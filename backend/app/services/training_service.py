from datetime import datetime
from app.extensions import db
from app.models import (
    TrainingRequest,
    TrainingSession,
    TrainingModule,
    SessionParticipant,
    TrainingFeedback,
    SMEProfile,
    Notification,
    User,
    Skill,
    UserSkill
)


def create_training_request(user_id: int, data):
    request = TrainingRequest(
        requested_by=user_id,
        skill_id=data.skill_id,
        current_level=data.current_level,
        target_level=data.target_level,
        description=data.description,
        priority=data.priority,
        preferred_date=data.preferred_date,
        preferred_duration_minutes=data.preferred_duration_minutes,
        status="PENDING"
    )
    db.session.add(request)
    db.session.flush()

    # Find suitable SMEs with this skill and notify them
    skill_obj = Skill.query.filter_by(skill_id=data.skill_id).first()
    skill_name = skill_obj.skill_name if skill_obj else f"Skill #{data.skill_id}"
    requester = User.query.filter_by(user_id=user_id).first()
    requester_name = requester.full_name if requester else "An employee"

    sme_user_skills = UserSkill.query.filter_by(skill_id=data.skill_id, is_sme=True).all()
    for us in sme_user_skills:
        sme_profile = SMEProfile.query.filter_by(user_id=us.user_id, is_available=True).first()
        if sme_profile:
            notif = Notification(
                user_id=us.user_id,
                type="TRAINING_REQUEST",
                title="New Training Request Available",
                message=f"{requester_name} requested training for '{skill_name}' (Priority: {data.priority}).",
                reference_type="TRAINING_REQUEST",
                reference_id=request.request_id
            )
            db.session.add(notif)

    db.session.commit()
    return request


def claim_training_request(request_id: int, sme_id: int):
    request = TrainingRequest.query.filter_by(request_id=request_id).first()
    if not request:
        return None, "Training request not found"

    if request.status != "PENDING":
        return None, "Training request is no longer available"

    request.assigned_sme_id = sme_id
    request.status = "CLAIMED"

    # Notify requester
    sme_user = User.query.filter_by(user_id=sme_id).first()
    sme_name = sme_user.full_name if sme_user else "An SME"
    skill_obj = Skill.query.filter_by(skill_id=request.skill_id).first()
    skill_name = skill_obj.skill_name if skill_obj else "your requested skill"

    notif = Notification(
        user_id=request.requested_by,
        type="TRAINING_REQUEST",
        title="Training Request Accepted",
        message=f"{sme_name} has accepted your training request for '{skill_name}'.",
        reference_type="TRAINING_REQUEST",
        reference_id=request.request_id
    )
    db.session.add(notif)

    db.session.commit()
    return request, None


def schedule_training(request_id: int, sme_id: int, data):
    request = TrainingRequest.query.filter_by(request_id=request_id).first()
    if not request:
        return None, "Training request not found"

    if request.assigned_sme_id != sme_id:
        return None, "Training request is not assigned to you"

    session = TrainingSession(
        training_request_id=request_id,
        sme_id=sme_id,
        title=data.title,
        description=data.description,
        scheduled_start=data.scheduled_start,
        scheduled_end=data.scheduled_end,
        meeting_url=data.meeting_url,
        location=data.location,
        status="SCHEDULED"
    )
    request.status = "SCHEDULED"
    db.session.add(session)
    db.session.flush()

    participant = SessionParticipant(
        session_id=session.session_id,
        employee_id=request.requested_by,
        attendance_status="REGISTERED",
        pre_level=request.current_level
    )
    db.session.add(participant)

    # Notify participant
    notif = Notification(
        user_id=request.requested_by,
        type="SESSION_SCHEDULED",
        title="Training Session Scheduled",
        message=f"Session '{session.title}' scheduled for {session.scheduled_start.strftime('%Y-%m-%d %H:%M')}.",
        reference_type="TRAINING_SESSION",
        reference_id=session.session_id
    )
    db.session.add(notif)

    db.session.commit()
    return session, None


def create_training_module(session_id: int, data):
    session = TrainingSession.query.filter_by(session_id=session_id).first()
    if not session:
        return None, "Training session not found"

    module = TrainingModule(
        session_id=session_id,
        module_order=data.module_order,
        title=data.title,
        description=data.description,
        scheduled_start=data.scheduled_start,
        scheduled_end=data.scheduled_end,
        meeting_url=data.meeting_url,
        location=data.location,
        status="SCHEDULED",
        is_published=True
    )
    db.session.add(module)

    # Notify session participants
    participants = SessionParticipant.query.filter_by(session_id=session_id).all()
    for p in participants:
        notif = Notification(
            user_id=p.employee_id,
            type="MODULE_ASSIGNED",
            title="New Training Module Added",
            message=f"Module '{module.title}' has been scheduled for {module.scheduled_start.strftime('%Y-%m-%d %H:%M')}.",
            reference_type="TRAINING_SESSION",
            reference_id=session_id
        )
        db.session.add(notif)

    db.session.commit()
    return module, None


