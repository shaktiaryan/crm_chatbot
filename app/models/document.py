"""
Document model for insurance CRM system.
"""

from datetime import datetime
from typing import Optional
from sqlalchemy import Column, Integer, String, DateTime, Text, Enum as SQLEnum, Boolean, ForeignKey, BigInteger
from sqlalchemy.orm import relationship
from pydantic import BaseModel, ConfigDict
from enum import Enum
from .database import Base


class DocumentType(str, Enum):
    POLICY_DOCUMENT = "policy_document"
    CLAIM_FORM = "claim_form"
    MEDICAL_RECORD = "medical_record"
    PHOTO = "photo"
    RECEIPT = "receipt"
    POLICE_REPORT = "police_report"
    APPRAISAL = "appraisal"
    CONTRACT = "contract"
    ID_VERIFICATION = "id_verification"
    CORRESPONDENCE = "correspondence"
    OTHER = "other"


class DocumentStatus(str, Enum):
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    VERIFIED = "verified"
    REJECTED = "rejected"
    ARCHIVED = "archived"


# SQLAlchemy Model
class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(String(100), unique=True, index=True, nullable=False)
    
    # Relationships
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=True)
    policy_id = Column(Integer, ForeignKey("policies.id"), nullable=True)
    claim_id = Column(Integer, ForeignKey("claims.id"), nullable=True)
    uploaded_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    # Document Details
    type = Column(SQLEnum(DocumentType), nullable=False)
    status = Column(SQLEnum(DocumentStatus), default=DocumentStatus.UPLOADED, nullable=False)
    filename = Column(String(255), nullable=False)
    original_filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size = Column(BigInteger, nullable=False)  # Size in bytes
    mime_type = Column(String(100), nullable=False)
    
    # Metadata
    title = Column(String(255), nullable=True)
    description = Column(Text, nullable=True)
    tags = Column(Text, nullable=True)  # Comma-separated tags
    
    # Security and Access
    is_confidential = Column(Boolean, default=False, nullable=False)
    access_level = Column(String(20), default="internal", nullable=False)  # public, internal, restricted
    
    # Processing Information
    ocr_extracted_text = Column(Text, nullable=True)
    ai_analysis = Column(Text, nullable=True)
    validation_notes = Column(Text, nullable=True)
    
    # Versions and History
    version = Column(String(10), default="1.0", nullable=False)
    parent_document_id = Column(Integer, ForeignKey("documents.id"), nullable=True)
    
    # Timestamps
    upload_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    last_accessed = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    customer = relationship("Customer", back_populates="documents")
    policy = relationship("Policy", back_populates="documents")
    claim = relationship("Claim", back_populates="documents")
    uploader = relationship("User")
    parent_document = relationship("Document", remote_side=[id])


# Pydantic Schemas
class DocumentBase(BaseModel):
    document_id: str
    customer_id: Optional[int] = None
    policy_id: Optional[int] = None
    claim_id: Optional[int] = None
    uploaded_by: Optional[int] = None
    type: DocumentType
    status: DocumentStatus = DocumentStatus.UPLOADED
    filename: str
    original_filename: str
    file_path: str
    file_size: int
    mime_type: str
    title: Optional[str] = None
    description: Optional[str] = None
    tags: Optional[str] = None
    is_confidential: bool = False
    access_level: str = "internal"
    ocr_extracted_text: Optional[str] = None
    ai_analysis: Optional[str] = None
    validation_notes: Optional[str] = None
    version: str = "1.0"
    parent_document_id: Optional[int] = None


class DocumentCreate(DocumentBase):
    pass


class DocumentUpdate(BaseModel):
    customer_id: Optional[int] = None
    policy_id: Optional[int] = None
    claim_id: Optional[int] = None
    type: Optional[DocumentType] = None
    status: Optional[DocumentStatus] = None
    title: Optional[str] = None
    description: Optional[str] = None
    tags: Optional[str] = None
    is_confidential: Optional[bool] = None
    access_level: Optional[str] = None
    ocr_extracted_text: Optional[str] = None
    ai_analysis: Optional[str] = None
    validation_notes: Optional[str] = None


