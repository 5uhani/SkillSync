from pydantic import BaseModel, Field
from typing import Optional
from datetime import date
from decimal import Decimal


class GoalCreateSchema(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    start_date: Optional[date] = None
    target_date: Optional[date] = None


class MilestoneCreateSchema(BaseModel):
    goal_id: int = Field(..., ge=1)
    title: str = Field(..., min_length=1, max_length=200)
    due_date: Optional[date] = None


class CertificationCreateSchema(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    issuer: Optional[str] = Field(None, max_length=150)
    issue_date: Optional[date] = None
    expiry_date: Optional[date] = None
    certificate_url: Optional[str] = Field(None, max_length=500)
    verification_url: Optional[str] = Field(None, max_length=500)
