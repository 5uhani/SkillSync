from pydantic import BaseModel, Field, model_validator
from typing import Optional
from datetime import datetime, date
from decimal import Decimal


class TrainingRequestCreate(BaseModel):
    skill_id: int = Field(..., ge=1)
    current_level: Optional[int] = Field(None, ge=1, le=10)
    target_level: Optional[int] = Field(None, ge=1, le=10)
    description: Optional[str] = None
    priority: Optional[str] = Field("MEDIUM", pattern="^(LOW|MEDIUM|HIGH|CRITICAL)$")
    preferred_date: Optional[date] = None
    preferred_duration_minutes: Optional[int] = Field(60, ge=15, le=480)


class ScheduleTrainingRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    scheduled_start: datetime
    scheduled_end: datetime
    meeting_url: Optional[str] = Field(None, max_length=500)
    location: Optional[str] = Field(None, max_length=200)

    @model_validator(mode="after")
    def validate_times(self):
        if self.scheduled_end <= self.scheduled_start:
            raise ValueError("scheduled_end must be greater than scheduled_start")
        return self


class ModuleCreateRequest(BaseModel):
    module_order: int = Field(..., ge=1)
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    scheduled_start: datetime
    scheduled_end: datetime
    meeting_url: Optional[str] = Field(None, max_length=500)
    location: Optional[str] = Field(None, max_length=200)

    @model_validator(mode="after")
    def validate_times(self):
        if self.scheduled_end <= self.scheduled_start:
            raise ValueError("scheduled_end must be greater than scheduled_start")
        return self


class FeedbackSubmitRequest(BaseModel):
    rating: int = Field(..., ge=1, le=5)
    comments: Optional[str] = None


class SessionCompleteRequest(BaseModel):
    comments: Optional[str] = None
    post_level: Optional[int] = Field(None, ge=1, le=10)


class SMEAvailabilityUpdate(BaseModel):
    is_available: bool
    available_hours_per_week: Optional[Decimal] = Field(None, ge=0, le=168)
    bio: Optional[str] = None