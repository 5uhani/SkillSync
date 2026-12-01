from datetime import datetime
from app.extensions import db
from app.models import UserSkill, SkillValidation, Notification, Skill


def add_or_update_skill(user_id: int, data):
    existing = UserSkill.query.filter_by(
        user_id=user_id,
        skill_id=data.skill_id
    ).first()

    if existing:
        if data.self_level is not None:
            existing.self_level = data.self_level
        if data.target_level is not None:
            existing.target_level = data.target_level
        if data.years_experience is not None:
            existing.years_experience = data.years_experience
        if data.last_used_date is not None:
            existing.last_used_date = data.last_used_date

        db.session.commit()
        return existing

    user_skill = UserSkill(
        user_id=user_id,
        skill_id=data.skill_id,
        self_level=data.self_level,
        target_level=data.target_level,
        years_experience=data.years_experience,
        last_used_date=data.last_used_date,
        validation_status="NOT_VALIDATED"
    )

    db.session.add(user_skill)
    db.session.commit()
    return user_skill


def validate_skill(user_skill_id: int, validator_id: int, validation_level: int, comments: str = None):
    user_skill = UserSkill.query.filter_by(user_skill_id=user_skill_id).first()
    if not user_skill:
        return None, "Skill record not found"

    old_level = user_skill.validated_level
    user_skill.validated_level = validation_level
    user_skill.validation_status = "VALIDATED"
    user_skill.validated_by = validator_id
    user_skill.validated_at = datetime.utcnow()

    validation = SkillValidation(
        user_skill_id=user_skill_id,
        validator_id=validator_id,
        old_level=old_level,
        new_level=validation_level,
        comments=comments
    )
    db.session.add(validation)

    # Create notification for employee
    skill_obj = Skill.query.filter_by(skill_id=user_skill.skill_id).first()
    skill_name = skill_obj.skill_name if skill_obj else f"Skill #{user_skill.skill_id}"
    notification = Notification(
        user_id=user_skill.user_id,
        type="VALIDATION",
        title="Skill Validated",
        message=f"Your skill '{skill_name}' has been validated to level {validation_level}.",
        reference_type="USER_SKILL",
        reference_id=user_skill.user_skill_id
    )
    db.session.add(notification)

    db.session.commit()
    return user_skill, None