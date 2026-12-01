from datetime import datetime
from app.extensions import db


class User(db.Model):
    __tablename__ = "users"

    user_id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), primary_key=True, autoincrement=True)
    employee_code = db.Column(db.String(50), unique=True, nullable=False, index=True)
    full_name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    department_id = db.Column(db.BigInteger, nullable=True, index=True)
    location_id = db.Column(db.BigInteger, nullable=True, index=True)
    experience_level = db.Column(db.String(30), nullable=True)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    def to_dict(self):
        return {
            "user_id": self.user_id,
            "employee_code": self.employee_code,
            "full_name": self.full_name,
            "email": self.email,
            "department_id": self.department_id,
            "location_id": self.location_id,
            "experience_level": self.experience_level,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class Role(db.Model):
    __tablename__ = "roles"

    role_id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), primary_key=True, autoincrement=True)
    role_name = db.Column(db.String(30), unique=True, nullable=False)

    def to_dict(self):
        return {
            "role_id": self.role_id,
            "role_name": self.role_name
        }


class UserRole(db.Model):
    __tablename__ = "user_roles"

    user_role_id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), primary_key=True, autoincrement=True)
    user_id = db.Column(db.BigInteger, nullable=False, index=True)
    role_id = db.Column(db.BigInteger, nullable=False, index=True)

    def to_dict(self):
        return {
            "user_role_id": self.user_role_id,
            "user_id": self.user_id,
            "role_id": self.role_id
        }


class Department(db.Model):
    __tablename__ = "departments"

    department_id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), primary_key=True, autoincrement=True)
    department_name = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.String(255), nullable=True)

    def to_dict(self):
        return {
            "department_id": self.department_id,
            "department_name": self.department_name,
            "description": self.description
        }


class Location(db.Model):
    __tablename__ = "locations"

    location_id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), primary_key=True, autoincrement=True)
    location_name = db.Column(db.String(100), nullable=False)
    city = db.Column(db.String(100), nullable=False)
    state = db.Column(db.String(100), nullable=True)
    country = db.Column(db.String(100), default="India", nullable=False)

    def to_dict(self):
        return {
            "location_id": self.location_id,
            "location_name": self.location_name,
            "city": self.city,
            "state": self.state,
            "country": self.country
        }


class SkillCategory(db.Model):
    __tablename__ = "skill_categories"

    category_id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), primary_key=True, autoincrement=True)
    category_name = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.String(255), nullable=True)

    def to_dict(self):
        return {
            "category_id": self.category_id,
            "category_name": self.category_name,
            "description": self.description
        }


class Skill(db.Model):
    __tablename__ = "skills"

    skill_id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), primary_key=True, autoincrement=True)
    category_id = db.Column(db.BigInteger, nullable=False, index=True)
    skill_name = db.Column(db.String(100), nullable=False, unique=True, index=True)
    description = db.Column(db.String(255), nullable=True)
    max_level = db.Column(db.Integer, default=5, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)

    def to_dict(self):
        return {
            "skill_id": self.skill_id,
            "category_id": self.category_id,
            "skill_name": self.skill_name,
            "description": self.description,
            "max_level": self.max_level,
            "is_active": self.is_active
        }


class UserSkill(db.Model):
    __tablename__ = "user_skills"

    user_skill_id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), primary_key=True, autoincrement=True)
    user_id = db.Column(db.BigInteger, nullable=False, index=True)
    skill_id = db.Column(db.BigInteger, nullable=False, index=True)
    self_level = db.Column(db.Integer, nullable=True)
    validated_level = db.Column(db.Integer, nullable=True)
    target_level = db.Column(db.Integer, nullable=True)
    validation_status = db.Column(db.String(30), default="NOT_VALIDATED", nullable=False)
    validated_by = db.Column(db.BigInteger, nullable=True)
    validated_at = db.Column(db.DateTime, nullable=True)
    is_sme = db.Column(db.Boolean, default=False, nullable=False)
    years_experience = db.Column(db.Numeric(4, 1), nullable=True)
    last_used_date = db.Column(db.Date, nullable=True)

    def to_dict(self):
        return {
            "user_skill_id": self.user_skill_id,
            "user_id": self.user_id,
            "skill_id": self.skill_id,
            "self_level": self.self_level,
            "validated_level": self.validated_level,
            "target_level": self.target_level,
            "validation_status": self.validation_status,
            "validated_by": self.validated_by,
            "validated_at": self.validated_at.isoformat() if self.validated_at else None,
            "is_sme": self.is_sme,
            "years_experience": float(self.years_experience) if self.years_experience is not None else None,
            "last_used_date": self.last_used_date.isoformat() if self.last_used_date else None
        }


