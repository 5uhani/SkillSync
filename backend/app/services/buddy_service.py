from app.extensions import db
from app.models import (
    BuddyRequest,
    User,
    UserSkill,
    SMEProfile,
    Skill,
    Location,
    Department,
    Notification
)


def find_best_buddy_match(user_id: int, skill_id: int):
    """
    Finds the absolute best SME match for an employee wanting a 'Buddy' for a specific skill.
    Calculates weighted score based on:
    - Same Location (30 points)
    - Same Department (25 points)
    - SME Validated Skill Level (20 points)
    - SME Average Rating & Impact Score (15 points)
    - Available Bandwidth / Capacity (10 points)
    """
    requester = User.query.filter_by(user_id=user_id).first()
    if not requester:
        return None, "Requester not found"

    skill = Skill.query.filter_by(skill_id=skill_id, is_active=True).first()
    if not skill:
        return None, "Skill not found"

    # Query all active SMEs for this skill
    candidates = (
        db.session.query(UserSkill, SMEProfile, User)
        .join(SMEProfile, SMEProfile.user_id == UserSkill.user_id)
        .join(User, User.user_id == UserSkill.user_id)
        .filter(
            UserSkill.skill_id == skill_id,
            UserSkill.is_sme == True,
            SMEProfile.is_available == True,
            User.is_active == True,
            User.user_id != user_id
        )
        .all()
    )

    if not candidates:
        # Fallback to any user with high validated level (>=3) in the skill
        candidates = (
            db.session.query(UserSkill, SMEProfile, User)
            .outerjoin(SMEProfile, SMEProfile.user_id == UserSkill.user_id)
            .join(User, User.user_id == UserSkill.user_id)
            .filter(
                UserSkill.skill_id == skill_id,
                UserSkill.validated_level >= 3,
                User.is_active == True,
                User.user_id != user_id
            )
            .all()
        )

    if not candidates:
        return None, f"No available SME found for skill '{skill.skill_name}'"

    scored_candidates = []

    for user_skill, profile, sme_user in candidates:
        score = 0.0
        match_factors = []

        # 1. Location match
        is_same_location = (
            requester.location_id is not None and
            sme_user.location_id is not None and
            requester.location_id == sme_user.location_id
        )
        if is_same_location:
            score += 30.0
            match_factors.append("Same Location")

        # 2. Department match
        is_same_dept = (
            requester.department_id is not None and
            sme_user.department_id is not None and
            requester.department_id == sme_user.department_id
        )
        if is_same_dept:
            score += 25.0
            match_factors.append("Same Department")

        # 3. Skill Level (up to 20 pts)
        sme_level = user_skill.validated_level or user_skill.self_level or 1
        level_score = min(20.0, (sme_level / 5.0) * 20.0)
        score += level_score
        match_factors.append(f"Level {sme_level}/5 Expertise")

        # 4. Rating & Impact (up to 15 pts)
        avg_rating = float(profile.average_rating if profile else 0.0)
        rating_score = min(15.0, (avg_rating / 5.0) * 15.0) if avg_rating > 0 else 7.5
        score += rating_score
        if avg_rating > 0:
            match_factors.append(f"{avg_rating:.1f}★ Rating")

        # 5. Bandwidth / Capacity (up to 10 pts)
        capacity = float(profile.weekly_capacity_hours if profile else 5.0)
        allocated = float(profile.allocated_hours if profile else 0.0)
        available_bw = max(0.0, capacity - allocated)
        bw_score = min(10.0, (available_bw / max(1.0, capacity)) * 10.0)
        score += bw_score
        match_factors.append(f"{available_bw:.1f}h/wk Bandwidth")

        sme_loc = Location.query.filter_by(location_id=sme_user.location_id).first() if sme_user.location_id else None
        sme_dept = Department.query.filter_by(department_id=sme_user.department_id).first() if sme_user.department_id else None

        scored_candidates.append({
            "sme_id": sme_user.user_id,
            "full_name": sme_user.full_name,
            "employee_code": sme_user.employee_code,
            "email": sme_user.email,
            "department": sme_dept.department_name if sme_dept else "General",
            "location": f"{sme_loc.city}, {sme_loc.state}" if sme_loc else "Remote",
            "skill_level": sme_level,
            "average_rating": avg_rating,
            "available_bandwidth": available_bw,
            "match_score": round(score, 1),
            "match_factors": match_factors,
            "location_matched": is_same_location,
            "dept_matched": is_same_dept,
            "faculty_tier": profile.faculty_tier if profile else "Faculty Member"
        })

    # Sort descending by match score
    scored_candidates.sort(key=lambda x: x["match_score"], reverse=True)
    best_match = scored_candidates[0]

    return {
        "best_match": best_match,
        "skill": skill.to_dict(),
        "total_candidates": len(scored_candidates),
        "all_ranked_candidates": scored_candidates
    }, None


