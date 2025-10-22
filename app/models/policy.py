"""
Policy model for insurance CRM system.
"""

from datetime import datetime, date
from typing import Optional
from sqlalchemy import Column, Integer, String, DateTime, Date, Text, Enum as SQLEnum, Numeric, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from pydantic import BaseModel, ConfigDict
from enum import Enum
from .database import Base


class PolicyType(str, Enum):
    AUTO = "auto"
    HOME = "home"
    LIFE = "life"
    HEALTH = "health"
    BUSINESS = "business"
    UMBRELLA = "umbrella"
    DISABILITY = "disability"
    TRAVEL = "travel"


class PolicyStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    CANCELLED = "cancelled"
    EXPIRED = "expired"
    PENDING = "pending"
    SUSPENDED = "suspended"


class PaymentFrequency(str, Enum):
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    SEMI_ANNUAL = "semi_annual"
    ANNUAL = "annual"


# SQLAlchemy Model
class Policy(Base):
    __tablename__ = "policies"

    id = Column(Integer, primary_key=True, index=True)
    policy_number = Column(String(50), unique=True, index=True, nullable=False)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    
    # Policy Details
    type = Column(SQLEnum(PolicyType), nullable=False)
    status = Column(SQLEnum(PolicyStatus), default=PolicyStatus.PENDING, nullable=False)
    product_name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    
    # Coverage Details
    coverage_amount = Column(Numeric(15, 2), nullable=False)
    deductible = Column(Numeric(10, 2), nullable=True)
    
    # Premium Information
    premium_amount = Column(Numeric(10, 2), nullable=False)
    payment_frequency = Column(SQLEnum(PaymentFrequency), default=PaymentFrequency.MONTHLY, nullable=False)
    
    # Dates
    effective_date = Column(Date, nullable=False)
    expiration_date = Column(Date, nullable=False)
    renewal_date = Column(Date, nullable=True)
    
    # Underwriting
    underwriter = Column(String(100), nullable=True)
    risk_score = Column(Integer, nullable=True)  # 1-100 scale
    
    # Additional Information
    terms_conditions = Column(Text, nullable=True)
    special_provisions = Column(Text, nullable=True)
    is_auto_renew = Column(Boolean, default=True, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    customer = relationship("Customer", back_populates="policies")
    claims = relationship("Claim", back_populates="policy")
    documents = relationship("Document", back_populates="policy")


# Pydantic Schemas
class PolicyBase(BaseModel):
    policy_number: str
    customer_id: int
    type: PolicyType
    status: PolicyStatus = PolicyStatus.PENDING
    product_name: str
    description: Optional[str] = None
    coverage_amount: float
    deductible: Optional[float] = None
    premium_amount: float
    payment_frequency: PaymentFrequency = PaymentFrequency.MONTHLY
    effective_date: date
    expiration_date: date
    renewal_date: Optional[date] = None
    underwriter: Optional[str] = None
    risk_score: Optional[int] = None
    terms_conditions: Optional[str] = None
    special_provisions: Optional[str] = None
    is_auto_renew: bool = True


class PolicyCreate(PolicyBase):
    pass


class PolicyUpdate(BaseModel):
    policy_number: Optional[str] = None
    customer_id: Optional[int] = None
    type: Optional[PolicyType] = None
    status: Optional[PolicyStatus] = None
    product_name: Optional[str] = None
    description: Optional[str] = None
    coverage_amount: Optional[float] = None
    deductible: Optional[float] = None
    premium_amount: Optional[float] = None
    payment_frequency: Optional[PaymentFrequency] = None
    effective_date: Optional[date] = None
    expiration_date: Optional[date] = None
    renewal_date: Optional[date] = None
    underwriter: Optional[str] = None
    risk_score: Optional[int] = None
    terms_conditions: Optional[str] = None
    special_provisions: Optional[str] = None
    is_auto_renew: Optional[bool] = None


class PolicyResponse(PolicyBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    created_at: datetime
    updated_at: datetime


# Dummy Data Examples
DUMMY_POLICIES = [
    {
        "id": 1,
        "policy_number": "AUTO-2024-001",
        "customer_id": 1,  # John Smith
        "type": PolicyType.AUTO,
        "status": PolicyStatus.ACTIVE,
        "product_name": "Comprehensive Auto Insurance",
        "description": "Full coverage auto insurance with collision and comprehensive",
        "coverage_amount": 100000.00,
        "deductible": 500.00,
        "premium_amount": 1200.00,
        "payment_frequency": PaymentFrequency.MONTHLY,
        "effective_date": date(2024, 1, 1),
        "expiration_date": date(2025, 1, 1),
        "renewal_date": date(2025, 1, 1),
        "underwriter": "Emma Davis",
        "risk_score": 25,
        "terms_conditions": "Standard auto insurance terms and conditions apply.",
        "is_auto_renew": True,
        "created_at": datetime(2024, 1, 15, 11, 0),
        "updated_at": datetime(2024, 10, 1, 9, 30)
    },
    {
        "id": 2,
        "policy_number": "HOME-2024-001",
        "customer_id": 1,  # John Smith
        "type": PolicyType.HOME,
        "status": PolicyStatus.ACTIVE,
        "product_name": "Homeowner's Insurance Premium",
        "description": "Comprehensive homeowner's insurance with extended coverage",
        "coverage_amount": 500000.00,
        "deductible": 1000.00,
        "premium_amount": 1800.00,
        "payment_frequency": PaymentFrequency.ANNUAL,
        "effective_date": date(2024, 2, 1),
        "expiration_date": date(2025, 2, 1),
        "renewal_date": date(2025, 2, 1),
        "underwriter": "Emma Davis",
        "risk_score": 15,
        "terms_conditions": "Premium homeowner's coverage with flood protection.",
        "special_provisions": "Includes jewelry coverage up to $25,000",
        "is_auto_renew": True,
        "created_at": datetime(2024, 1, 28, 14, 30),
        "updated_at": datetime(2024, 10, 5, 16, 15)
    },
    {
        "id": 3,
        "policy_number": "LIFE-2024-001",
        "customer_id": 2,  # Maria Garcia
        "type": PolicyType.LIFE,
        "status": PolicyStatus.ACTIVE,
        "product_name": "Term Life Insurance",
        "description": "20-year term life insurance policy",
        "coverage_amount": 250000.00,
        "premium_amount": 450.00,
        "payment_frequency": PaymentFrequency.QUARTERLY,
        "effective_date": date(2024, 3, 1),
        "expiration_date": date(2044, 3, 1),
        "underwriter": "Mike Chen",
        "risk_score": 20,
        "terms_conditions": "Term life insurance with conversion option.",
        "is_auto_renew": False,
        "created_at": datetime(2024, 2, 25, 10, 45),
        "updated_at": datetime(2024, 9, 20, 11, 20)
    },
    {
        "id": 4,
        "policy_number": "BUS-2024-001",
        "customer_id": 3,  # TechStartup Inc.
        "type": PolicyType.BUSINESS,
        "status": PolicyStatus.ACTIVE,
        "product_name": "Commercial General Liability",
        "description": "General liability insurance for technology companies",
        "coverage_amount": 2000000.00,
        "deductible": 5000.00,
        "premium_amount": 8500.00,
        "payment_frequency": PaymentFrequency.SEMI_ANNUAL,
        "effective_date": date(2024, 4, 1),
        "expiration_date": date(2025, 4, 1),
        "renewal_date": date(2025, 4, 1),
        "underwriter": "Sarah Johnson",
        "risk_score": 35,
        "terms_conditions": "Commercial liability with cyber coverage included.",
        "special_provisions": "Includes product liability and professional indemnity",
        "is_auto_renew": True,
        "created_at": datetime(2024, 3, 15, 9, 20),
        "updated_at": datetime(2024, 10, 10, 8, 45)
    },
    {
        "id": 5,
        "policy_number": "HEALTH-2024-001",
        "customer_id": 4,  # Sarah Wilson (Prospect)
        "type": PolicyType.HEALTH,
        "status": PolicyStatus.PENDING,
        "product_name": "Individual Health Insurance",
        "description": "Comprehensive health insurance with dental and vision",
        "coverage_amount": 50000.00,
        "deductible": 2500.00,
        "premium_amount": 650.00,
        "payment_frequency": PaymentFrequency.MONTHLY,
        "effective_date": date(2024, 11, 1),
        "expiration_date": date(2025, 11, 1),
        "underwriter": "Mike Chen",
        "risk_score": 30,
        "terms_conditions": "Individual health plan with network providers.",
        "is_auto_renew": True,
        "created_at": datetime(2024, 10, 15, 13, 30),
        "updated_at": datetime(2024, 10, 15, 13, 30)
    },
    {
        "id": 6,
        "policy_number": "UMB-2024-001",
        "customer_id": 5,  # MegaCorp Industries
        "type": PolicyType.UMBRELLA,
        "status": PolicyStatus.ACTIVE,
        "product_name": "Corporate Umbrella Policy",
        "description": "Excess liability coverage for large corporations",
        "coverage_amount": 10000000.00,
        "premium_amount": 25000.00,
        "payment_frequency": PaymentFrequency.ANNUAL,
        "effective_date": date(2024, 1, 1),
        "expiration_date": date(2025, 1, 1),
        "renewal_date": date(2025, 1, 1),
        "underwriter": "Sarah Johnson",
        "risk_score": 40,
        "terms_conditions": "Umbrella coverage over primary commercial policies.",
        "special_provisions": "Worldwide coverage included",
        "is_auto_renew": True,
        "created_at": datetime(2024, 1, 10, 15, 0),
        "updated_at": datetime(2024, 10, 1, 12, 30)
    }
]