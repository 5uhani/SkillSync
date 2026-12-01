from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List
from decimal import Decimal


class EmployeeCreateSchema(BaseModel):
    employee_code: str = Field(..., min_length=1, max_length=50)
    full_name: str = Field(..., min_length=1, max_length=150)
    email: EmailStr
    password: str = Field(..., min_length=6)
    department_id: Optional[int] = None
    location_id: Optional[int] = None
    experience_level: Optional[str] = "INTERMEDIATE"
    roles: Optional[List[str]] = ["EMPLOYEE"]


class EmployeeUpdateSchema(BaseModel):
    full_name: Optional[str] = Field(None, min_length=1, max_length=150)
    email: Optional[EmailStr] = None
    department_id: Optional[int] = None
    location_id: Optional[int] = None
    experience_level: Optional[str] = None
    is_active: Optional[bool] = None


class UserRoleUpdateSchema(BaseModel):
    roles: List[str] = Field(..., min_length=1)


class SkillCreateSchema(BaseModel):
    category_id: int = Field(..., ge=1)
    skill_name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    max_level: Optional[int] = Field(5, ge=1, le=10)
    is_active: Optional[bool] = True


class SkillUpdateSchema(BaseModel):
    category_id: Optional[int] = Field(None, ge=1)
    skill_name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = None
    max_level: Optional[int] = Field(None, ge=1, le=10)
    is_active: Optional[bool] = None


class CourseCreateSchema(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    provider: Optional[str] = Field(None, max_length=150)
    course_url: Optional[str] = Field(None, max_length=500)
    difficulty: Optional[str] = Field("BEGINNER", max_length=30)
    duration_hours: Optional[Decimal] = Field(None, ge=0)
    course_type: Optional[str] = Field("ONLINE", max_length=30)
    is_internal: Optional[bool] = False
    is_active: Optional[bool] = True


class CourseUpdateSchema(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    provider: Optional[str] = Field(None, max_length=150)
    course_url: Optional[str] = Field(None, max_length=500)
    difficulty: Optional[str] = None
    duration_hours: Optional[Decimal] = Field(None, ge=0)
    course_type: Optional[str] = None
    is_internal: Optional[bool] = None
    is_active: Optional[bool] = None


class EmployeeSkillItemSchema(BaseModel):
    skill_id: int = Field(..., ge=1)
    self_level: Optional[int] = Field(None, ge=1, le=10)
    validated_level: Optional[int] = Field(None, ge=1, le=10)
    target_level: Optional[int] = Field(None, ge=1, le=10)
    validation_status: Optional[str] = "VALIDATED"
    is_sme: Optional[bool] = False


class EmployeeSkillsUpdateSchema(BaseModel):
    skills: List[EmployeeSkillItemSchema]