def create_buddy_request(requester_id: int, skill_id: int, notes: str = None, target_sme_id: int = None):
    """
    Submits a 'Match Me' Buddy connection request.
    If target_sme_id is not provided, auto-picks the top matched SME.
    """
    if not target_sme_id:
        match_result, err = find_best_buddy_match(requester_id, skill_id)
        if err:
            return None, err
        target_sme_id = match_result["best_match"]["sme_id"]
        match_score = match_result["best_match"]["match_score"]
        loc_match = match_result["best_match"]["location_matched"]
        dept_match = match_result["best_match"]["dept_matched"]
    else:
        match_score = 80.0
        loc_match = False
        dept_match = False

    # Check if there's already an active buddy request
    existing = BuddyRequest.query.filter_by(
        requester_id=requester_id,
        sme_id=target_sme_id,
        skill_id=skill_id,
        status="PENDING"
    ).first()

    if existing:
        return existing, None

    buddy_req = BuddyRequest(
        requester_id=requester_id,
        sme_id=target_sme_id,
        skill_id=skill_id,
        status="PENDING",
        match_score=match_score,
        location_matched=loc_match,
        dept_matched=dept_match,
        notes=notes
    )
    db.session.add(buddy_req)

    # Notify the SME
    requester = User.query.filter_by(user_id=requester_id).first()
    skill = Skill.query.filter_by(skill_id=skill_id).first()
    notif = Notification(
        user_id=target_sme_id,
        type="BUDDY_REQUEST",
        title="New 'Match Me' Buddy Request",
        message=f"{requester.full_name if requester else 'An employee'} requested you as a Skill Buddy for {skill.skill_name if skill else 'a skill'}!",
        reference_type="BUDDY_REQUEST"
    )
    db.session.add(notif)
    db.session.commit()

    return buddy_req, None


def get_user_buddy_requests(user_id: int, as_sme: bool = False):
    """
    Fetches buddy requests for a user (as requester or as SME mentor).
    """
    if as_sme:
        requests = BuddyRequest.query.filter_by(sme_id=user_id).order_by(BuddyRequest.created_at.desc()).all()
    else:
        requests = BuddyRequest.query.filter_by(requester_id=user_id).order_by(BuddyRequest.created_at.desc()).all()

    results = []
    for r in requests:
        req_user = User.query.filter_by(user_id=r.requester_id).first()
        sme_user = User.query.filter_by(user_id=r.sme_id).first()
        skill = Skill.query.filter_by(skill_id=r.skill_id).first()

        item = r.to_dict()
        item["requester_name"] = req_user.full_name if req_user else "Unknown"
        item["requester_code"] = req_user.employee_code if req_user else ""
        item["sme_name"] = sme_user.full_name if sme_user else "Unknown"
        item["sme_code"] = sme_user.employee_code if sme_user else ""
        item["skill_name"] = skill.skill_name if skill else "Skill"
        results.append(item)

    return results


def respond_to_buddy_request(sme_id: int, buddy_request_id: int, status: str, response_notes: str = None):
    """
    SME accepts or declines a buddy pairing request.
    """
    req = BuddyRequest.query.filter_by(buddy_request_id=buddy_request_id, sme_id=sme_id).first()
    if not req:
        return None, "Buddy request not found or unauthorized"

    if status not in ["ACCEPTED", "DECLINED", "COMPLETED"]:
        return None, "Invalid status. Must be ACCEPTED, DECLINED, or COMPLETED"

    req.status = status
    req.response_notes = response_notes

    # Send notification back to requester
    sme = User.query.filter_by(user_id=sme_id).first()
    skill = Skill.query.filter_by(skill_id=req.skill_id).first()
    notif = Notification(
        user_id=req.requester_id,
        type="BUDDY_RESPONSE",
        title=f"Buddy Request {status.capitalize()}",
        message=f"{sme.full_name if sme else 'Your SME'} has {status.lower()} your Buddy Request for {skill.skill_name if skill else 'your skill'}.",
        reference_type="BUDDY_REQUEST",
        reference_id=req.buddy_request_id
    )
    db.session.add(notif)
    db.session.commit()

    return req, None
