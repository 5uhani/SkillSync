from app.extensions import db
from app.models import (
    User,
    UserSkill,
    Skill,
    Department,
    Project,
    ProjectMember,
    ProjectSkillRequirement,
    TrainingSession,
    TrainingRequest,
    SessionParticipant
)
from .retriever import build_semantic_context
from .llm import generate_answer


def build_mysql_live_context(user_id: int | None) -> str:
    """
    Retrieves live structured relational data from MySQL for the authenticated user:
    - Profile info
    - Validated & current skills
    - Projects assigned and required skills
    - Calculated skill gaps
    - Upcoming / pending training
    """
    if not user_id:
        return "No authenticated user context provided."

    user = User.query.filter_by(user_id=user_id).first()
    if not user:
        return "User not found in live database."

    dept = Department.query.filter_by(department_id=user.department_id).first() if user.department_id else None
    dept_name = dept.department_name if dept else "Unassigned"

    # User skills
    user_skills = UserSkill.query.filter_by(user_id=user_id).all()
    skills_lines = []
    user_skill_levels = {}
    for us in user_skills:
        skill_obj = Skill.query.filter_by(skill_id=us.skill_id).first()
        s_name = skill_obj.skill_name if skill_obj else f"Skill #{us.skill_id}"
        v_lvl = us.validated_level or "Not Validated"
        s_lvl = us.self_level or 0
        user_skill_levels[us.skill_id] = us.validated_level or us.self_level or 0
        skills_lines.append(f"- {s_name}: Validated Level: {v_lvl}, Self-Assessed Level: {s_lvl}, Status: {us.validation_status}")

    # Projects and project skill requirements
    project_memberships = ProjectMember.query.filter_by(user_id=user_id).all()
    project_lines = []
    gaps_lines = []

    for pm in project_memberships:
        proj = Project.query.filter_by(project_id=pm.project_id).first()
        if not proj:
            continue
        project_lines.append(f"- Project '{proj.project_name}' (Status: {proj.status}, Role: {pm.project_role or 'Member'})")
        
        reqs = ProjectSkillRequirement.query.filter_by(project_id=proj.project_id).all()
        for req in reqs:
            sk = Skill.query.filter_by(skill_id=req.skill_id).first()
            sk_name = sk.skill_name if sk else f"Skill #{req.skill_id}"
            user_lvl = user_skill_levels.get(req.skill_id, 0)
            if user_lvl < req.required_level:
                gap = req.required_level - user_lvl
                gaps_lines.append(f"- Project '{proj.project_name}' requires '{sk_name}' at Level {req.required_level} (Current: Level {user_lvl}, Gap: -{gap} levels, Priority: {req.priority})")

    # Upcoming training
    participants = SessionParticipant.query.filter_by(employee_id=user_id).all()
    session_lines = []
    for p in participants:
        sess = TrainingSession.query.filter_by(session_id=p.session_id).first()
        if sess and sess.status in ["SCHEDULED", "IN_PROGRESS"]:
            session_lines.append(f"- Session '{sess.title}' scheduled at {sess.scheduled_start.strftime('%Y-%m-%d %H:%M')}")

    context_blocks = [
        f"AUTHENTICATED EMPLOYEE PROFILE:\n- Name: {user.full_name} (Code: {user.employee_code})\n- Department: {dept_name}\n- Experience Level: {user.experience_level or 'Not specified'}",
        "CURRENT EMPLOYEE SKILLS:\n" + ("\n".join(skills_lines) if skills_lines else "- No skills recorded yet."),
        "ASSIGNED PROJECTS:\n" + ("\n".join(project_lines) if project_lines else "- No active projects assigned."),
        "IDENTIFIED SKILL GAPS FOR PROJECTS:\n" + ("\n".join(gaps_lines) if gaps_lines else "- No current project skill gaps identified."),
        "ENROLLED UPCOMING TRAINING:\n" + ("\n".join(session_lines) if session_lines else "- No upcoming training sessions.")
    ]

    return "\n\n".join(context_blocks)


def ask_skillsync(
    question: str,
    user_id: int | None = None,
    n_results: int = 5,
    conversation: list = None
):
    """
    Hybrid RAG query pipeline (optional):
    1. Fetches MySQL live structured data for the authenticated employee
    2. Fetches ChromaDB semantic vectors for the query (if available)
    3. Merges them into a comprehensive context prompt
    4. Prompts Groq LLM and returns the structured response
    """
    # 1. Fetch live relational data
    try:
        mysql_context = build_mysql_live_context(user_id)
    except Exception as e:
        mysql_context = f"Live relational context unavailable: {str(e)}"

    # 2. Fetch semantic knowledge base docs (optional)
    try:
        semantic_context, sources = build_semantic_context(question, n_results=n_results)
    except Exception:
        semantic_context = "ChromaDB semantic search unavailable or not configured."
        sources = []

    # 3. Combine contexts
    combined_context = f"""=== [1] LIVE MYSQL DATABASE CONTEXT ===
{mysql_context}

=== [2] CHROMADB KNOWLEDGE BASE & COURSES ===
{semantic_context}"""

    # 4. Generate response via Groq (optional)
    try:
        answer = generate_answer(
            question=question,
            context=combined_context,
            conversation=conversation
        )
    except Exception as e:
        answer = (
            f"AI Assistant is currently offline: {str(e)}. "
            "Please use the standard SkillSync dashboard to view your profile, skills, and training."
        )

    return {
        "question": question,
        "answer": answer,
        "sources": sources
    }