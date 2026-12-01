from flask import Blueprint, jsonify, request
from pydantic import ValidationError
from app.extensions import db
from app.middleware import get_current_user_id, role_required
from app.models import (
    SMEProfile,
    UserSkill,
    Skill,
    TrainingRequest,
    TrainingSession,
    TrainingModule,
    SessionParticipant,
    User
)
from app.schemas.training import (
    ScheduleTrainingRequest,
    ModuleCreateRequest,
    SessionCompleteRequest,
    FeedbackSubmitRequest,
    SMEAvailabilityUpdate
)
from app.services.training_service import (
    claim_training_request,
    schedule_training,
    create_training_module,
    complete_training_session,
    submit_training_feedback
)

sme_bp = Blueprint("sme", __name__)


@sme_bp.get("/profile")
@role_required("SME")
def profile():
    user_id = get_current_user_id()
    sme_profile = SMEProfile.query.filter_by(user_id=user_id).first()
    if not sme_profile:
        sme_profile = SMEProfile(user_id=user_id)
        db.session.add(sme_profile)
        db.session.commit()

    user = User.query.filter_by(user_id=user_id).first()
    skills = UserSkill.query.filter_by(user_id=user_id, is_sme=True).all()

    skills_data = []
    for s in skills:
        sk_obj = Skill.query.filter_by(skill_id=s.skill_id).first()
        skills_data.append({
            "skill_id": s.skill_id,
            "skill_name": sk_obj.skill_name if sk_obj else None,
            "validated_level": s.validated_level,
            "self_level": s.self_level,
            "years_experience": float(s.years_experience) if s.years_experience is not None else None
        })

    # Count distinct employees taught
    completed_sessions = TrainingSession.query.filter_by(sme_id=user_id, status="COMPLETED").all()
    session_ids = [cs.session_id for cs in completed_sessions]
    employees_taught = 0
    if session_ids:
        employees_taught = (
            db.session.query(SessionParticipant.employee_id)
            .filter(SessionParticipant.session_id.in_(session_ids))
            .distinct()
            .count()
        )

    return jsonify({
        "success": True,
        "profile": {
            "sme_id": sme_profile.sme_id,
            "user_id": user_id,
            "full_name": user.full_name if user else "",
            "is_available": sme_profile.is_available,
            "available_hours_per_week": float(sme_profile.available_hours_per_week or 0),
            "impact_score": float(sme_profile.impact_score or 0),
            "average_rating": float(sme_profile.average_rating or 0),
            "bio": sme_profile.bio,
            "employees_taught": employees_taught,
            "completed_sessions": len(completed_sessions),
            "skills": skills_data
        }
    }), 200


@sme_bp.patch("/availability")
@role_required("SME")
def update_availability():
    try:
        data = SMEAvailabilityUpdate(**request.get_json() or {})
    except ValidationError as error:
        return jsonify({"success": False, "errors": error.errors()}), 400

    user_id = get_current_user_id()
    sme_profile = SMEProfile.query.filter_by(user_id=user_id).first()
    if not sme_profile:
        sme_profile = SMEProfile(user_id=user_id)
        db.session.add(sme_profile)

    sme_profile.is_available = data.is_available
    if data.available_hours_per_week is not None:
        sme_profile.available_hours_per_week = data.available_hours_per_week
    if data.bio is not None:
        sme_profile.bio = data.bio

    db.session.commit()
    return jsonify({
        "success": True,
        "message": "SME availability updated successfully",
        "profile": sme_profile.to_dict()
    }), 200


@sme_bp.get("/requests")
@role_required("SME")
def list_requests():
    user_id = get_current_user_id()
    # Find all skills where this user is an SME
    sme_skills = UserSkill.query.filter_by(user_id=user_id, is_sme=True).all()
    skill_ids = [s.skill_id for s in sme_skills]

    if not skill_ids:
        # Also allow general pending requests if user has validated skills
        val_skills = UserSkill.query.filter_by(user_id=user_id).filter(UserSkill.validated_level >= 3).all()
        skill_ids = [s.skill_id for s in val_skills]

    requests = (
        TrainingRequest.query
        .filter(TrainingRequest.status == "PENDING")
        .filter(TrainingRequest.skill_id.in_(skill_ids) if skill_ids else True)
        .order_by(TrainingRequest.created_at.desc())
        .all()
    )

    results = []
    for r in requests:
        sk = Skill.query.filter_by(skill_id=r.skill_id).first()
        req_user = User.query.filter_by(user_id=r.requested_by).first()
        d = r.to_dict()
        d["skill_name"] = sk.skill_name if sk else None
        d["requester_name"] = req_user.full_name if req_user else None
        results.append(d)

    return jsonify({"success": True, "requests": results}), 200