class SkillValidation(db.Model):
    __tablename__ = "skill_validations"

    validation_id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), primary_key=True, autoincrement=True)
    user_skill_id = db.Column(db.BigInteger, nullable=False, index=True)
    validator_id = db.Column(db.BigInteger, nullable=False, index=True)
    old_level = db.Column(db.Integer, nullable=True)
    new_level = db.Column(db.Integer, nullable=False)
    comments = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def to_dict(self):
        return {
            "validation_id": self.validation_id,
            "user_skill_id": self.user_skill_id,
            "validator_id": self.validator_id,
            "old_level": self.old_level,
            "new_level": self.new_level,
            "comments": self.comments,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }


class Project(db.Model):
    __tablename__ = "projects"

    project_id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), primary_key=True, autoincrement=True)
    project_name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=True)
    department_id = db.Column(db.BigInteger, nullable=True, index=True)
    manager_id = db.Column(db.BigInteger, nullable=False, index=True)
    start_date = db.Column(db.Date, nullable=True)
    end_date = db.Column(db.Date, nullable=True)
    status = db.Column(db.String(30), default="PLANNED", nullable=False)

    def to_dict(self):
        return {
            "project_id": self.project_id,
            "project_name": self.project_name,
            "description": self.description,
            "department_id": self.department_id,
            "manager_id": self.manager_id,
            "start_date": self.start_date.isoformat() if self.start_date else None,
            "end_date": self.end_date.isoformat() if self.end_date else None,
            "status": self.status
        }


class ProjectMember(db.Model):
    __tablename__ = "project_members"

    project_member_id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), primary_key=True, autoincrement=True)
    project_id = db.Column(db.BigInteger, nullable=False, index=True)
    user_id = db.Column(db.BigInteger, nullable=False, index=True)
    project_role = db.Column(db.String(100), nullable=True)

    def to_dict(self):
        return {
            "project_member_id": self.project_member_id,
            "project_id": self.project_id,
            "user_id": self.user_id,
            "project_role": self.project_role
        }


class ProjectSkillRequirement(db.Model):
    __tablename__ = "project_skill_requirements"

    requirement_id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), primary_key=True, autoincrement=True)
    project_id = db.Column(db.BigInteger, nullable=False, index=True)
    skill_id = db.Column(db.BigInteger, nullable=False, index=True)
    required_level = db.Column(db.Integer, nullable=False)
    required_people = db.Column(db.Integer, default=1, nullable=False)
    required_smes = db.Column(db.Integer, default=0, nullable=False)
    required_by_date = db.Column(db.Date, nullable=True)
    priority = db.Column(db.String(20), default="MEDIUM", nullable=False)

    def to_dict(self):
        return {
            "requirement_id": self.requirement_id,
            "project_id": self.project_id,
            "skill_id": self.skill_id,
            "required_level": self.required_level,
            "required_people": self.required_people,
            "required_smes": self.required_smes,
            "required_by_date": self.required_by_date.isoformat() if self.required_by_date else None,
            "priority": self.priority
        }


