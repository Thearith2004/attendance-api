from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.schemas.user import (
    UserCreate, UserLogin, UserResponse,
    PasswordResetRequest, PasswordReset, PasswordChange
)
from app.db.session import SessionLocal
from app.services.auth_service import (
    register_user, authenticate_user,
    request_password_reset, reset_password, change_password
)
from app.core.dependencies import get_db, get_current_user
from app.models.user import User

router = APIRouter(prefix="/auth", tags=["authentication"])

@router.post("/register", response_model=dict, status_code=status.HTTP_201_CREATED)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """Register a new user account"""
    new_user = register_user(db, user_data)
    return {
        "message": "Account created successfully. Please wait for administrator activation.",
        "user_id": new_user.id
    }

@router.post("/login", response_model=dict)
def login(credentials: UserLogin, db: Session = Depends(get_db)):
    """Login with email and password"""
    return authenticate_user(db, credentials.email, credentials.password)

@router.post("/forgot-password", response_model=dict)
def forgot_password(request: PasswordResetRequest, db: Session = Depends(get_db)):
    """Request password reset"""
    return request_password_reset(db, request.email)

@router.post("/reset-password", response_model=dict)
def reset_password_endpoint(reset_data: PasswordReset, db: Session = Depends(get_db)):
    """Reset password using token"""
    return reset_password(db, reset_data.token, reset_data.new_password)

@router.post("/change-password", response_model=dict)
def change_password_endpoint(
    password_data: PasswordChange,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Change password for logged-in user"""
    return change_password(db, current_user, password_data.current_password, password_data.new_password)

@router.get("/me", response_model=UserResponse)
def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Get current user information"""
    return current_user
