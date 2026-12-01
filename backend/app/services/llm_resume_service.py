import os
import json
import re
from app.extensions import db
from app.models import Skill, UserSkill
from app.services.skill_extraction_service import extract_matched_skills
from app.rag.llm import get_groq_client


def parse_resume_with_llm(resume_text: str):
    """
    Parses resume text using Groq LLM (or fallback) to extract:
    - candidate name
    - years of experience
    - experience level (ENTRY, INTERMEDIATE, ADVANCED, LEAD)
    - extracted skills with estimated proficiency (1-5) and confidence
    - professional summary
    - suggested target roles / skills
    """
    if not resume_text or len(resume_text.strip()) < 10:
        return {
            "candidate_name": None,
            "years_experience": 0,
            "experience_level": "ENTRY",
            "extracted_skills": [],
            "suggested_roles": [],
            "summary": "No readable resume content provided."
        }

    # First get keyword matches from DB active skills
    keyword_matched_skills = extract_matched_skills(resume_text)
    keyword_names = [s.skill_name for s in keyword_matched_skills]

    client = get_groq_client()
    if not client:
        # High quality heuristic fallback if LLM is offline
        return {
            "candidate_name": "Candidate",
            "years_experience": 2.0,
            "experience_level": "INTERMEDIATE" if len(keyword_names) >= 4 else "ENTRY",
            "extracted_skills": [{"skill_name": name, "estimated_level": 3, "confidence": 0.85} for name in keyword_names],
            "suggested_roles": ["Software Engineer", "Full Stack Developer"],
            "summary": f"Identified {len(keyword_names)} technical skills: {', '.join(keyword_names[:8])}."
        }

    prompt = f"""You are an expert HR Tech & Technical Skill Extraction AI for SkillSync.
Analyze the following resume text and extract technical skills, estimated proficiency (1-5 scale), total years of experience, and suggested target roles.

Return ONLY valid JSON matching this exact schema:
{{
  "candidate_name": "Full Name or null",
  "years_experience": 3.5,
  "experience_level": "INTERMEDIATE",
  "extracted_skills": [
    {{
      "skill_name": "Python",
      "estimated_level": 3,
      "confidence": 0.95
    }}
  ],
  "suggested_roles": ["Backend Developer", "Cloud Architect"],
  "summary": "Brief 2-sentence career summary"
}}

RESUME TEXT:
-------------------------
{resume_text[:4000]}
-------------------------
"""

    try:
        candidate_models = [
            os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
            "openai/gpt-oss-120b",
            "openai/gpt-oss-20b",
            "qwen/qwen3.8-27b"
        ]
        parsed = None
        for model_name in candidate_models:
            try:
                response = client.chat.completions.create(
                    model=model_name,
                    messages=[
                        {"role": "system", "content": "You are a specialized JSON resume skill extractor. Return ONLY a valid JSON object."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.1,
                    max_completion_tokens=800,
                    response_format={"type": "json_object"}
                )
                raw_json = response.choices[0].message.content
                parsed = json.loads(raw_json)
                if parsed:
                    break
            except Exception:
                continue

        if not parsed:
            raise ValueError("All models failed JSON parsing")

        # Merge with database skills
        db_skills = Skill.query.filter_by(is_active=True).all()
        db_skill_names_lower = {s.skill_name.lower(): s for s in db_skills}

        normalized_extracted = []
        seen = set()

        for item in parsed.get("extracted_skills", []):
            s_name = item.get("skill_name", "").strip()
            if not s_name or s_name.lower() in seen:
                continue
            seen.add(s_name.lower())

            # Find matching DB skill if exists
            matched_db = db_skill_names_lower.get(s_name.lower())
            normalized_extracted.append({
                "skill_name": matched_db.skill_name if matched_db else s_name,
                "skill_id": matched_db.skill_id if matched_db else None,
                "estimated_level": max(1, min(5, item.get("estimated_level", 3))),
                "confidence": round(float(item.get("confidence", 0.9)), 2)
            })

        # Ensure keyword matches are included
        for kw in keyword_matched_skills:
            if kw.skill_name.lower() not in seen:
                seen.add(kw.skill_name.lower())
                normalized_extracted.append({
                    "skill_name": kw.skill_name,
                    "skill_id": kw.skill_id,
                    "estimated_level": 3,
                    "confidence": 0.85
                })

        parsed["extracted_skills"] = normalized_extracted
        return parsed

    except Exception as e:
        # Return graceful keyword fallback on any API error
        return {
            "candidate_name": "Candidate",
            "years_experience": 2.0,
            "experience_level": "INTERMEDIATE" if len(keyword_names) >= 4 else "ENTRY",
            "extracted_skills": [{"skill_name": name, "estimated_level": 3, "confidence": 0.85} for name in keyword_names],
            "suggested_roles": ["Software Engineer"],
            "summary": f"Extracted skills from resume: {', '.join(keyword_names[:8])}."
        }


def assign_llm_parsed_skills_to_user(user_id: int, resume_text: str):
    """
    Parses resume via LLM and populates user_skills with validation_status='PENDING'.
    """
    parsed = parse_resume_with_llm(resume_text)
    user_skills_created = []

    for item in parsed.get("extracted_skills", []):
        skill_id = item.get("skill_id")
        if not skill_id:
            # Look up or create skill if necessary
            db_skill = Skill.query.filter(Skill.skill_name.ilike(item["skill_name"])).first()
            if db_skill:
                skill_id = db_skill.skill_id

        if skill_id:
            existing = UserSkill.query.filter_by(user_id=user_id, skill_id=skill_id).first()
            if not existing:
                user_skill = UserSkill(
                    user_id=user_id,
                    skill_id=skill_id,
                    self_level=item.get("estimated_level", 3),
                    validation_status="PENDING",
                    years_experience=float(parsed.get("years_experience", 1.0))
                )
                db.session.add(user_skill)
                user_skills_created.append(user_skill)

    db.session.commit()
    return parsed, user_skills_created
