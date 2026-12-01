from flask import Blueprint, jsonify, request
from pydantic import BaseModel, Field, ValidationError
from app.middleware import get_current_user_id, role_required
from app.services.market_trends_service import (
    get_market_trends_analysis,
    recommend_training_for_employee
)
from app.services.llm_resume_service import (
    parse_resume_with_llm,
    assign_llm_parsed_skills_to_user
)

ai_bp = Blueprint("ai", __name__)


class ResumeParseRequest(BaseModel):
    resume_text: str = Field(min_length=10)


@ai_bp.get("/market-trends")
@role_required("EMPLOYEE", "MANAGER", "SME", "ADMIN")
def market_trends():
    """
    Get 2026 Industry Technology Market Trends & Organizational Demand
    ---
    tags:
      - AI & Market Trends
    security:
      - Bearer: []
    responses:
      200:
        description: AI Market trend analysis and high-growth technologies
    """
    dept_id = request.args.get("department_id")
    dept_id_int = int(dept_id) if dept_id and dept_id.isdigit() else None

    trends = get_market_trends_analysis(department_id=dept_id_int)
    return jsonify({
        "success": True,
        **trends
    }), 200


@ai_bp.get("/recommendations")
@role_required("EMPLOYEE", "MANAGER", "SME", "ADMIN")
def ai_recommendations():
    """
    Get AI-Generated Skill-to-Training Recommendations for Current User
    ---
    tags:
      - AI & Market Trends
    security:
      - Bearer: []
    responses:
      200:
        description: Personalized skill gap closures and course recommendations
    """
    user_id = get_current_user_id()
    recs = recommend_training_for_employee(user_id)
    return jsonify({
        "success": True,
        "recommendations": recs
    }), 200


@ai_bp.post("/parse-resume")
@role_required("EMPLOYEE", "MANAGER", "SME", "ADMIN")
def parse_resume():
    """
    Parse Raw Resume Text with LLM (Groq / OpenAI)
    ---
    tags:
      - AI & Market Trends
    security:
      - Bearer: []
    consumes:
      - application/json
    responses:
      200:
        description: Extracted skills, levels, and career summary
    """
    try:
        data = ResumeParseRequest(**request.get_json() or {})
    except ValidationError as err:
        return jsonify({"success": False, "errors": err.errors()}), 400

    parsed = parse_resume_with_llm(data.resume_text)
    return jsonify({
        "success": True,
        "parsed_resume": parsed
    }), 200
