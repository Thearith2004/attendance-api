from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.core.dependencies import get_db, get_current_user, get_current_teacher
from app.models.user import User
from app.schemas.session import SessionCreate, SessionUpdate, SessionResponse
from app.services.session_service import create_session, get_session, list_sessions, update_session

router = APIRouter(prefix="/sessions", tags=["sessions"])

@router.post("", response_model=SessionResponse, status_code=201)
def create_new_session(
    session_data: SessionCreate,
    current_user: User = Depends(get_current_teacher),
    db: Session = Depends(get_db)
):
    """Schedule a new Google Meet session (Teacher only)"""
    return create_session(db, session_data, current_user.id)

@router.get("", response_model=dict)
def get_sessions(
    course_id: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List sessions"""
    teacher_id = None
    if current_user.role == "teacher":
        teacher_id = current_user.id
    
    sessions, total = list_sessions(db, course_id, teacher_id, status, skip, limit)
    return {
        "sessions": sessions,
        "total": total,
        "skip": skip,
        "limit": limit
    }

@router.get("/{session_id}", response_model=SessionResponse)
def get_session_details(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get session details"""
    return get_session(db, session_id)

@router.put("/{session_id}", response_model=SessionResponse)
def update_session_details(
    session_id: str,
    session_data: SessionUpdate,
    current_user: User = Depends(get_current_teacher),
    db: Session = Depends(get_db)
):
    """Update session (Teacher only)"""
    return update_session(db, session_id, session_data, current_user.id)

