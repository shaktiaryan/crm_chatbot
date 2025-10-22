"""
Audit log model for insurance CRM system.
"""

from datetime import datetime
from typing import Optional
from sqlalchemy import Column, Integer, String, DateTime, Text, Enum as SQLEnum, ForeignKey, JSON
from sqlalchemy.orm import relationship
from pydantic import BaseModel, ConfigDict
from enum import Enum
from .database import Base


class AuditAction(str, Enum):
    CREATE = "create"
    READ = "read"
    UPDATE = "update"
    DELETE = "delete"
    LOGIN = "login"
    LOGOUT = "logout"
    EXPORT = "export"
    IMPORT = "import"
    APPROVE = "approve"
    REJECT = "reject"
    ESCALATE = "escalate"


class AuditEntityType(str, Enum):
    USER = "user"
    CUSTOMER = "customer"
    POLICY = "policy"
    CLAIM = "claim"
    DOCUMENT = "document"
    CHAT_SESSION = "chat_session"
    CHAT_MESSAGE = "chat_message"
    SYSTEM = "system"


class AuditSeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


# SQLAlchemy Model
class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    
    # Actor Information
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    ip_address = Column(String(45), nullable=True)  # IPv6 compatible
    user_agent = Column(String(500), nullable=True)
    session_id = Column(String(100), nullable=True)
    
    # Action Information
    action = Column(SQLEnum(AuditAction), nullable=False)
    entity_type = Column(SQLEnum(AuditEntityType), nullable=False)
    entity_id = Column(String(50), nullable=True)  # ID of the affected entity
    entity_name = Column(String(255), nullable=True)  # Name/title of affected entity
    
    # Details
    description = Column(Text, nullable=False)
    old_values = Column(JSON, nullable=True)  # Previous state for updates
    new_values = Column(JSON, nullable=True)  # New state for updates
    additional_data = Column(JSON, nullable=True)  # Extra context data
    
    # Metadata
    severity = Column(SQLEnum(AuditSeverity), default=AuditSeverity.LOW, nullable=False)
    module = Column(String(100), nullable=True)  # Which part of system
    endpoint = Column(String(255), nullable=True)  # API endpoint if applicable
    
    # Success/Failure
    success = Column(String(10), default="true", nullable=False)  # "true", "false"
    error_message = Column(Text, nullable=True)
    
    # Timestamps
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="audit_logs")


# Pydantic Schemas
class AuditLogBase(BaseModel):
    user_id: Optional[int] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    session_id: Optional[str] = None
    action: AuditAction
    entity_type: AuditEntityType
    entity_id: Optional[str] = None
    entity_name: Optional[str] = None
    description: str
    old_values: Optional[dict] = None
    new_values: Optional[dict] = None
    additional_data: Optional[dict] = None
    severity: AuditSeverity = AuditSeverity.LOW
    module: Optional[str] = None
    endpoint: Optional[str] = None
    success: str = "true"
    error_message: Optional[str] = None


class AuditLogCreate(AuditLogBase):
    pass


