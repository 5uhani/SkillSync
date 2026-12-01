from flask import Blueprint, jsonify, request
from pydantic import ValidationError

from app.models import User
from app.schemas.auth import LoginRequest, AdminLoginRequest
from app.services.auth_service import (
    authenticate_user,
    generate_token,
    get_user_roles
)

auth_bp = Blueprint("auth", __name__)


@auth_bp.get("/roles/<employee_code>")
def get_login_roles(employee_code):
    """
    Get Available Login Roles
    ---
    tags:
      - Authentication
    parameters:
      - name: employee_code
        in: path
        type: string
        required: true
        example: EMP001
    responses:
      200:
        description: Available roles for the employee
        schema:
          type: object
          properties:
            success:
              type: boolean
              example: true
            employee_code:
              type: string
              example: EMP001
            multiple_roles:
              type: boolean
              example: true
            roles:
              type: array
              items:
                type: string
              example:
                - EMPLOYEE
                - MANAGER
      404:
        description: Employee code not found or inactive
    """
    user = User.query.filter_by(
        employee_code=employee_code,
        is_active=True
    ).first()

    if not user:
        return jsonify({
            "success": False,
            "message": "Employee code not found or inactive"
        }), 404

    roles = get_user_roles(user.user_id)

    # Exclude ADMIN from normal role selector
    visible_roles = [
        r for r in roles
        if r != "ADMIN"
    ]

    return jsonify({
        "success": True,
        "employee_code": employee_code,
        "multiple_roles": len(visible_roles) > 1,
        "roles": visible_roles
    }), 200


@auth_bp.post("/login")
def login():
    """
    Employee Login
    ---
    tags:
      - Authentication
    consumes:
      - application/json
    produces:
      - application/json
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - employee_code
            - password
          properties:
            employee_code:
              type: string
              example: EMP001
            password:
              type: string
              example: password123
            role:
              type: string
              example: EMPLOYEE
              description: Required when the user has multiple roles
    responses:
      200:
        description: Login successful
        schema:
          type: object
          properties:
            success:
              type: boolean
              example: true
            access_token:
              type: string
              example: eyJhbGciOiJIUzI1NiIs...
            user:
              type: object
      400:
        description: Invalid request or role selection required
      401:
        description: Invalid employee ID or password
      403:
        description: Access forbidden
    """
    try:
        data = LoginRequest(
            **request.get_json() or {}
        )
    except ValidationError as error:
        return jsonify({
            "success": False,
            "errors": error.errors()
        }), 400

    user, roles = authenticate_user(
        data.employee_code,
        data.password
    )

    if not user:
        return jsonify({
            "success": False,
            "message": "Invalid employee ID or password"
        }), 401

    # Admin must not log in through normal employee login
    if "ADMIN" in roles and len(roles) == 1:
        return jsonify({
            "success": False,
            "message": "Admin users must use the Admin Login portal"
        }), 403

    user_roles = [
        r for r in roles
        if r != "ADMIN"
    ]

    selected_role = data.role

    if len(user_roles) > 1:

        if not selected_role:
            return jsonify({
                "success": False,
                "message": "Role selection required",
                "roles": user_roles
            }), 400

        if selected_role not in user_roles:
            return jsonify({
                "success": False,
                "message": f"Invalid role selected. Allowed: {user_roles}"
            }), 403

        token_roles = [selected_role]

    else:
        token_roles = (
            user_roles
            if user_roles
            else roles
        )

    token = generate_token(
        user,
        token_roles
    )

    return jsonify({
        "success": True,
        "access_token": token,
        "user": {
            "user_id": user.user_id,
            "employee_code": user.employee_code,
            "full_name": user.full_name,
            "email": user.email,
            "roles": token_roles
        }
    }), 200


@auth_bp.post("/admin/login")
def admin_login():
    """
    Admin Login
    ---
    tags:
      - Authentication
    consumes:
      - application/json
    produces:
      - application/json
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - employee_code
            - password
          properties:
            employee_code:
              type: string
              example: ADMIN001
            password:
              type: string
              example: adminpassword
    responses:
      200:
        description: Admin login successful
        schema:
          type: object
          properties:
            success:
              type: boolean
              example: true
            access_token:
              type: string
              example: eyJhbGciOiJIUzI1NiIs...
            user:
              type: object
      400:
        description: Invalid request
      401:
        description: Invalid admin credentials
      403:
        description: Admin access required
    """
    try:
        data = AdminLoginRequest(
            **request.get_json() or {}
        )
    except ValidationError as error:
        return jsonify({
            "success": False,
            "errors": error.errors()
        }), 400

    user, roles = authenticate_user(
        data.employee_code,
        data.password
    )

    if not user:
        return jsonify({
            "success": False,
            "message": "Invalid admin credentials"
        }), 401

    if "ADMIN" not in roles:
        return jsonify({
            "success": False,
            "message": "Access forbidden: Admin access required"
        }), 403

    token = generate_token(
        user,
        ["ADMIN"]
    )

    return jsonify({
        "success": True,
        "access_token": token,
        "user": {
            "user_id": user.user_id,
            "employee_code": user.employee_code,
            "full_name": user.full_name,
            "email": user.email,
            "roles": ["ADMIN"]
        }
    }), 200