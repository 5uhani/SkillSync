from flask import Blueprint, jsonify, request
from pydantic import ValidationError

from app.extensions import db
from app.middleware import role_required

from app.models import (
    User,
    Role,
    Department,
    Location,
    Skill,
    Course,
    UserSkill
)

from app.schemas.admin import (
    EmployeeUpdateSchema,
    UserRoleUpdateSchema,
    SkillCreateSchema,
    SkillUpdateSchema,
    CourseCreateSchema,
    CourseUpdateSchema,
    EmployeeSkillsUpdateSchema
)

from app.services.admin_service import (
    get_dashboard_stats,
    create_employee_with_transaction,
    get_all_employees,
    get_employee_by_id,
    update_employee,
    soft_delete_employee,
    update_employee_roles,
    get_employee_skills_admin,
    update_employee_skills_admin
)

from app.services.auth_service import get_user_roles
from app.services.resume_service import extract_text_from_resume
from app.services.skill_extraction_service import (
    assign_extracted_skills_to_user
)


admin_bp = Blueprint("admin", __name__)


# ============================================================
# ADMIN DASHBOARD
# ============================================================

@admin_bp.get("/dashboard")
@role_required("ADMIN")
def dashboard():
    """
    Admin Dashboard
    ---
    tags:
      - Admin
    security:
      - BearerAuth: []

    responses:
      200:
        description: Dashboard statistics retrieved successfully
        schema:
          type: object
          properties:
            success:
              type: boolean
              example: true
            dashboard:
              type: object
              example:
                total_employees: 25
                active_employees: 23
                total_skills: 18
                total_courses: 10

      401:
        description: Authentication required

      403:
        description: Admin access required
    """

    stats = get_dashboard_stats()

    return jsonify({
        "success": True,
        "dashboard": stats
    }), 200


# ============================================================
# EMPLOYEES
# ============================================================

@admin_bp.get("/employees")
@role_required("ADMIN")
def list_employees():
    """
    Get All Employees
    ---
    tags:
      - Admin - Employees

    security:
      - BearerAuth: []

    responses:
      200:
        description: Employees retrieved successfully
        schema:
          type: object
          properties:
            success:
              type: boolean
              example: true
            employees:
              type: array
              items:
                type: object

      401:
        description: Authentication required

      403:
        description: Admin access required
    """

    employees = get_all_employees()

    return jsonify({
        "success": True,
        "employees": employees
    }), 200


@admin_bp.post("/employees")
@role_required("ADMIN")
def create_employee():
    """
    Create Employee
    ---
    tags:
      - Admin - Employees

    security:
      - BearerAuth: []

    consumes:
      - application/json
      - multipart/form-data

    parameters:

      - in: body
        name: body
        required: false
        schema:
          type: object
          required:
            - employee_code
            - full_name
            - email
            - password
          properties:

            employee_code:
              type: string
              example: EMP001

            full_name:
              type: string
              example: John Doe

            email:
              type: string
              format: email
              example: john@example.com

            password:
              type: string
              format: password
              example: Test@123

            department_id:
              type: integer
              example: 1

            location_id:
              type: integer
              example: 1

            experience_level:
              type: string
              example: INTERMEDIATE

            roles:
              type: array
              items:
                type: string
              example:
                - EMPLOYEE

    responses:

      201:
        description: Employee created successfully
        schema:
          type: object
          properties:
            success:
              type: boolean
              example: true

            message:
              type: string
              example: Employee created successfully

            employee:
              type: object

      400:
        description: Missing or invalid employee information

      401:
        description: Authentication required

      403:
        description: Admin access required
    """

    # --------------------------------------------------------
    # MULTIPART REQUEST
    # --------------------------------------------------------

    if request.content_type and "multipart/form-data" in request.content_type:

        form = request.form

        employee_code = form.get("employee_code")
        full_name = form.get("full_name")
        email = form.get("email")
        password = form.get("password")

        department_id = (
            int(form.get("department_id"))
            if form.get("department_id")
            else None
        )

        location_id = (
            int(form.get("location_id"))
            if form.get("location_id")
            else None
        )

        experience_level = form.get(
            "experience_level",
            "INTERMEDIATE"
        )

        roles_str = form.get(
            "roles",
            "EMPLOYEE"
        )

        roles = [
            r.strip()
            for r in roles_str.split(",")
            if r.strip()
        ]

        resume_file = request.files.get("resume")

    # --------------------------------------------------------
    # JSON REQUEST
    # --------------------------------------------------------

    else:

        json_data = request.get_json() or {}

        employee_code = json_data.get("employee_code")
        full_name = json_data.get("full_name")
        email = json_data.get("email")
        password = json_data.get("password")

        department_id = json_data.get("department_id")
        location_id = json_data.get("location_id")

        experience_level = json_data.get(
            "experience_level",
            "INTERMEDIATE"
        )

        roles = json_data.get(
            "roles",
            ["EMPLOYEE"]
        )

        if isinstance(roles, str):
            roles = [
                r.strip()
                for r in roles.split(",")
                if r.strip()
            ]

        resume_file = None

    # --------------------------------------------------------
    # VALIDATION
    # --------------------------------------------------------

    if not employee_code or not full_name or not email or not password:

        return jsonify({
            "success": False,
            "message": (
                "Missing required fields: "
                "employee_code, full_name, email, password"
            )
        }), 400

    # --------------------------------------------------------
    # CREATE EMPLOYEE
    # --------------------------------------------------------

    user, assigned_roles, extracted_skills, error = (
        create_employee_with_transaction(
            employee_code=employee_code,
            full_name=full_name,
            email=email,
            password=password,
            department_id=department_id,
            location_id=location_id,
            experience_level=experience_level,
            roles=roles,
            resume_file=resume_file
        )
    )

    if error:

        return jsonify({
            "success": False,
            "message": error
        }), 400

    return jsonify({
        "success": True,
        "message": "Employee created successfully",
        "employee": {
            **user.to_dict(),
            "roles": assigned_roles,
            "extracted_skills": extracted_skills or []
        }
    }), 201


