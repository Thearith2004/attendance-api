from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import Optional, List
from datetime import datetime
from app.models.session import Session as SessionModel
from app.models.course import Course
from app.models.enrollment import Enrollment
from app.schemas.session import SessionCreate, SessionUpdate
from app.utils.google_api import create_google_calendar_event
from app.services.email_service import send_session_notification_email

def create_session(
    db: Session,
    session_data: SessionCreate,
    teacher_id: str
) -> SessionModel:
    # Verify course exists and belongs to teacher
    course = db.query(Course).filter(
        Course.id == session_data.course_id,
        Course.teacher_id == teacher_id,
        Course.deleted == False
    ).first()
    
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found or you don't have permission"
        )
    
    # Create Google Calendar event and Meet link
    meet_link = None
    calendar_event_id = None
    
    try:
        calendar_result = create_google_calendar_event(
            title=session_data.title,
            description=session_data.description or "",
            start_time=session_data.scheduled_at,
            duration_minutes=session_data.duration
        )
        meet_link = calendar_result.get("meet_link")
        calendar_event_id = calendar_result.get("event_id")
    except Exception as e:
        print(f"Failed to create Google Calendar event: {e}")
        # Continue without Google Calendar integration for now
        # In production, you might want to handle this differently
    
    # Create session
    new_session = SessionModel(
        course_id=session_data.course_id,
        title=session_data.title,
        description=session_data.description,
        scheduled_at=session_data.scheduled_at,
        duration=session_data.duration,
        meet_link=meet_link,
        calendar_event_id=calendar_event_id,
        status="scheduled"
    )
    
    db.add(new_session)
    db.commit()
    db.refresh(new_session)
    
    # Notify enrolled students
    enrollments = db.query(Enrollment).filter(Enrollment.course_id == session_data.course_id).all()
    for enrollment in enrollments:
        try:
            send_session_notification_email(
                enrollment.student.email,
                enrollment.student.name,
                course.title,
                session_data.title,
                session_data.scheduled_at,
                meet_link
            )
        except Exception as e:
            print(f"Failed to send session notification email: {e}")
    
    return new_session

def get_session(db: Session, session_id: str) -> SessionModel:
    session = db.query(SessionModel).filter(SessionModel.id == session_id).first()
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    return session

def list_sessions(
    db: Session,
    course_id: Optional[str] = None,
    teacher_id: Optional[str] = None,
    status_filter: Optional[str] = None,
    skip: int = 0,
    limit: int = 100
) -> tuple[List[SessionModel], int]:
    query = db.query(SessionModel)
    
    if course_id:
        query = query.filter(SessionModel.course_id == course_id)
    
    if teacher_id:
        # Join with courses to filter by teacher
        query = query.join(Course).filter(Course.teacher_id == teacher_id)
    
    if status_filter:
        query = query.filter(SessionModel.status == status_filter)
    
    total = query.count()
    sessions = query.order_by(SessionModel.scheduled_at).offset(skip).limit(limit).all()
    
    return sessions, total

def update_session(
    db: Session,
    session_id: str,
    session_data: SessionUpdate,
    teacher_id: str
) -> SessionModel:
    session = get_session(db, session_id)
    
    # Verify course belongs to teacher
    course = db.query(Course).filter(
        Course.id == session.course_id,
        Course.teacher_id == teacher_id
    ).first()
    
    if not course:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only edit sessions for your own courses"
        )
    
    if session_data.title is not None:
        session.title = session_data.title
    if session_data.description is not None:
        session.description = session_data.description
    if session_data.scheduled_at is not None:
        session.scheduled_at = session_data.scheduled_at
    if session_data.duration is not None:
        session.duration = session_data.duration
    
    db.commit()
    db.refresh(session)
    
    return session