@sme_bp.post("/requests/<int:request_id>/claim")
@role_required("SME")
def claim_request(request_id):
    sme_id = get_current_user_id()
    req, error = claim_training_request(request_id, sme_id)
    if error:
        return jsonify({"success": False, "message": error}), 400

    return jsonify({
        "success": True,
        "message": "Training request claimed successfully",
        "request": req.to_dict()
    }), 200


@sme_bp.post("/requests/<int:request_id>/schedule")
@role_required("SME")
def schedule_session(request_id):
    try:
        data = ScheduleTrainingRequest(**request.get_json() or {})
    except ValidationError as error:
        return jsonify({"success": False, "errors": error.errors()}), 400

    sme_id = get_current_user_id()
    session, error = schedule_training(request_id, sme_id, data)
    if error:
        return jsonify({"success": False, "message": error}), 400

    return jsonify({
        "success": True,
        "message": "Training session scheduled successfully",
        "session": session.to_dict()
    }), 201


@sme_bp.post("/sessions/<int:session_id>/modules")
@role_required("SME")
def add_module(session_id):
    try:
        data = ModuleCreateRequest(**request.get_json() or {})
    except ValidationError as error:
        return jsonify({"success": False, "errors": error.errors()}), 400

    module, error = create_training_module(session_id, data)
    if error:
        return jsonify({"success": False, "message": error}), 400

    return jsonify({
        "success": True,
        "message": "Training module added successfully",
        "module": module.to_dict()
    }), 201


@sme_bp.get("/history")
@role_required("SME")
def history():
    sme_id = get_current_user_id()
    sessions = (
        TrainingSession.query
        .filter_by(sme_id=sme_id)
        .order_by(TrainingSession.scheduled_start.desc())
        .all()
    )

    results = []
    for s in sessions:
        modules = TrainingModule.query.filter_by(session_id=s.session_id).all()
        participants = SessionParticipant.query.filter_by(session_id=s.session_id).all()
        d = s.to_dict()
        d["modules_count"] = len(modules)
        d["participants_count"] = len(participants)
        results.append(d)

    return jsonify({"success": True, "sessions": results}), 200


@sme_bp.post("/sessions/<int:session_id>/complete")
@role_required("SME")
def complete_session(session_id):
    try:
        data = SessionCompleteRequest(**request.get_json() or {})
    except ValidationError as error:
        return jsonify({"success": False, "errors": error.errors()}), 400

    sme_id = get_current_user_id()
    session, error = complete_training_session(
        session_id=session_id,
        sme_id=sme_id,
        post_level=data.post_level,
        comments=data.comments
    )
    if error:
        return jsonify({"success": False, "message": error}), 400

    return jsonify({
        "success": True,
        "message": "Training session marked as complete",
        "session": session.to_dict()
    }), 200


@sme_bp.post("/sessions/<int:session_id>/feedback")
@role_required("EMPLOYEE", "MANAGER", "SME")
def submit_feedback(session_id):
    try:
        data = FeedbackSubmitRequest(**request.get_json() or {})
    except ValidationError as error:
        return jsonify({"success": False, "errors": error.errors()}), 400

    user_id = get_current_user_id()
    feedback, error = submit_training_feedback(
        session_id=session_id,
        employee_id=user_id,
        rating=data.rating,
        comments=data.comments
    )
    if error:
        return jsonify({"success": False, "message": error}), 400

    return jsonify({
        "success": True,
        "message": "Feedback submitted successfully",
        "feedback": feedback.to_dict()
    }), 201


@sme_bp.get("/buddy-requests")
@role_required("SME")
def sme_buddy_requests():
    """
    Get Incoming 'Match Me' Buddy Requests for this SME
    ---
    tags:
      - SME
    security:
      - Bearer: []
    responses:
      200:
        description: List of incoming buddy pairing requests
    """
    from app.services.buddy_service import get_user_buddy_requests

    user_id = get_current_user_id()
    requests = get_user_buddy_requests(user_id=user_id, as_sme=True)
    return jsonify({
        "success": True,
        "buddy_requests": requests
    }), 200


@sme_bp.post("/buddy-requests/<int:request_id>/respond")
@role_required("SME")
def respond_buddy_request(request_id):
    """
    Accept or Decline an Incoming Buddy Request
    ---
    tags:
      - SME
    security:
      - Bearer: []
    consumes:
      - application/json
    responses:
      200:
        description: Buddy request response updated
    """
    from app.services.buddy_service import respond_to_buddy_request

    data = request.get_json() or {}
    status = data.get("status", "ACCEPTED").upper()
    notes = data.get("response_notes")

    user_id = get_current_user_id()
    req, err = respond_to_buddy_request(
        sme_id=user_id,
        buddy_request_id=request_id,
        status=status,
        response_notes=notes
    )
    if err:
        return jsonify({"success": False, "message": err}), 400

    return jsonify({
        "success": True,
        "message": f"Buddy request {status.lower()} successfully",
        "buddy_request": req.to_dict()
    }), 200