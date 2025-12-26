from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime, date
from decimal import Decimal

class PaymentUpdate(BaseModel):
    status: str = Field(..., pattern="^(pending|paid|overdue)$")
    payment_date: Optional[date] = None

class PaymentResponse(BaseModel):
    id: str
    enrollment_id: str
    course_id: Optional[str] = None
    course_title: Optional[str] = None
    student_id: Optional[str] = None
    student_name: Optional[str] = None
    amount: Decimal
    status: str
    due_date: date
    payment_date: Optional[date]
    created_at: datetime

    class Config:
        from_attributes = True

