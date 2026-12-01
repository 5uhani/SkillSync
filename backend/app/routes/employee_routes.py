from flask import Blueprint, jsonify, request
from pydantic import ValidationError

from app.middleware import get_current_user_id, role_required
from app.models import Skill
from app.schemas.skill import AddSkillRequest
from app.schemas.training import TrainingRequestCreate
from app.services.skill_service import add_or_update_skill
from app.services.training_service import create_training_request
from app.services.matching_service import find_matching_smes
from app.services.employee_service import (
    get_employee_profile_details,
    get_employee_skills_list,
    get_employee_upcoming_training,
    get_employee_training_history,
    get_employee_roadmap_details,
    get_user_notifications,
    mark_notification_read
)

employee_bp = Blueprint("employee", __name__)


@employee_bp.get("/profile")
@role_required("EMPLOYEE", "MANAGER", "SME")
def profile():
    """
    Get Employee Profile
    ---
    tags:
      - Employee
    security:
      - Bearer: []
    responses:
      200:
        description: Employee profile retrieved successfully
      401:
        description: Authorization token missing or invalid
      404:
        description: Employee not found
    """
    user_id = get_current_user_id()

    data = get_employee_profile_details(user_id)

    if not data:
        return jsonify({
            "success": False,
            "message": "Employee not found"
        }), 404

    return jsonify({
        "success": True,
        **data
    }), 200


@employee_bp.get("/skills")
@role_required("EMPLOYEE", "MANAGER", "SME")
def skills():
    """
    Get Employee Skills
    ---
    tags:
      - Employee
    security:
      - Bearer: []
    responses:
      200:
        description: Employee skills retrieved successfully
      401:
        description: Authorization token missing or invalid
    """
    user_id = get_current_user_id()

    skills_list = get_employee_skills_list(user_id)

    return jsonify({
        "success": True,
        "skills": skills_list
    }), 200


@employee_bp.post("/skills")
@role_required("EMPLOYEE", "MANAGER", "SME")
def add_skill():
    """
    Add or Update Employee Skill
    ---
    tags:
      - Employee
    security:
      - Bearer: []
    consumes:
      - application/json
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - skill_id
          properties:
            skill_id:
              type: integer
              example: 1
    responses:
      201:
        description: Skill saved successfully
      400:
        description: Validation error
      401:
        description: Authorization token missing or invalid
      404:
        description: Skill not found or inactive
    """
    try:
        data = AddSkillRequest(**request.get_json() or {})
    except ValidationError as error:
        return jsonify({
            "success": False,
            "errors": error.errors()
        }), 400

    skill = Skill.query.filter_by(
        skill_id=data.skill_id,
        is_active=True
    ).first()

    if not skill:
        return jsonify({
            "success": False,
            "message": "Skill not found or inactive"
        }), 404

    user_id = get_current_user_id()

    user_skill = add_or_update_skill(user_id, data)

    return jsonify({
        "success": True,
        "message": "Skill saved successfully",
        "user_skill_id": user_skill.user_skill_id,
        "skill": user_skill.to_dict()
    }), 201


@employee_bp.post("/training/request")
@role_required("EMPLOYEE", "MANAGER", "SME")
def request_training():
    """
    Create Training Request
    ---
    tags:
      - Employee
    security:
      - Bearer: []
    consumes:
      - application/json
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - skill_id
          properties:
            skill_id:
              type: integer
              example: 1
    responses:
      201:
        description: Training request created successfully
      400:
        description: Validation error
      401:
        description: Authorization token missing or invalid
      404:
        description: Skill not found or inactive
    """
    try:
        data = TrainingRequestCreate(**request.get_json() or {})
    except ValidationError as error:
        return jsonify({
            "success": False,
            "errors": error.errors()
        }), 400

    skill = Skill.query.filter_by(
        skill_id=data.skill_id,
        is_active=True
    ).first()

    if not skill:
        return jsonify({
            "success": False,
            "message": "Skill not found or inactive"
        }), 404

    user_id = get_current_user_id()

    req = create_training_request(user_id, data)

    return jsonify({
        "success": True,
        "message": "Training request created successfully",
        "request_id": req.request_id,
        "status": req.status,
        "training_request": req.to_dict()
    }), 201


@employee_bp.get("/training/upcoming")
@role_required("EMPLOYEE", "MANAGER", "SME")
def upcoming_training():
    """
    Get Upcoming Training Sessions
    ---
    tags:
      - Employee
    security:
      - Bearer: []
    responses:
      200:
        description: Upcoming training sessions
      401:
        description: Authorization token missing or invalid
    """
    user_id = get_current_user_id()

    sessions = get_employee_upcoming_training(user_id)

    return jsonify({
        "success": True,
        "sessions": sessions
    }), 200


@employee_bp.get("/training/history")
@role_required("EMPLOYEE", "MANAGER", "SME")
def training_history():
    """
    Get Training History
    ---
    tags:
      - Employee
    security:
      - Bearer: []
    responses:
      200:
        description: Employee training history
      401:
        description: Authorization token missing or invalid
    """
    user_id = get_current_user_id()

    history = get_employee_training_history(user_id)

    return jsonify({
        "success": True,
        "history": history
    }), 200


@employee_bp.get("/roadmap")
@role_required("EMPLOYEE", "MANAGER", "SME")
def roadmap():
    """
    Get Employee Roadmap
    ---
    tags:
      - Employee
    security:
      - Bearer: []
    responses:
      200:
        description: Employee learning roadmap
      401:
        description: Authorization token missing or invalid
    """
    user_id = get_current_user_id()

    roadmap_data = get_employee_roadmap_details(user_id)

    return jsonify({
        "success": True,
        "roadmap": roadmap_data
    }), 200