@admin_bp.get("/employees/<int:user_id>")
@role_required("ADMIN")
def get_employee(user_id):
    """
    Get Employee By ID
    ---
    tags:
      - Admin - Employees

    security:
      - BearerAuth: []

    parameters:
      - in: path
        name: user_id
        required: true
        type: integer
        example: 1

    responses:

      200:
        description: Employee retrieved successfully

      401:
        description: Authentication required

      403:
        description: Admin access required

      404:
        description: Employee not found
    """

    employee = get_employee_by_id(user_id)

    if not employee:

        return jsonify({
            "success": False,
            "message": "Employee not found"
        }), 404

    return jsonify({
        "success": True,
        "employee": employee
    }), 200


@admin_bp.put("/employees/<int:user_id>")
@role_required("ADMIN")
def update_employee_endpoint(user_id):
    """
    Update Employee
    ---
    tags:
      - Admin - Employees

    security:
      - BearerAuth: []

    parameters:

      - in: path
        name: user_id
        required: true
        type: integer
        example: 1

      - in: body
        name: body
        required: true
        schema:
          type: object
          properties:

            full_name:
              type: string
              example: John Updated

            email:
              type: string
              example: john.updated@example.com

            department_id:
              type: integer
              example: 2

            location_id:
              type: integer
              example: 1

            experience_level:
              type: string
              example: ADVANCED

            is_active:
              type: boolean
              example: true

    responses:

      200:
        description: Employee updated successfully

      400:
        description: Validation error

      401:
        description: Authentication required

      403:
        description: Admin access required

      404:
        description: Employee not found
    """

    try:

        data = EmployeeUpdateSchema(
            **(request.get_json() or {})
        )

    except ValidationError as error:

        return jsonify({
            "success": False,
            "errors": error.errors()
        }), 400

    user, error = update_employee(
        user_id,
        data.model_dump(exclude_unset=True)
    )

    if error:

        return jsonify({
            "success": False,
            "message": error
        }), 400

    return jsonify({
        "success": True,
        "message": "Employee updated successfully",
        "employee": user.to_dict()
    }), 200


@admin_bp.delete("/employees/<int:user_id>")
@role_required("ADMIN")
def delete_employee(user_id):
    """
    Deactivate Employee
    ---
    tags:
      - Admin - Employees

    security:
      - BearerAuth: []

    parameters:
      - in: path
        name: user_id
        required: true
        type: integer
        example: 1

    responses:

      200:
        description: Employee deactivated successfully

      401:
        description: Authentication required

      403:
        description: Admin access required

      404:
        description: Employee not found
    """

    success, error = soft_delete_employee(user_id)

    if not success:

        return jsonify({
            "success": False,
            "message": error
        }), 404

    return jsonify({
        "success": True,
        "message": "Employee deactivated successfully (soft-deleted)"
    }), 200


