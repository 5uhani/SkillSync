from flask import Blueprint, jsonify
from app.middleware import get_current_user_id, role_required
from app.models import (
    TrainingRequest,
    TrainingSession,
    Skill,
    User,
    SessionParticipant,
    TrainingModule
)

training_bp = Blueprint("training", __name__)


@training_bp.get("/my-requests")
@role_required("EMPLOYEE", "MANAGER", "SME")
def my_requests():
    user_id = get_current_user_id()
    requests = (
        TrainingRequest.query
        .filter_by(requested_by=user_id)
        .order_by(TrainingRequest.created_at.desc())
        .all()
    )

    results = []
    for r in requests:
        sk = Skill.query.filter_by(skill_id=r.skill_id).first()
        sme_user = User.query.filter_by(user_id=r.assigned_sme_id).first() if r.assigned_sme_id else None
        d = r.to_dict()
        d["skill_name"] = sk.skill_name if sk else None
        d["assigned_sme_name"] = sme_user.full_name if sme_user else None
        results.append(d)

    return jsonify({"success": True, "requests": results}), 200


@training_bp.get("/sessions")
@role_required("EMPLOYEE", "MANAGER", "SME")
def list_sessions():
    user_id = get_current_user_id()

    # Find sessions where the user is either the assigned SME or a registered participant
    sme_sessions = TrainingSession.query.filter_by(sme_id=user_id).all()
    participant_session_ids = [
        p.session_id for p in SessionParticipant.query.filter_by(employee_id=user_id).all()
    ]
    part_sessions = TrainingSession.query.filter(TrainingSession.session_id.in_(participant_session_ids)).all() if participant_session_ids else []

    # Merge distinct sessions
    session_map = {}
    for s in (sme_sessions + part_sessions):
        session_map[s.session_id] = s

    results = []
    for s in session_map.values():
        sme = User.query.filter_by(user_id=s.sme_id).first()
        modules = TrainingModule.query.filter_by(session_id=s.session_id, is_published=True).order_by(TrainingModule.module_order).all()
        d = s.to_dict()
        d["sme_name"] = sme.full_name if sme else None
        d["modules"] = [m.to_dict() for m in modules]
        results.append(d)

    # Sort chronologically by scheduled_start
    results.sort(key=lambda x: x["scheduled_start"] or "", reverse=True)

    return jsonify({"success": True, "sessions": results}), 200