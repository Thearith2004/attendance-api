"""
Background job for tracking attendance from Google Meet sessions.
Runs every 5 minutes to check active sessions and update attendance.
"""
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from datetime import datetime
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.session import Session as SessionModel
from app.services.attendance_service import sync_attendance_from_google_meet
from app.services.payment_service import check_overdue_payments
from app.utils.google_api import get_active_sessions, get_google_meet_participants

scheduler = BackgroundScheduler()

def update_session_status(db: Session):
    """Update session status based on scheduled time"""
    now = datetime.utcnow()
    
    # Update sessions to active
    db.query(SessionModel).filter(
        SessionModel.status == "scheduled",
        SessionModel.scheduled_at <= now
    ).update({"status": "active"})
    
    # Update sessions to completed (after duration)
    sessions = db.query(SessionModel).filter(SessionModel.status == "active").all()
    for session in sessions:
        end_time = session.scheduled_at.replace(
            hour=session.scheduled_at.hour,
            minute=session.scheduled_at.minute
        )
        from datetime import timedelta
        end_time = end_time + timedelta(minutes=session.duration)
        
        if now >= end_time:
            session.status = "completed"
    
    db.commit()

def track_attendance():
    """Main attendance tracking job"""
    db = SessionLocal()
    try:
        # Update session statuses
        update_session_status(db)
        
        # Get active sessions
        active_sessions = db.query(SessionModel).filter(
            SessionModel.status == "active",
            SessionModel.meet_link.isnot(None)
        ).all()
        
        for session in active_sessions:
            try:
                # Get participants from Google Meet
                participant_emails = get_google_meet_participants(session.meet_link)
                
                # Sync attendance
                if participant_emails:
                    sync_attendance_from_google_meet(db, session.id, participant_emails)
                
            except Exception as e:
                print(f"Error tracking attendance for session {session.id}: {e}")
                # Continue with other sessions
        
        # Check overdue payments
        try:
            check_overdue_payments(db)
        except Exception as e:
            print(f"Error checking overdue payments: {e}")
        
    except Exception as e:
        print(f"Error in attendance tracking job: {e}")
    finally:
        db.close()

def start_scheduler():
    """Start the background scheduler"""
    if not scheduler.running:
        scheduler.add_job(
            track_attendance,
            trigger=IntervalTrigger(minutes=5),
            id='attendance_tracking',
            name='Track attendance from Google Meet',
            replace_existing=True
        )
        scheduler.start()
        print("Background scheduler started - Attendance tracking every 5 minutes")

def stop_scheduler():
    """Stop the background scheduler"""
    if scheduler.running:
        scheduler.shutdown()
        print("Background scheduler stopped")

