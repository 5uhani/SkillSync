from flask import Blueprint, jsonify
from app.extensions import db
from app.middleware import get_current_user_id, role_required
from app.models import (
    Project,
    ProjectMember,
    ProjectSkillRequirement,
    User,
    UserSkill,
    Skill,
    Department
)

manager_bp = Blueprint("manager", __name__)


@manager_bp.get("/projects")
@role_required("MANAGER")
def get_projects():
    """
    Get projects accessible to the current manager.

    ---
    tags:
      - Manager

    security:
      - Bearer: []

    responses:
      200:
        description: List of projects managed by or associated with the current manager.
        schema:
          type: object
          properties:
            success:
              type: boolean
              example: true
            projects:
              type: array
              items:
                type: object
                properties:
                  project_id:
                    type: integer
                    example: 1
                  project_name:
                    type: string
                    example: SkillSync Platform
                  manager_id:
                    type: integer
                    example: 10
                  members_count:
                    type: integer
                    example: 8
                  skill_requirements_count:
                    type: integer
                    example: 5

      401:
        description: Authentication required.

      403:
        description: User is not a manager.

    """
    manager_id = get_current_user_id()

    projects = Project.query.filter(
        (Project.manager_id == manager_id) |
        (Project.project_id.in_(
            db.session.query(ProjectMember.project_id).filter_by(
                user_id=manager_id
            )
        ))
    ).all()

    results = []

    for p in projects:
        members_count = ProjectMember.query.filter_by(
            project_id=p.project_id
        ).count()

        reqs_count = ProjectSkillRequirement.query.filter_by(
            project_id=p.project_id
        ).count()

        d = p.to_dict()
        d["members_count"] = members_count
        d["skill_requirements_count"] = reqs_count

        results.append(d)

    return jsonify({
        "success": True,
        "projects": results
    }), 200


@manager_bp.get("/skill-gaps")
@role_required("MANAGER")
def get_manager_skill_gaps():
    """
    Get skill gaps across all projects managed by the current manager.

    ---
    tags:
      - Manager

    security:
      - Bearer: []

    responses:
      200:
        description: Skill gap information for manager projects.
        schema:
          type: object
          properties:
            success:
              type: boolean
              example: true
            skill_gaps:
              type: array
              items:
                type: object
                properties:
                  project_id:
                    type: integer
                    example: 1
                  project_name:
                    type: string
                    example: SkillSync Platform
                  skill_id:
                    type: integer
                    example: 5
                  skill_name:
                    type: string
                    example: Python
                  required_level:
                    type: integer
                    example: 4
                  required_people:
                    type: integer
                    example: 3
                  qualified_people:
                    type: integer
                    example: 2
                  people_gap:
                    type: integer
                    example: 1
                  priority:
                    type: string
                    example: HIGH
                  required_by_date:
                    type: string
                    format: date
                    example: 2026-10-15

      401:
        description: Authentication required.

      403:
        description: User is not a manager.

    """
    manager_id = get_current_user_id()

    projects = Project.query.filter_by(
        manager_id=manager_id
    ).all()

    all_gaps = []

    for p in projects:
        reqs = ProjectSkillRequirement.query.filter_by(
            project_id=p.project_id
        ).all()

        members = ProjectMember.query.filter_by(
            project_id=p.project_id
        ).all()

        member_ids = [m.user_id for m in members]

        for req in reqs:
            sk = Skill.query.filter_by(
                skill_id=req.skill_id
            ).first()

            qualified_count = 0

            if member_ids:
                qualified_count = (
                    UserSkill.query
                    .filter(
                        UserSkill.user_id.in_(member_ids),
                        UserSkill.skill_id == req.skill_id,
                        (
                            (UserSkill.validated_level >= req.required_level) |
                            (UserSkill.self_level >= req.required_level)
                        )
                    )
                    .count()
                )

            gap_count = max(
                0,
                req.required_people - qualified_count
            )

            all_gaps.append({
                "project_id": p.project_id,
                "project_name": p.project_name,
                "skill_id": req.skill_id,
                "skill_name": sk.skill_name if sk else None,
                "required_level": req.required_level,
                "required_people": req.required_people,
                "qualified_people": qualified_count,
                "people_gap": gap_count,
                "priority": req.priority,
                "required_by_date": (
                    req.required_by_date.isoformat()
                    if req.required_by_date
                    else None
                )
            })

    return jsonify({
        "success": True,
        "skill_gaps": all_gaps
    }), 200


