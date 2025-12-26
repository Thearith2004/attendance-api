from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.core.dependencies import get_db, get_current_user, get_current_teacher, get_current_student
from app.models.user import User
from app.schemas.attendance import (
    AttendanceResponse, AttendanceUpdate, SessionAttendanceResponse, AttendanceStats
)
from app.services.attendance_service import (
    get_attendance_for_session, update_attendance, get_student_attendance_history
)

router = APIRouter(prefix="/attendance", tags=["attendance"])

@router.get("/session/{session_id}", response_model=SessionAttendanceResponse)
def get_session_attendance(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get attendance for a session"""
    teacher_id = current_user.id if current_user.role in ["teacher", "admin"] else None
    attendance_records, stats = get_attendance_for_session(db, session_id, teacher_id)
    
    from app.models.session import Session as SessionModel
    session = db.query(SessionModel).filter(SessionModel.id == session_id).first()
    from app.models.course import Course
    course = db.query(Course).filter(Course.id == session.course_id).first() if session else None
    
    # Enrich attendance records with student info
    enriched_records = []
    for record in attendance_records:
        enriched_records.append(AttendanceResponse(
            id=record.id,
            session_id=record.session_id,
            student_id=record.student_id,
            student_name=record.student.name if record.student else None,
            student_email=record.student.email if record.student else None,
            status=record.status,
            join_time=record.join_time,
            leave_time=record.leave_time,
            reason=record.reason,
            last_updated=record.last_updated
        ))
    
    return SessionAttendanceResponse(
        session_id=session_id,
        session_title=session.title if session else "",
        course_name=course.title if course else "",
        scheduled_at=session.scheduled_at if session else None,
        status=session.status if session else "",
        stats=AttendanceStats(**stats),
        attendance_records=enriched_records
    )

@router.put("/{attendance_id}", response_model=AttendanceResponse)
def update_attendance_record(
    attendance_id: str,
    attendance_data: AttendanceUpdate,
    current_user: User = Depends(get_current_teacher),
    db: Session = Depends(get_db)
):
    """Update attendance record (Teacher only)"""
    updated = update_attendance(db, attendance_id, attendance_data, current_user.id)
    
    return AttendanceResponse(
        id=updated.id,
        session_id=updated.session_id,
        student_id=updated.student_id,
        student_name=updated.student.name if updated.student else None,
        student_email=updated.student.email if updated.student else None,
        status=updated.status,
        join_time=updated.join_time,
        leave_time=updated.leave_time,
        reason=updated.reason,
        last_updated=updated.last_updated
    )

@router.get("/history", response_model=list[AttendanceResponse])
def get_attendance_history(
    course_id: Optional[str] = Query(None),
    current_user: User = Depends(get_current_student),
    db: Session = Depends(get_db)
):
    """Get student's attendance history"""
    records = get_student_attendance_history(db, current_user.id, course_id)
    
    enriched_records = []
    for record in records:
        enriched_records.append(AttendanceResponse(
            id=record.id,
            session_id=record.session_id,
            student_id=record.student_id,
            student_name=record.student.name if record.student else None,
            student_email=record.student.email if record.student else None,
            status=record.status,
            join_time=record.join_time,
            leave_time=record.leave_time,
            reason=record.reason,
            last_updated=record.last_updated
        ))
    
    return enriched_records