# ============================================================
# EMPLOYEE SKILLS
# ============================================================

@admin_bp.get("/employees/<int:user_id>/skills")
@role_required("ADMIN")
def get_user_skills(user_id):
    """
    Get Employee Skills
    ---
    tags:
      - Admin - Employee Skills

    security:
      - BearerAuth: []

    parameters:
      - in: path
        name: user_id
        required: true
        type: integer
        example: 1

    responses:

      200:
        description: Employee skills retrieved successfully

      401:
        description: Authentication required

      403:
        description: Admin access required

      404:
        description: Employee not found
    """

    skills = get_employee_skills_admin(user_id)

    return jsonify({
        "success": True,
        "skills": skills
    }), 200


@admin_bp.put("/employees/<int:user_id>/skills")
@role_required("ADMIN")
def update_user_skills(user_id):
    """
    Update Employee Skills
    ---
    tags:
      - Admin - Employee Skills

    security:
      - BearerAuth: []

    parameters:

      - in: path
        name: user_id
        required: true
        type: integer
        example: 1

      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - skills
          properties:

            skills:
              type: array
              items:
                type: object
                properties:

                  skill_id:
                    type: integer
                    example: 1

                  self_level:
                    type: integer
                    example: 4

                  validated_level:
                    type: integer
                    example: 4

                  target_level:
                    type: integer
                    example: 5

                  years_experience:
                    type: number
                    example: 2.5

    responses:

      200:
        description: Employee skills updated successfully

      400:
        description: Validation error

      401:
        description: Authentication required

      403:
        description: Admin access required
    """

    try:

        data = EmployeeSkillsUpdateSchema(
            **(request.get_json() or {})
        )

    except ValidationError as error:

        return jsonify({
            "success": False,
            "errors": error.errors()
        }), 400

    skills_data = [
        s.model_dump()
        for s in data.skills
    ]

    updated, error = update_employee_skills_admin(
        user_id,
        skills_data
    )

    if error:

        return jsonify({
            "success": False,
            "message": error
        }), 400

    return jsonify({
        "success": True,
        "message": "Employee skills updated successfully",
        "skills": updated
    }), 200


# ============================================================
# EMPLOYEE ROLES
# ============================================================

@admin_bp.get("/employees/<int:user_id>/roles")
@role_required("ADMIN")
def get_roles_for_employee(user_id):
    """
    Get Employee Roles
    ---
    tags:
      - Admin - Employee Roles

    security:
      - BearerAuth: []

    parameters:
      - in: path
        name: user_id
        required: true
        type: integer
        example: 1

    responses:

      200:
        description: Employee roles retrieved successfully

      401:
        description: Authentication required

      403:
        description: Admin access required

      404:
        description: Employee not found
    """

    user = User.query.filter_by(
        user_id=user_id
    ).first()

    if not user:

        return jsonify({
            "success": False,
            "message": "Employee not found"
        }), 404

    roles = get_user_roles(user_id)

    return jsonify({
        "success": True,
        "user_id": user_id,
        "roles": roles
    }), 200


@admin_bp.put("/employees/<int:user_id>/roles")
@role_required("ADMIN")
def set_employee_roles(user_id):
    """
    Update Employee Roles
    ---
    tags:
      - Admin - Employee Roles

    security:
      - BearerAuth: []

    parameters:

      - in: path
        name: user_id
        required: true
        type: integer
        example: 1

      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - roles
          properties:

            roles:
              type: array
              items:
                type: string
              example:
                - EMPLOYEE
                - SME

    responses:

      200:
        description: Employee roles updated successfully

      400:
        description: Validation error

      401:
        description: Authentication required

      403:
        description: Admin access required

      404:
        description: Employee not found
    """

    try:

        data = UserRoleUpdateSchema(
            **(request.get_json() or {})
        )

    except ValidationError as error:

        return jsonify({
            "success": False,
            "errors": error.errors()
        }), 400

    roles, error = update_employee_roles(
        user_id,
        data.roles
    )

    if error:

        return jsonify({
            "success": False,
            "message": error
        }), 400

    return jsonify({
        "success": True,
        "message": "Employee roles updated successfully",
        "user_id": user_id,
        "roles": roles
    }), 200


# ============================================================
# RESUME
# ============================================================

