import pytest
from config import TestConfig
from app import create_app
from app.extensions import db
from app.models import Role, Department, Location, SkillCategory, Skill, User, UserRole, SMEProfile
from app.services.auth_service import hash_password, generate_token


@pytest.fixture
def app():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()

        # Seed essential roles
        admin_role = Role(role_id=1, role_name="ADMIN")
        employee_role = Role(role_id=2, role_name="EMPLOYEE")
        manager_role = Role(role_id=3, role_name="MANAGER")
        sme_role = Role(role_id=4, role_name="SME")
        db.session.add_all([admin_role, employee_role, manager_role, sme_role])

        # Seed department and location
        dept = Department(department_id=1, department_name="Engineering", description="Software development")
        loc = Location(location_id=1, location_name="HQ", city="Bengaluru", country="India")
        db.session.add_all([dept, loc])

        # Seed skill categories & skills
        cat = SkillCategory(category_id=1, category_name="Software Engineering")
        db.session.add(cat)
        db.session.flush()

        s1 = Skill(skill_id=1, category_id=1, skill_name="Python", description="Python programming", max_level=5, is_active=True)
        s2 = Skill(skill_id=2, category_id=1, skill_name="Flask", description="Flask web framework", max_level=5, is_active=True)
        s3 = Skill(skill_id=3, category_id=1, skill_name="MySQL", description="Relational database", max_level=5, is_active=True)
        s4 = Skill(skill_id=4, category_id=1, skill_name="Docker", description="Containerization", max_level=5, is_active=True)
        db.session.add_all([s1, s2, s3, s4])

        # Seed admin user
        admin = User(
            user_id=1,
            employee_code="ADMIN001",
            full_name="System Admin",
            email="admin@skillsync.com",
            password_hash=hash_password("Admin@123"),
            is_active=True
        )
        db.session.add(admin)
        db.session.flush()
        db.session.add(UserRole(user_id=admin.user_id, role_id=1))

        # Seed employee user
        emp = User(
            user_id=2,
            employee_code="EMP001",
            full_name="John Doe",
            email="john@example.com",
            password_hash=hash_password("Password@123"),
            department_id=1,
            location_id=1,
            is_active=True
        )
        db.session.add(emp)
        db.session.flush()
        db.session.add(UserRole(user_id=emp.user_id, role_id=2))

        # Seed manager user (also has EMPLOYEE role)
        mgr = User(
            user_id=3,
            employee_code="MGR001",
            full_name="Jane Manager",
            email="jane@example.com",
            password_hash=hash_password("Password@123"),
            department_id=1,
            location_id=1,
            is_active=True
        )
        db.session.add(mgr)
        db.session.flush()
        db.session.add_all([
            UserRole(user_id=mgr.user_id, role_id=2),
            UserRole(user_id=mgr.user_id, role_id=3)
        ])

        # Seed SME user
        sme_user = User(
            user_id=4,
            employee_code="SME001",
            full_name="Bob Expert",
            email="bob@example.com",
            password_hash=hash_password("Password@123"),
            department_id=1,
            location_id=1,
            is_active=True
        )
        db.session.add(sme_user)
        db.session.flush()
        db.session.add_all([
            UserRole(user_id=sme_user.user_id, role_id=2),
            UserRole(user_id=sme_user.user_id, role_id=4)
        ])
        db.session.add(SMEProfile(user_id=sme_user.user_id, is_available=True, available_hours_per_week=10))

        db.session.commit()

        yield app

        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def admin_token(app):
    with app.app_context():
        user = User.query.filter_by(employee_code="ADMIN001").first()
        return generate_token(user, ["ADMIN"])


@pytest.fixture
def employee_token(app):
    with app.app_context():
        user = User.query.filter_by(employee_code="EMP001").first()
        return generate_token(user, ["EMPLOYEE"])


@pytest.fixture
def manager_token(app):
    with app.app_context():
        user = User.query.filter_by(employee_code="MGR001").first()
        return generate_token(user, ["EMPLOYEE", "MANAGER"])


@pytest.fixture
def sme_token(app):
    with app.app_context():
        user = User.query.filter_by(employee_code="SME001").first()
        return generate_token(user, ["EMPLOYEE", "SME"])
