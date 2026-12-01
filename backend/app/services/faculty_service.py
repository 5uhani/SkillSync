from app.extensions import db
from app.models import (
    SMEProfile,
    User,
    UserSkill,
    Skill,
    Department,
    Location,
    TrainingSession,
    SessionParticipant
)


def get_faculty_guild_directory(department_id: int = None, skill_id: int = None):
    """
    Retrieves the SME Volunteer Guild ("Internal Faculty") registry.
    Shows capacity, bandwidth, impact scores, active training sessions, and faculty tiers.
    """
    query = (
        db.session.query(SMEProfile, User)
        .join(User, User.user_id == SMEProfile.user_id)
        .filter(User.is_active == True)
    )

    if department_id:
        query = query.filter(User.department_id == department_id)

    profiles = query.all()
    results = []

    for profile, user in profiles:
        # Get SME skills
        user_skills = (
            db.session.query(UserSkill, Skill)
            .join(Skill, Skill.skill_id == UserSkill.skill_id)
            .filter(UserSkill.user_id == user.user_id, UserSkill.is_sme == True)
            .all()
        )

        if skill_id:
            user_skills = [us for us in user_skills if us[0].skill_id == skill_id]
            if not user_skills:
                continue

        skills_list = [{
            "skill_id": s.skill_id,
            "skill_name": s.skill_name,
            "level": us.validated_level or us.self_level or 1,
            "years_experience": float(us.years_experience or 0)
        } for us, s in user_skills]

        # Calculate active training sessions and hours allocated
        active_sessions = TrainingSession.query.filter(
            TrainingSession.sme_id == user.user_id,
            TrainingSession.status.in_(["SCHEDULED", "IN_PROGRESS"])
        ).all()

        completed_sessions = TrainingSession.query.filter_by(
            sme_id=user.user_id,
            status="COMPLETED"
        ).all()

        dept = Department.query.filter_by(department_id=user.department_id).first() if user.department_id else None
        loc = Location.query.filter_by(location_id=user.location_id).first() if user.location_id else None

        capacity = float(profile.weekly_capacity_hours or profile.available_hours_per_week or 5.0)
        allocated = float(len(active_sessions) * 1.5)  # Estimate 1.5h per active session or from profile
        available_bw = max(0.0, capacity - allocated)
        utilization_pct = min(100.0, (allocated / capacity * 100.0)) if capacity > 0 else 0.0

        # Faculty Recognition Tier based on completed sessions & rating
        comp_count = len(completed_sessions)
        avg_rating = float(profile.average_rating or 0.0)

        if comp_count >= 10 and avg_rating >= 4.5:
            tier = "Distinguished Faculty Master 👑"
        elif comp_count >= 5 and avg_rating >= 4.0:
            tier = "Senior Guild Mentor 🌟"
        elif comp_count >= 2:
            tier = "Certified Faculty Member 🏅"
        else:
            tier = "Associate Volunteer 🎓"

        results.append({
            "sme_id": profile.sme_id,
            "user_id": user.user_id,
            "full_name": user.full_name,
            "employee_code": user.employee_code,
            "email": user.email,
            "department": dept.department_name if dept else "General",
            "location": f"{loc.city}, {loc.state}" if loc else "HQ",
            "is_available": profile.is_available,
            "weekly_capacity_hours": capacity,
            "allocated_hours": allocated,
            "available_bandwidth": available_bw,
            "utilization_percentage": round(utilization_pct, 1),
            "faculty_tier": tier,
            "faculty_status": profile.faculty_status or ("ACTIVE" if profile.is_available else "ON_LEAVE"),
            "impact_score": float(profile.impact_score or 0.0),
            "average_rating": avg_rating,
            "completed_sessions": comp_count,
            "active_sessions": len(active_sessions),
            "bio": profile.bio,
            "skills": skills_list
        })

    # Sort by impact score & rating
    results.sort(key=lambda x: (x["is_available"], x["impact_score"], x["average_rating"]), reverse=True)
    return results


def update_faculty_capacity(user_id: int, is_available: bool = None, weekly_capacity_hours: float = None, bio: str = None, faculty_status: str = None):
    """
    Updates SME capacity, availability, and guild status.
    """
    profile = SMEProfile.query.filter_by(user_id=user_id).first()
    if not profile:
        profile = SMEProfile(user_id=user_id)
        db.session.add(profile)

    if is_available is not None:
        profile.is_available = is_available
    if weekly_capacity_hours is not None:
        profile.weekly_capacity_hours = weekly_capacity_hours
        profile.available_hours_per_week = weekly_capacity_hours
    if bio is not None:
        profile.bio = bio
    if faculty_status is not None:
        profile.faculty_status = faculty_status

    db.session.commit()
    return profile


def get_faculty_analytics():
    """
    Computes overall SME Guild / Internal Faculty analytics.
    """
    total_faculty = SMEProfile.query.count()
    active_faculty = SMEProfile.query.filter_by(is_available=True).count()
    
    total_capacity = sum([float(p.weekly_capacity_hours or 5.0) for p in SMEProfile.query.all()]) or 0.0
    
    completed_sessions = TrainingSession.query.filter_by(status="COMPLETED").count()
    active_sessions = TrainingSession.query.filter(TrainingSession.status.in_(["SCHEDULED", "IN_PROGRESS"])).count()

    total_training_hours = completed_sessions * 2.0  # Approx 2 hours per session

    return {
        "total_faculty_members": total_faculty,
        "active_available_faculty": active_faculty,
        "total_guild_capacity_hours_weekly": round(total_capacity, 1),
        "active_training_sessions": active_sessions,
        "completed_training_sessions": completed_sessions,
        "estimated_training_hours_delivered": round(total_training_hours, 1)
    }
