from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import Optional, List
from app.models.user import User
from app.schemas.user import UserUpdate
from app.models.audit_log import AuditLog
from app.services.email_service import send_account_status_email

def get_user(db: Session, user_id: str) -> User:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user

def list_users(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = None,
    role: Optional[str] = None,
    status_filter: Optional[str] = None
) -> tuple[List[User], int]:
    query = db.query(User)
    
    if search:
        query = query.filter(
            (User.email.ilike(f"%{search}%")) |
            (User.name.ilike(f"%{search}%"))
        )
    
    if role:
        query = query.filter(User.role == role)
    
    if status_filter:
        if status_filter == "active":
            query = query.filter(User.is_active == True)
        elif status_filter == "inactive":
            query = query.filter(User.is_active == False)
    
    total = query.count()
    users = query.offset(skip).limit(limit).all()
    
    return users, total

def activate_user(db: Session, user_id: str, admin_user: User) -> User:
    user = get_user(db, user_id)
    
    if user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User is already active"
        )
    
    user.is_active = True
    db.commit()
    db.refresh(user)
    
    # Create audit log
    audit_log = AuditLog(
        user_id=admin_user.id,
        action_type="activate",
        resource_type="user",
        resource_id=user.id,
        old_value={"is_active": False},
        new_value={"is_active": True}
    )
    db.add(audit_log)
    db.commit()
    
    # Send notification email
    try:
        send_account_status_email(user.email, user.name, "activated")
    except Exception as e:
        print(f"Failed to send activation email: {e}")
    
    return user

def deactivate_user(db: Session, user_id: str, admin_user: User) -> User:
    user = get_user(db, user_id)
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User is already inactive"
        )
    
    old_value = {"is_active": True}
    user.is_active = False
    db.commit()
    db.refresh(user)
    
    # Create audit log
    audit_log = AuditLog(
        user_id=admin_user.id,
        action_type="deactivate",
        resource_type="user",
        resource_id=user.id,
        old_value=old_value,
        new_value={"is_active": False}
    )
    db.add(audit_log)
    db.commit()
    
    # Send notification email
    try:
        send_account_status_email(user.email, user.name, "deactivated")
    except Exception as e:
        print(f"Failed to send deactivation email: {e}")
    
    return user

def update_user(db: Session, user: User, user_data: UserUpdate) -> User:
    if user_data.name is not None:
        user.name = user_data.name
    if user_data.email is not None:
        # Check if email already exists
        existing = db.query(User).filter(User.email == user_data.email, User.id != user.id).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already in use"
            )
        user.email = user_data.email
    
    db.commit()
    db.refresh(user)
    return user

