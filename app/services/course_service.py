from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import Optional, List
from datetime import datetime
from app.models.course import Course
from app.models.enrollment import Enrollment
from app.models.session import Session as SessionModel
from app.schemas.course import CourseCreate, CourseUpdate, CourseConfigure
from app.models.audit_log import AuditLog
from app.services.email_service import send_schedule_change_email

def create_course(db: Session, course_data: CourseCreate, teacher_id: str) -> Course:
    new_course = Course(
        title=course_data.title,
        description=course_data.description,
        schedule=[item.dict() for item in course_data.schedule],
        teacher_id=teacher_id,
        payment_model="per_course",
        price=0.00,
        published=False
    )
    
    db.add(new_course)
    db.commit()
    db.refresh(new_course)
    
    return new_course

def get_course(db: Session, course_id: str) -> Course:
    course = db.query(Course).filter(Course.id == course_id, Course.deleted == False).first()
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )
    return course

def list_courses(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    teacher_id: Optional[str] = None,
    published_only: bool = False,
    search: Optional[str] = None
) -> tuple[List[Course], int]:
    query = db.query(Course).filter(Course.deleted == False)
    
    if teacher_id:
        query = query.filter(Course.teacher_id == teacher_id)
    
    if published_only:
        query = query.filter(Course.published == True)
    
    if search:
        query = query.filter(
            (Course.title.ilike(f"%{search}%")) |
            (Course.description.ilike(f"%{search}%"))
        )
    
    total = query.count()
    courses = query.offset(skip).limit(limit).all()
    
    return courses, total

def update_course(
    db: Session,
    course_id: str,
    course_data: CourseUpdate,
    teacher_id: str
) -> Course:
    course = get_course(db, course_id)
    
    # Check ownership
    if course.teacher_id != teacher_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only edit your own courses"
        )
    
    old_schedule = course.schedule.copy() if course.schedule else None
    
    if course_data.title is not None:
        course.title = course_data.title
    if course_data.description is not None:
        course.description = course_data.description
    if course_data.schedule is not None:
        course.schedule = [item.dict() for item in course_data.schedule]
    
    course.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(course)
    
    # If schedule changed, notify enrolled students
    if course_data.schedule and old_schedule != course.schedule:
        enrollments = db.query(Enrollment).filter(Enrollment.course_id == course_id).all()
        for enrollment in enrollments:
            try:
                send_schedule_change_email(
                    enrollment.student.email,
                    enrollment.student.name,
                    course.title,
                    old_schedule,
                    course.schedule
                )
            except Exception as e:
                print(f"Failed to send schedule change email: {e}")
    
    # Create audit log
    audit_log = AuditLog(
        user_id=teacher_id,
        action_type="update",
        resource_type="course",
        resource_id=course.id,
        old_value={"title": course_data.title, "schedule": old_schedule} if old_schedule else None,
        new_value={"title": course.title, "schedule": course.schedule}
    )
    db.add(audit_log)
    db.commit()
    
    return course

def delete_course(db: Session, course_id: str, teacher_id: str) -> Course:
    course = get_course(db, course_id)
    
    # Check ownership
    if course.teacher_id != teacher_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only delete your own courses"
        )
    
    # Soft delete
    course.deleted = True
    course.updated_at = datetime.utcnow()
    db.commit()
    
    # Create audit log
    audit_log = AuditLog(
        user_id=teacher_id,
        action_type="delete",
        resource_type="course",
        resource_id=course.id
    )
    db.add(audit_log)
    db.commit()
    
    return course

def configure_course(
    db: Session,
    course_id: str,
    config_data: CourseConfigure,
    admin_id: str
) -> Course:
    course = get_course(db, course_id)
    
    course.payment_model = config_data.payment_model
    course.price = config_data.price
    course.published = config_data.published
    
    db.commit()
    db.refresh(course)
    
    # Create audit log
    audit_log = AuditLog(
        user_id=admin_id,
        action_type="configure",
        resource_type="course",
        resource_id=course.id,
        new_value={
            "payment_model": config_data.payment_model,
            "price": float(config_data.price),
            "published": config_data.published
        }
    )
    db.add(audit_log)
    db.commit()
    
    return course

