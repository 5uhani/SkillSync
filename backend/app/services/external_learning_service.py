import urllib.parse
from app.models import Course, Skill


# Curated high-yield learning resource registry across YouTube, Coursera, Udemy
CURATED_EXTERNAL_RESOURCES = [
    # Python
    {
        "skill": "Python",
        "title": "Python for Beginners - Full Course [2026 Edition]",
        "provider": "YouTube",
        "channel_instructor": "freeCodeCamp.org / Mosh Hamedani",
        "url": "https://www.youtube.com/watch?v=_uQrJ0TkZlc",
        "thumbnail_url": "https://images.unsplash.com/photo-1526379095098-d400fd0bf935?w=600&auto=format&fit=crop&q=80",
        "duration": "6 hours 15 mins",
        "rating": 4.9,
        "review_count": "1.2M views",
        "level": "Beginner",
        "is_free": True,
        "type": "Video Series"
    },
    {
        "skill": "Python",
        "title": "Python for Everybody Specialization",
        "provider": "Coursera",
        "channel_instructor": "University of Michigan (Dr. Charles Severance)",
        "url": "https://www.coursera.org/specializations/python",
        "thumbnail_url": "https://images.unsplash.com/photo-1515879218367-8466d910aaa4?w=600&auto=format&fit=crop&q=80",
        "duration": "3 months (4 hrs/wk)",
        "rating": 4.8,
        "review_count": "320K reviews",
        "level": "Beginner to Intermediate",
        "is_free": False,
        "type": "Guided Specialization"
    },
    {
        "skill": "Python",
        "title": "2026 Complete Python Bootcamp: From Zero to Hero",
        "provider": "Udemy",
        "channel_instructor": "Jose Portilla (Pierian Data)",
        "url": "https://www.udemy.com/course/complete-python-bootcamp/",
        "thumbnail_url": "https://images.unsplash.com/photo-1555066931-4365d14bab8c?w=600&auto=format&fit=crop&q=80",
        "duration": "22 hours on-demand",
        "rating": 4.7,
        "review_count": "490K ratings",
        "level": "All Levels",
        "is_free": False,
        "type": "Certification Course"
    },

    # Docker & Kubernetes
    {
        "skill": "Docker",
        "title": "Docker Tutorial for Beginners [Hands-on Full Course]",
        "provider": "YouTube",
        "channel_instructor": "TechWorld with Nana",
        "url": "https://www.youtube.com/watch?v=3c-iBn73dDE",
        "thumbnail_url": "https://images.unsplash.com/photo-1607799279861-4dd421887fb3?w=600&auto=format&fit=crop&q=80",
        "duration": "3 hours 10 mins",
        "rating": 4.9,
        "review_count": "3.5M views",
        "level": "Beginner",
        "is_free": True,
        "type": "Video Tutorial"
    },
    {
        "skill": "Kubernetes",
        "title": "Kubernetes Mastery: Hands-On Deployments & Clusters",
        "provider": "Udemy",
        "channel_instructor": "Bret Fisher (Docker Captain)",
        "url": "https://www.udemy.com/course/kubernetes-mastery/",
        "thumbnail_url": "https://images.unsplash.com/photo-1667372393119-3d4c48d07fc9?w=600&auto=format&fit=crop&q=80",
        "duration": "14.5 hours",
        "rating": 4.8,
        "review_count": "65K reviews",
        "level": "Intermediate to Advanced",
        "is_free": False,
        "type": "Certification Course"
    },

    # Machine Learning & AI
    {
        "skill": "Machine Learning",
        "title": "Machine Learning Specialization",
        "provider": "Coursera",
        "channel_instructor": "DeepLearning.AI & Stanford (Andrew Ng)",
        "url": "https://www.coursera.org/specializations/machine-learning-introduction",
        "thumbnail_url": "https://images.unsplash.com/photo-1620712943543-bcc4688e7485?w=600&auto=format&fit=crop&q=80",
        "duration": "2 months (8 hrs/wk)",
        "rating": 4.9,
        "review_count": "180K reviews",
        "level": "Beginner to Intermediate",
        "is_free": False,
        "type": "Stanford Specialization"
    },
    {
        "skill": "Machine Learning",
        "title": "Generative AI and Large Language Models (LLMs) Full Course",
        "provider": "YouTube",
        "channel_instructor": "Andrej Karpathy",
        "url": "https://www.youtube.com/watch?v=zjkBMFhNj_g",
        "thumbnail_url": "https://images.unsplash.com/photo-1677442136019-21780efad99a?w=600&auto=format&fit=crop&q=80",
        "duration": "2 hours 15 mins",
        "rating": 4.9,
        "review_count": "2.1M views",
        "level": "Advanced",
        "is_free": True,
        "type": "Deep Dive Lecture"
    },

    # React & Frontend
    {
        "skill": "React",
        "title": "React 19 & Next.js Full Stack Masterclass",
        "provider": "YouTube",
        "channel_instructor": "Fireship & Traversy Media",
        "url": "https://www.youtube.com/watch?v=w7ejDZ8SWv8",
        "thumbnail_url": "https://images.unsplash.com/photo-1633356122544-f134324a6cee?w=600&auto=format&fit=crop&q=80",
        "duration": "4 hours 45 mins",
        "rating": 4.8,
        "review_count": "890K views",
        "level": "Intermediate",
        "is_free": True,
        "type": "Interactive Video"
    },

    # AWS & Cloud
    {
        "skill": "AWS",
        "title": "AWS Certified Solutions Architect Associate (SAA-C03)",
        "provider": "Udemy",
        "channel_instructor": "Stephane Maarek",
        "url": "https://www.udemy.com/course/aws-certified-solutions-architect-associate-saa-c03/",
        "thumbnail_url": "https://images.unsplash.com/photo-1451187580459-43490279c0fa?w=600&auto=format&fit=crop&q=80",
        "duration": "27 hours on-demand",
        "rating": 4.8,
        "review_count": "240K ratings",
        "level": "Intermediate",
        "is_free": False,
        "type": "Official Certification Prep"
    },

    # SQL & Database
    {
        "skill": "SQL",
        "title": "SQL Database Masterclass: PostgreSQL, MySQL & Query Optimization",
        "provider": "Coursera",
        "channel_instructor": "IBM / Meta Skills Program",
        "url": "https://www.coursera.org/learn/sql-databases",
        "thumbnail_url": "https://images.unsplash.com/photo-1544383835-bda2bc66a55d?w=600&auto=format&fit=crop&q=80",
        "duration": "18 hours",
        "rating": 4.7,
        "review_count": "45K reviews",
        "level": "All Levels",
        "is_free": False,
        "type": "Course"
    }
]


