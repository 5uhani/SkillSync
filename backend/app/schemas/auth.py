from pydantic import BaseModel, Field
from typing import Optional


class LoginRequest(BaseModel):
    employee_code: str = Field(..., min_length=1, max_length=50)
    password: str = Field(..., min_length=1)
    role: Optional[str] = None


class AdminLoginRequest(BaseModel):
    employee_code: str = Field(..., min_length=1, max_length=50)
    password: str = Field(..., min_length=1)