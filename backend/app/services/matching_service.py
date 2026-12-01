from app.extensions import db
from app.models import (
    UserSkill,
    SMEProfile,
    User,
    Skill,
    TrainingSession,
    SessionParticipant
)


def find_matching_smes(skill_id: int | None = None, location_id: int | None = None, department_id: int | None = None):
    query = (
        db.session.query(UserSkill, SMEProfile, User)
        .join(SMEProfile, SMEProfile.user_id == UserSkill.user_id)
        .join(User, User.user_id == UserSkill.user_id)
        .filter(
            UserSkill.is_sme == True,
            SMEProfile.is_available == True,
            User.is_active == True
        )
    )

    if skill_id is not None:
        query = query.filter(UserSkill.skill_id == skill_id)

    if location_id is not None:
        query = query.filter(User.location_id == location_id)

    if department_id is not None:
        query = query.filter(User.department_id == department_id)

    matches = query.all()
    result = []

    for user_skill, profile, user in matches:
        skill_obj = Skill.query.filter_by(skill_id=user_skill.skill_id).first()
        level = user_skill.validated_level or user_skill.self_level or 0

        # Calculate employees taught by this SME
        completed_sessions = TrainingSession.query.filter_by(sme_id=user.user_id, status="COMPLETED").all()
        session_ids = [s.session_id for s in completed_sessions]
        employees_taught = 0
        if session_ids:
            employees_taught = (
                db.session.query(SessionParticipant.employee_id)
                .filter(SessionParticipant.session_id.in_(session_ids))
                .distinct()
                .count()
            )

        result.append({
            "sme_id": profile.sme_id,
            "user_id": user.user_id,
            "full_name": user.full_name,
            "employee_code": user.employee_code,
            "email": user.email,
            "skill_id": user_skill.skill_id,
            "skill_name": skill_obj.skill_name if skill_obj else None,
            "skill_level": level,
            "impact_score": float(profile.impact_score or 0),
            "average_rating": float(profile.average_rating or 0),
            "available_hours_per_week": float(profile.available_hours_per_week or 0),
            "bio": profile.bio,
            "employees_taught": employees_taught,
            "completed_sessions": len(completed_sessions)
        })

    # Rank by skill level, rating, and impact score
    result.sort(
        key=lambda x: (
            x["skill_level"],
            x["average_rating"],
            x["impact_score"]
        ),
        reverse=True
    )

    return result