@manager_bp.get("/projects/<int:project_id>/skill-gaps")
@role_required("MANAGER")
def get_project_skill_gaps(project_id):
    """
    Get detailed skill gaps for a specific project.

    ---
    tags:
      - Manager

    security:
      - Bearer: []

    parameters:
      - name: project_id
        in: path
        required: true
        type: integer
        description: ID of the project.
        example: 1

    responses:
      200:
        description: Detailed skill gap information for the project.
        schema:
          type: object
          properties:
            success:
              type: boolean
              example: true
            project:
              type: object
            skill_gaps:
              type: array
              items:
                type: object
                properties:
                  requirement_id:
                    type: integer
                    example: 1
                  skill_id:
                    type: integer
                    example: 5
                  skill_name:
                    type: string
                    example: Python
                  required_level:
                    type: integer
                    example: 4
                  required_people:
                    type: integer
                    example: 3
                  required_smes:
                    type: integer
                    example: 1
                  qualified_count:
                    type: integer
                    example: 2
                  people_gap:
                    type: integer
                    example: 1
                  priority:
                    type: string
                    example: HIGH
                  qualified_members:
                    type: array
                    items:
                      type: object
                  unqualified_members:
                    type: array
                    items:
                      type: object

      401:
        description: Authentication required.

      403:
        description: User is not a manager.

      404:
        description: Project not found.

    """
    project = Project.query.filter_by(
        project_id=project_id
    ).first()

    if not project:
        return jsonify({
            "success": False,
            "message": "Project not found"
        }), 404

    reqs = ProjectSkillRequirement.query.filter_by(
        project_id=project_id
    ).all()

    members = ProjectMember.query.filter_by(
        project_id=project_id
    ).all()

    member_ids = [m.user_id for m in members]

    project_gaps = []

    for req in reqs:
        sk = Skill.query.filter_by(
            skill_id=req.skill_id
        ).first()

        qualified_members = []
        unqualified_members = []

        if member_ids:
            user_skills = (
                UserSkill.query
                .filter(
                    UserSkill.user_id.in_(member_ids),
                    UserSkill.skill_id == req.skill_id
                )
                .all()
            )

            for us in user_skills:
                u = User.query.filter_by(
                    user_id=us.user_id
                ).first()

                lvl = (
                    us.validated_level
                    or us.self_level
                    or 0
                )

                item = {
                    "user_id": us.user_id,
                    "full_name": u.full_name if u else "",
                    "level": lvl,
                    "validation_status": us.validation_status
                }

                if lvl >= req.required_level:
                    qualified_members.append(item)
                else:
                    unqualified_members.append(item)

        project_gaps.append({
            "requirement_id": req.requirement_id,
            "skill_id": req.skill_id,
            "skill_name": sk.skill_name if sk else None,
            "required_level": req.required_level,
            "required_people": req.required_people,
            "required_smes": req.required_smes,
            "qualified_count": len(qualified_members),
            "people_gap": max(
                0,
                req.required_people - len(qualified_members)
            ),
            "priority": req.priority,
            "qualified_members": qualified_members,
            "unqualified_members": unqualified_members
        })

    return jsonify({
        "success": True,
        "project": project.to_dict(),
        "skill_gaps": project_gaps
    }), 200