class AuditLogResponse(AuditLogBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    timestamp: datetime
    created_at: datetime


# Dummy Data Examples
DUMMY_AUDIT_LOGS = [
    {
        "id": 1,
        "user_id": 1,  # Admin
        "ip_address": "192.168.1.100",
        "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "session_id": "sess_2024_10_19_001",
        "action": AuditAction.LOGIN,
        "entity_type": AuditEntityType.USER,
        "entity_id": "1",
        "entity_name": "admin",
        "description": "User admin logged into the system",
        "additional_data": {"login_method": "username_password", "remember_me": True},
        "severity": AuditSeverity.LOW,
        "module": "authentication",
        "endpoint": "/api/auth/login",
        "success": "true",
        "timestamp": datetime(2024, 10, 19, 8, 30, 0),
        "created_at": datetime(2024, 10, 19, 8, 30, 0)
    },
    {
        "id": 2,
        "user_id": 3,  # Mike Chen
        "ip_address": "192.168.1.105",
        "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "session_id": "sess_2024_10_19_002",
        "action": AuditAction.UPDATE,
        "entity_type": AuditEntityType.CLAIM,
        "entity_id": "1",
        "entity_name": "CLM-2024-001",
        "description": "Updated claim status from 'approved' to 'closed'",
        "old_values": {"status": "approved", "settlement_amount": None},
        "new_values": {"status": "closed", "settlement_amount": 7300.00},
        "additional_data": {"settlement_date": "2024-09-15", "payment_method": "direct_deposit"},
        "severity": AuditSeverity.MEDIUM,
        "module": "claims",
        "endpoint": "/api/claims/1",
        "success": "true",
        "timestamp": datetime(2024, 9, 20, 10, 15, 30),
        "created_at": datetime(2024, 9, 20, 10, 15, 30)
    },
    {
        "id": 3,
        "user_id": 2,  # Sarah Johnson
        "ip_address": "192.168.1.103",
        "user_agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
        "session_id": "sess_2024_10_18_003",
        "action": AuditAction.CREATE,
        "entity_type": AuditEntityType.CUSTOMER,
        "entity_id": "4",
        "entity_name": "Sarah Wilson",
        "description": "Created new customer record for Sarah Wilson",
        "new_values": {
            "customer_number": "CUST-2024-004",
            "email": "sarah.wilson@email.com",
            "status": "prospect"
        },
        "additional_data": {"source": "social_media", "campaign_id": "SM_2024_Q4"},
        "severity": AuditSeverity.LOW,
        "module": "customers",
        "endpoint": "/api/customers",
        "success": "true",
        "timestamp": datetime(2024, 10, 1, 14, 20, 45),
        "created_at": datetime(2024, 10, 1, 14, 20, 45)
    },
    {
        "id": 4,
        "user_id": 4,  # Emma Davis
        "ip_address": "192.168.1.108",
        "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "session_id": "sess_2024_10_15_004",
        "action": AuditAction.APPROVE,
        "entity_type": AuditEntityType.POLICY,
        "entity_id": "5",
        "entity_name": "HEALTH-2024-001",
        "description": "Approved health insurance policy after underwriting review",
        "old_values": {"status": "pending", "underwriter": None},
        "new_values": {"status": "approved", "underwriter": "Emma Davis"},
        "additional_data": {
            "risk_score": 30,
            "premium_adjustment": 0,
            "special_conditions": "Standard terms"
        },
        "severity": AuditSeverity.MEDIUM,
        "module": "underwriting",
        "endpoint": "/api/policies/5/approve",
        "success": "true",
        "timestamp": datetime(2024, 10, 15, 16, 30, 20),
        "created_at": datetime(2024, 10, 15, 16, 30, 20)
    },
    {
        "id": 5,
        "user_id": None,  # System action
        "ip_address": "127.0.0.1",
        "user_agent": "Python/FastAPI System Process",
        "action": AuditAction.EXPORT,
        "entity_type": AuditEntityType.SYSTEM,
        "entity_id": "backup_2024_10_19",
        "entity_name": "Daily Database Backup",
        "description": "Automated daily database backup completed successfully",
        "additional_data": {
            "backup_size": "2.5GB",
            "backup_location": "/backups/2024/10/19/",
            "tables_backed_up": 8,
            "compression": "gzip"
        },
        "severity": AuditSeverity.LOW,
        "module": "backup_system",
        "success": "true",
        "timestamp": datetime(2024, 10, 19, 2, 0, 0),
        "created_at": datetime(2024, 10, 19, 2, 0, 0)
    },
    {
        "id": 6,
        "user_id": 3,  # Mike Chen
        "ip_address": "192.168.1.105",
        "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "session_id": "sess_2024_10_17_005",
        "action": AuditAction.READ,
        "entity_type": AuditEntityType.DOCUMENT,
        "entity_id": "2",
        "entity_name": "police_report_NYPD_2024_081501.pdf",
        "description": "Accessed confidential police report document",
        "additional_data": {
            "document_type": "police_report",
            "access_reason": "claim_investigation",
            "claim_id": "1"
        },
        "severity": AuditSeverity.MEDIUM,
        "module": "documents",
        "endpoint": "/api/documents/2/download",
        "success": "true",
        "timestamp": datetime(2024, 10, 17, 11, 45, 15),
        "created_at": datetime(2024, 10, 17, 11, 45, 15)
    },
    {
        "id": 7,
        "user_id": 5,  # Alex Rodriguez (inactive user)
        "ip_address": "192.168.1.110",
        "user_agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
        "session_id": "sess_2024_09_30_006",
        "action": AuditAction.LOGIN,
        "entity_type": AuditEntityType.USER,
        "entity_id": "5",
        "entity_name": "alex.rodriguez",
        "description": "Failed login attempt for inactive user account",
        "additional_data": {"failure_reason": "account_inactive", "attempts": 1},
        "severity": AuditSeverity.HIGH,
        "module": "authentication",
        "endpoint": "/api/auth/login",
        "success": "false",
        "error_message": "Account is inactive. Please contact administrator.",
        "timestamp": datetime(2024, 9, 30, 16, 30, 45),
        "created_at": datetime(2024, 9, 30, 16, 30, 45)
    },
    {
        "id": 8,
        "user_id": 2,  # Sarah Johnson
        "ip_address": "192.168.1.103",
        "user_agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
        "session_id": "sess_2024_10_19_007",
        "action": AuditAction.ESCALATE,
        "entity_type": AuditEntityType.CHAT_SESSION,
        "entity_id": "3",
        "entity_name": "chat_2024_10_17_003",
        "description": "Escalated chat session from AI to human agent due to complex quote request",
        "old_values": {"agent_id": None, "status": "active"},
        "new_values": {"agent_id": 2, "status": "escalated"},
        "additional_data": {
            "escalation_reason": "complex_commercial_quote",
            "ai_confidence": 0.45,
            "customer_type": "business"
        },
        "severity": AuditSeverity.MEDIUM,
        "module": "chat_system",
        "endpoint": "/api/chat/sessions/3/escalate",
        "success": "true",
        "timestamp": datetime(2024, 10, 19, 10, 30, 30),
        "created_at": datetime(2024, 10, 19, 10, 30, 30)
    }
]