class SMEProfile(db.Model):
    __tablename__ = "sme_profiles"

    sme_id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), primary_key=True, autoincrement=True)
    user_id = db.Column(db.BigInteger, unique=True, nullable=False, index=True)
    is_available = db.Column(db.Boolean, default=True, nullable=False)
    available_hours_per_week = db.Column(db.Numeric(5, 2), default=5.0, nullable=False)
    weekly_capacity_hours = db.Column(db.Numeric(5, 2), default=5.0, nullable=False)
    allocated_hours = db.Column(db.Numeric(5, 2), default=0.0, nullable=False)
    faculty_tier = db.Column(db.String(50), default="Faculty Member", nullable=False)
    faculty_status = db.Column(db.String(30), default="ACTIVE_FACULTY", nullable=False)
    is_faculty = db.Column(db.Boolean, default=True, nullable=False)
    bio = db.Column(db.Text, nullable=True)
    impact_score = db.Column(db.Numeric(5, 2), default=0.0, nullable=False)
    average_rating = db.Column(db.Numeric(3, 2), default=0.0, nullable=False)

    def to_dict(self):
        return {
            "sme_id": self.sme_id,
            "user_id": self.user_id,
            "is_available": self.is_available,
            "available_hours_per_week": float(self.available_hours_per_week or 0),
            "weekly_capacity_hours": float(self.weekly_capacity_hours or self.available_hours_per_week or 0),
            "allocated_hours": float(self.allocated_hours or 0),
            "faculty_tier": self.faculty_tier or "Faculty Member",
            "faculty_status": self.faculty_status or "ACTIVE_FACULTY",
            "is_faculty": self.is_faculty,
            "bio": self.bio,
            "impact_score": float(self.impact_score or 0),
            "average_rating": float(self.average_rating or 0)
        }


class TrainingRequest(db.Model):
    __tablename__ = "training_requests"

    request_id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), primary_key=True, autoincrement=True)
    requested_by = db.Column(db.BigInteger, nullable=False, index=True)
    skill_id = db.Column(db.BigInteger, nullable=False, index=True)
    current_level = db.Column(db.Integer, nullable=True)
    target_level = db.Column(db.Integer, nullable=True)
    description = db.Column(db.Text, nullable=True)
    priority = db.Column(db.String(20), default="MEDIUM", nullable=False)
    status = db.Column(db.String(30), default="PENDING", nullable=False)
    assigned_sme_id = db.Column(db.BigInteger, nullable=True, index=True)
    preferred_date = db.Column(db.Date, nullable=True)
    preferred_duration_minutes = db.Column(db.Integer, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def to_dict(self):
        return {
            "request_id": self.request_id,
            "requested_by": self.requested_by,
            "skill_id": self.skill_id,
            "current_level": self.current_level,
            "target_level": self.target_level,
            "description": self.description,
            "priority": self.priority,
            "status": self.status,
            "assigned_sme_id": self.assigned_sme_id,
            "preferred_date": self.preferred_date.isoformat() if self.preferred_date else None,
            "preferred_duration_minutes": self.preferred_duration_minutes,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }


class TrainingSession(db.Model):
    __tablename__ = "training_sessions"

    session_id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), primary_key=True, autoincrement=True)
    training_request_id = db.Column(db.BigInteger, nullable=False, index=True)
    sme_id = db.Column(db.BigInteger, nullable=False, index=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    scheduled_start = db.Column(db.DateTime, nullable=False)
    scheduled_end = db.Column(db.DateTime, nullable=False)
    meeting_url = db.Column(db.String(500), nullable=True)
    location = db.Column(db.String(200), nullable=True)
    status = db.Column(db.String(30), default="SCHEDULED", nullable=False)

    def to_dict(self):
        return {
            "session_id": self.session_id,
            "training_request_id": self.training_request_id,
            "sme_id": self.sme_id,
            "title": self.title,
            "description": self.description,
            "scheduled_start": self.scheduled_start.isoformat() if self.scheduled_start else None,
            "scheduled_end": self.scheduled_end.isoformat() if self.scheduled_end else None,
            "meeting_url": self.meeting_url,
            "location": self.location,
            "status": self.status
        }


class TrainingModule(db.Model):
    __tablename__ = "training_modules"

    module_id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), primary_key=True, autoincrement=True)
    session_id = db.Column(db.BigInteger, nullable=False, index=True)
    module_order = db.Column(db.Integer, nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    scheduled_start = db.Column(db.DateTime, nullable=False)
    scheduled_end = db.Column(db.DateTime, nullable=False)
    meeting_url = db.Column(db.String(500), nullable=True)
    location = db.Column(db.String(200), nullable=True)
    status = db.Column(db.String(30), default="SCHEDULED", nullable=False)
    is_published = db.Column(db.Boolean, default=True, nullable=False)

    def to_dict(self):
        return {
            "module_id": self.module_id,
            "session_id": self.session_id,
            "module_order": self.module_order,
            "title": self.title,
            "description": self.description,
            "scheduled_start": self.scheduled_start.isoformat() if self.scheduled_start else None,
            "scheduled_end": self.scheduled_end.isoformat() if self.scheduled_end else None,
            "meeting_url": self.meeting_url,
            "location": self.location,
            "status": self.status,
            "is_published": self.is_published
        }


class SessionParticipant(db.Model):
    __tablename__ = "session_participants"

    participant_id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), primary_key=True, autoincrement=True)
    session_id = db.Column(db.BigInteger, nullable=False, index=True)
    employee_id = db.Column(db.BigInteger, nullable=False, index=True)
    attendance_status = db.Column(db.String(30), default="REGISTERED", nullable=False)
    pre_level = db.Column(db.Integer, nullable=True)
    post_level = db.Column(db.Integer, nullable=True)
    feedback_rating = db.Column(db.Integer, nullable=True)
    feedback_comment = db.Column(db.String(500), nullable=True)

    def to_dict(self):
        return {
            "participant_id": self.participant_id,
            "session_id": self.session_id,
            "employee_id": self.employee_id,
            "attendance_status": self.attendance_status,
            "pre_level": self.pre_level,
            "post_level": self.post_level,
            "feedback_rating": self.feedback_rating,
            "feedback_comment": self.feedback_comment
        }


