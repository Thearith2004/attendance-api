from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime

class SessionCreate(BaseModel):
    course_id: str
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    scheduled_at: datetime
    duration: int = Field(..., ge=15, le=480)  # 15-480 minutes

class SessionUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    scheduled_at: Optional[datetime] = None
    duration: Optional[int] = Field(None, ge=15, le=480)

class SessionResponse(BaseModel):
    id: str
    course_id: str
    course_title: Optional[str] = None
    title: str
    description: Optional[str]
    scheduled_at: datetime
    duration: int
    meet_link: Optional[str]
    calendar_event_id: Optional[str]
    status: str
    created_at: datetime

    class Config:
        from_attributes = True