class DocumentResponse(DocumentBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    upload_date: datetime
    last_accessed: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime


# Dummy Data Examples
DUMMY_DOCUMENTS = [
    {
        "id": 1,
        "document_id": "DOC-2024-001",
        "customer_id": 1,  # John Smith
        "policy_id": 1,    # Auto policy
        "claim_id": 1,     # Auto claim
        "uploaded_by": 3,  # Mike Chen
        "type": DocumentType.PHOTO,
        "status": DocumentStatus.VERIFIED,
        "filename": "accident_scene_001.jpg",
        "original_filename": "IMG_20240815_143022.jpg",
        "file_path": "/documents/claims/2024/08/accident_scene_001.jpg",
        "file_size": 2048576,  # 2MB
        "mime_type": "image/jpeg",
        "title": "Accident Scene Photo 1",
        "description": "Front view of vehicle damage from rear-end collision",
        "tags": "accident, vehicle damage, front end",
        "is_confidential": False,
        "access_level": "internal",
        "ai_analysis": "Vehicle shows significant front-end damage consistent with collision impact. License plate visible and readable.",
        "validation_notes": "Photo quality good, timestamp matches incident date",
        "version": "1.0",
        "upload_date": datetime(2024, 8, 15, 15, 30),
        "last_accessed": datetime(2024, 10, 18, 14, 20),
        "created_at": datetime(2024, 8, 15, 15, 30),
        "updated_at": datetime(2024, 8, 20, 10, 15)
    },
    {
        "id": 2,
        "document_id": "DOC-2024-002",
        "customer_id": 1,  # John Smith
        "claim_id": 1,     # Auto claim
        "uploaded_by": 1,  # John Smith
        "type": DocumentType.POLICE_REPORT,
        "status": DocumentStatus.VERIFIED,
        "filename": "police_report_NYPD_2024_081501.pdf",
        "original_filename": "Police Report.pdf",
        "file_path": "/documents/claims/2024/08/police_report_NYPD_2024_081501.pdf",
        "file_size": 1573648,  # 1.5MB
        "mime_type": "application/pdf",
        "title": "NYPD Police Report #2024-081501",
        "description": "Official police report for traffic accident on Main St & 5th Ave",
        "tags": "police report, traffic accident, official document",
        "is_confidential": True,
        "access_level": "restricted",
        "ocr_extracted_text": "POLICE REPORT #2024-081501... [Traffic collision at intersection of Main St and 5th Ave...]",
        "ai_analysis": "Official police report confirms fault determination. Other driver cited for running red light.",
        "validation_notes": "Verified with NYPD database, report number confirmed",
        "version": "1.0",
        "upload_date": datetime(2024, 8, 16, 9, 45),
        "last_accessed": datetime(2024, 9, 15, 11, 30),
        "created_at": datetime(2024, 8, 16, 9, 45),
        "updated_at": datetime(2024, 8, 20, 14, 22)
    },
    {
        "id": 3,
        "document_id": "DOC-2024-003",
        "customer_id": 1,  # John Smith
        "policy_id": 2,    # Home policy
        "claim_id": 2,     # Home fire claim
        "uploaded_by": 2,  # Sarah Johnson
        "type": DocumentType.APPRAISAL,
        "status": DocumentStatus.VERIFIED,
        "filename": "fire_damage_appraisal_2024.pdf",
        "original_filename": "Kitchen Fire Damage Assessment.pdf",
        "file_path": "/documents/claims/2024/09/fire_damage_appraisal_2024.pdf",
        "file_size": 3145728,  # 3MB
        "mime_type": "application/pdf",
        "title": "Fire Damage Appraisal Report",
        "description": "Professional appraisal of kitchen and dining room fire damage",
        "tags": "appraisal, fire damage, kitchen, dining room",
        "is_confidential": False,
        "access_level": "internal",
        "ocr_extracted_text": "DAMAGE ASSESSMENT REPORT... Kitchen: $35,000... Dining Room: $7,000...",
        "ai_analysis": "Professional appraisal report shows detailed breakdown of fire damage costs. Amounts within expected range for this type of claim.",
        "validation_notes": "Appraiser license verified, report format standard",
        "version": "1.0",
        "upload_date": datetime(2024, 9, 18, 13, 20),
        "last_accessed": datetime(2024, 10, 10, 16, 45),
        "created_at": datetime(2024, 9, 18, 13, 20),
        "updated_at": datetime(2024, 9, 20, 9, 10)
    },
    {
        "id": 4,
        "document_id": "DOC-2024-004",
        "customer_id": 2,  # Maria Garcia
        "policy_id": 3,    # Life policy
        "uploaded_by": 2,  # Maria Garcia
        "type": DocumentType.MEDICAL_RECORD,
        "status": DocumentStatus.PROCESSING,
        "filename": "medical_records_2024_10.pdf",
        "original_filename": "Recent Medical Records.pdf",
        "file_path": "/documents/customers/2024/10/medical_records_2024_10.pdf",
        "file_size": 2621440,  # 2.5MB
        "mime_type": "application/pdf",
        "title": "Medical Records - October 2024",
        "description": "Recent medical examination results for life insurance review",
        "tags": "medical records, life insurance, health examination",
        "is_confidential": True,
        "access_level": "restricted",
        "validation_notes": "Under review by medical underwriter",
        "version": "1.0",
        "upload_date": datetime(2024, 10, 5, 11, 15),
        "last_accessed": datetime(2024, 10, 18, 9, 30),
        "created_at": datetime(2024, 10, 5, 11, 15),
        "updated_at": datetime(2024, 10, 18, 9, 30)
    },
    {
        "id": 5,
        "document_id": "DOC-2024-005",
        "customer_id": 3,  # TechStartup Inc.
        "policy_id": 4,    # Business policy
        "uploaded_by": 4,  # Emma Davis
        "type": DocumentType.CONTRACT,
        "status": DocumentStatus.VERIFIED,
        "filename": "business_liability_policy_2024.pdf",
        "original_filename": "TechStartup_Policy_Document.pdf",
        "file_path": "/documents/policies/2024/04/business_liability_policy_2024.pdf",
        "file_size": 1867776,  # 1.8MB
        "mime_type": "application/pdf",
        "title": "Commercial General Liability Policy",
        "description": "Signed policy document for TechStartup Inc. business insurance",
        "tags": "policy document, business insurance, liability, signed",
        "is_confidential": False,
        "access_level": "internal",
        "ocr_extracted_text": "COMMERCIAL GENERAL LIABILITY POLICY... Effective Date: April 1, 2024...",
        "ai_analysis": "Complete policy document with all required signatures and endorsements",
        "validation_notes": "All signatures verified, policy terms standard",
        "version": "1.0",
        "upload_date": datetime(2024, 4, 1, 10, 30),
        "last_accessed": datetime(2024, 10, 15, 14, 20),
        "created_at": datetime(2024, 4, 1, 10, 30),
        "updated_at": datetime(2024, 4, 5, 16, 45)
    }
]