@admin_bp.post("/employees/<int:user_id>/resume")
@role_required("ADMIN")
def upload_employee_resume(user_id):
    """
    Upload Employee Resume
    ---
    tags:
      - Admin - Resume

    security:
      - BearerAuth: []

    consumes:
      - multipart/form-data

    parameters:

      - in: path
        name: user_id
        required: true
        type: integer
        example: 1

      - in: formData
        name: resume
        required: true
        type: file

    responses:

      200:
        description: Resume processed successfully

      400:
        description: Resume processing failed

      401:
        description: Authentication required

      403:
        description: Admin access required

      404:
        description: Employee not found
    """

    user = User.query.filter_by(
        user_id=user_id
    ).first()

    if not user:

        return jsonify({
            "success": False,
            "message": "Employee not found"
        }), 404

    resume_file = request.files.get("resume")

    if not resume_file:

        return jsonify({
            "success": False,
            "message": "No resume file provided"
        }), 400

    try:

        resume_text = extract_text_from_resume(
            resume_file
        )

        created_skills = assign_extracted_skills_to_user(
            user_id,
            resume_text
        )

        db.session.commit()

        matched_names = []

        for cs in created_skills:

            sk = Skill.query.filter_by(
                skill_id=cs.skill_id
            ).first()

            if sk:
                matched_names.append(
                    sk.skill_name
                )

        return jsonify({
            "success": True,
            "message": (
                "Resume processed successfully. "
                f"Extracted {len(created_skills)} skills."
            ),
            "extracted_skills": matched_names
        }), 200

    except Exception as e:

        db.session.rollback()

        return jsonify({
            "success": False,
            "message": str(e)
        }), 400


@admin_bp.get("/employees/<int:user_id>/resume")
@role_required("ADMIN")
def get_resume_status(user_id):
    """
    Get Resume Skill Status
    ---
    tags:
      - Admin - Resume

    security:
      - BearerAuth: []

    parameters:
      - in: path
        name: user_id
        required: true
        type: integer
        example: 1

    responses:

      200:
        description: Resume extracted skill status retrieved successfully

      401:
        description: Authentication required

      403:
        description: Admin access required

      404:
        description: Employee not found
    """

    user = User.query.filter_by(
        user_id=user_id
    ).first()

    if not user:

        return jsonify({
            "success": False,
            "message": "Employee not found"
        }), 404

    pending_skills = UserSkill.query.filter_by(
        user_id=user_id,
        validation_status="PENDING"
    ).all()

    results = []

    for ps in pending_skills:

        sk = Skill.query.filter_by(
            skill_id=ps.skill_id
        ).first()

        results.append({
            "skill_id": ps.skill_id,
            "skill_name": (
                sk.skill_name
                if sk
                else None
            ),
            "validation_status": (
                ps.validation_status
            )
        })

    return jsonify({
        "success": True,
        "user_id": user_id,
        "pending_resume_skills": results
    }), 200


# ============================================================
# MASTER DATA
# ============================================================

@admin_bp.get("/roles")
@role_required("ADMIN")
def list_roles():
    """
    List Roles
    ---
    tags:
      - Admin - Master Data

    security:
      - BearerAuth: []

    responses:

      200:
        description: Roles retrieved successfully

      401:
        description: Authentication required

      403:
        description: Admin access required
    """

    roles = Role.query.all()

    return jsonify({
        "success": True,
        "roles": [
            r.to_dict()
            for r in roles
        ]
    }), 200


@admin_bp.get("/departments")
@role_required("ADMIN")
def list_departments():
    """
    List Departments
    ---
    tags:
      - Admin - Master Data

    security:
      - BearerAuth: []

    responses:

      200:
        description: Departments retrieved successfully

      401:
        description: Authentication required

      403:
        description: Admin access required
    """

    depts = Department.query.all()

    return jsonify({
        "success": True,
        "departments": [
            d.to_dict()
            for d in depts
        ]
    }), 200


@admin_bp.get("/locations")
@role_required("ADMIN")
def list_locations():
    """
    List Locations
    ---
    tags:
      - Admin - Master Data

    security:
      - BearerAuth: []

    responses:

      200:
        description: Locations retrieved successfully

      401:
        description: Authentication required

      403:
        description: Admin access required
    """

    locations = Location.query.all()

    return jsonify({
        "success": True,
        "locations": [
            l.to_dict()
            for l in locations
        ]
    }), 200


# ============================================================
# SKILLS
# ============================================================

