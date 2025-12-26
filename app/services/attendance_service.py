from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import Optional, List
from datetime import datetime
from app.models.attendance import Attendance
from app.models.session import Session as SessionModel
from app.models.enrollment import Enrollment
from app.models.course import Course
from app.schemas.attendance import AttendanceUpdate
from app.models.audit_log import AuditLog
from app.services.email_service import send_attendance_update_email

def get_attendance_for_session(
    db: Session,
    session_id: str,
    teacher_id: Optional[str] = None
) -> tuple[List[Attendance], dict]:
    session = db.query(SessionModel).filter(SessionModel.id == session_id).first()
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    # Verify teacher has access
    if teacher_id:
        course = db.query(Course).filter(
            Course.id == session.course_id,
            Course.teacher_id == teacher_id
        ).first()
        if not course:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have access to this session"
            )
    
    # Get all enrolled students
    enrollments = db.query(Enrollment).filter(Enrollment.course_id == session.course_id).all()
    student_ids = [e.student_id for e in enrollments]
    
    # Get or create attendance records
    attendance_records = []
    for student_id in student_ids:
        attendance = db.query(Attendance).filter(
            Attendance.session_id == session_id,
            Attendance.student_id == student_id
        ).first()
        
        if not attendance:
            # Create pending attendance record
            attendance = Attendance(
                session_id=session_id,
                student_id=student_id,
                status="pending"
            )
            db.add(attendance)
            db.flush()
        
        attendance_records.append(attendance)
    
    db.commit()
    
    # Calculate stats
    total = len(attendance_records)
    present = sum(1 for a in attendance_records if a.status == "present")
    absent = sum(1 for a in attendance_records if a.status == "absent")
    excused = sum(1 for a in attendance_records if a.status == "excused")
    pending = sum(1 for a in attendance_records if a.status == "pending")
    
    percentage = (present / total * 100) if total > 0 else 0
    
    stats = {
        "total_students": total,
        "present_count": present,
        "absent_count": absent,
        "excused_count": excused,
        "pending_count": pending,
        "attendance_percentage": round(percentage, 2)
    }
    
    return attendance_records, stats

def update_attendance(
    db: Session,
    attendance_id: str,
    attendance_data: AttendanceUpdate,
    teacher_id: str
) -> Attendance:
    attendance = db.query(Attendance).filter(Attendance.id == attendance_id).first()
    if not attendance:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Attendance record not found"
        )
    
    # Verify teacher has access
    session = db.query(SessionModel).filter(SessionModel.id == attendance.session_id).first()
    course = db.query(Course).filter(
        Course.id == session.course_id,
        Course.teacher_id == teacher_id
    ).first()
    
    if not course:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to edit this attendance"
        )
    
    old_status = attendance.status
    old_reason = attendance.reason
    
    attendance.status = attendance_data.status
    attendance.reason = attendance_data.reason if attendance_data.status == "excused" else None
    attendance.last_updated = datetime.utcnow()
    
    db.commit()
    db.refresh(attendance)
    
    # Create audit log
    audit_log = AuditLog(
        user_id=teacher_id,
        action_type="update",
        resource_type="attendance",
        resource_id=attendance.id,
        old_value={"status": old_status, "reason": old_reason},
        new_value={"status": attendance.status, "reason": attendance.reason},
        reason=attendance_data.reason
    )
    db.add(audit_log)
    db.commit()
    
    # Send notification to student
    try:
        send_attendance_update_email(
            attendance.student.email,
            attendance.student.name,
            session.title,
            attendance.status,
            attendance.reason
        )
    except Exception as e:
        print(f"Failed to send attendance update email: {e}")
    
    return attendance

def get_student_attendance_history(
    db: Session,
    student_id: str,
    course_id: Optional[str] = None
) -> List[Attendance]:
    from app.models.session import Session as SessionModel
    query = db.query(Attendance).join(SessionModel).filter(Attendance.student_id == student_id)
    
    if course_id:
        # Filter by course
        query = query.filter(SessionModel.course_id == course_id)
    
    return query.order_by(SessionModel.scheduled_at.desc()).all()

def sync_attendance_from_google_meet(
    db: Session,
    session_id: str,
    participant_emails: List[str]
) -> dict:
    """
    Sync attendance from Google Meet participants.
    This is called by the background job.
    """
    session = db.query(SessionModel).filter(SessionModel.id == session_id).first()
    if not session:
        return {"error": "Session not found"}
    
    # Get enrolled students
    enrollments = db.query(Enrollment).filter(Enrollment.course_id == session.course_id).all()
    
    updated_count = 0
    for enrollment in enrollments:
        # Check if student email is in participants
        student_email = enrollment.student.email.lower()
        is_present = any(email.lower() == student_email for email in participant_emails)
        
        # Get or create attendance record
        attendance = db.query(Attendance).filter(
            Attendance.session_id == session_id,
            Attendance.student_id == enrollment.student_id
        ).first()
        
        if not attendance:
            attendance = Attendance(
                session_id=session_id,
                student_id=enrollment.student_id,
                status="pending"
            )
            db.add(attendance)
        
        if is_present:
            if attendance.status != "present":
                attendance.status = "present"
                if not attendance.join_time:
                    attendance.join_time = datetime.utcnow()
                attendance.leave_time = datetime.utcnow()
                updated_count += 1
        else:
            # Only update if still pending (don't override manual edits)
            if attendance.status == "pending":
                attendance.status = "absent"
                updated_count += 1
        
        attendance.last_updated = datetime.utcnow()
    
    db.commit()
    
    return {
        "session_id": session_id,
        "participants_found": len(participant_emails),
        "records_updated": updated_count
    }

