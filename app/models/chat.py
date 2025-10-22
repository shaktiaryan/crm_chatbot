"""
Chat models for AI-powered insurance CRM system.
"""

from datetime import datetime
from typing import Optional
from sqlalchemy import Column, Integer, String, DateTime, Text, Enum as SQLEnum, Boolean, ForeignKey, JSON
from sqlalchemy.orm import relationship
from pydantic import BaseModel, ConfigDict
from enum import Enum
from .database import Base


class ChatSessionStatus(str, Enum):
    ACTIVE = "active"
    RESOLVED = "resolved"
    ESCALATED = "escalated"
    CLOSED = "closed"


class ChatMessageType(str, Enum):
    USER = "user"
    AI_AGENT = "ai_agent"
    HUMAN_AGENT = "human_agent"
    SYSTEM = "system"


class ChatSentiment(str, Enum):
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"
    FRUSTRATED = "frustrated"


# SQLAlchemy Models
class ChatSession(Base):
    __tablename__ = "chat_sessions"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(100), unique=True, index=True, nullable=False)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=True)
    agent_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    # Session Details
    status = Column(SQLEnum(ChatSessionStatus), default=ChatSessionStatus.ACTIVE, nullable=False)
    subject = Column(String(255), nullable=True)
    category = Column(String(100), nullable=True)  # e.g., "claim", "policy", "billing"
    priority = Column(String(20), default="medium", nullable=False)
    
    # Customer Information (for non-authenticated users)
    guest_name = Column(String(100), nullable=True)
    guest_email = Column(String(255), nullable=True)
    guest_phone = Column(String(20), nullable=True)
    
    # AI Analysis
    intent_detected = Column(String(100), nullable=True)
    sentiment = Column(SQLEnum(ChatSentiment), default=ChatSentiment.NEUTRAL, nullable=False)
    confidence_score = Column(String(10), nullable=True)  # AI confidence level
    
    # Session Metadata
    channel = Column(String(50), default="web", nullable=False)  # web, mobile, phone
    language = Column(String(10), default="en", nullable=False)
    timezone = Column(String(50), nullable=True)
    
    # Resolution
    resolution_summary = Column(Text, nullable=True)
    satisfaction_rating = Column(Integer, nullable=True)  # 1-5 scale
    feedback = Column(Text, nullable=True)
    
    # Timestamps
    started_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    ended_at = Column(DateTime, nullable=True)
    last_activity = Column(DateTime, default=datetime.utcnow, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    customer = relationship("Customer", back_populates="chat_sessions")
    agent = relationship("User", back_populates="chat_sessions")
    messages = relationship("ChatMessage", back_populates="session", cascade="all, delete-orphan")


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("chat_sessions.id"), nullable=False)
    
    # Message Details
    message_type = Column(SQLEnum(ChatMessageType), nullable=False)
    content = Column(Text, nullable=False)
    sender_name = Column(String(100), nullable=True)
    
    # AI Metadata
    agent_type = Column(String(50), nullable=True)  # e.g., "orchestrator", "policy_expert"
    processing_time = Column(String(20), nullable=True)  # Time taken to generate response
    tokens_used = Column(Integer, nullable=True)
    
    # Message Metadata
    is_sensitive = Column(Boolean, default=False, nullable=False)
    requires_followup = Column(Boolean, default=False, nullable=False)
    attachments = Column(JSON, nullable=True)  # File references
    
    # Timestamps
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    session = relationship("ChatSession", back_populates="messages")


# Pydantic Schemas
class ChatSessionBase(BaseModel):
    session_id: str
    customer_id: Optional[int] = None
    agent_id: Optional[int] = None
    status: ChatSessionStatus = ChatSessionStatus.ACTIVE
    subject: Optional[str] = None
    category: Optional[str] = None
    priority: str = "medium"
    guest_name: Optional[str] = None
    guest_email: Optional[str] = None
    guest_phone: Optional[str] = None
    intent_detected: Optional[str] = None
    sentiment: ChatSentiment = ChatSentiment.NEUTRAL
    confidence_score: Optional[str] = None
    channel: str = "web"
    language: str = "en"
    timezone: Optional[str] = None
    resolution_summary: Optional[str] = None
    satisfaction_rating: Optional[int] = None
    feedback: Optional[str] = None


class ChatSessionCreate(ChatSessionBase):
    pass


