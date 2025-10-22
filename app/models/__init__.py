"""
Database models for AI-powered insurance CRM system.
"""

from .user import User, UserRole, UserStatus, UserCreate, UserUpdate, UserResponse, DUMMY_USERS
from .customer import Customer, CustomerType, CustomerStatus, CustomerCreate, CustomerUpdate, CustomerResponse, DUMMY_CUSTOMERS
from .policy import Policy, PolicyType, PolicyStatus, PaymentFrequency, PolicyCreate, PolicyUpdate, PolicyResponse, DUMMY_POLICIES
from .claim import Claim, ClaimType, ClaimStatus, ClaimPriority, ClaimCreate, ClaimUpdate, ClaimResponse, DUMMY_CLAIMS
from .chat import ChatSession, ChatMessage, ChatSessionStatus, ChatMessageType, ChatSentiment, ChatSessionCreate, ChatSessionUpdate, ChatSessionResponse, ChatMessageCreate, ChatMessageResponse, DUMMY_CHAT_SESSIONS, DUMMY_CHAT_MESSAGES
from .document import Document, DocumentType, DocumentStatus, DocumentCreate, DocumentUpdate, DocumentResponse, DUMMY_DOCUMENTS
from .audit import AuditLog, AuditAction, AuditEntityType, AuditSeverity, AuditLogCreate, AuditLogResponse, DUMMY_AUDIT_LOGS
from .database import Base, engine, SessionLocal, get_db

__all__ = [
    # SQLAlchemy Models
    "User",
    "Customer", 
    "Policy",
    "Claim",
    "ChatSession",
    "ChatMessage",
    "Document",
    "AuditLog",
    
    # Enums
    "UserRole",
    "UserStatus",
    "CustomerType",
    "CustomerStatus",
    "PolicyType",
    "PolicyStatus",
    "PaymentFrequency",
    "ClaimType",
    "ClaimStatus",
    "ClaimPriority",
    "ChatSessionStatus",
    "ChatMessageType",
    "ChatSentiment",
    "DocumentType",
    "DocumentStatus",
    "AuditAction",
    "AuditEntityType",
    "AuditSeverity",
    
    # Pydantic Schemas
    "UserCreate",
    "UserUpdate",
    "UserResponse",
    "CustomerCreate",
    "CustomerUpdate",
    "CustomerResponse",
    "PolicyCreate",
    "PolicyUpdate",
    "PolicyResponse",
    "ClaimCreate",
    "ClaimUpdate",
    "ClaimResponse",
    "ChatSessionCreate",
    "ChatSessionUpdate",
    "ChatSessionResponse",
    "ChatMessageCreate",
    "ChatMessageResponse",
    "DocumentCreate",
    "DocumentUpdate",
    "DocumentResponse",
    "AuditLogCreate",
    "AuditLogResponse",
    
    # Database
    "Base",
    "engine",
    "SessionLocal",
    "get_db",
    
    # Dummy Data
    "DUMMY_USERS",
    "DUMMY_CUSTOMERS",
    "DUMMY_POLICIES",
    "DUMMY_CLAIMS",
    "DUMMY_CHAT_SESSIONS",
    "DUMMY_CHAT_MESSAGES",
    "DUMMY_DOCUMENTS",
    "DUMMY_AUDIT_LOGS"
]