def complete_training_session(session_id: int, sme_id: int, post_level: int = None, comments: str = None):
    session = TrainingSession.query.filter_by(session_id=session_id, sme_id=sme_id).first()
    if not session:
        return None, "Training session not found or not assigned to you"

    session.status = "COMPLETED"

    # Mark all modules completed
    TrainingModule.query.filter_by(session_id=session_id).update({"status": "COMPLETED"})

    # Update associated training request
    if session.training_request_id:
        req = TrainingRequest.query.filter_by(request_id=session.training_request_id).first()
        if req:
            req.status = "COMPLETED"

    # Update session participant post level & notify
    participants = SessionParticipant.query.filter_by(session_id=session_id).all()
    for p in participants:
        p.attendance_status = "ATTENDED"
        if post_level is not None:
            p.post_level = post_level
            # Update user skill validated level if applicable
            if session.training_request_id and req:
                user_skill = UserSkill.query.filter_by(user_id=p.employee_id, skill_id=req.skill_id).first()
                if user_skill:
                    user_skill.validated_level = max(user_skill.validated_level or 0, post_level)
                    user_skill.validation_status = "VALIDATED"
                    user_skill.validated_by = sme_id
                    user_skill.validated_at = datetime.utcnow()

        # Prompt for feedback
        notif = Notification(
            user_id=p.employee_id,
            type="FEEDBACK",
            title="Training Completed - Submit Feedback",
            message=f"Session '{session.title}' is completed. Please rate and provide feedback for your SME.",
            reference_type="TRAINING_SESSION",
            reference_id=session.session_id
        )
        db.session.add(notif)

    # Recalculate SME impact score
    recalculate_sme_metrics(sme_id)

    db.session.commit()
    return session, None


def submit_training_feedback(session_id: int, employee_id: int, rating: int, comments: str = None):
    session = TrainingSession.query.filter_by(session_id=session_id).first()
    if not session:
        return None, "Training session not found"

    # Check participant record
    participant = SessionParticipant.query.filter_by(session_id=session_id, employee_id=employee_id).first()
    if not participant:
        return None, "You are not a registered participant in this session"

    participant.feedback_rating = rating
    participant.feedback_comment = comments

    feedback = TrainingFeedback(
        session_id=session_id,
        employee_id=employee_id,
        sme_id=session.sme_id,
        rating=rating,
        comments=comments
    )
    db.session.add(feedback)

    # Recalculate SME metrics
    recalculate_sme_metrics(session.sme_id)

    # Notify SME of feedback
    notif = Notification(
        user_id=session.sme_id,
        type="FEEDBACK",
        title="New Feedback Received",
        message=f"You received a rating of {rating}/5 for session '{session.title}'.",
        reference_type="TRAINING_SESSION",
        reference_id=session_id
    )
    db.session.add(notif)

    db.session.commit()
    return feedback, None


def recalculate_sme_metrics(sme_id: int):
    profile = SMEProfile.query.filter_by(user_id=sme_id).first()
    if not profile:
        profile = SMEProfile(user_id=sme_id)
        db.session.add(profile)

    # Average rating from all feedback
    feedbacks = TrainingFeedback.query.filter_by(sme_id=sme_id).all()
    if feedbacks:
        avg_rating = sum(f.rating for f in feedbacks) / len(feedbacks)
        profile.average_rating = round(avg_rating, 2)
    else:
        profile.average_rating = 0.0

    # Count completed sessions & distinct employees taught
    completed_sessions = TrainingSession.query.filter_by(sme_id=sme_id, status="COMPLETED").all()
    session_ids = [s.session_id for s in completed_sessions]
    
    employees_taught = 0
    if session_ids:
        employees_taught = (
            db.session.query(SessionParticipant.employee_id)
            .filter(SessionParticipant.session_id.in_(session_ids))
            .distinct()
            .count()
        )

    # Impact score formula: (completed_sessions * 2) + (employees_taught * 3) + (avg_rating * 4)
    impact = (len(completed_sessions) * 2.0) + (employees_taught * 3.0) + (float(profile.average_rating) * 4.0)
    profile.impact_score = round(impact, 2)