def search_external_learning_resources(skill_query: str = "", provider: str = "all", level: str = "all", limit: int = 15):
    """
    Searches external learning videos and courses across YouTube, Coursera, and Udemy.
    Dynamically constructs targeted search queries for any skill if not found in pre-curated cache.
    """
    skill_cleaned = skill_query.strip()
    provider_cleaned = provider.strip().lower()

    results = []

    # Filter pre-curated catalog first
    for item in CURATED_EXTERNAL_RESOURCES:
        matches_skill = not skill_cleaned or (
            skill_cleaned.lower() in item["skill"].lower() or
            skill_cleaned.lower() in item["title"].lower()
        )
        matches_provider = (provider_cleaned == "all") or (provider_cleaned == item["provider"].lower())
        matches_level = (level == "all") or (level.lower() in item["level"].lower())

        if matches_skill and matches_provider and matches_level:
            results.append(item)

    # If the user searched for a custom skill not in pre-curated list, dynamically synthesize top-rated provider resources
    if skill_cleaned and len(results) < 3:
        search_encoded = urllib.parse.quote_plus(f"{skill_cleaned} tutorial course 2026")
        
        dynamic_resources = [
            {
                "skill": skill_cleaned,
                "title": f"Mastering {skill_cleaned} - Full Practical Course [YouTube]",
                "provider": "YouTube",
                "channel_instructor": f"Top Tech Educators & {skill_cleaned} Community",
                "url": f"https://www.youtube.com/results?search_query={search_encoded}",
                "thumbnail_url": "https://images.unsplash.com/photo-1516321318423-f06f85e504b3?w=600&auto=format&fit=crop&q=80",
                "duration": "3 - 6 hours",
                "rating": 4.8,
                "review_count": "500K+ views",
                "level": "Beginner to Intermediate",
                "is_free": True,
                "type": "Video Playlist"
            },
            {
                "skill": skill_cleaned,
                "title": f"Professional Certificate in {skill_cleaned} [Coursera]",
                "provider": "Coursera",
                "channel_instructor": "Industry Partner University",
                "url": f"https://www.coursera.org/search?query={search_encoded}",
                "thumbnail_url": "https://images.unsplash.com/photo-1501504905252-473c47e087f8?w=600&auto=format&fit=crop&q=80",
                "duration": "1 - 3 months",
                "rating": 4.7,
                "review_count": "50K+ reviews",
                "level": "Intermediate",
                "is_free": False,
                "type": "Specialization"
            },
            {
                "skill": skill_cleaned,
                "title": f"The Complete {skill_cleaned} Bootcamp: Zero to Mastery [Udemy]",
                "provider": "Udemy",
                "channel_instructor": f"Senior {skill_cleaned} Engineers",
                "url": f"https://www.udemy.com/courses/search/?src=ukw&q={search_encoded}",
                "thumbnail_url": "https://images.unsplash.com/photo-1498050108023-c5249f4df085?w=600&auto=format&fit=crop&q=80",
                "duration": "15+ hours",
                "rating": 4.8,
                "review_count": "80K+ ratings",
                "level": "All Levels",
                "is_free": False,
                "type": "Hands-on Course"
            }
        ]

        for dyn in dynamic_resources:
            if (provider_cleaned == "all") or (provider_cleaned == dyn["provider"].lower()):
                results.append(dyn)

    # Also search internal Course database to correlate
    db_courses = []
    if skill_cleaned:
        matched_db = Course.query.filter(Course.title.ilike(f"%{skill_cleaned}%")).limit(5).all()
        for c in matched_db:
            db_courses.append({
                "course_id": c.course_id,
                "title": c.title,
                "provider": c.provider or "Internal LMS",
                "url": c.course_url or "#",
                "difficulty": c.difficulty or "Intermediate",
                "duration_hours": float(c.duration_hours or 0),
                "is_internal": c.is_internal
            })

    return {
        "query": skill_cleaned,
        "provider_filter": provider,
        "total_results": len(results),
        "external_resources": results[:limit],
        "internal_matched_courses": db_courses
    }