@admin_bp.get("/skills")
@role_required("ADMIN")
def list_skills():
    """
    List Skills
    ---
    tags:
      - Admin - Skills

    security:
      - BearerAuth: []

    responses:

      200:
        description: Skills retrieved successfully

      401:
        description: Authentication required

      403:
        description: Admin access required
    """

    skills = Skill.query.all()

    return jsonify({
        "success": True,
        "skills": [
            s.to_dict()
            for s in skills
        ]
    }), 200


@admin_bp.post("/skills")
@role_required("ADMIN")
def create_skill():
    """
    Create Skill
    ---
    tags:
      - Admin - Skills

    security:
      - BearerAuth: []

    parameters:

      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - category_id
            - skill_name

          properties:

            category_id:
              type: integer
              example: 1

            skill_name:
              type: string
              example: Python

            description:
              type: string
              example: Python programming

            max_level:
              type: integer
              example: 5

            is_active:
              type: boolean
              example: true

    responses:

      201:
        description: Skill created successfully

      400:
        description: Validation error

      409:
        description: Skill already exists

      401:
        description: Authentication required

      403:
        description: Admin access required
    """

    try:

        data = SkillCreateSchema(
            **(request.get_json() or {})
        )

    except ValidationError as error:

        return jsonify({
            "success": False,
            "errors": error.errors()
        }), 400

    existing = Skill.query.filter_by(
        skill_name=data.skill_name
    ).first()

    if existing:

        return jsonify({
            "success": False,
            "message": (
                f"Skill '{data.skill_name}' already exists"
            )
        }), 409

    skill = Skill(
        category_id=data.category_id,
        skill_name=data.skill_name,
        description=data.description,
        max_level=data.max_level,
        is_active=data.is_active
    )

    db.session.add(skill)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Skill created successfully",
        "skill": skill.to_dict()
    }), 201


@admin_bp.put("/skills/<int:skill_id>")
@role_required("ADMIN")
def update_skill(skill_id):
    """
    Update Skill
    ---
    tags:
      - Admin - Skills

    security:
      - BearerAuth: []

    parameters:

      - in: path
        name: skill_id
        required: true
        type: integer
        example: 1

      - in: body
        name: body
        required: true
        schema:
          type: object
          properties:

            category_id:
              type: integer
              example: 1

            skill_name:
              type: string
              example: Advanced Python

            description:
              type: string
              example: Advanced Python programming

            max_level:
              type: integer
              example: 5

            is_active:
              type: boolean
              example: true

    responses:

      200:
        description: Skill updated successfully

      400:
        description: Validation error

      404:
        description: Skill not found

      409:
        description: Skill already exists

      401:
        description: Authentication required

      403:
        description: Admin access required
    """

    skill = Skill.query.filter_by(
        skill_id=skill_id
    ).first()

    if not skill:

        return jsonify({
            "success": False,
            "message": "Skill not found"
        }), 404

    try:

        data = SkillUpdateSchema(
            **(request.get_json() or {})
        )

    except ValidationError as error:

        return jsonify({
            "success": False,
            "errors": error.errors()
        }), 400

    if data.skill_name is not None:

        existing = Skill.query.filter(
            Skill.skill_name == data.skill_name,
            Skill.skill_id != skill_id
        ).first()

        if existing:

            return jsonify({
                "success": False,
                "message": (
                    f"Skill '{data.skill_name}' already exists"
                )
            }), 409

        skill.skill_name = data.skill_name

    if data.category_id is not None:
        skill.category_id = data.category_id

    if data.description is not None:
        skill.description = data.description

    if data.max_level is not None:
        skill.max_level = data.max_level

    if data.is_active is not None:
        skill.is_active = data.is_active

    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Skill updated successfully",
        "skill": skill.to_dict()
    }), 200


@admin_bp.delete("/skills/<int:skill_id>")
@role_required("ADMIN")
def delete_skill(skill_id):
    """
    Deactivate Skill
    ---
    tags:
      - Admin - Skills

    security:
      - BearerAuth: []

    parameters:
      - in: path
        name: skill_id
        required: true
        type: integer
        example: 1

    responses:

      200:
        description: Skill deactivated successfully

      401:
        description: Authentication required

      403:
        description: Admin access required

      404:
        description: Skill not found
    """

    skill = Skill.query.filter_by(
        skill_id=skill_id
    ).first()

    if not skill:

        return jsonify({
            "success": False,
            "message": "Skill not found"
        }), 404

    skill.is_active = False

    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Skill deactivated successfully"
    }), 200


# ============================================================
# COURSES
# ============================================================

