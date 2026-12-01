from flask import Blueprint, jsonify, request
from app.middleware import role_required
from app.services.external_learning_service import search_external_learning_resources

external_bp = Blueprint("external", __name__)


@external_bp.get("/courses/search")
@role_required("EMPLOYEE", "MANAGER", "SME", "ADMIN")
def search_courses():
    """
    Search External Video Tutorials & Courses across YouTube, Coursera, and Udemy
    ---
    tags:
      - External Learning
    security:
      - Bearer: []
    parameters:
      - name: skill
        in: query
        type: string
        required: false
        example: Python
      - name: provider
        in: query
        type: string
        enum: [all, youtube, coursera, udemy]
        default: all
      - name: level
        in: query
        type: string
        enum: [all, beginner, intermediate, advanced]
        default: all
    responses:
      200:
        description: Aggregated external tutorials and courses matching the query
    """
    skill = request.args.get("skill", "")
    provider = request.args.get("provider", "all")
    level = request.args.get("level", "all")
    limit = int(request.args.get("limit", 15))

    results = search_external_learning_resources(
        skill_query=skill,
        provider=provider,
        level=level,
        limit=limit
    )

    return jsonify({
        "success": True,
        **results
    }), 200