@manager_bp.get("/skill-heatmap")
@role_required("MANAGER")
def skill_heatmap():
    """
    Get skill heatmap for active users in the manager's department.

    ---
    tags:
      - Manager

    security:
      - Bearer: []

    responses:
      200:
        description: Skill heatmap containing employees and their skill levels.
        schema:
          type: object
          properties:
            success:
              type: boolean
              example: true
            department_id:
              type: integer
              nullable: true
              example: 2
            skills:
              type: array
              items:
                type: object
            heatmap:
              type: array
              items:
                type: object
                properties:
                  user_id:
                    type: integer
                    example: 101
                  full_name:
                    type: string
                    example: John Doe
                  employee_code:
                    type: string
                    example: EMP001
                  skills:
                    type: array
                    items:
                      type: object
                      properties:
                        skill_id:
                          type: integer
                          example: 1
                        skill_name:
                          type: string
                          example: Python
                        level:
                          type: integer
                          example: 4

      401:
        description: Authentication required.

      403:
        description: User is not a manager.

    """
    manager_id = get_current_user_id()

    manager = User.query.filter_by(
        user_id=manager_id
    ).first()

    dept_id = manager.department_id if manager else None

    if dept_id:
        team_users = User.query.filter_by(
            department_id=dept_id,
            is_active=True
        ).all()
    else:
        team_users = User.query.filter_by(
            is_active=True
        ).limit(20).all()

    skills = Skill.query.filter_by(
        is_active=True
    ).all()

    heatmap = []

    for u in team_users:
        user_skills = UserSkill.query.filter_by(
            user_id=u.user_id
        ).all()

        skill_map = {
            us.skill_id: (
                us.validated_level
                or us.self_level
                or 0
            )
            for us in user_skills
        }

        heatmap.append({
            "user_id": u.user_id,
            "full_name": u.full_name,
            "employee_code": u.employee_code,
            "skills": [
                {
                    "skill_id": s.skill_id,
                    "skill_name": s.skill_name,
                    "level": skill_map.get(
                        s.skill_id,
                        0
                    )
                }
                for s in skills
            ]
        })

    return jsonify({
        "success": True,
        "department_id": dept_id,
        "skills": [s.to_dict() for s in skills],
        "heatmap": heatmap
    }), 200


@manager_bp.get("/team/<int:department_id>/skills")
@role_required("MANAGER")
def team_department_skills(department_id):
    """
    Get skills of all active employees in a department.

    ---
    tags:
      - Manager

    security:
      - Bearer: []

    parameters:
      - name: department_id
        in: path
        required: true
        type: integer
        description: ID of the department.
        example: 2

    responses:
      200:
        description: Department employees and their skills.
        schema:
          type: object
          properties:
            success:
              type: boolean
              example: true
            department:
              type: object
            team_skills:
              type: array
              items:
                type: object
                properties:
                  user_id:
                    type: integer
                    example: 101
                  full_name:
                    type: string
                    example: John Doe
                  employee_code:
                    type: string
                    example: EMP001
                  email:
                    type: string
                    example: john@example.com
                  experience_level:
                    type: string
                    example: SENIOR
                  skills:
                    type: array
                    items:
                      type: object

      401:
        description: Authentication required.

      403:
        description: User is not a manager.

      404:
        description: Department not found.

    """
    dept = Department.query.filter_by(
        department_id=department_id
    ).first()

    if not dept:
        return jsonify({
            "success": False,
            "message": "Department not found"
        }), 404

    employees = User.query.filter_by(
        department_id=department_id,
        is_active=True
    ).all()

    results = []

    for emp in employees:
        user_skills = UserSkill.query.filter_by(
            user_id=emp.user_id
        ).all()

        emp_skills = []

        for us in user_skills:
            sk = Skill.query.filter_by(
                skill_id=us.skill_id
            ).first()

            d = us.to_dict()
            d["skill_name"] = (
                sk.skill_name if sk else None
            )

            emp_skills.append(d)

        results.append({
            "user_id": emp.user_id,
            "full_name": emp.full_name,
            "employee_code": emp.employee_code,
            "email": emp.email,
            "experience_level": emp.experience_level,
            "skills": emp_skills
        })

    return jsonify({
        "success": True,
        "department": dept.to_dict(),
        "team_skills": results
    }), 200