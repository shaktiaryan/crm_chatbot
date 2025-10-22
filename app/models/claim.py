"""
Claim model for insurance CRM system.
"""

from datetime import datetime, date
from typing import Optional
from sqlalchemy import Column, Integer, String, DateTime, Date, Text, Enum as SQLEnum, Numeric, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from pydantic import BaseModel, ConfigDict
from enum import Enum
from .database import Base


class ClaimStatus(str, Enum):
    SUBMITTED = "submitted"
    UNDER_REVIEW = "under_review"
    INVESTIGATING = "investigating"
    APPROVED = "approved"
    DENIED = "denied"
    CLOSED = "closed"
    PENDING_DOCS = "pending_docs"
    PENDING_PAYMENT = "pending_payment"


class ClaimType(str, Enum):
    ACCIDENT = "accident"
    THEFT = "theft"
    FIRE = "fire"
    FLOOD = "flood"
    MEDICAL = "medical"
    LIABILITY = "liability"
    PROPERTY_DAMAGE = "property_damage"
    VANDALISM = "vandalism"
    WEATHER = "weather"
    OTHER = "other"


class ClaimPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


# SQLAlchemy Model
class Claim(Base):
    __tablename__ = "claims"

    id = Column(Integer, primary_key=True, index=True)
    claim_number = Column(String(50), unique=True, index=True, nullable=False)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    policy_id = Column(Integer, ForeignKey("policies.id"), nullable=False)
    
    # Claim Details
    type = Column(SQLEnum(ClaimType), nullable=False)
    status = Column(SQLEnum(ClaimStatus), default=ClaimStatus.SUBMITTED, nullable=False)
    priority = Column(SQLEnum(ClaimPriority), default=ClaimPriority.MEDIUM, nullable=False)
    
    # Incident Information
    incident_date = Column(Date, nullable=False)
    incident_description = Column(Text, nullable=False)
    incident_location = Column(String(500), nullable=True)
    
    # Financial Information
    claimed_amount = Column(Numeric(15, 2), nullable=False)
    approved_amount = Column(Numeric(15, 2), nullable=True)
    deductible_amount = Column(Numeric(10, 2), nullable=True)
    settlement_amount = Column(Numeric(15, 2), nullable=True)
    
    # Processing Information
    adjuster_name = Column(String(100), nullable=True)
    adjuster_phone = Column(String(20), nullable=True)
    adjuster_email = Column(String(255), nullable=True)
    
    # Investigation
    police_report_number = Column(String(50), nullable=True)
    witness_names = Column(Text, nullable=True)
    photos_available = Column(Boolean, default=False, nullable=False)
    
    # Notes and Communication
    internal_notes = Column(Text, nullable=True)
    customer_communication = Column(Text, nullable=True)
    
    # Important Dates
    reported_date = Column(Date, nullable=False)
    review_date = Column(Date, nullable=True)
    settlement_date = Column(Date, nullable=True)
    closed_date = Column(Date, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    customer = relationship("Customer", back_populates="claims")
    policy = relationship("Policy", back_populates="claims")
    documents = relationship("Document", back_populates="claim")


# Pydantic Schemas
class ClaimBase(BaseModel):
    claim_number: str
    customer_id: int
    policy_id: int
    type: ClaimType
    status: ClaimStatus = ClaimStatus.SUBMITTED
    priority: ClaimPriority = ClaimPriority.MEDIUM
    incident_date: date
    incident_description: str
    incident_location: Optional[str] = None
    claimed_amount: float
    approved_amount: Optional[float] = None
    deductible_amount: Optional[float] = None
    settlement_amount: Optional[float] = None
    adjuster_name: Optional[str] = None
    adjuster_phone: Optional[str] = None
    adjuster_email: Optional[str] = None
    police_report_number: Optional[str] = None
    witness_names: Optional[str] = None
    photos_available: bool = False
    internal_notes: Optional[str] = None
    customer_communication: Optional[str] = None
    reported_date: date
    review_date: Optional[date] = None
    settlement_date: Optional[date] = None
    closed_date: Optional[date] = None


class ClaimCreate(ClaimBase):
    pass


class ClaimUpdate(BaseModel):
    claim_number: Optional[str] = None
    customer_id: Optional[int] = None
    policy_id: Optional[int] = None
    type: Optional[ClaimType] = None
    status: Optional[ClaimStatus] = None
    priority: Optional[ClaimPriority] = None
    incident_date: Optional[date] = None
    incident_description: Optional[str] = None
    incident_location: Optional[str] = None
    claimed_amount: Optional[float] = None
    approved_amount: Optional[float] = None
    deductible_amount: Optional[float] = None
    settlement_amount: Optional[float] = None
    adjuster_name: Optional[str] = None
    adjuster_phone: Optional[str] = None
    adjuster_email: Optional[str] = None
    police_report_number: Optional[str] = None
    witness_names: Optional[str] = None
    photos_available: Optional[bool] = None
    internal_notes: Optional[str] = None
    customer_communication: Optional[str] = None
    reported_date: Optional[date] = None
    review_date: Optional[date] = None
    settlement_date: Optional[date] = None
    closed_date: Optional[date] = None


class ClaimResponse(ClaimBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    created_at: datetime
    updated_at: datetime


# Dummy Data Examples
DUMMY_CLAIMS = [
    {
        "id": 1,
        "claim_number": "CLM-2024-001",
        "customer_id": 1,  # John Smith
        "policy_id": 1,    # Auto policy
        "type": ClaimType.ACCIDENT,
        "status": ClaimStatus.CLOSED,
        "priority": ClaimPriority.MEDIUM,
        "incident_date": date(2024, 8, 15),
        "incident_description": "Rear-end collision at intersection of Main St and 5th Ave. Other driver ran red light.",
        "incident_location": "Main St & 5th Ave, New York, NY",
        "claimed_amount": 8500.00,
        "approved_amount": 7800.00,
        "deductible_amount": 500.00,
        "settlement_amount": 7300.00,
        "adjuster_name": "Jennifer Adams",
        "adjuster_phone": "+1-555-ADJ1",
        "adjuster_email": "j.adams@insurance.com",
        "police_report_number": "NYPD-2024-081501",
        "witness_names": "Susan Miller, Bob Wilson",
        "photos_available": True,
        "internal_notes": "Clear liability on other driver. Police report supports our insured.",
        "customer_communication": "Settlement check issued on 9/15/2024.",
        "reported_date": date(2024, 8, 15),
        "review_date": date(2024, 8, 20),
        "settlement_date": date(2024, 9, 15),
        "closed_date": date(2024, 9, 20),
        "created_at": datetime(2024, 8, 15, 14, 30),
        "updated_at": datetime(2024, 9, 20, 10, 15)
    },
    {
        "id": 2,
        "claim_number": "CLM-2024-002",
        "customer_id": 1,  # John Smith
        "policy_id": 2,    # Home policy
        "type": ClaimType.FIRE,
        "status": ClaimStatus.APPROVED,
        "priority": ClaimPriority.HIGH,
        "incident_date": date(2024, 9, 10),
        "incident_description": "Kitchen fire caused by faulty electrical wiring. Damage to kitchen and adjacent dining room.",
        "incident_location": "123 Main Street, Apt 4B, New York, NY",
        "claimed_amount": 45000.00,
        "approved_amount": 42000.00,
        "deductible_amount": 1000.00,
        "settlement_amount": 41000.00,
        "adjuster_name": "Michael Torres",
        "adjuster_phone": "+1-555-ADJ2",
        "adjuster_email": "m.torres@insurance.com",
        "photos_available": True,
        "internal_notes": "Fire department report confirms electrical fault. No negligence on insured's part.",
        "customer_communication": "Approved for full coverage minus deductible. Settlement processing.",
        "reported_date": date(2024, 9, 11),
        "review_date": date(2024, 9, 15),
        "settlement_date": date(2024, 10, 10),
        "created_at": datetime(2024, 9, 11, 8, 45),
        "updated_at": datetime(2024, 10, 10, 16, 20)
    },
    {
        "id": 3,
        "claim_number": "CLM-2024-003",
        "customer_id": 2,  # Maria Garcia
        "policy_id": 3,    # Life policy
        "type": ClaimType.MEDICAL,
        "status": ClaimStatus.UNDER_REVIEW,
        "priority": ClaimPriority.MEDIUM,
        "incident_date": date(2024, 10, 1),
        "incident_description": "Routine medical examination revealed pre-existing condition requiring treatment.",
        "claimed_amount": 5000.00,
        "adjuster_name": "Lisa Rodriguez",
        "adjuster_phone": "+1-555-ADJ3",
        "adjuster_email": "l.rodriguez@insurance.com",
        "internal_notes": "Reviewing medical records to determine coverage eligibility.",
        "customer_communication": "Medical records requested. Review in progress.",
        "reported_date": date(2024, 10, 5),
        "review_date": date(2024, 10, 8),
        "created_at": datetime(2024, 10, 5, 11, 20),
        "updated_at": datetime(2024, 10, 18, 9, 30)
    },
    {
        "id": 4,
        "claim_number": "CLM-2024-004",
        "customer_id": 3,  # TechStartup Inc.
        "policy_id": 4,    # Business policy
        "type": ClaimType.LIABILITY,
        "status": ClaimStatus.INVESTIGATING,
        "priority": ClaimPriority.HIGH,
        "incident_date": date(2024, 9, 25),
        "incident_description": "Client alleges software bug caused data loss and business interruption.",
        "incident_location": "Client site - Dallas, TX",
        "claimed_amount": 150000.00,
        "adjuster_name": "David Kim",
        "adjuster_phone": "+1-555-ADJ4",
        "adjuster_email": "d.kim@insurance.com",
        "internal_notes": "Technical expert engaged to review code and incident timeline.",
        "customer_communication": "Investigation ongoing. Technical review in progress.",
        "reported_date": date(2024, 9, 28),
        "review_date": date(2024, 10, 2),
        "created_at": datetime(2024, 9, 28, 13, 15),
        "updated_at": datetime(2024, 10, 15, 14, 45)
    },
    {
        "id": 5,
        "claim_number": "CLM-2024-005",
        "customer_id": 5,  # MegaCorp Industries
        "policy_id": 6,    # Umbrella policy
        "type": ClaimType.PROPERTY_DAMAGE,
        "status": ClaimStatus.PENDING_DOCS,
        "priority": ClaimPriority.URGENT,
        "incident_date": date(2024, 10, 12),
        "incident_description": "Warehouse fire caused significant inventory and equipment damage.",
        "incident_location": "Warehouse District, Chicago, IL",
        "claimed_amount": 2500000.00,
        "adjuster_name": "Patricia Chen",
        "adjuster_phone": "+1-555-ADJ5",
        "adjuster_email": "p.chen@insurance.com",
        "photos_available": True,
        "internal_notes": "Large loss - multiple adjusters assigned. Waiting for fire department report.",
        "customer_communication": "Additional documentation requested for inventory valuation.",
        "reported_date": date(2024, 10, 13),
        "review_date": date(2024, 10, 15),
        "created_at": datetime(2024, 10, 13, 7, 30),
        "updated_at": datetime(2024, 10, 19, 11, 0)
    }
]