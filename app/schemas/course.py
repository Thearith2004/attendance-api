from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict
from datetime import datetime
from decimal import Decimal

class ScheduleItem(BaseModel):
    day: str = Field(..., pattern="^(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)$")
    time: str = Field(..., pattern="^([0-1][0-9]|2[0-3]):[0-5][0-9]$")  # HH:MM format
    duration: int = Field(..., ge=15, le=480)  # Duration in minutes, 15-480

class CourseCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=100)
    description: str = Field(..., min_length=10, max_length=1000)
    schedule: List[ScheduleItem]

    @validator('schedule')
    def validate_schedule(cls, v):
        if not v or len(v) == 0:
            raise ValueError('Schedule must have at least one item')
        return v

class CourseUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=3, max_length=100)
    description: Optional[str] = Field(None, min_length=10, max_length=1000)
    schedule: Optional[List[ScheduleItem]] = None

    @validator('schedule')
    def validate_schedule(cls, v):
        if v is not None and len(v) == 0:
            raise ValueError('Schedule must have at least one item')
        return v

class CourseConfigure(BaseModel):
    payment_model: str = Field(..., pattern="^(per_course|monthly_subscription)$")
    price: Decimal = Field(..., ge=0)
    published: bool = False

class CourseResponse(BaseModel):
    id: str
    title: str
    description: str
    schedule: List[Dict]
    teacher_id: str
    payment_model: str
    price: Decimal
    published: bool
    deleted: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class CourseListResponse(BaseModel):
    id: str
    title: str
    description: str
    teacher_id: str
    teacher_name: Optional[str] = None
    payment_model: str
    price: Decimal
    published: bool
    enrolled_count: int = 0
    sessions_count: int = 0

    class Config:
        from_attributes = True

