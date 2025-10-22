"""
User model for authentication and authorization.

# DEMO LOGIN CREDENTIAL (for testing):
#   Email: admin@insurancecrm.com
#   Password: admin123
"""

from datetime import datetime
from typing import Optional
from sqlalchemy import Column, Integer, String, DateTime, Enum as SQLEnum
from sqlalchemy.orm import relationship
from pydantic import BaseModel, EmailStr, ConfigDict
from enum import Enum
from .database import Base


class UserRole(str, Enum):
    ADMIN = "admin"
    AGENT = "agent"
    MANAGER = "manager"
    VIEWER = "viewer"


class UserStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"


# SQLAlchemy Model
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    username = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    role = Column(SQLEnum(UserRole), default=UserRole.AGENT, nullable=False)
    status = Column(SQLEnum(UserStatus), default=UserStatus.ACTIVE, nullable=False)
    phone = Column(String(20), nullable=True)
    department = Column(String(100), nullable=True)
    last_login = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    chat_sessions = relationship("ChatSession", back_populates="agent")
    audit_logs = relationship("AuditLog", back_populates="user")


# Pydantic Schemas
class UserBase(BaseModel):
    email: EmailStr
    username: str
    first_name: str
    last_name: str
    role: UserRole = UserRole.AGENT
    status: UserStatus = UserStatus.ACTIVE
    phone: Optional[str] = None
    department: Optional[str] = None


class UserCreate(UserBase):
    password: str


class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    username: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    role: Optional[UserRole] = None
    status: Optional[UserStatus] = None
    phone: Optional[str] = None
    department: Optional[str] = None


class UserResponse(UserBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    last_login: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime


class UserLogin(BaseModel):
    username: str
    password: str


# Dummy Data Examples
DUMMY_USERS = [
    {
        "id": 1,
        "email": "admin@insurancecrm.com",
        "username": "admin",
        "first_name": "System",
        "last_name": "Administrator",
        "role": UserRole.ADMIN,
        "status": UserStatus.ACTIVE,
        "phone": "+1-555-0001",
        "department": "IT",
        "last_login": datetime(2024, 10, 19, 8, 30),
        "created_at": datetime(2024, 1, 1, 10, 0),
        "updated_at": datetime(2024, 10, 19, 8, 30)
    },
    {
        "id": 2,
        "email": "sarah.johnson@insurancecrm.com",
        "username": "sarah.johnson",
        "first_name": "Sarah",
        "last_name": "Johnson",
        "role": UserRole.MANAGER,
        "status": UserStatus.ACTIVE,
        "phone": "+1-555-0102",
        "department": "Customer Service",
        "last_login": datetime(2024, 10, 19, 9, 15),
        "created_at": datetime(2024, 2, 15, 14, 30),
        "updated_at": datetime(2024, 10, 19, 9, 15)
    },
    {
        "id": 3,
        "email": "mike.chen@insurancecrm.com",
        "username": "mike.chen",
        "first_name": "Mike",
        "last_name": "Chen",
        "role": UserRole.AGENT,
        "status": UserStatus.ACTIVE,
        "phone": "+1-555-0203",
        "department": "Claims",
        "last_login": datetime(2024, 10, 18, 17, 45),
        "created_at": datetime(2024, 3, 20, 9, 0),
        "updated_at": datetime(2024, 10, 18, 17, 45)
    },
    {
        "id": 4,
        "email": "emma.davis@insurancecrm.com",
        "username": "emma.davis",
        "first_name": "Emma",
        "last_name": "Davis",
        "role": UserRole.AGENT,
        "status": UserStatus.ACTIVE,
        "phone": "+1-555-0304",
        "department": "Underwriting",
        "last_login": datetime(2024, 10, 19, 8, 0),
        "created_at": datetime(2024, 4, 10, 11, 20),
        "updated_at": datetime(2024, 10, 19, 8, 0)
    },
    {
        "id": 5,
        "email": "alex.rodriguez@insurancecrm.com",
        "username": "alex.rodriguez",
        "first_name": "Alex",
        "last_name": "Rodriguez",
        "role": UserRole.VIEWER,
        "status": UserStatus.INACTIVE,
        "phone": "+1-555-0405",
        "department": "Audit",
        "last_login": datetime(2024, 9, 30, 16, 30),
        "created_at": datetime(2024, 5, 5, 13, 45),
        "updated_at": datetime(2024, 9, 30, 16, 30)
    }
]