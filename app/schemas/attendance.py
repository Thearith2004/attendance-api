from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime

class AttendanceUpdate(BaseModel):
    status: str = Field(..., pattern="^(present|absent|excused)$")
    reason: Optional[str] = Field(None, min_length=10, max_length=500)

    @validator('reason')
    def validate_reason_for_excused(cls, v, values):
        if values.get('status') == 'excused' and (not v or len(v) < 10):
            raise ValueError('Reason is required and must be at least 10 characters when status is excused')
        return v

class AttendanceResponse(BaseModel):
    id: str
    session_id: str
    student_id: str
    student_name: Optional[str] = None
    student_email: Optional[str] = None
    status: str
    join_time: Optional[datetime]
    leave_time: Optional[datetime]
    reason: Optional[str]
    last_updated: datetime

    class Config:
        from_attributes = True

class AttendanceStats(BaseModel):
    total_students: int
    present_count: int
    absent_count: int
    excused_count: int
    pending_count: int
    attendance_percentage: float

class SessionAttendanceResponse(BaseModel):
    session_id: str
    session_title: str
    course_name: str
    scheduled_at: datetime
    status: str
    stats: AttendanceStats
    attendance_records: list[AttendanceResponse]

