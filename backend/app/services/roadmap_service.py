from app.extensions import db
from app.models import Roadmap, RoadmapItem


def create_roadmap(user_id: int, data):
    roadmap = Roadmap(
        user_id=user_id,
        title=data.title,
        description=data.description,
        start_date=data.start_date,
        target_date=data.target_date,
        status="NOT_STARTED"
    )
    db.session.add(roadmap)
    db.session.commit()
    return roadmap


def add_roadmap_item(data):
    item = RoadmapItem(
        roadmap_id=data.roadmap_id,
        skill_id=data.skill_id,
        course_id=data.course_id,
        sequence_number=data.sequence_number,
        planned_start=data.planned_start,
        planned_end=data.planned_end,
        priority=data.priority,
        target_level=data.target_level,
        status="NOT_STARTED"
    )
    db.session.add(item)
    db.session.commit()
    return item