class ChatSessionUpdate(BaseModel):
    customer_id: Optional[int] = None
    agent_id: Optional[int] = None
    status: Optional[ChatSessionStatus] = None
    subject: Optional[str] = None
    category: Optional[str] = None
    priority: Optional[str] = None
    guest_name: Optional[str] = None
    guest_email: Optional[str] = None
    guest_phone: Optional[str] = None
    intent_detected: Optional[str] = None
    sentiment: Optional[ChatSentiment] = None
    confidence_score: Optional[str] = None
    resolution_summary: Optional[str] = None
    satisfaction_rating: Optional[int] = None
    feedback: Optional[str] = None


class ChatSessionResponse(ChatSessionBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    started_at: datetime
    ended_at: Optional[datetime] = None
    last_activity: datetime
    created_at: datetime
    updated_at: datetime


class ChatMessageBase(BaseModel):
    session_id: int
    message_type: ChatMessageType
    content: str
    sender_name: Optional[str] = None
    agent_type: Optional[str] = None
    processing_time: Optional[str] = None
    tokens_used: Optional[int] = None
    is_sensitive: bool = False
    requires_followup: bool = False
    attachments: Optional[dict] = None


class ChatMessageCreate(ChatMessageBase):
    pass


class ChatMessageResponse(ChatMessageBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    timestamp: datetime
    created_at: datetime


# Dummy Data Examples
DUMMY_CHAT_SESSIONS = [
    {
        "id": 1,
        "session_id": "chat_2024_10_19_001",
        "customer_id": 1,  # John Smith
        "agent_id": None,  # AI-only session
        "status": ChatSessionStatus.RESOLVED,
        "subject": "Auto Insurance Claim Status",
        "category": "claim",
        "priority": "medium",
        "intent_detected": "claim_inquiry",
        "sentiment": ChatSentiment.NEUTRAL,
        "confidence_score": "0.85",
        "channel": "web",
        "language": "en",
        "timezone": "America/New_York",
        "resolution_summary": "Customer inquired about claim CLM-2024-001 status. Provided settlement details and confirmed payment.",
        "satisfaction_rating": 4,
        "feedback": "Quick and helpful response.",
        "started_at": datetime(2024, 10, 19, 9, 15),
        "ended_at": datetime(2024, 10, 19, 9, 28),
        "last_activity": datetime(2024, 10, 19, 9, 28),
        "created_at": datetime(2024, 10, 19, 9, 15),
        "updated_at": datetime(2024, 10, 19, 9, 28)
    },
    {
        "id": 2,
        "session_id": "chat_2024_10_18_002",
        "customer_id": 2,  # Maria Garcia
        "agent_id": 3,     # Mike Chen
        "status": ChatSessionStatus.CLOSED,
        "subject": "Life Insurance Policy Questions",
        "category": "policy",
        "priority": "low",
        "intent_detected": "policy_inquiry",
        "sentiment": ChatSentiment.POSITIVE,
        "confidence_score": "0.92",
        "channel": "web",
        "language": "en",
        "resolution_summary": "Customer had questions about beneficiary changes. Guided through online portal.",
        "satisfaction_rating": 5,
        "feedback": "Very satisfied with the help received.",
        "started_at": datetime(2024, 10, 18, 14, 30),
        "ended_at": datetime(2024, 10, 18, 15, 10),
        "last_activity": datetime(2024, 10, 18, 15, 10),
        "created_at": datetime(2024, 10, 18, 14, 30),
        "updated_at": datetime(2024, 10, 18, 15, 10)
    },
    {
        "id": 3,
        "session_id": "chat_2024_10_17_003",
        "customer_id": None,  # Guest user
        "agent_id": None,
        "status": ChatSessionStatus.ACTIVE,
        "subject": "Insurance Quote Request",
        "category": "sales",
        "priority": "high",
        "guest_name": "Jennifer Thompson",
        "guest_email": "j.thompson@email.com",
        "guest_phone": "+1-555-9999",
        "intent_detected": "quote_request",
        "sentiment": ChatSentiment.POSITIVE,
        "confidence_score": "0.78",
        "channel": "web",
        "language": "en",
        "started_at": datetime(2024, 10, 17, 16, 45),
        "last_activity": datetime(2024, 10, 19, 10, 30),
        "created_at": datetime(2024, 10, 17, 16, 45),
        "updated_at": datetime(2024, 10, 19, 10, 30)
    }
]

DUMMY_CHAT_MESSAGES = [
    # Session 1 Messages (John Smith - Claim Status)
    {
        "id": 1,
        "session_id": 1,
        "message_type": ChatMessageType.USER,
        "content": "Hi, I'd like to check the status of my auto insurance claim CLM-2024-001.",
        "sender_name": "John Smith",
        "timestamp": datetime(2024, 10, 19, 9, 15, 30),
        "created_at": datetime(2024, 10, 19, 9, 15, 30)
    },
    {
        "id": 2,
        "session_id": 1,
        "message_type": ChatMessageType.AI_AGENT,
        "content": "Hello John! I can help you with your claim status. Let me look up claim CLM-2024-001 for you.",
        "sender_name": "AI Assistant",
        "agent_type": "customer_service",
        "processing_time": "1.2s",
        "tokens_used": 45,
        "timestamp": datetime(2024, 10, 19, 9, 15, 35),
        "created_at": datetime(2024, 10, 19, 9, 15, 35)
    },
    {
        "id": 3,
        "session_id": 1,
        "message_type": ChatMessageType.AI_AGENT,
        "content": "Great news! Your claim CLM-2024-001 has been closed and settled. The settlement amount of $7,300 was processed on September 15, 2024. You should have received payment by now. Is there anything else I can help you with?",
        "sender_name": "AI Assistant",
        "agent_type": "policy_expert",
        "processing_time": "2.1s",
        "tokens_used": 78,
        "timestamp": datetime(2024, 10, 19, 9, 15, 42),
        "created_at": datetime(2024, 10, 19, 9, 15, 42)
    },
    {
        "id": 4,
        "session_id": 1,
        "message_type": ChatMessageType.USER,
        "content": "Perfect! Yes, I received the payment. Thank you for the quick response!",
        "sender_name": "John Smith",
        "timestamp": datetime(2024, 10, 19, 9, 16, 10),
        "created_at": datetime(2024, 10, 19, 9, 16, 10)
    },
    
    # Session 2 Messages (Maria Garcia - Policy Questions)
    {
        "id": 5,
        "session_id": 2,
        "message_type": ChatMessageType.USER,
        "content": "I need to update the beneficiary on my life insurance policy. How do I do that?",
        "sender_name": "Maria Garcia",
        "timestamp": datetime(2024, 10, 18, 14, 31, 0),
        "created_at": datetime(2024, 10, 18, 14, 31, 0)
    },
    {
        "id": 6,
        "session_id": 2,
        "message_type": ChatMessageType.AI_AGENT,
        "content": "I can help you with updating your beneficiary information. Let me connect you with a human agent who specializes in life insurance policy changes.",
        "sender_name": "AI Assistant",
        "agent_type": "orchestrator",
        "processing_time": "0.8s",
        "tokens_used": 32,
        "timestamp": datetime(2024, 10, 18, 14, 31, 15),
        "created_at": datetime(2024, 10, 18, 14, 31, 15)
    },
    {
        "id": 7,
        "session_id": 2,
        "message_type": ChatMessageType.HUMAN_AGENT,
        "content": "Hello Maria! I'm Mike from the policy services team. I'll be happy to help you update your beneficiary information. You can do this through our online portal, or I can guide you through the process right now.",
        "sender_name": "Mike Chen",
        "timestamp": datetime(2024, 10, 18, 14, 32, 30),
        "created_at": datetime(2024, 10, 18, 14, 32, 30)
    },
    
    # Session 3 Messages (Jennifer Thompson - Quote Request)
    {
        "id": 8,
        "session_id": 3,
        "message_type": ChatMessageType.USER,
        "content": "Hi, I'm looking for a quote for home insurance. I just bought a house and need coverage.",
        "sender_name": "Jennifer Thompson",
        "timestamp": datetime(2024, 10, 17, 16, 45, 20),
        "created_at": datetime(2024, 10, 17, 16, 45, 20)
    },
    {
        "id": 9,
        "session_id": 3,
        "message_type": ChatMessageType.AI_AGENT,
        "content": "Congratulations on your new home! I'd be happy to help you get a homeowner's insurance quote. I'll need some information about your property. Could you please provide the address and approximate value of your home?",
        "sender_name": "AI Assistant",
        "agent_type": "sales_agent",
        "processing_time": "1.5s",
        "tokens_used": 56,
        "timestamp": datetime(2024, 10, 17, 16, 45, 35),
        "created_at": datetime(2024, 10, 17, 16, 45, 35)
    },
    {
        "id": 10,
        "session_id": 3,
        "message_type": ChatMessageType.USER,
        "content": "The address is 567 Elm Street, Springfield, IL 62701. The home value is approximately $275,000.",
        "sender_name": "Jennifer Thompson",
        "timestamp": datetime(2024, 10, 19, 10, 30, 15),
        "created_at": datetime(2024, 10, 19, 10, 30, 15)
    }
]