@admin_bp.get("/courses")
@role_required("ADMIN")
def list_courses():
    """
    List Courses
    ---
    tags:
      - Admin - Courses

    security:
      - BearerAuth: []

    responses:

      200:
        description: Courses retrieved successfully

      401:
        description: Authentication required

      403:
        description: Admin access required
    """

    courses = Course.query.all()

    return jsonify({
        "success": True,
        "courses": [
            c.to_dict()
            for c in courses
        ]
    }), 200


@admin_bp.post("/courses")
@role_required("ADMIN")
def create_course():
    """
    Create Course
    ---
    tags:
      - Admin - Courses

    security:
      - BearerAuth: []

    parameters:

      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - title

          properties:

            title:
              type: string
              example: Python Advanced Training

            description:
              type: string
              example: Advanced Python programming course

            provider:
              type: string
              example: SkillSync

            course_url:
              type: string
              example: https://example.com/course

            difficulty:
              type: string
              example: INTERMEDIATE

            duration_hours:
              type: number
              example: 20

            course_type:
              type: string
              example: ONLINE

            is_internal:
              type: boolean
              example: true

            is_active:
              type: boolean
              example: true

    responses:

      201:
        description: Course created successfully

      400:
        description: Validation error

      401:
        description: Authentication required

      403:
        description: Admin access required
    """

    try:

        data = CourseCreateSchema(
            **(request.get_json() or {})
        )

    except ValidationError as error:

        return jsonify({
            "success": False,
            "errors": error.errors()
        }), 400

    course = Course(
        title=data.title,
        description=data.description,
        provider=data.provider,
        course_url=data.course_url,
        difficulty=data.difficulty,
        duration_hours=data.duration_hours,
        course_type=data.course_type,
        is_internal=data.is_internal,
        is_active=data.is_active
    )

    db.session.add(course)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Course created successfully",
        "course": course.to_dict()
    }), 201


@admin_bp.put("/courses/<int:course_id>")
@role_required("ADMIN")
def update_course(course_id):
    """
    Update Course
    ---
    tags:
      - Admin - Courses

    security:
      - BearerAuth: []

    parameters:

      - in: path
        name: course_id
        required: true
        type: integer
        example: 1

      - in: body
        name: body
        required: true
        schema:
          type: object
          properties:

            title:
              type: string
              example: Updated Python Course

            description:
              type: string

            provider:
              type: string

            course_url:
              type: string

            difficulty:
              type: string

            duration_hours:
              type: number

            course_type:
              type: string

            is_internal:
              type: boolean

            is_active:
              type: boolean

    responses:

      200:
        description: Course updated successfully

      400:
        description: Validation error

      401:
        description: Authentication required

      403:
        description: Admin access required

      404:
        description: Course not found
    """

    course = Course.query.filter_by(
        course_id=course_id
    ).first()

    if not course:

        return jsonify({
            "success": False,
            "message": "Course not found"
        }), 404

    try:

        data = CourseUpdateSchema(
            **(request.get_json() or {})
        )

    except ValidationError as error:

        return jsonify({
            "success": False,
            "errors": error.errors()
        }), 400

    if data.title is not None:
        course.title = data.title

    if data.description is not None:
        course.description = data.description

    if data.provider is not None:
        course.provider = data.provider

    if data.course_url is not None:
        course.course_url = data.course_url

    if data.difficulty is not None:
        course.difficulty = data.difficulty

    if data.duration_hours is not None:
        course.duration_hours = data.duration_hours

    if data.course_type is not None:
        course.course_type = data.course_type

    if data.is_internal is not None:
        course.is_internal = data.is_internal

    if data.is_active is not None:
        course.is_active = data.is_active

    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Course updated successfully",
        "course": course.to_dict()
    }), 200


@admin_bp.delete("/courses/<int:course_id>")
@role_required("ADMIN")
def delete_course(course_id):
    """
    Deactivate Course
    ---
    tags:
      - Admin - Courses

    security:
      - BearerAuth: []

    parameters:

      - in: path
        name: course_id
        required: true
        type: integer
        example: 1

    responses:

      200:
        description: Course deactivated successfully

      401:
        description: Authentication required

      403:
        description: Admin access required

      404:
        description: Course not found
    """

    course = Course.query.filter_by(
        course_id=course_id
    ).first()

    if not course:

        return jsonify({
            "success": False,
            "message": "Course not found"
        }), 404

    course.is_active = False

    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Course deactivated successfully"
    }), 200