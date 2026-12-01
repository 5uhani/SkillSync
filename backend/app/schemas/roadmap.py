from pydantic import BaseModel, Field
from typing import Optional
from datetime import date


class RoadmapCreateRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    start_date: Optional[date] = None
    target_date: Optional[date] = None


class RoadmapItemCreateRequest(BaseModel):
    roadmap_id: int = Field(..., ge=1)
    skill_id: Optional[int] = Field(None, ge=1)
    course_id: Optional[int] = Field(None, ge=1)
    sequence_number: int = Field(..., ge=1)
    planned_start: Optional[date] = None
    planned_end: Optional[date] = None
    priority: Optional[str] = Field("MEDIUM", max_length=20)
    target_level: Optional[int] = Field(None, ge=1, le=10)