from flask import Flask, jsonify
from flasgger import Swagger

from config import Config
from .extensions import db, jwt, cors
from .routes import (
    auth_bp,
    employee_bp,
    sme_bp,
    manager_bp,
    admin_bp,
    training_bp,
    chat_bp,
    quiz_bp,
    faculty_bp,
    external_bp,
    ai_bp
)


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # =========================
    # Swagger
    # =========================
    swagger_template = {
    "swagger": "2.0",
    "info": {
        "title": "SkillSync API",
        "description": "Employee skill-development and training management platform",
        "version": "1.0.0"
    },
    "securityDefinitions": {
        "Bearer": {
            "type": "apiKey",
            "name": "Authorization",
            "in": "header",
            "description": "Enter: Bearer <JWT_TOKEN>"
        }
    }
}

    Swagger(app, template=swagger_template)

    # =========================
    # Initialize extensions
    # =========================
    db.init_app(app)
    jwt.init_app(app)

    cors.init_app(
        app,
        resources={r"/api/*": {"origins": "*"}}
    )

    # =========================
    # JWT Error handlers
    # =========================
    @jwt.unauthorized_loader
    def unauthorized_callback(error_string):
        return jsonify({
            "success": False,
            "message": "Authorization token is missing",
            "error": error_string
        }), 401

    @jwt.invalid_token_loader
    def invalid_token_callback(error_string):
        return jsonify({
            "success": False,
            "message": "Authorization token is invalid",
            "error": error_string
        }), 401

    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return jsonify({
            "success": False,
            "message": "Authorization token has expired"
        }), 401

    # =========================
    # Error handlers
    # =========================
    @app.errorhandler(400)
    def bad_request_error(e):
        return jsonify({
            "success": False,
            "message": "Bad request"
        }), 400

    @app.errorhandler(404)
    def not_found_error(e):
        return jsonify({
            "success": False,
            "message": "Endpoint not found"
        }), 404

    @app.errorhandler(405)
    def method_not_allowed_error(e):
        return jsonify({
            "success": False,
            "message": "Method not allowed"
        }), 405

    @app.errorhandler(500)
    def internal_server_error(e):
        return jsonify({
            "success": False,
            "message": "Internal server error"
        }), 500

    # =========================
    # Public endpoints
    # =========================
    @app.get("/")
    def index():
        """
        SkillSync API
        ---
        tags:
          - System
        responses:
          200:
            description: SkillSync API information
        """
        return jsonify({
            "success": True,
            "name": "SkillSync API",
            "message": "Employee skill-development and training management platform backend",
            "version": "1.0.0"
        }), 200

    @app.get("/health")
    def health():
        """
        Health Check
        ---
        tags:
          - System
        responses:
          200:
            description: API is healthy
        """
        return jsonify({
            "success": True,
            "status": "healthy"
        }), 200

    # =========================
    # Register API Blueprints
    # =========================
    app.register_blueprint(
        auth_bp,
        url_prefix="/api/auth"
    )

    app.register_blueprint(
        employee_bp,
        url_prefix="/api/employee"
    )

    app.register_blueprint(
        sme_bp,
        url_prefix="/api/sme"
    )

    app.register_blueprint(
        manager_bp,
        url_prefix="/api/manager"
    )

    app.register_blueprint(
        admin_bp,
        url_prefix="/api/admin"
    )

    app.register_blueprint(
        training_bp,
        url_prefix="/api/training"
    )

    app.register_blueprint(
        chat_bp,
        url_prefix="/api/chat"
    )

    app.register_blueprint(
        quiz_bp,
        url_prefix="/api/quiz"
    )

    app.register_blueprint(
        faculty_bp,
        url_prefix="/api/faculty"
    )

    app.register_blueprint(
        external_bp,
        url_prefix="/api/external"
    )

    app.register_blueprint(
        ai_bp,
        url_prefix="/api/ai"
    )

    # =========================
    # PRINT REGISTERED ROUTES
    # =========================
    print("\n" + "=" * 70)
    print("SKILLSYNC REGISTERED ROUTES")
    print("=" * 70)

    for rule in app.url_map.iter_rules():
        methods = ", ".join(
            sorted(
                method
                for method in rule.methods
                if method not in {"HEAD", "OPTIONS"}
            )
        )

        print(f"{methods:10} {rule}")

    print("=" * 70)
    print(f"Total routes: {len(list(app.url_map.iter_rules()))}")
    print("=" * 70 + "\n")

    return app