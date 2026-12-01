import time

from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token

from app.extensions import db
from app.models import User, UserRole, Role


def hash_password(password: str) -> str:
    return generate_password_hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return check_password_hash(password_hash, password)
    except Exception:
        return False


def get_user_roles(user_id: int) -> list:

    results = (
        db.session.query(Role.role_name)
        .join(
            UserRole,
            UserRole.role_id == Role.role_id
        )
        .filter(
            UserRole.user_id == user_id
        )
        .all()
    )

    return [r[0] for r in results]


def authenticate_user(employee_code: str, password: str):
    user = User.query.filter(
        (User.employee_code == employee_code) | (User.email == employee_code)
    ).first()

    if not user:
        return None, []

    if not user.is_active:
        return None, []

    if not verify_password(
        password,
        user.password_hash
    ):
        return None, []

    roles = get_user_roles(user.user_id)

    return user, roles


def generate_token(user: User, roles: list) -> str:

    return create_access_token(
        identity=str(user.user_id),
        additional_claims={
            "employee_code": user.employee_code,
            "roles": roles
        }
    )