@employee_bp.get("/smes")
@role_required("EMPLOYEE", "MANAGER", "SME")
def list_smes():
    """
    Find Matching SMEs
    ---
    tags:
      - Employee
    security:
      - Bearer: []
    parameters:
      - name: skill_id
        in: query
        type: integer
        required: false
        example: 1
      - name: location_id
        in: query
        type: integer
        required: false
        example: 1
      - name: department_id
        in: query
        type: integer
        required: false
        example: 1
    responses:
      200:
        description: Matching SMEs retrieved successfully
      401:
        description: Authorization token missing or invalid
    """
    skill_id_param = request.args.get("skill_id")
    skill_id = (
        int(skill_id_param)
        if skill_id_param and skill_id_param.isdigit()
        else None
    )

    location_id_param = request.args.get("location_id")
    location_id = (
        int(location_id_param)
        if location_id_param and location_id_param.isdigit()
        else None
    )

    department_id_param = request.args.get("department_id")
    department_id = (
        int(department_id_param)
        if department_id_param and department_id_param.isdigit()
        else None
    )

    smes = find_matching_smes(
        skill_id=skill_id,
        location_id=location_id,
        department_id=department_id
    )

    return jsonify({
        "success": True,
        "smes": smes
    }), 200


@employee_bp.get("/notifications")
@role_required("EMPLOYEE", "MANAGER", "SME")
def notifications():
    """
    Get User Notifications
    ---
    tags:
      - Employee
    security:
      - Bearer: []
    responses:
      200:
        description: User notifications
      401:
        description: Authorization token missing or invalid
    """
    user_id = get_current_user_id()

    notifs = get_user_notifications(user_id)

    return jsonify({
        "success": True,
        "notifications": notifs
    }), 200


@employee_bp.patch("/notifications/<int:notification_id>/read")
@role_required("EMPLOYEE", "MANAGER", "SME")
def read_notification(notification_id):
    """
    Mark Notification as Read
    ---
    tags:
      - Employee
    security:
      - Bearer: []
    parameters:
      - name: notification_id
        in: path
        type: integer
        required: true
        example: 1
    responses:
      200:
        description: Notification marked as read
      401:
        description: Authorization token missing or invalid
      404:
        description: Notification not found
    """
    user_id = get_current_user_id()

    success = mark_notification_read(
        user_id,
        notification_id
    )

    if not success:
        return jsonify({
            "success": False,
            "message": "Notification not found"
        }), 404

    return jsonify({
        "success": True,
        "message": "Notification marked as read"
    }), 200


@employee_bp.post("/match-me")
@role_required("EMPLOYEE", "MANAGER", "SME")
def match_me():
    """
    Match Me: Instantly Connects to the Best SME in Location/Department
    ---
    tags:
      - Employee
    security:
      - Bearer: []
    consumes:
      - application/json
    responses:
      200:
        description: Best SME match found with score and breakdown
    """
    from app.services.buddy_service import find_best_buddy_match, create_buddy_request

    data = request.get_json() or {}
    skill_id = data.get("skill_id")
    auto_request = data.get("auto_request", False)
    notes = data.get("notes")

    if not skill_id:
        return jsonify({"success": False, "message": "skill_id is required"}), 400

    user_id = get_current_user_id()
    match_result, err = find_best_buddy_match(user_id=user_id, skill_id=int(skill_id))
    if err:
        return jsonify({"success": False, "message": err}), 404

    buddy_req_data = None
    if auto_request:
        req, req_err = create_buddy_request(
            requester_id=user_id,
            skill_id=int(skill_id),
            notes=notes,
            target_sme_id=match_result["best_match"]["sme_id"]
        )
        if not req_err and req:
            buddy_req_data = req.to_dict()

    return jsonify({
        "success": True,
        **match_result,
        "buddy_request": buddy_req_data
    }), 200


@employee_bp.get("/buddy-requests")
@role_required("EMPLOYEE", "MANAGER", "SME")
def list_buddy_requests():
    """
    Get Employee's Sent Buddy Requests
    ---
    tags:
      - Employee
    security:
      - Bearer: []
    responses:
      200:
        description: List of sent buddy requests and status
    """
    from app.services.buddy_service import get_user_buddy_requests

    user_id = get_current_user_id()
    requests = get_user_buddy_requests(user_id=user_id, as_sme=False)
    return jsonify({
        "success": True,
        "buddy_requests": requests
    }), 200


@employee_bp.post("/buddy-requests")
@role_required("EMPLOYEE", "MANAGER", "SME")
def send_buddy_request():
    """
    Send a Buddy Pairing Request to a specific SME
    ---
    tags:
      - Employee
    security:
      - Bearer: []
    consumes:
      - application/json
    responses:
      201:
        description: Buddy request sent successfully
    """
    from app.services.buddy_service import create_buddy_request

    data = request.get_json() or {}
    skill_id = data.get("skill_id")
    sme_id = data.get("sme_id")
    notes = data.get("notes")

    if not skill_id:
        return jsonify({"success": False, "message": "skill_id is required"}), 400

    user_id = get_current_user_id()
    req, err = create_buddy_request(
        requester_id=user_id,
        skill_id=int(skill_id),
        notes=notes,
        target_sme_id=int(sme_id) if sme_id else None
    )
    if err:
        return jsonify({"success": False, "message": err}), 400

    return jsonify({
        "success": True,
        "message": "Buddy request sent successfully",
        "buddy_request": req.to_dict()
    }), 201