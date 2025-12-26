from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import Optional
from datetime import datetime, timedelta
from app.models.enrollment import Enrollment
from app.models.course import Course
from app.models.payment import Payment
from app.models.user import User
from app.services.email_service import send_enrollment_confirmation_email

def enroll_in_course(db: Session, course_id: str, student_id: str) -> Enrollment:
    # Check if course exists and is published
    course = db.query(Course).filter(
        Course.id == course_id,
        Course.deleted == False,
        Course.published == True
    ).first()
    
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found or not published"
        )
    
    # Check if already enrolled
    existing = db.query(Enrollment).filter(
        Enrollment.student_id == student_id,
        Enrollment.course_id == course_id
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Already enrolled in this course"
        )
    
    # Create enrollment
    enrollment = Enrollment(
        student_id=student_id,
        course_id=course_id
    )
    db.add(enrollment)
    db.commit()
    db.refresh(enrollment)
    
    # Create payment record
    due_date = datetime.utcnow().date() + timedelta(days=7)  # Default 7 days for per_course
    if course.payment_model == "monthly_subscription":
        # Set due date to end of current month
        today = datetime.utcnow().date()
        if today.month == 12:
            due_date = datetime(today.year + 1, 1, 1).date()
        else:
            due_date = datetime(today.year, today.month + 1, 1).date()
    
    payment = Payment(
        enrollment_id=enrollment.id,
        amount=course.price,
        status="pending",
        due_date=due_date
    )
    db.add(payment)
    db.commit()
    
    # Send confirmation email
    student = db.query(User).filter(User.id == student_id).first()
    try:
        send_enrollment_confirmation_email(
            student.email,
            student.name,
            course.title,
            float(course.price),
            course.payment_model,
            due_date
        )
    except Exception as e:
        print(f"Failed to send enrollment confirmation email: {e}")
    
    return enrollment

def get_enrollments(
    db: Session,
    student_id: Optional[str] = None,
    course_id: Optional[str] = None
) -> list[Enrollment]:
    query = db.query(Enrollment)
    
    if student_id:
        query = query.filter(Enrollment.student_id == student_id)
    
    if course_id:
        query = query.filter(Enrollment.course_id == course_id)
    
    return query.all()