class TrainingFeedback(db.Model):
    __tablename__ = "training_feedback"

    feedback_id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), primary_key=True, autoincrement=True)
    session_id = db.Column(db.BigInteger, nullable=False, index=True)
    employee_id = db.Column(db.BigInteger, nullable=False, index=True)
    sme_id = db.Column(db.BigInteger, nullable=False, index=True)
    rating = db.Column(db.Integer, nullable=False)
    comments = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def to_dict(self):
        return {
            "feedback_id": self.feedback_id,
            "session_id": self.session_id,
            "employee_id": self.employee_id,
            "sme_id": self.sme_id,
            "rating": self.rating,
            "comments": self.comments,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }


class Course(db.Model):
    __tablename__ = "courses"

    course_id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), primary_key=True, autoincrement=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    provider = db.Column(db.String(150), nullable=True)
    course_url = db.Column(db.String(500), nullable=True)
    difficulty = db.Column(db.String(30), nullable=True)
    duration_hours = db.Column(db.Numeric(6, 2), nullable=True)
    course_type = db.Column(db.String(30), nullable=True)
    is_internal = db.Column(db.Boolean, default=False, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)

    def to_dict(self):
        return {
            "course_id": self.course_id,
            "title": self.title,
            "description": self.description,
            "provider": self.provider,
            "course_url": self.course_url,
            "difficulty": self.difficulty,
            "duration_hours": float(self.duration_hours) if self.duration_hours is not None else None,
            "course_type": self.course_type,
            "is_internal": self.is_internal,
            "is_active": self.is_active
        }


class CourseSkill(db.Model):
    __tablename__ = "course_skills"

    course_skill_id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), primary_key=True, autoincrement=True)
    course_id = db.Column(db.BigInteger, nullable=False, index=True)
    skill_id = db.Column(db.BigInteger, nullable=False, index=True)
    level_from = db.Column(db.Integer, nullable=True)
    level_to = db.Column(db.Integer, nullable=True)

    def to_dict(self):
        return {
            "course_skill_id": self.course_skill_id,
            "course_id": self.course_id,
            "skill_id": self.skill_id,
            "level_from": self.level_from,
            "level_to": self.level_to
        }


