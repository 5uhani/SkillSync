from .auth_routes import auth_bp
from .employee_routes import employee_bp
from .sme_routes import sme_bp
from .manager_routes import manager_bp
from .admin_routes import admin_bp
from .training_routes import training_bp
from .chat_routes import chat_bp
from .quiz_routes import quiz_bp
from .faculty_routes import faculty_bp
from .external_routes import external_bp
from .ai_routes import ai_bp

__all__ = [
    "auth_bp",
    "employee_bp",
    "sme_bp",
    "manager_bp",
    "admin_bp",
    "training_bp",
    "chat_bp",
    "quiz_bp",
    "faculty_bp",
    "external_bp",
    "ai_bp"
]
