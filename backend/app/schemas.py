from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, List, Any


# ─── Auth ────────────────────────────────────────────────────────────────────

class UserRegister(BaseModel):
    username: str
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    is_active: bool
    created_at: datetime
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse

class TokenData(BaseModel):
    username: Optional[str] = None


# ─── EEG Sessions ─────────────────────────────────────────────────────────────

class EEGSessionCreate(BaseModel):
    title: str
    analysis_type: str          # motor_imagery_left / motor_imagery_right / free
    duration_seconds: Optional[int] = 0
    classification_result: Optional[str] = None   # Left / Right
    confidence_score: Optional[float] = None
    raw_score: Optional[float] = None
    notes: Optional[str] = None
    eeg_data: Optional[Any] = None

class EEGSessionResponse(BaseModel):
    id: int
    user_id: int
    title: str
    analysis_type: str
    status: str
    duration_seconds: int
    classification_result: Optional[str]
    confidence_score: Optional[float]
    raw_score: Optional[float]
    notes: Optional[str]
    created_at: datetime
    class Config:
        from_attributes = True

class EEGSessionList(BaseModel):
    total: int
    sessions: List[EEGSessionResponse]
