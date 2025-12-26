from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.dependencies import get_db, get_current_user, get_current_student
from app.models.user import User
from app.schemas.enrollment import EnrollmentCreate, EnrollmentResponse
from app.services.enrollment_service import enroll_in_course, get_enrollments

router = APIRouter(prefix="/enrollments", tags=["enrollments"])

@router.post("", response_model=EnrollmentResponse, status_code=201)
def enroll_in_course_endpoint(
    enrollment_data: EnrollmentCreate,
    current_user: User = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    """Enroll in a course (Student only)"""
    return enroll_in_course(db, enrollment_data.course_id, current_user.id)

@router.get("", response_model=list[EnrollmentResponse])
def get_my_enrollments(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current user's enrollments"""
    enrollments = get_enrollments(db, student_id=current_user.id)
    return enrollments

