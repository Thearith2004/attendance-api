from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.core.dependencies import get_db, get_current_user, get_current_admin, get_current_student
from app.models.user import User
from app.schemas.payment import PaymentResponse, PaymentUpdate
from app.services.payment_service import list_payments, update_payment_status

router = APIRouter(prefix="/payments", tags=["payments"])

@router.get("", response_model=dict)
def get_payment_list(
    course_id: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List payments"""
    student_id = None
    if current_user.role == "student":
        student_id = current_user.id
    
    payments, total = list_payments(db, student_id, course_id, status, skip, limit)
    
    # Enrich payment records
    enriched_payments = []
    for payment in payments:
        enrollment = payment.enrollment
        course = enrollment.course if enrollment else None
        student = enrollment.student if enrollment else None
        
        enriched_payments.append(PaymentResponse(
            id=payment.id,
            enrollment_id=payment.enrollment_id,
            course_id=course.id if course else None,
            course_title=course.title if course else None,
            student_id=student.id if student else None,
            student_name=student.name if student else None,
            amount=payment.amount,
            status=payment.status,
            due_date=payment.due_date,
            payment_date=payment.payment_date,
            created_at=payment.created_at
        ))
    
    return {
        "payments": enriched_payments,
        "total": total,
        "skip": skip,
        "limit": limit
    }

@router.put("/{payment_id}", response_model=PaymentResponse)
def update_payment(
    payment_id: str,
    payment_data: PaymentUpdate,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update payment status (Admin only)"""
    updated = update_payment_status(db, payment_id, payment_data, current_user.id)
    
    enrollment = updated.enrollment
    course = enrollment.course if enrollment else None
    student = enrollment.student if enrollment else None
    
    return PaymentResponse(
        id=updated.id,
        enrollment_id=updated.enrollment_id,
        course_id=course.id if course else None,
        course_title=course.title if course else None,
        student_id=student.id if student else None,
        student_name=student.name if student else None,
        amount=updated.amount,
        status=updated.status,
        due_date=updated.due_date,
        payment_date=updated.payment_date,
        created_at=updated.created_at
    )

