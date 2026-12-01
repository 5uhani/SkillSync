from flask import Blueprint, jsonify, request
from pydantic import BaseModel, Field, ValidationError
from app.middleware import get_current_user_id, role_required
from app.rag.chatbot import ask_skillsync

chat_bp = Blueprint("chat", __name__)


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=2000)
    n_results: int = Field(default=5, ge=1, le=10)
    conversation: list = []


@chat_bp.post("/")
@role_required("EMPLOYEE", "MANAGER", "SME", "ADMIN")
def chat():
    try:
        data = ChatRequest(**request.get_json() or {})
    except ValidationError as error:
        return jsonify({
            "success": False,
            "errors": error.errors()
        }), 400

    user_id = get_current_user_id()

    try:
        result = ask_skillsync(
            question=data.question,
            user_id=user_id,
            n_results=data.n_results,
            conversation=data.conversation
        )
        return jsonify({
            "success": True,
            **result
        }), 200
    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"AI Chat error: {str(e)}"
        }), 500