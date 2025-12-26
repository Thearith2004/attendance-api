from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional
from app.core.dependencies import get_db, get_current_user, get_current_teacher, get_current_admin
from app.models.user import User
from app.schemas.course import (
    CourseCreate, CourseUpdate, CourseResponse, CourseListResponse, CourseConfigure
)
from app.services.course_service import (
    create_course, get_course, list_courses, update_course, delete_course, configure_course
)

router = APIRouter(prefix="/courses", tags=["courses"])

@router.post("", response_model=CourseResponse, status_code=status.HTTP_201_CREATED)
def create_new_course(
    course_data: CourseCreate,
    current_user: User = Depends(get_current_teacher),
    db: Session = Depends(get_db)
):
    """Create a new course (Teacher only)"""
    return create_course(db, course_data, current_user.id)

@router.get("", response_model=dict)
def get_courses(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    teacher_id: Optional[str] = Query(None),
    published_only: bool = Query(False),
    search: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List courses"""
    # Students can only see published courses
    if current_user.role == "student":
        published_only = True
    
    courses, total = list_courses(db, skip, limit, teacher_id, published_only, search)
    return {
        "courses": courses,
        "total": total,
        "skip": skip,
        "limit": limit
    }

@router.get("/{course_id}", response_model=CourseResponse)
def get_course_details(
    course_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get course details"""
    course = get_course(db, course_id)
    
    # Students can only see published courses
    if current_user.role == "student" and not course.published:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )
    
    return course

@router.put("/{course_id}", response_model=CourseResponse)
def update_course_details(
    course_id: str,
    course_data: CourseUpdate,
    current_user: User = Depends(get_current_teacher),
    db: Session = Depends(get_db)
):
    """Update course (Teacher only, own courses)"""
    return update_course(db, course_id, course_data, current_user.id)

@router.delete("/{course_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_course_endpoint(
    course_id: str,
    current_user: User = Depends(get_current_teacher),
    db: Session = Depends(get_db)
):
    """Delete course (Teacher only, own courses)"""
    delete_course(db, course_id, current_user.id)
    return None

@router.put("/{course_id}/configure", response_model=CourseResponse)
def configure_course_payment(
    course_id: str,
    config_data: CourseConfigure,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Configure course payment and publish status (Admin only)"""
    return configure_course(db, course_id, config_data, current_user.id)