class Roadmap(db.Model):
    __tablename__ = "roadmaps"

    roadmap_id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), primary_key=True, autoincrement=True)
    user_id = db.Column(db.BigInteger, nullable=False, index=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    start_date = db.Column(db.Date, nullable=True)
    target_date = db.Column(db.Date, nullable=True)
    status = db.Column(db.String(30), default="NOT_STARTED", nullable=False)

    def to_dict(self):
        return {
            "roadmap_id": self.roadmap_id,
            "user_id": self.user_id,
            "title": self.title,
            "description": self.description,
            "start_date": self.start_date.isoformat() if self.start_date else None,
            "target_date": self.target_date.isoformat() if self.target_date else None,
            "status": self.status
        }


class RoadmapItem(db.Model):
    __tablename__ = "roadmap_items"

    roadmap_item_id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), primary_key=True, autoincrement=True)
    roadmap_id = db.Column(db.BigInteger, nullable=False, index=True)
    course_id = db.Column(db.BigInteger, nullable=True, index=True)
    skill_id = db.Column(db.BigInteger, nullable=True, index=True)
    sequence_number = db.Column(db.Integer, nullable=False)
    planned_start = db.Column(db.Date, nullable=True)
    planned_end = db.Column(db.Date, nullable=True)
    status = db.Column(db.String(30), default="NOT_STARTED", nullable=False)
    priority = db.Column(db.String(20), default="MEDIUM", nullable=False)
    target_level = db.Column(db.Integer, nullable=True)

    def to_dict(self):
        return {
            "roadmap_item_id": self.roadmap_item_id,
            "roadmap_id": self.roadmap_id,
            "course_id": self.course_id,
            "skill_id": self.skill_id,
            "sequence_number": self.sequence_number,
            "planned_start": self.planned_start.isoformat() if self.planned_start else None,
            "planned_end": self.planned_end.isoformat() if self.planned_end else None,
            "status": self.status,
            "priority": self.priority,
            "target_level": self.target_level
        }


class Goal(db.Model):
    __tablename__ = "goals"

    goal_id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), primary_key=True, autoincrement=True)
    user_id = db.Column(db.BigInteger, nullable=False, index=True)
    created_by = db.Column(db.BigInteger, nullable=False, index=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    start_date = db.Column(db.Date, nullable=True)
    target_date = db.Column(db.Date, nullable=True)
    status = db.Column(db.String(30), default="NOT_STARTED", nullable=False)
    progress_percentage = db.Column(db.Numeric(5, 2), default=0.0, nullable=False)

    def to_dict(self):
        return {
            "goal_id": self.goal_id,
            "user_id": self.user_id,
            "created_by": self.created_by,
            "title": self.title,
            "description": self.description,
            "start_date": self.start_date.isoformat() if self.start_date else None,
            "target_date": self.target_date.isoformat() if self.target_date else None,
            "status": self.status,
            "progress_percentage": float(self.progress_percentage or 0)
        }


class Milestone(db.Model):
    __tablename__ = "milestones"

    milestone_id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), primary_key=True, autoincrement=True)
    goal_id = db.Column(db.BigInteger, nullable=False, index=True)
    title = db.Column(db.String(200), nullable=False)
    due_date = db.Column(db.Date, nullable=True)
    status = db.Column(db.String(30), default="NOT_STARTED", nullable=False)
    progress_percentage = db.Column(db.Numeric(5, 2), default=0.0, nullable=False)

    def to_dict(self):
        return {
            "milestone_id": self.milestone_id,
            "goal_id": self.goal_id,
            "title": self.title,
            "due_date": self.due_date.isoformat() if self.due_date else None,
            "status": self.status,
            "progress_percentage": float(self.progress_percentage or 0)
        }


class Certification(db.Model):
    __tablename__ = "certifications"

    certification_id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), primary_key=True, autoincrement=True)
    user_id = db.Column(db.BigInteger, nullable=False, index=True)
    name = db.Column(db.String(200), nullable=False)
    issuer = db.Column(db.String(150), nullable=True)
    issue_date = db.Column(db.Date, nullable=True)
    expiry_date = db.Column(db.Date, nullable=True)
    certificate_url = db.Column(db.String(500), nullable=True)
    verification_url = db.Column(db.String(500), nullable=True)
    status = db.Column(db.String(30), default="ACTIVE", nullable=False)

    def to_dict(self):
        return {
            "certification_id": self.certification_id,
            "user_id": self.user_id,
            "name": self.name,
            "issuer": self.issuer,
            "issue_date": self.issue_date.isoformat() if self.issue_date else None,
            "expiry_date": self.expiry_date.isoformat() if self.expiry_date else None,
            "certificate_url": self.certificate_url,
            "verification_url": self.verification_url,
            "status": self.status
        }


