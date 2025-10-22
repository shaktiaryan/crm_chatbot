"""
Chat endpoints for AI agent interactions in insurance CRM system.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel

from app.models import (
    ChatSession, ChatMessage, ChatSessionUpdate, ChatSessionResponse,
    ChatMessageResponse, ChatSessionStatus, ChatMessageType, ChatSentiment,
    Customer, User, AuditLog, AuditAction, AuditEntityType
)
from app.models.database import get_db
from app.core.security import get_current_user
from app.agents.orchestrator import orchestrator

router = APIRouter()


class ChatMessageRequest(BaseModel):
    content: str
    session_id: Optional[str] = None
    customer_id: Optional[int] = None
    agent_type: Optional[str] = None  # NEW: allow frontend to specify agent


class ChatResponse(BaseModel):
    session_id: str
    message_id: int
    response: str
    agent_type: str
    processing_time: str


def create_audit_log(db: Session, user_id: int = None, action: str = "read", entity_id: str = None, details: str = "", success: bool = True):
    """Create audit log entry for chat operations."""
    audit_log = AuditLog(
        user_id=user_id,
        action=AuditAction(action),
        entity_type=AuditEntityType.CHAT_SESSION,
        entity_id=entity_id,
        description=details,
        success="true" if success else "false",
        module="chat_system",
        endpoint="/api/chat"
    )
    db.add(audit_log)
    db.commit()


@router.post("/send", response_model=ChatResponse)
async def send_message(
    message_request: ChatMessageRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> ChatResponse:
    """Send a message to AI agent and get response."""
    
    start_time = datetime.utcnow()
    
    # Get or create chat session
    if message_request.session_id:
        session = db.query(ChatSession).filter(
            ChatSession.session_id == message_request.session_id
        ).first()
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Chat session {message_request.session_id} not found"
            )
    else:
        # Create new session
        session_id = f"chat_{datetime.utcnow().strftime('%Y_%m_%d_%H_%M_%S')}_{current_user.id}"
        session = ChatSession(
            session_id=session_id,
            customer_id=message_request.customer_id,
            agent_id=current_user.id,
            status=ChatSessionStatus.ACTIVE,
            channel="web",
            language="en"
        )
        db.add(session)
        db.commit()
        db.refresh(session)
    
    # Save user message
    user_message = ChatMessage(
        session_id=session.id,
        message_type=ChatMessageType.USER,
        content=message_request.content,
        sender_name=f"{current_user.first_name} {current_user.last_name}"
    )
    db.add(user_message)
    db.commit()
    db.refresh(user_message)
    
    # Get AI response
    try:
        ai_response = await orchestrator.process_message(
            message=message_request.content,
            session_id=session.session_id,
            customer_id=message_request.customer_id,
            context={},
            agent_type=message_request.agent_type  # Pass agent_type to orchestrator
        )
        
        processing_time = (datetime.utcnow() - start_time).total_seconds()
        
        # Save AI response
        ai_message = ChatMessage(
            session_id=session.id,
            message_type=ChatMessageType.AI_AGENT,
            content=ai_response["response"],
            sender_name="AI Assistant",
            agent_type=ai_response.get("agent_type", "orchestrator"),
            processing_time=f"{processing_time:.2f}s",
            tokens_used=ai_response.get("tokens_used")
        )
        db.add(ai_message)
        
        # Update session activity
        session.last_activity = datetime.utcnow()
        session.intent_detected = ai_response.get("intent")
        session.sentiment = ChatSentiment(ai_response.get("sentiment", "neutral"))
        session.confidence_score = str(ai_response.get("confidence", 0.0))
        
        db.commit()
        db.refresh(ai_message)
        
        # Log the interaction
        create_audit_log(
            db, 
            current_user.id, 
            "create", 
            str(session.id),
            f"AI chat interaction in session {session.session_id}"
        )
        
        return ChatResponse(
            session_id=session.session_id,
            message_id=ai_message.id,
            response=ai_response["response"],
            agent_type=ai_response.get("agent_type", "orchestrator"),
            processing_time=f"{processing_time:.2f}s"
        )
        
    except Exception as e:
        # Log error
        error_message = ChatMessage(
            session_id=session.id,
            message_type=ChatMessageType.SYSTEM,
            content=f"Error processing message: {str(e)}",
            sender_name="System"
        )
        db.add(error_message)
        db.commit()
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error processing chat message"
        )


@router.get("/sessions", response_model=List[ChatSessionResponse])
async def get_chat_sessions(
    skip: int = Query(0, ge=0, description="Number of sessions to skip"),
    limit: int = Query(50, ge=1, le=200, description="Number of sessions to return"),
    status: Optional[ChatSessionStatus] = Query(None, description="Filter by session status"),
    customer_id: Optional[int] = Query(None, description="Filter by customer ID"),
    include_messages: bool = Query(False, description="Include session messages"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> List[ChatSessionResponse]:
    """Get chat sessions with optional filtering."""
    
    # Build query
    query = db.query(ChatSession)
    
    # Include messages if requested
    if include_messages:
        query = query.options(joinedload(ChatSession.messages))
    
    # Apply filters
    if status:
        query = query.filter(ChatSession.status == status)
    
    if customer_id:
        query = query.filter(ChatSession.customer_id == customer_id)
    
    # For non-admin users, only show their own sessions or sessions they're assigned to
    if current_user.role.value != "admin":
        query = query.filter(
            (ChatSession.agent_id == current_user.id) |
            (ChatSession.customer_id.in_(
                db.query(Customer.id).filter(Customer.id.isnot(None))
            ))
        )
    
    # Order by most recent first
    query = query.order_by(ChatSession.last_activity.desc())
    
    # Apply pagination
    sessions = query.offset(skip).limit(limit).all()
    
    # Log the read operation
    create_audit_log(
        db, 
        current_user.id, 
        "read", 
        details=f"Retrieved {len(sessions)} chat sessions"
    )
    
    return [ChatSessionResponse.model_validate(session) for session in sessions]


@router.get("/sessions/{session_id}", response_model=ChatSessionResponse)
async def get_chat_session(
    session_id: str,
    include_messages: bool = Query(True, description="Include session messages"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> ChatSessionResponse:
    """Get specific chat session with messages."""
    
    # Build query
    query = db.query(ChatSession)
    
    if include_messages:
        query = query.options(joinedload(ChatSession.messages))
    
    session = query.filter(ChatSession.session_id == session_id).first()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Chat session {session_id} not found"
        )
    
    # Check access permissions
    if (current_user.role.value != "admin" and 
        session.agent_id != current_user.id and 
        session.customer_id is not None):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied to this chat session"
        )
    
    # Log the read operation
    create_audit_log(
        db, 
        current_user.id, 
        "read", 
        str(session.id),
        f"Retrieved chat session: {session.session_id}"
    )
    
    return ChatSessionResponse.model_validate(session)


@router.put("/sessions/{session_id}", response_model=ChatSessionResponse)
async def update_chat_session(
    session_id: str,
    session_update: ChatSessionUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> ChatSessionResponse:
    """Update chat session (e.g., escalate, resolve, add notes)."""
    
    session = db.query(ChatSession).filter(ChatSession.session_id == session_id).first()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Chat session {session_id} not found"
        )
    
    # Store old values for audit
    old_values = {
        "status": session.status.value,
        "agent_id": session.agent_id,
        "satisfaction_rating": session.satisfaction_rating
    }
    
    # Update session fields
    update_data = session_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(session, field, value)
    
    session.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(session)
    
    # Store new values for audit
    new_values = {
        "status": session.status.value,
        "agent_id": session.agent_id,
        "satisfaction_rating": session.satisfaction_rating
    }
    
    # Log the update
    audit_log = AuditLog(
        user_id=current_user.id,
        action=AuditAction.UPDATE,
        entity_type=AuditEntityType.CHAT_SESSION,
        entity_id=str(session.id),
        description=f"Updated chat session: {session.session_id}",
        old_values=old_values,
        new_values=new_values,
        success="true",
        module="chat_system"
    )
    db.add(audit_log)
    db.commit()
    
    return ChatSessionResponse.model_validate(session)


@router.post("/sessions/{session_id}/escalate")
async def escalate_chat_session(
    session_id: str,
    reason: str = Query(..., description="Reason for escalation"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> dict:
    """Escalate chat session to human agent."""
    
    session = db.query(ChatSession).filter(ChatSession.session_id == session_id).first()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Chat session {session_id} not found"
        )
    
    if session.status == ChatSessionStatus.ESCALATED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Session is already escalated"
        )
    
    # Update session status
    session.status = ChatSessionStatus.ESCALATED
    session.agent_id = current_user.id
    session.updated_at = datetime.utcnow()
    
    # Add escalation message
    escalation_message = ChatMessage(
        session_id=session.id,
        message_type=ChatMessageType.SYSTEM,
        content=f"Session escalated to human agent. Reason: {reason}",
        sender_name="System"
    )
    db.add(escalation_message)
    db.commit()
    
    # Log the escalation
    create_audit_log(
        db, 
        current_user.id, 
        "escalate", 
        str(session.id),
        f"Escalated chat session {session.session_id}. Reason: {reason}"
    )
    
    return {
        "message": f"Chat session {session_id} has been escalated",
        "session_id": session_id,
        "status": session.status.value,
        "assigned_agent": f"{current_user.first_name} {current_user.last_name}",
        "reason": reason
    }


@router.post("/sessions/{session_id}/resolve")
async def resolve_chat_session(
    session_id: str,
    resolution_summary: str = Query(..., description="Summary of resolution"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> dict:
    """Mark chat session as resolved."""
    
    session = db.query(ChatSession).filter(ChatSession.session_id == session_id).first()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Chat session {session_id} not found"
        )
    
    if session.status == ChatSessionStatus.RESOLVED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Session is already resolved"
        )
    
    # Update session
    session.status = ChatSessionStatus.RESOLVED
    session.resolution_summary = resolution_summary
    session.ended_at = datetime.utcnow()
    session.updated_at = datetime.utcnow()
    
    # Add resolution message
    resolution_message = ChatMessage(
        session_id=session.id,
        message_type=ChatMessageType.SYSTEM,
        content=f"Session resolved. Summary: {resolution_summary}",
        sender_name="System"
    )
    db.add(resolution_message)
    db.commit()
    
    # Log the resolution
    create_audit_log(
        db, 
        current_user.id, 
        "update", 
        str(session.id),
        f"Resolved chat session {session.session_id}"
    )
    
    return {
        "message": f"Chat session {session_id} has been resolved",
        "session_id": session_id,
        "status": session.status.value,
        "resolution_summary": resolution_summary,
        "resolved_at": session.ended_at
    }


@router.get("/sessions/{session_id}/messages", response_model=List[ChatMessageResponse])
async def get_session_messages(
    session_id: str,
    skip: int = Query(0, ge=0, description="Number of messages to skip"),
    limit: int = Query(100, ge=1, le=500, description="Number of messages to return"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> List[ChatMessageResponse]:
    """Get messages for a specific chat session."""
    
    # Verify session exists and user has access
    session = db.query(ChatSession).filter(ChatSession.session_id == session_id).first()
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Chat session {session_id} not found"
        )
    
    # Get messages with pagination
    messages = db.query(ChatMessage).filter(
        ChatMessage.session_id == session.id
    ).order_by(
        ChatMessage.timestamp.asc()
    ).offset(skip).limit(limit).all()
    
    # Log the read operation
    create_audit_log(
        db, 
        current_user.id, 
        "read", 
        str(session.id),
        f"Retrieved {len(messages)} messages from session {session_id}"
    )
    
    return [ChatMessageResponse.model_validate(message) for message in messages]


@router.delete("/sessions/{session_id}")
async def delete_chat_session(
    session_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> dict:
    """Delete a chat session (admin only)."""
    
    # Check admin permissions
    if current_user.role.value != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only administrators can delete chat sessions"
        )
    
    session = db.query(ChatSession).filter(ChatSession.session_id == session_id).first()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Chat session {session_id} not found"
        )
    
    # Delete messages first (cascade should handle this, but being explicit)
    db.query(ChatMessage).filter(ChatMessage.session_id == session.id).delete()
    
    # Delete session
    db.delete(session)
    db.commit()
    
    # Log the deletion
    create_audit_log(
        db, 
        current_user.id, 
        "delete", 
        str(session.id),
        f"Deleted chat session: {session_id}"
    )
    
    return {"message": f"Chat session {session_id} has been deleted"}