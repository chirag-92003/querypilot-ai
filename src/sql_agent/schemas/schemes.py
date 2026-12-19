from pydantic import BaseModel, ConfigDict, Field
from typing import Literal


class RegisterRequest(BaseModel):
    name: str = Field(min_length=1)
    email: str = Field(min_length=3)
    password: str = Field(min_length=6)


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    access_role: str


class ChatRequest(BaseModel):
    prompt: str = Field(min_length=1)


class ApprovalRequest(BaseModel):
    interrupt_id: str = Field(min_length=1)
    decision: Literal["approve", "reject"]


class UpdateRoleRequest(BaseModel):
    access_role: Literal["employee", "manager", "admin"]


class UpdateJobRoleForManager(BaseModel):
    job_role: str


class AdminUserRow(BaseModel):
    id: int
    name: str
    email: str
    access_role: str
    employee_id: int | None
    job_role: str | None
