from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import Optional, List
from datetime import date, datetime
from app.models.payment import Payment
from app.models.enrollment import Enrollment
from app.schemas.payment import PaymentUpdate
from app.models.audit_log import AuditLog

def get_payment(db: Session, payment_id: str) -> Payment:
    payment = db.query(Payment).filter(Payment.id == payment_id).first()
    if not payment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payment not found"
        )
    return payment

def list_payments(
    db: Session,
    student_id: Optional[str] = None,
    course_id: Optional[str] = None,
    status_filter: Optional[str] = None,
    skip: int = 0,
    limit: int = 100
) -> tuple[List[Payment], int]:
    query = db.query(Payment)
    
    if student_id:
        # Join with enrollment to filter by student
        query = query.join(Enrollment).filter(Enrollment.student_id == student_id)
    
    if course_id:
        query = query.join(Enrollment).filter(Enrollment.course_id == course_id)
    
    if status_filter:
        query = query.filter(Payment.status == status_filter)
    
    total = query.count()
    payments = query.order_by(Payment.created_at.desc()).offset(skip).limit(limit).all()
    
    return payments, total

def update_payment_status(
    db: Session,
    payment_id: str,
    payment_data: PaymentUpdate,
    admin_id: str
) -> Payment:
    payment = get_payment(db, payment_id)
    
    old_status = payment.status
    old_payment_date = payment.payment_date
    
    payment.status = payment_data.status
    
    if payment_data.status == "paid" and payment_data.payment_date:
        payment.payment_date = payment_data.payment_date
    elif payment_data.status != "paid":
        payment.payment_date = None
    
    db.commit()
    db.refresh(payment)
    
    # Create audit log
    audit_log = AuditLog(
        user_id=admin_id,
        action_type="update",
        resource_type="payment",
        resource_id=payment.id,
        old_value={"status": old_status, "payment_date": str(old_payment_date) if old_payment_date else None},
        new_value={"status": payment.status, "payment_date": str(payment.payment_date) if payment.payment_date else None}
    )
    db.add(audit_log)
    db.commit()
    
    return payment

def check_overdue_payments(db: Session):
    """Check and update overdue payments. Called by background job."""
    today = date.today()
    overdue_payments = db.query(Payment).filter(
        Payment.status == "pending",
        Payment.due_date < today
    ).all()
    
    updated_count = 0
    for payment in overdue_payments:
        payment.status = "overdue"
        updated_count += 1
    
    db.commit()
    return {"updated": updated_count}

