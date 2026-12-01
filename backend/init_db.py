"""Create all tables and seed the minimum data SkillSync needs to log in.

Safe to run repeatedly: it only inserts rows that are missing.

    cd backend
    python init_db.py

Demo accounts (password for all of them: Password@123)
    ADMIN001 (admin) · MGR001 (manager) · SME001 (SME) · EMP001 / EMP002 (employees)
"""
from app import create_app
from app.extensions import db
from app.models import (
    Role, Department, Location, SkillCategory, Skill, User, UserRole, SMEProfile,
)
from app.services.auth_service import hash_password

DEMO_PASSWORD = "Password@123"

ROLES = ["ADMIN", "EMPLOYEE", "MANAGER", "SME"]
DEPARTMENTS = ["Engineering", "Human Resources", "Finance", "Operations"]
LOCATIONS = [
    ("Chennai Office", "Chennai", "Tamil Nadu"),
    ("Bangalore Office", "Bangalore", "Karnataka"),
    ("Hyderabad Office", "Hyderabad", "Telangana"),
]
SKILLS = {
    "Programming": ["Python", "Java", "JavaScript", "SQL", "React"],
    "Cloud & DevOps": ["AWS", "Docker", "Kubernetes"],
    "Data & AI": ["Machine Learning"],
    "Security": ["Cloud Security"],
}
# employee_code, full name, email, department, roles
USERS = [
    ("ADMIN001", "System Administrator", "admin@skillsync.local", "Engineering", ["ADMIN"]),
    ("MGR001", "Arun Kumar", "arun.manager@skillsync.local", "Engineering", ["EMPLOYEE", "MANAGER"]),
    ("SME001", "Ravi Menon", "ravi.sme@skillsync.local", "Engineering", ["EMPLOYEE", "SME"]),
    ("EMP001", "Rahul Raj", "rahul.employee@skillsync.local", "Engineering", ["EMPLOYEE"]),
    ("EMP002", "Sneha Iyer", "sneha.employee@skillsync.local", "Human Resources", ["EMPLOYEE"]),
]


def seed():
    db.create_all()

    roles = {}
    for name in ROLES:
        r = Role.query.filter_by(role_name=name).first() or Role(role_name=name)
        db.session.add(r)
        roles[name] = r

    depts = {}
    for name in DEPARTMENTS:
        d = Department.query.filter_by(department_name=name).first() or Department(department_name=name)
        db.session.add(d)
        depts[name] = d

    first_location = None
    for loc_name, city, state in LOCATIONS:
        loc = Location.query.filter_by(location_name=loc_name).first() or Location(
            location_name=loc_name, city=city, state=state, country="India"
        )
        db.session.add(loc)
        first_location = first_location or loc

    for cat_name, skill_names in SKILLS.items():
        cat = SkillCategory.query.filter_by(category_name=cat_name).first() or SkillCategory(category_name=cat_name)
        db.session.add(cat)
        db.session.flush()
        for skill_name in skill_names:
            if not Skill.query.filter_by(skill_name=skill_name).first():
                db.session.add(Skill(category_id=cat.category_id, skill_name=skill_name, max_level=5, is_active=True))

    db.session.flush()

    pwd_hash = hash_password(DEMO_PASSWORD)
    for code, full_name, email, dept, user_roles in USERS:
        user = User.query.filter_by(employee_code=code).first()
        if user is None:
            user = User(
                employee_code=code, full_name=full_name, email=email, password_hash=pwd_hash,
                department_id=depts[dept].department_id, location_id=first_location.location_id,
                experience_level="Senior" if code != "EMP002" else "Beginner", is_active=True,
            )
            db.session.add(user)
            db.session.flush()
        for role_name in user_roles:
            exists = UserRole.query.filter_by(user_id=user.user_id, role_id=roles[role_name].role_id).first()
            if not exists:
                db.session.add(UserRole(user_id=user.user_id, role_id=roles[role_name].role_id))
        if "SME" in user_roles and not SMEProfile.query.filter_by(user_id=user.user_id).first():
            db.session.add(SMEProfile(user_id=user.user_id, bio="Demo subject-matter expert", is_available=True))

    db.session.commit()


if __name__ == "__main__":
    app = create_app()
    with app.app_context():
        seed()
        print("Database ready:", app.config["SQLALCHEMY_DATABASE_URI"])
        print("Demo logins (password %s): ADMIN001, MGR001, SME001, EMP001, EMP002" % DEMO_PASSWORD)
