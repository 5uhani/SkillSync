from app.extensions import db
from app.models import (
    User,
    Role,
    UserRole,
    Department,
    Location,
    Skill,
    UserSkill,
    Course,
    TrainingSession,
    TrainingRequest,
    SMEProfile
)
from app.services.auth_service import hash_password, get_user_roles
from app.services.resume_service import extract_text_from_resume
from app.services.skill_extraction_service import assign_extracted_skills_to_user


def get_dashboard_stats():
    total_users = User.query.filter_by(is_active=True).count()
    total_skills = Skill.query.filter_by(is_active=True).count()
    total_courses = Course.query.filter_by(is_active=True).count()
    total_sessions = TrainingSession.query.count()
    total_requests = TrainingRequest.query.count()
    total_smes = SMEProfile.query.count()

    return {
        "users": total_users,
        "skills": total_skills,
        "courses": total_courses,
        "training_sessions": total_sessions,
        "training_requests": total_requests,
        "smes": total_smes
    }


def create_employee_with_transaction(
    employee_code: str,
    full_name: str,
    email: str,
    password: str,
    department_id: int | None = None,
    location_id: int | None = None,
    experience_level: str | None = "INTERMEDIATE",
    roles: list[str] | None = None,
    resume_file = None
) -> tuple[User | None, list[str], list[str] | None, str | None]:
    """
    Creates an employee inside a database transaction.
    If a resume is attached, extracts text, identifies skills, and adds pending user skills.
    Rolls back transaction on any critical error.
    """
    if not roles:
        roles = ["EMPLOYEE"]

    # Check for existing employee code or email
    if User.query.filter_by(employee_code=employee_code).first():
        return None, [], None, f"Employee code '{employee_code}' already exists"

    if User.query.filter_by(email=email).first():
        return None, [], None, f"Email '{email}' already exists"

    try:
        # 1. Create user
        user = User(
            employee_code=employee_code,
            full_name=full_name,
            email=email,
            password_hash=hash_password(password),
            department_id=department_id,
            location_id=location_id,
            experience_level=experience_level,
            is_active=True
        )
        db.session.add(user)
        db.session.flush()  # Populates user.user_id

        # 2. Assign roles
        for role_name in roles:
            role_obj = Role.query.filter_by(role_name=role_name).first()
            if not role_obj:
                role_obj = Role(role_name=role_name)
                db.session.add(role_obj)
                db.session.flush()

            user_role = UserRole(user_id=user.user_id, role_id=role_obj.role_id)
            db.session.add(user_role)

            # If role is SME, ensure SMEProfile exists
            if role_name == "SME":
                sme_profile = SMEProfile.query.filter_by(user_id=user.user_id).first()
                if not sme_profile:
                    sme_profile = SMEProfile(user_id=user.user_id)
                    db.session.add(sme_profile)

        # 3. Process Resume if provided
        extracted_skill_names = []
        if resume_file:
            resume_text = extract_text_from_resume(resume_file)
            created_user_skills = assign_extracted_skills_to_user(user.user_id, resume_text)
            for us in created_user_skills:
                skill_obj = Skill.query.filter_by(skill_id=us.skill_id).first()
                if skill_obj:
                    extracted_skill_names.append(skill_obj.skill_name)

        db.session.commit()
        return user, roles, extracted_skill_names, None

    except Exception as e:
        db.session.rollback()
        return None, [], None, str(e)


def get_all_employees():
    users = User.query.all()
    results = []
    for user in users:
        roles = get_user_roles(user.user_id)
        user_dict = user.to_dict()
        user_dict["roles"] = roles
        results.append(user_dict)
    return results


def get_employee_by_id(user_id: int):
    user = User.query.filter_by(user_id=user_id).first()
    if not user:
        return None
    roles = get_user_roles(user.user_id)
    user_dict = user.to_dict()
    user_dict["roles"] = roles
    return user_dict


def update_employee(user_id: int, update_data: dict) -> tuple[User | None, str | None]:
    user = User.query.filter_by(user_id=user_id).first()
    if not user:
        return None, "Employee not found"

    if "full_name" in update_data and update_data["full_name"]:
        user.full_name = update_data["full_name"]
    if "email" in update_data and update_data["email"]:
        existing = User.query.filter(User.email == update_data["email"], User.user_id != user_id).first()
        if existing:
            return None, f"Email '{update_data['email']}' is already in use by another user"
        user.email = update_data["email"]
    if "department_id" in update_data:
        user.department_id = update_data["department_id"]
    if "location_id" in update_data:
        user.location_id = update_data["location_id"]
    if "experience_level" in update_data:
        user.experience_level = update_data["experience_level"]
    if "is_active" in update_data and update_data["is_active"] is not None:
        user.is_active = update_data["is_active"]

    db.session.commit()
    return user, None


def soft_delete_employee(user_id: int) -> tuple[bool, str | None]:
    user = User.query.filter_by(user_id=user_id).first()
    if not user:
        return False, "Employee not found"

    user.is_active = False
    db.session.commit()
    return True, None


def update_employee_roles(user_id: int, new_roles: list[str]) -> tuple[list[str] | None, str | None]:
    user = User.query.filter_by(user_id=user_id).first()
    if not user:
        return None, "Employee not found"

    # Remove existing roles
    UserRole.query.filter_by(user_id=user_id).delete()

    for role_name in new_roles:
        role_obj = Role.query.filter_by(role_name=role_name).first()
        if not role_obj:
            role_obj = Role(role_name=role_name)
            db.session.add(role_obj)
            db.session.flush()
        db.session.add(UserRole(user_id=user_id, role_id=role_obj.role_id))

        if role_name == "SME":
            if not SMEProfile.query.filter_by(user_id=user_id).first():
                db.session.add(SMEProfile(user_id=user_id))

    db.session.commit()
    return get_user_roles(user_id), None


def get_employee_skills_admin(user_id: int):
    skills = UserSkill.query.filter_by(user_id=user_id).all()
    results = []
    for item in skills:
        skill_obj = Skill.query.filter_by(skill_id=item.skill_id).first()
        d = item.to_dict()
        d["skill_name"] = skill_obj.skill_name if skill_obj else None
        results.append(d)
    return results


def update_employee_skills_admin(user_id: int, skills_list: list[dict]):
    user = User.query.filter_by(user_id=user_id).first()
    if not user:
        return None, "Employee not found"

    for s in skills_list:
        existing = UserSkill.query.filter_by(user_id=user_id, skill_id=s["skill_id"]).first()
        if existing:
            if "self_level" in s and s["self_level"] is not None:
                existing.self_level = s["self_level"]
            if "validated_level" in s and s["validated_level"] is not None:
                existing.validated_level = s["validated_level"]
            if "target_level" in s and s["target_level"] is not None:
                existing.target_level = s["target_level"]
            if "validation_status" in s and s["validation_status"]:
                existing.validation_status = s["validation_status"]
            if "is_sme" in s and s["is_sme"] is not None:
                existing.is_sme = s["is_sme"]
        else:
            new_skill = UserSkill(
                user_id=user_id,
                skill_id=s["skill_id"],
                self_level=s.get("self_level"),
                validated_level=s.get("validated_level"),
                target_level=s.get("target_level"),
                validation_status=s.get("validation_status", "VALIDATED"),
                is_sme=s.get("is_sme", False)
            )
            db.session.add(new_skill)

    db.session.commit()
    return get_employee_skills_admin(user_id), None
