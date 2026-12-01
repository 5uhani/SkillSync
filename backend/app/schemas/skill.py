from pydantic import BaseModel, Field
from typing import Optional
from decimal import Decimal
from datetime import date


class AddSkillRequest(BaseModel):
    skill_id: int = Field(..., ge=1)
    self_level: Optional[int] = Field(None, ge=1, le=10)
    target_level: Optional[int] = Field(None, ge=1, le=10)
    years_experience: Optional[Decimal] = Field(None, ge=0)
    last_used_date: Optional[date] = None


class SkillValidationRequest(BaseModel):
    validation_level: int = Field(..., ge=1, le=10)
    comments: Optional[str] = None