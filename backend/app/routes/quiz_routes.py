from flask import Blueprint, jsonify, request
from pydantic import BaseModel, Field, ValidationError
from app.middleware import get_current_user_id, role_required
from app.services.quiz_service import (
    get_available_quiz_skills,
    start_quiz,
    submit_quiz_evaluation,
    get_quiz_leaderboard,
    get_user_quiz_history
)

quiz_bp = Blueprint("quiz", __name__)


class QuizAnswerItem(BaseModel):
    question_id: int
    selected_option_index: int = Field(ge=0, le=3)


class QuizSubmitRequest(BaseModel):
    skill_id: int
    answers: list[QuizAnswerItem]
    time_taken_seconds: int = Field(default=60, ge=1)


@quiz_bp.get("/skills")
@role_required("EMPLOYEE", "MANAGER", "SME", "ADMIN")
def available_skills():
    """
    Get Skills Available for Self-Assessment Quizzes
    ---
    tags:
      - Self Assessment
    security:
      - Bearer: []
    responses:
      200:
        description: List of skills with question bank support
    """
    skills = get_available_quiz_skills()
    return jsonify({
        "success": True,
        "skills": skills
    }), 200


@quiz_bp.get("/start/<int:skill_id>")
@role_required("EMPLOYEE", "MANAGER", "SME", "ADMIN")
def get_quiz(skill_id):
    """
    Start Self-Assessment Quiz for a Skill
    ---
    tags:
      - Self Assessment
    security:
      - Bearer: []
    parameters:
      - name: skill_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Randomized questions for skill self-assessment
    """
    diff = int(request.args.get("difficulty", 2))
    count = int(request.args.get("count", 5))

    quiz_data, error = start_quiz(skill_id=skill_id, difficulty_level=diff, count=count)
    if error:
        return jsonify({"success": False, "message": error}), 404

    return jsonify({
        "success": True,
        "quiz": quiz_data
    }), 200


@quiz_bp.post("/submit")
@role_required("EMPLOYEE", "MANAGER", "SME", "ADMIN")
def submit_quiz():
    """
    Submit Quiz Answers & Get Instant Evaluation + Recommended Level
    ---
    tags:
      - Self Assessment
    security:
      - Bearer: []
    consumes:
      - application/json
    responses:
      200:
        description: Assessment evaluation, score breakdown, and recommended skill level
    """
    try:
        data = QuizSubmitRequest(**request.get_json() or {})
    except ValidationError as err:
        return jsonify({"success": False, "errors": err.errors()}), 400

    user_id = get_current_user_id()
    answers_dict = [{"question_id": a.question_id, "selected_option_index": a.selected_option_index} for a in data.answers]

    result, error = submit_quiz_evaluation(
        user_id=user_id,
        skill_id=data.skill_id,
        answers=answers_dict,
        time_taken_seconds=data.time_taken_seconds
    )
    if error:
        return jsonify({"success": False, "message": error}), 400

    return jsonify({
        "success": True,
        "evaluation": result
    }), 200


@quiz_bp.get("/leaderboard")
@role_required("EMPLOYEE", "MANAGER", "SME", "ADMIN")
def leaderboard():
    """
    Get Self-Assessment Leaderboard (Daily / Weekly / Monthly / All-time)
    ---
    tags:
      - Self Assessment
    security:
      - Bearer: []
    parameters:
      - name: period
        in: query
        type: string
        enum: [daily, weekly, monthly, all_time]
        default: weekly
      - name: role
        in: query
        type: string
        enum: [EMPLOYEE, SME]
    responses:
      200:
        description: Ranked leaderboard with points and badges
    """
    period = request.args.get("period", "weekly").lower()
    role_filter = request.args.get("role")
    limit = int(request.args.get("limit", 20))

    board = get_quiz_leaderboard(period=period, role_filter=role_filter, limit=limit)

    return jsonify({
        "success": True,
        "period": period,
        "role_filter": role_filter,
        "leaderboard": board
    }), 200


@quiz_bp.get("/history")
@role_required("EMPLOYEE", "MANAGER", "SME", "ADMIN")
def history():
    """
    Get Current User's Quiz Assessment History
    ---
    tags:
      - Self Assessment
    security:
      - Bearer: []
    responses:
      200:
        description: History of past quiz scores and evaluated levels
    """
    user_id = get_current_user_id()
    records = get_user_quiz_history(user_id)
    return jsonify({
        "success": True,
        "history": records
    }), 200
