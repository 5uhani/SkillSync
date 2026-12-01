from functools import wraps
from flask import jsonify
from flask_jwt_extended import (
    verify_jwt_in_request,
    get_jwt_identity,
    get_jwt
)


def get_current_user_id() -> int:
    """Returns the authenticated user_id as an integer from the JWT sub claim."""
    identity = get_jwt_identity()
    return int(identity) if identity is not None else None


def get_current_user_roles() -> list:
    """Returns the list of roles stored in the JWT claims."""
    claims = get_jwt()
    return claims.get("roles", [])


def get_current_employee_code() -> str:
    """Returns the employee_code stored in the JWT claims."""
    claims = get_jwt()
    return claims.get("employee_code", "")


def role_required(*allowed_roles):
    """
    Decorator to enforce JWT authentication and role-based authorization.
    Rules:
    - Return 401 if JWT is missing, invalid, or expired.
    - Return 403 if JWT is valid but user does not have any of the allowed roles.
    - If user has MANAGER or SME, they also qualify for EMPLOYEE access.
    """
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            try:
                verify_jwt_in_request()
            except Exception as e:
                return jsonify({
                    "success": False,
                    "message": "Missing, invalid, or expired token"
                }), 401

            claims = get_jwt()
            user_roles = set(claims.get("roles", []))

            # Managers and SMEs inherit Employee role capabilities
            effective_roles = set(user_roles)
            if "MANAGER" in user_roles or "SME" in user_roles:
                effective_roles.add("EMPLOYEE")

            target_roles = set(allowed_roles)

            if not effective_roles.intersection(target_roles):
                return jsonify({
                    "success": False,
                    "message": f"Access forbidden: required role in {list(allowed_roles)}"
                }), 403

            return fn(*args, **kwargs)
        return wrapper
    return decorator
