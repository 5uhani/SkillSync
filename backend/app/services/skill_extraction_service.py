import re
from app.extensions import db
from app.models import Skill, UserSkill


def normalize_string(s: str) -> str:
    """Normalize string by lowercasing, stripping, and reducing punctuation."""
    return re.sub(r'[^a-zA-Z0-9+#.]', '', s).lower()


def extract_matched_skills(resume_text: str) -> list[Skill]:
    """
    Extracts skills mentioned in the resume text by matching against
    the active SKILLS in the database.
    """
    if not resume_text:
        return []

    active_skills = Skill.query.filter_by(is_active=True).all()
    matched_skills = []

    # Pre-tokenize resume text into words and lowercased full text
    normalized_resume = resume_text.lower()

    for skill in active_skills:
        skill_name = skill.skill_name.strip()
        # Use regex boundary matching where appropriate
        pattern = r'(?:\b|(?<=[^a-zA-Z0-9]))' + re.escape(skill_name.lower()) + r'(?:\b|(?=[^a-zA-Z0-9]))'
        if re.search(pattern, normalized_resume, re.IGNORECASE):
            matched_skills.append(skill)

    return matched_skills


def assign_extracted_skills_to_user(user_id: int, resume_text: str) -> list[UserSkill]:
    """
    Matches skills from resume_text against SKILLS table and creates USER_SKILLS
    records marked with validation_status = 'PENDING'.
    """
    matched_skills = extract_matched_skills(resume_text)
    user_skills_created = []

    for skill in matched_skills:
        # Check if user already has this skill record
        existing = UserSkill.query.filter_by(user_id=user_id, skill_id=skill.skill_id).first()
        if not existing:
            user_skill = UserSkill(
                user_id=user_id,
                skill_id=skill.skill_id,
                self_level=3,  # Default moderate self level on resume extraction
                validated_level=None,
                target_level=None,
                validation_status="PENDING",
                is_sme=False,
                years_experience=1.0
            )
            db.session.add(user_skill)
            user_skills_created.append(user_skill)

    return user_skills_created
