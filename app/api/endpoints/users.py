"""
User management endpoints for AI-powered insurance CRM system.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.models import (
    User, UserCreate, UserUpdate, UserResponse, UserRole, UserStatus,
    AuditLog, AuditAction, AuditEntityType
)
from app.models.database import get_db
from app.core.security import get_current_user, get_password_hash

router = APIRouter()


def create_audit_log(db: Session, user_id: int, action: str, entity_id: str = None, details: str = "", success: bool = True, old_values: dict = None, new_values: dict = None):
    """Create audit log entry for user operations."""
    audit_log = AuditLog(
        user_id=user_id,
        action=AuditAction(action),
        entity_type=AuditEntityType.USER,
        entity_id=entity_id,
        description=details,
        old_values=old_values,
        new_values=new_values,
        success="true" if success else "false",
        module="users",
        endpoint="/api/users"
    )
    db.add(audit_log)
    db.commit()


@router.get("/", response_model=List[UserResponse])
async def get_users(
    skip: int = Query(0, ge=0, description="Number of users to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of users to return"),
    role: Optional[UserRole] = Query(None, description="Filter by user role"),
    status: Optional[UserStatus] = Query(None, description="Filter by user status"),
    department: Optional[str] = Query(None, description="Filter by department"),
    search: Optional[str] = Query(None, description="Search by name or email"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> List[UserResponse]:
    """Get users with optional filtering and pagination (admin/manager only)."""
    
    # Check permissions
    if current_user.role.value not in ["admin", "manager"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to list users"
        )
    
    # Build query
    query = db.query(User)
    
    # Apply filters
    if role:
        query = query.filter(User.role == role)
    
    if status:
        query = query.filter(User.status == status)
    
    if department:
        query = query.filter(User.department.ilike(f"%{department}%"))
    
    if search:
        search_filter = f"%{search}%"
        query = query.filter(
            (User.first_name.ilike(search_filter)) |
            (User.last_name.ilike(search_filter)) |
            (User.email.ilike(search_filter)) |
            (User.username.ilike(search_filter))
        )
    
    # Apply pagination
    users = query.offset(skip).limit(limit).all()
    
    # Log the read operation
    create_audit_log(
        db, 
        current_user.id, 
        "read", 
        details=f"Retrieved {len(users)} users with filters"
    )
    
    return [UserResponse.model_validate(user) for user in users]


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> UserResponse:
    """Get specific user by ID."""
    
    # Check permissions - users can only view their own profile unless admin/manager
    if (current_user.id != user_id and 
        current_user.role.value not in ["admin", "manager"]):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to view this user"
        )
    
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID {user_id} not found"
        )
    
    # Log the read operation
    create_audit_log(
        db, 
        current_user.id, 
        "read", 
        str(user.id),
        f"Retrieved user: {user.username}"
    )
    
    return UserResponse.model_validate(user)


@router.post("/", response_model=UserResponse)
async def create_user(
    user_data: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> UserResponse:
    """Create a new user (admin only)."""
    
    # Check admin permissions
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
        "create", 
        str(db_user.id),
        f"Created new user: {db_user.username}",
        new_values={
            "username": db_user.username,
            "email": db_user.email,
            "role": db_user.role.value,
            "department": db_user.department
        }
    )
    
    return UserResponse.model_validate(db_user)


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    user_data: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> UserResponse:
    """Update an existing user."""
    
    # Check permissions
    if (current_user.id != user_id and 
        current_user.role.value not in ["admin", "manager"]):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to update this user"
        )
    
    # Get existing user
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID {user_id} not found"
        )
    
    # Store old values for audit log
    old_values = {
        "email": user.email,
        "role": user.role.value,
        "status": user.status.value,
        "department": user.department
    }
    
    # Update user fields
    update_data = user_data.model_dump(exclude_unset=True)
    
    # Only admins can change role and status
    if current_user.role.value != "admin":
        update_data.pop("role", None)
        update_data.pop("status", None)
    
    for field, value in update_data.items():
        setattr(user, field, value)
    
    db.commit()
    db.refresh(user)
    
    # Store new values for audit log
    new_values = {
        "email": user.email,
        "role": user.role.value,
        "status": user.status.value,
        "department": user.department
    }
    
    # Log the update
    create_audit_log(
        db, 
        current_user.id, 
        "update", 
        str(user.id),
        f"Updated user: {user.username}",
        old_values=old_values,
        new_values=new_values
    )
    
    return UserResponse.model_validate(user)


@router.post("/{user_id}/deactivate")
async def deactivate_user(
    user_id: int,
    reason: Optional[str] = Query(None, description="Reason for deactivation"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> dict:
    """Deactivate a user account (admin only)."""
    
    # Check admin permissions
    if current_user.role.value != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only administrators can deactivate users"
        )
    
    # Cannot deactivate yourself
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot deactivate your own account"
        )
    
    # Get existing user
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID {user_id} not found"
        )
    
    if user.status == UserStatus.INACTIVE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User is already inactive"
        )
    
    # Update user status
    old_status = user.status.value
    user.status = UserStatus.INACTIVE
    db.commit()
    
    # Log the deactivation
    create_audit_log(
        db, 
        current_user.id, 
        "update", 
        str(user.id),
        f"Deactivated user: {user.username}. Reason: {reason or 'Not specified'}",
        old_values={"status": old_status},
        new_values={"status": user.status.value}
    )
    
    return {
        "message": f"User {user.username} has been deactivated",
        "user_id": user.id,
        "username": user.username,
        "status": user.status.value,
        "reason": reason
    }


@router.post("/{user_id}/activate")
async def activate_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> dict:
    """Activate a user account (admin only)."""
    
    # Check admin permissions
    if current_user.role.value != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only administrators can activate users"
        )
    
    # Get existing user
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID {user_id} not found"
        )
    
    if user.status == UserStatus.ACTIVE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User is already active"
        )
    
    # Update user status
    old_status = user.status.value
    user.status = UserStatus.ACTIVE
    db.commit()
    
    # Log the activation
    create_audit_log(
        db, 
        current_user.id, 
        "update", 
        str(user.id),
        f"Activated user: {user.username}",
        old_values={"status": old_status},
        new_values={"status": user.status.value}
    )
    
    return {
        "message": f"User {user.username} has been activated",
        "user_id": user.id,
        "username": user.username,
        "status": user.status.value
    }


@router.get("/roles/summary")
async def get_user_roles_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get summary of users by role (admin/manager only)."""
    
    # Check permissions
    if current_user.role.value not in ["admin", "manager"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to view user statistics"
        )
    
    # Get user counts by role and status
    from sqlalchemy import func
    
    role_summary = db.query(
        User.role,
        User.status,
        func.count(User.id).label('count')
    ).group_by(User.role, User.status).all()
    
    # Log the read operation
    create_audit_log(
        db, 
        current_user.id, 
        "read", 
        details="Retrieved user roles summary"
    )
    
    # Format the results
    summary = {}
    for role, user_status, count in role_summary:
        if role.value not in summary:
            summary[role.value] = {}
        summary[role.value][user_status.value] = count
    
    return {
        "role_summary": summary,
        "total_users": sum(count for _, _, count in role_summary)
    }