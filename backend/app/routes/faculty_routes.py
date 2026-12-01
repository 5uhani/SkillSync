from flask import Blueprint, jsonify, request
from pydantic import BaseModel, Field, ValidationError
from app.middleware import get_current_user_id, role_required
from app.services.faculty_service import (
    get_faculty_guild_directory,
    update_faculty_capacity,
    get_faculty_analytics
)

faculty_bp = Blueprint("faculty", __name__)


class CapacityUpdateRequest(BaseModel):
    is_available: bool | None = None
    weekly_capacity_hours: float | None = Field(default=None, ge=0.0, le=40.0)
    bio: str | None = None
    faculty_status: str | None = None


@faculty_bp.get("/guild")
@role_required("EMPLOYEE", "MANAGER", "SME", "ADMIN")
def guild_directory():
    """
    Get SME Volunteer Guild ("Internal Faculty") Directory
    ---
    tags:
      - SME Faculty Guild
    security:
      - Bearer: []
    responses:
      200:
        description: List of registered internal faculty members, bandwidth, and tiers
    """
    dept_id = request.args.get("department_id")
    skill_id = request.args.get("skill_id")

    dept_id_int = int(dept_id) if dept_id and dept_id.isdigit() else None
    skill_id_int = int(skill_id) if skill_id and skill_id.isdigit() else None

    faculty_list = get_faculty_guild_directory(department_id=dept_id_int, skill_id=skill_id_int)
    return jsonify({
        "success": True,
        "faculty_members": faculty_list
    }), 200


@faculty_bp.patch("/capacity")
@role_required("SME", "ADMIN")
def set_capacity():
    """
    Update SME Faculty Capacity & Bandwidth
    ---
    tags:
      - SME Faculty Guild
    security:
      - Bearer: []
    consumes:
      - application/json
    responses:
      200:
        description: Faculty capacity and availability updated
    """
    try:
        data = CapacityUpdateRequest(**request.get_json() or {})
    except ValidationError as err:
        return jsonify({"success": False, "errors": err.errors()}), 400

    user_id = get_current_user_id()
    profile = update_faculty_capacity(
        user_id=user_id,
        is_available=data.is_available,
        weekly_capacity_hours=data.weekly_capacity_hours,
        bio=data.bio,
        faculty_status=data.faculty_status
    )

    return jsonify({
        "success": True,
        "message": "Faculty capacity updated successfully",
        "profile": profile.to_dict()
    }), 200


@faculty_bp.get("/analytics")
@role_required("EMPLOYEE", "MANAGER", "SME", "ADMIN")
def guild_analytics():
    """
    Get Internal Faculty Guild Analytics
    ---
    tags:
      - SME Faculty Guild
    security:
      - Bearer: []
    responses:
      200:
        description: Summary of internal faculty capacity and hours delivered
    """
    analytics = get_faculty_analytics()
    return jsonify({
        "success": True,
        "analytics": analytics
    }), 200
