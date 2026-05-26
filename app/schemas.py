from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: Optional[str] = None
    user_id: Optional[int] = None


class UserBase(BaseModel):
    username: str
    email: Optional[str] = None
    full_name: Optional[str] = None


class UserCreate(UserBase):
    password: str


class UserResponse(UserBase):
    id: int
    is_admin: bool
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class RuleCondition(BaseModel):
    city: Optional[str] = None
    employee_level: Optional[str] = None
    expense_type: str
    limit_amount: float


class RuleConditionUpdate(BaseModel):
    city: Optional[str] = None
    employee_level: Optional[str] = None
    expense_type: Optional[str] = None
    limit_amount: Optional[float] = None


class RuleDraftCreate(BaseModel):
    name: str
    description: Optional[str] = None
    expense_type: str = Field(..., pattern="^(accommodation|entertainment)$")
    conditions: RuleCondition


class RuleDraftUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    expense_type: Optional[str] = Field(None, pattern="^(accommodation|entertainment)$")
    conditions: Optional[RuleConditionUpdate] = None


class RuleDraftResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    expense_type: str
    conditions: Dict[str, Any]
    is_draft: bool
    created_by: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class RuleVersionResponse(BaseModel):
    id: int
    rule_id: int
    version_number: int
    name: str
    description: Optional[str]
    expense_type: str
    conditions: Dict[str, Any]
    limit_amount: float
    is_active: bool
    published_by: int
    published_at: datetime

    class Config:
        from_attributes = True


class ValidationRequestCreate(BaseModel):
    expense_type: str = Field(..., pattern="^(accommodation|entertainment)$")
    city: Optional[str] = None
    employee_level: Optional[str] = None
    amount: float


class ValidationResponse(BaseModel):
    request_id: str
    result: str
    explanation: str
    rule_version_id: Optional[int]
    threshold: Optional[float]
    input_amount: float


class ValidationHistoryItem(BaseModel):
    id: int
    request_id: str
    expense_type: str
    city: Optional[str]
    employee_level: Optional[str]
    amount: float
    requested_at: datetime
    result: Optional[str]
    explanation: Optional[str]

    class Config:
        from_attributes = True


class HealthResponse(BaseModel):
    status: str
    timestamp: datetime