class Notification(db.Model):
    __tablename__ = "notifications"

    notification_id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), primary_key=True, autoincrement=True)
    user_id = db.Column(db.BigInteger, nullable=False, index=True)
    type = db.Column(db.String(50), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    reference_type = db.Column(db.String(50), nullable=True)
    reference_id = db.Column(db.BigInteger, nullable=True)
    is_read = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def to_dict(self):
        return {
            "notification_id": self.notification_id,
            "user_id": self.user_id,
            "type": self.type,
            "title": self.title,
            "message": self.message,
            "reference_type": self.reference_type,
            "reference_id": self.reference_id,
            "is_read": self.is_read,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }


class BuddyRequest(db.Model):
    __tablename__ = "buddy_requests"

    buddy_request_id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), primary_key=True, autoincrement=True)
    requester_id = db.Column(db.BigInteger, nullable=False, index=True)
    sme_id = db.Column(db.BigInteger, nullable=False, index=True)
    skill_id = db.Column(db.BigInteger, nullable=False, index=True)
    status = db.Column(db.String(30), default="PENDING", nullable=False)  # PENDING, ACCEPTED, DECLINED, COMPLETED
    match_score = db.Column(db.Numeric(5, 2), default=0.0, nullable=False)
    location_matched = db.Column(db.Boolean, default=False, nullable=False)
    dept_matched = db.Column(db.Boolean, default=False, nullable=False)
    notes = db.Column(db.Text, nullable=True)
    response_notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    def to_dict(self):
        return {
            "buddy_request_id": self.buddy_request_id,
            "requester_id": self.requester_id,
            "sme_id": self.sme_id,
            "skill_id": self.skill_id,
            "status": self.status,
            "match_score": float(self.match_score or 0),
            "location_matched": self.location_matched,
            "dept_matched": self.dept_matched,
            "notes": self.notes,
            "response_notes": self.response_notes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }


class QuestionBank(db.Model):
    __tablename__ = "question_bank"

    question_id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), primary_key=True, autoincrement=True)
    skill_id = db.Column(db.BigInteger, nullable=False, index=True)
    difficulty_level = db.Column(db.Integer, default=1, nullable=False)  # 1 to 5
    question_text = db.Column(db.Text, nullable=False)
    options = db.Column(db.Text, nullable=False)  # JSON-encoded array of options e.g. ["A", "B", "C", "D"]
    correct_option_index = db.Column(db.Integer, nullable=False)  # 0 to 3
    explanation = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def to_dict(self, include_answer=False):
        import json
        try:
            opts = json.loads(self.options) if isinstance(self.options, str) else self.options
        except Exception:
            opts = [self.options]

        data = {
            "question_id": self.question_id,
            "skill_id": self.skill_id,
            "difficulty_level": self.difficulty_level,
            "question_text": self.question_text,
            "options": opts,
            "explanation": self.explanation if include_answer else None,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
        if include_answer:
            data["correct_option_index"] = self.correct_option_index
        return data


class QuizSession(db.Model):
    __tablename__ = "quiz_sessions"

    quiz_id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), primary_key=True, autoincrement=True)
    user_id = db.Column(db.BigInteger, nullable=False, index=True)
    skill_id = db.Column(db.BigInteger, nullable=False, index=True)
    difficulty_level = db.Column(db.Integer, default=1, nullable=False)
    total_questions = db.Column(db.Integer, default=5, nullable=False)
    correct_answers = db.Column(db.Integer, default=0, nullable=False)
    score_percentage = db.Column(db.Numeric(5, 2), default=0.0, nullable=False)
    evaluated_level = db.Column(db.Integer, nullable=True)
    time_taken_seconds = db.Column(db.Integer, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def to_dict(self):
        return {
            "quiz_id": self.quiz_id,
            "user_id": self.user_id,
            "skill_id": self.skill_id,
            "difficulty_level": self.difficulty_level,
            "total_questions": self.total_questions,
            "correct_answers": self.correct_answers,
            "score_percentage": float(self.score_percentage or 0),
            "evaluated_level": self.evaluated_level,
            "time_taken_seconds": self.time_taken_seconds,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }