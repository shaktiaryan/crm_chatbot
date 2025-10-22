"""
Customer model for insurance CRM system.
"""

from datetime import datetime, date
from typing import Optional
from sqlalchemy import Column, Integer, String, DateTime, Date, Text, Enum as SQLEnum, Numeric, Boolean
from sqlalchemy.orm import relationship
from pydantic import BaseModel, EmailStr, ConfigDict
from enum import Enum
from .database import Base


class CustomerStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"
    PROSPECT = "prospect"


class CustomerType(str, Enum):
    INDIVIDUAL = "individual"
    BUSINESS = "business"
    CORPORATE = "corporate"


# SQLAlchemy Model
class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    customer_number = Column(String(50), unique=True, index=True, nullable=False)
    type = Column(SQLEnum(CustomerType), nullable=False)
    status = Column(SQLEnum(CustomerStatus), default=CustomerStatus.PROSPECT, nullable=False)
    
    # Personal Information
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    date_of_birth = Column(Date, nullable=True)
    ssn = Column(String(11), nullable=True)  # XXX-XX-XXXX format
    
    # Contact Information
    email = Column(String(255), index=True, nullable=False)
    phone_primary = Column(String(20), nullable=False)
    phone_secondary = Column(String(20), nullable=True)
    
    # Address Information
    address_line1 = Column(String(255), nullable=False)
    address_line2 = Column(String(255), nullable=True)
    city = Column(String(100), nullable=False)
    state = Column(String(50), nullable=False)
    zip_code = Column(String(10), nullable=False)
    country = Column(String(50), default="USA", nullable=False)
    
    # Business Information (for business customers)
    business_name = Column(String(255), nullable=True)
    tax_id = Column(String(20), nullable=True)
    industry = Column(String(100), nullable=True)
    annual_revenue = Column(Numeric(15, 2), nullable=True)
    
    # CRM Information
    source = Column(String(100), nullable=True)  # How they found us
    preferred_contact_method = Column(String(20), default="email", nullable=False)
    notes = Column(Text, nullable=True)
    is_vip = Column(Boolean, default=False, nullable=False)
    credit_score = Column(Integer, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    policies = relationship("Policy", back_populates="customer")
    claims = relationship("Claim", back_populates="customer")
    chat_sessions = relationship("ChatSession", back_populates="customer")
    documents = relationship("Document", back_populates="customer")


# Pydantic Schemas
class CustomerBase(BaseModel):
    customer_number: str
    type: CustomerType
    status: CustomerStatus = CustomerStatus.PROSPECT
    first_name: str
    last_name: str
    date_of_birth: Optional[date] = None
    ssn: Optional[str] = None
    email: EmailStr
    phone_primary: str
    phone_secondary: Optional[str] = None
    address_line1: str
    address_line2: Optional[str] = None
    city: str
    state: str
    zip_code: str
    country: str = "USA"
    business_name: Optional[str] = None
    tax_id: Optional[str] = None
    industry: Optional[str] = None
    annual_revenue: Optional[float] = None
    source: Optional[str] = None
    preferred_contact_method: str = "email"
    notes: Optional[str] = None
    is_vip: bool = False
    credit_score: Optional[int] = None


class CustomerCreate(CustomerBase):
    pass


class CustomerUpdate(BaseModel):
    customer_number: Optional[str] = None
    type: Optional[CustomerType] = None
    status: Optional[CustomerStatus] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    date_of_birth: Optional[date] = None
    ssn: Optional[str] = None
    email: Optional[EmailStr] = None
    phone_primary: Optional[str] = None
    phone_secondary: Optional[str] = None
    address_line1: Optional[str] = None
    address_line2: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    country: Optional[str] = None
    business_name: Optional[str] = None
    tax_id: Optional[str] = None
    industry: Optional[str] = None
    annual_revenue: Optional[float] = None
    source: Optional[str] = None
    preferred_contact_method: Optional[str] = None
    notes: Optional[str] = None
    is_vip: Optional[bool] = None
    credit_score: Optional[int] = None


class CustomerResponse(CustomerBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    created_at: datetime
    updated_at: datetime


# Dummy Data Examples
DUMMY_CUSTOMERS = [
    {
        "id": 1,
        "customer_number": "CUST-2024-001",
        "type": CustomerType.INDIVIDUAL,
        "status": CustomerStatus.ACTIVE,
        "first_name": "John",
        "last_name": "Smith",
        "date_of_birth": date(1985, 6, 15),
        "ssn": "123-45-6789",
        "email": "john.smith@email.com",
        "phone_primary": "+1-555-1001",
        "phone_secondary": "+1-555-1002",
        "address_line1": "123 Main Street",
        "address_line2": "Apt 4B",
        "city": "New York",
        "state": "NY",
        "zip_code": "10001",
        "country": "USA",
        "source": "Website",
        "preferred_contact_method": "email",
        "notes": "Excellent payment history. Preferred customer.",
        "is_vip": True,
        "credit_score": 750,
        "created_at": datetime(2024, 1, 15, 10, 30),
        "updated_at": datetime(2024, 10, 18, 14, 20)
    },
    {
        "id": 2,
        "customer_number": "CUST-2024-002",
        "type": CustomerType.INDIVIDUAL,
        "status": CustomerStatus.ACTIVE,
        "first_name": "Maria",
        "last_name": "Garcia",
        "date_of_birth": date(1990, 3, 22),
        "ssn": "987-65-4321",
        "email": "maria.garcia@email.com",
        "phone_primary": "+1-555-2001",
        "address_line1": "456 Oak Avenue",
        "city": "Los Angeles",
        "state": "CA",
        "zip_code": "90210",
        "country": "USA",
        "source": "Referral",
        "preferred_contact_method": "phone",
        "notes": "New customer, excellent credit profile.",
        "is_vip": False,
        "credit_score": 720,
        "created_at": datetime(2024, 2, 20, 9, 15),
        "updated_at": datetime(2024, 10, 15, 16, 45)
    },
    {
        "id": 3,
        "customer_number": "CUST-2024-003",
        "type": CustomerType.BUSINESS,
        "status": CustomerStatus.ACTIVE,
        "first_name": "David",
        "last_name": "Johnson",
        "date_of_birth": date(1975, 11, 8),
        "email": "david@techstartup.com",
        "phone_primary": "+1-555-3001",
        "address_line1": "789 Business Park Drive",
        "city": "Austin",
        "state": "TX",
        "zip_code": "78701",
        "country": "USA",
        "business_name": "TechStartup Inc.",
        "tax_id": "12-3456789",
        "industry": "Technology",
        "annual_revenue": 2500000.00,
        "source": "Cold Call",
        "preferred_contact_method": "email",
        "notes": "Growing tech company, multiple policies needed.",
        "is_vip": True,
        "created_at": datetime(2024, 3, 10, 11, 0),
        "updated_at": datetime(2024, 10, 19, 8, 30)
    },
    {
        "id": 4,
        "customer_number": "CUST-2024-004",
        "type": CustomerType.INDIVIDUAL,
        "status": CustomerStatus.PROSPECT,
        "first_name": "Sarah",
        "last_name": "Wilson",
        "date_of_birth": date(1988, 7, 30),
        "ssn": "456-78-9012",
        "email": "sarah.wilson@email.com",
        "phone_primary": "+1-555-4001",
        "address_line1": "321 Pine Street",
        "city": "Seattle",
        "state": "WA",
        "zip_code": "98101",
        "country": "USA",
        "source": "Social Media",
        "preferred_contact_method": "phone",
        "notes": "Interested in life insurance. Follow up needed.",
        "is_vip": False,
        "credit_score": 680,
        "created_at": datetime(2024, 10, 1, 14, 20),
        "updated_at": datetime(2024, 10, 1, 14, 20)
    },
    {
        "id": 5,
        "customer_number": "CUST-2024-005",
        "type": CustomerType.CORPORATE,
        "status": CustomerStatus.ACTIVE,
        "first_name": "Robert",
        "last_name": "Brown",
        "date_of_birth": date(1970, 12, 5),
        "email": "rbrown@megacorp.com",
        "phone_primary": "+1-555-5001",
        "phone_secondary": "+1-555-5002",
        "address_line1": "1000 Corporate Plaza",
        "address_line2": "Suite 500",
        "city": "Chicago",
        "state": "IL",
        "zip_code": "60601",
        "country": "USA",
        "business_name": "MegaCorp Industries",
        "tax_id": "98-7654321",
        "industry": "Manufacturing",
        "annual_revenue": 50000000.00,
        "source": "Industry Conference",
        "preferred_contact_method": "email",
        "notes": "Large corporate client with complex insurance needs.",
        "is_vip": True,
        "created_at": datetime(2024, 1, 5, 9, 0),
        "updated_at": datetime(2024, 10, 10, 13, 15)
    }
]