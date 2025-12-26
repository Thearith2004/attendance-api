from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.core.dependencies import get_db, get_current_admin, get_current_user
from app.models.user import User
from app.schemas.user import UserResponse, UserUpdate
from app.services.user_service import (
    list_users, get_user, activate_user, deactivate_user, update_user
)
from app.schemas.user import UserResponse

router = APIRouter(prefix="/users", tags=["users"])

@router.get("", response_model=dict)
def list_all_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    search: Optional[str] = Query(None),
    role: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """List all users (Admin only)"""
    users, total = list_users(db, skip, limit, search, role, status)
    return {
        "users": users,
        "total": total,
        "skip": skip,
        "limit": limit
    }

@router.get("/{user_id}", response_model=UserResponse)
def get_user_details(
    user_id: str,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Get user details (Admin only)"""
    return get_user(db, user_id)

@router.put("/{user_id}/activate", response_model=UserResponse)
def activate_user_account(
    user_id: str,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Activate user account (Admin only)"""
    return activate_user(db, user_id, current_user)

@router.put("/{user_id}/deactivate", response_model=UserResponse)
def deactivate_user_account(
    user_id: str,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Deactivate user account (Admin only)"""
    return deactivate_user(db, user_id, current_user)

@router.put("/me", response_model=UserResponse)
def update_current_user(
    user_data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update current user profile"""
    return update_user(db, current_user, user_data)
