from __future__ import annotations

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)


class ChatResponse(BaseModel):
    reply: str
    message: str
    user_id: str
    history_length: int
    usage: dict
    model: str
    served_by: str
    timestamp: str


class LoginRequest(BaseModel):
    username: str = Field(..., min_length=1, max_length=80)
    password: str = Field(..., min_length=1)


class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=1, max_length=80)
    password: str = Field(..., min_length=8, max_length=200)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    expires_in_minutes: int


class UserResponse(BaseModel):
    id: str
    username: str
    is_active: bool


class UsageResponse(BaseModel):
    user_id: str
    spent_usd: float
    budget_usd: float
    remaining_usd: float
