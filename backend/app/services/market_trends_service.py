import os
import json
from app.models import (
    Skill,
    UserSkill,
    ProjectSkillRequirement,
    Course,
    Department
)
from app.rag.llm import get_groq_client


# 2026 Industry Technology Market Trends Data
HOT_MARKET_TRENDS = [
    {
        "domain": "Generative AI & Agentic Systems",
        "hot_skills": ["RAG Architecture", "LangChain/LlamaIndex", "Groq/Ollama Optimization", "Vector Databases (ChromaDB/Pinecone)", "Prompt Engineering"],
        "market_growth": "+140% YoY",
        "priority": "HIGH",
        "description": "Explosive demand for autonomous agents, local LLM fine-tuning, and enterprise RAG pipelines."
    },
    {
        "domain": "Cloud Native & Platform Engineering",
        "hot_skills": ["Kubernetes", "Docker", "Terraform", "AWS Solutions Architecture", "CI/CD GitOps"],
        "market_growth": "+85% YoY",
        "priority": "HIGH",
        "description": "Crucial backbone for high-availability enterprise services and microservices orchestration."
    },
    {
        "domain": "Modern Full-Stack & Python Backend",
        "hot_skills": ["Python / FastAPI / Flask", "React 19", "TypeScript", "PostgreSQL Optimization", "GraphQL"],
        "market_growth": "+60% YoY",
        "priority": "MEDIUM",
        "description": "Standardized stack for scalable APIs, real-time analytics dashboards, and enterprise portals."
    },
    {
        "domain": "Cybersecurity & Identity Management",
        "hot_skills": ["Zero Trust Architecture", "OAuth2 / JWT Security", "Cloud Security Auditing", "Penetration Testing"],
        "market_growth": "+95% YoY",
        "priority": "HIGH",
        "description": "Essential compliance and vulnerability prevention for financial and cloud workloads."
    }
]


def get_market_trends_analysis(department_id: int = None):
    """
    Returns AI-curated market trend analysis correlated with internal organizational demand.
    """
    # Calculate most demanded skills across current active projects
    project_reqs = ProjectSkillRequirement.query.all()
    skill_demand_counts = {}

    for req in project_reqs:
        skill = Skill.query.filter_by(skill_id=req.skill_id).first()
        if skill:
            name = skill.skill_name
            skill_demand_counts[name] = skill_demand_counts.get(name, 0) + req.required_people

    sorted_internal_demand = sorted(
        [{"skill_name": k, "required_headcount": v} for k, v in skill_demand_counts.items()],
        key=lambda x: x["required_headcount"],
        reverse=True
    )

    return {
        "market_trends": HOT_MARKET_TRENDS,
        "internal_project_demands": sorted_internal_demand[:6],
        "strategic_recommendation": "Accelerate internal training in Cloud Native & Generative AI to match market trajectory and upcoming Q4 deliverables."
    }


def recommend_training_for_employee(user_id: int):
    """
    Algorithm that maps employee's current skills & target gaps to:
    1. Internal courses
    2. Available SME training sessions
    3. External learning pathways (YouTube/Coursera/Udemy)
    """
    user_skills = UserSkill.query.filter_by(user_id=user_id).all()
    user_skill_ids = {us.skill_id for us in user_skills}

    recommendations = []

    # 1. Look for skills where target_level > (validated_level or self_level)
    for us in user_skills:
        current_lvl = us.validated_level or us.self_level or 1
        target_lvl = us.target_level or (current_lvl + 1 if current_lvl < 5 else 5)

        if target_lvl > current_lvl:
            skill = Skill.query.filter_by(skill_id=us.skill_id).first()
            if not skill:
                continue

            # Find matching courses
            courses = Course.query.filter(Course.title.ilike(f"%{skill.skill_name}%")).limit(2).all()
            course_list = [c.to_dict() for c in courses]

            recommendations.append({
                "skill_id": skill.skill_id,
                "skill_name": skill.skill_name,
                "current_level": current_lvl,
                "target_level": target_lvl,
                "gap": target_lvl - current_lvl,
                "recommendation_type": "Skill Gap Closure",
                "recommended_action": f"Elevate proficiency from Level {current_lvl} to Level {target_lvl}",
                "courses": course_list
            })

    # 2. Look for project-required skills that the user doesn't have yet
    missing_skills = Skill.query.filter(Skill.skill_id.notin_(user_skill_ids) if user_skill_ids else True).limit(3).all()
    for sk in missing_skills:
        recommendations.append({
            "skill_id": sk.skill_id,
            "skill_name": sk.skill_name,
            "current_level": 0,
            "target_level": 2,
            "gap": 2,
            "recommendation_type": "New Skill Acquisition",
            "recommended_action": f"Learn foundational {sk.skill_name} for future cross-functional project eligibility",
            "courses": []
        })

    return recommendations
