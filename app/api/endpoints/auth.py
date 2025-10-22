"""
Authentication endpoints for AI-powered insurance CRM system.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta, datetime
from typing import Dict, Any

from app.models import User, UserCreate, UserResponse, UserStatus, AuditLog, AuditAction, AuditEntityType
from app.models.database import get_db
from app.core.security import verify_password, get_password_hash, create_access_token, get_current_user
from app.core.config import settings

router = APIRouter()


def authenticate_user(db: Session, username: str, password: str) -> User | None:
    """Authenticate user by username/email and password."""
    user = db.query(User).filter(
        (User.username == username) | (User.email == username)
    ).first()
    
    if not user:
        return None
    
    if not verify_password(password, user.hashed_password):
        return None
    
    return user


def create_audit_log(db: Session, user_id: int = None, action: str = "login", success: bool = True, details: str = "", ip_address: str = None):
    """Create audit log entry for authentication events."""
    audit_log = AuditLog(
        user_id=user_id,
        ip_address=ip_address,
        action=AuditAction(action),
        entity_type=AuditEntityType.USER,
        entity_id=str(user_id) if user_id else None,
        description=details,
        success="true" if success else "false",
        module="authentication",
        endpoint="/api/auth/" + action
    )
    db.add(audit_log)
    db.commit()


@router.post("/login")
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """Authenticate user and return access token."""
    
    # Authenticate user
    user = authenticate_user(db, form_data.username, form_data.password)
    
    if not user:
        # Log failed login attempt
        create_audit_log(
            db, 
            action="login", 
            success=False, 
            details=f"Failed login attempt for username: {form_data.username}"
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Check if user account is active
    if user.status != UserStatus.ACTIVE:
        create_audit_log(
            db, 
            user.id, 
            action="login", 
            success=False, 
            details=f"Login attempt for inactive user: {user.username}"
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is inactive. Please contact administrator."
        )
    
    # Update last login timestamp
    user.last_login = datetime.utcnow()
    db.commit()
    
    # Create access token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={
            "sub": user.username,
            "email": user.email,
            "user_id": user.id,
            "role": user.role.value,
            "full_name": f"{user.first_name} {user.last_name}"
        },
        expires_delta=access_token_expires
    )
    
    # Log successful login
    create_audit_log(
        db, 
        user.id, 
        action="login", 
        success=True, 
        details=f"User {user.username} logged in successfully"
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "full_name": f"{user.first_name} {user.last_name}",
            "role": user.role.value,
            "department": user.department
        }
    }


@router.post("/register", response_model=UserResponse)
async def register(
    user_data: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> UserResponse:
    """Register a new user (admin only)."""
    
    # Check if current user is admin
    if current_user.role.value != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only administrators can create new users"
        )
    
    # Check if username or email already exists
    existing_user = db.query(User).filter(
        (User.username == user_data.username) | (User.email == user_data.email)
    ).first()
    
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username or email already registered"
        )
    
    # Create new user
    hashed_password = get_password_hash(user_data.password)
    db_user = User(
        email=user_data.email,
        username=user_data.username,
        hashed_password=hashed_password,
        first_name=user_data.first_name,
        last_name=user_data.last_name,
        role=user_data.role,
        status=user_data.status,
        phone=user_data.phone,
        department=user_data.department
    )
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    # Log user creation
    create_audit_log(
        db, 
        current_user.id, 
        action="create", 
        success=True, 
        details=f"Created new user: {db_user.username}"
    )
    
    return UserResponse.model_validate(db_user)


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_user)
) -> UserResponse:
    """Get current authenticated user information."""
    return UserResponse.model_validate(current_user)


@router.post("/refresh")
async def refresh_token(
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """Refresh access token for authenticated user."""
    
    # Create new access token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={
            "sub": current_user.username,
            "email": current_user.email,
            "user_id": current_user.id,
            "role": current_user.role.value,
            "full_name": f"{current_user.first_name} {current_user.last_name}"
        },
        expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    }


@router.post("/logout")
async def logout(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Dict[str, str]:
    """Logout user and log the event."""
    
    # Log logout event
    create_audit_log(
        db, 
        current_user.id, 
        action="logout", 
        success=True, 
        details=f"User {current_user.username} logged out"
    )
    
    return {"message": "Successfully logged out"}


@router.post("/change-password")
async def change_password(
    current_password: str,
    new_password: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Dict[str, str]:
    """Change user password."""
    
    # Verify current password
    if not verify_password(current_password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect"
        )
    
    # Update password
    current_user.hashed_password = get_password_hash(new_password)
    current_user.updated_at = datetime.utcnow()
    db.commit()
    
    # Log password change
    create_audit_log(
        db, 
        current_user.id, 
        action="update", 
        success=True, 
        details=f"Password changed for user: {current_user.username}"
    )
    
    return {"message": "Password changed successfully"}