from app.extensions import db
from app.models import (
    User,
    UserSkill,
    Skill,
    Department,
    Location,
    TrainingSession,
    TrainingModule,
    SessionParticipant,
    Roadmap,
    RoadmapItem,
    Goal,
    Milestone,
    Certification,
    Notification,
    ProjectMember,
    ProjectSkillRequirement
)


def get_employee_profile_details(user_id: int):
    user = User.query.filter_by(user_id=user_id).first()
    if not user:
        return None

    department = Department.query.filter_by(department_id=user.department_id).first() if user.department_id else None
    location = Location.query.filter_by(location_id=user.location_id).first() if user.location_id else None

    user_skills = UserSkill.query.filter_by(user_id=user_id).all()
    skills_data = []
    for item in user_skills:
        skill_obj = Skill.query.filter_by(skill_id=item.skill_id).first()
        d = item.to_dict()
        d["skill_name"] = skill_obj.skill_name if skill_obj else None
        d["category_id"] = skill_obj.category_id if skill_obj else None
        skills_data.append(d)

    # Calculate skill gaps based on project requirements for projects the user is a member of
    user_project_memberships = ProjectMember.query.filter_by(user_id=user_id).all()
    skill_gaps = []
    user_skill_map = {item.skill_id: (item.validated_level or item.self_level or 0) for item in user_skills}

    for pm in user_project_memberships:
        requirements = ProjectSkillRequirement.query.filter_by(project_id=pm.project_id).all()
        for req in requirements:
            current_lvl = user_skill_map.get(req.skill_id, 0)
            if current_lvl < req.required_level:
                skill_obj = Skill.query.filter_by(skill_id=req.skill_id).first()
                skill_gaps.append({
                    "project_id": req.project_id,
                    "skill_id": req.skill_id,
                    "skill_name": skill_obj.skill_name if skill_obj else None,
                    "current_level": current_lvl,
                    "required_level": req.required_level,
                    "gap": req.required_level - current_lvl,
                    "priority": req.priority
                })

    return {
        "user": {
            **user.to_dict(),
            "department_name": department.department_name if department else None,
            "location_name": location.location_name if location else None,
            "city": location.city if location else None
        },
        "skills": skills_data,
        "skill_gaps": skill_gaps
    }


def get_employee_skills_list(user_id: int):
    user_skills = UserSkill.query.filter_by(user_id=user_id).all()
    results = []
    for item in user_skills:
        skill_obj = Skill.query.filter_by(skill_id=item.skill_id).first()
        d = item.to_dict()
        d["skill_name"] = skill_obj.skill_name if skill_obj else None
        results.append(d)
    return results


def get_employee_upcoming_training(user_id: int):
    participants = SessionParticipant.query.filter_by(employee_id=user_id).all()
    sessions = []
    for p in participants:
        session = TrainingSession.query.filter(
            TrainingSession.session_id == p.session_id,
            TrainingSession.status.in_(["SCHEDULED", "IN_PROGRESS"])
        ).first()

        if not session:
            continue

        modules = (
            TrainingModule.query
            .filter_by(session_id=session.session_id, is_published=True)
            .order_by(TrainingModule.module_order)
            .all()
        )

        sessions.append({
            **session.to_dict(),
            "modules": [m.to_dict() for m in modules],
            "attendance_status": p.attendance_status,
            "pre_level": p.pre_level
        })
    return sessions


def get_employee_training_history(user_id: int):
    participants = SessionParticipant.query.filter_by(employee_id=user_id).all()
    history = []
    for p in participants:
        session = TrainingSession.query.filter_by(session_id=p.session_id).first()
        if not session:
            continue

        history.append({
            **session.to_dict(),
            "attendance_status": p.attendance_status,
            "pre_level": p.pre_level,
            "post_level": p.post_level,
            "feedback_rating": p.feedback_rating,
            "feedback_comment": p.feedback_comment
        })
    return history


def get_employee_roadmap_details(user_id: int):
    roadmap = Roadmap.query.filter_by(user_id=user_id).first()
    if not roadmap:
        return None

    items = (
        RoadmapItem.query
        .filter_by(roadmap_id=roadmap.roadmap_id)
        .order_by(RoadmapItem.sequence_number)
        .all()
    )

    roadmap_dict = roadmap.to_dict()
    roadmap_dict["items"] = [item.to_dict() for item in items]
    return roadmap_dict


def get_user_notifications(user_id: int):
    notifications = (
        Notification.query
        .filter_by(user_id=user_id)
        .order_by(Notification.created_at.desc())
        .all()
    )
    return [n.to_dict() for n in notifications]


def mark_notification_read(user_id: int, notification_id: int) -> bool:
    notification = Notification.query.filter_by(notification_id=notification_id, user_id=user_id).first()
    if not notification:
        return False
    notification.is_read = True
    db.session.commit()
    return True
