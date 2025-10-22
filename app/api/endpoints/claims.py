"""
Claims management endpoints for AI-powered insurance CRM system.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
from datetime import datetime, date

from app.models import (
    Claim, ClaimCreate, ClaimUpdate, ClaimResponse, ClaimStatus, ClaimType, ClaimPriority,
    Policy, Customer, User, AuditLog, AuditAction, AuditEntityType
)
from app.models.database import get_db
from app.core.security import get_current_user

router = APIRouter()


def create_audit_log(db: Session, user_id: int, action: str, entity_id: str = None, details: str = "", success: bool = True, old_values: dict = None, new_values: dict = None):
    """Create audit log entry for claim operations."""
    audit_log = AuditLog(
        user_id=user_id,
        action=AuditAction(action),
        entity_type=AuditEntityType.CLAIM,
        entity_id=entity_id,
        description=details,
        old_values=old_values,
        new_values=new_values,
        success="true" if success else "false",
        module="claims",
        endpoint="/api/claims"
    )
    db.add(audit_log)
    db.commit()


@router.get("/", response_model=List[ClaimResponse])
async def get_claims(
    skip: int = Query(0, ge=0, description="Number of claims to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of claims to return"),
    status: Optional[ClaimStatus] = Query(None, description="Filter by claim status"),
    claim_type: Optional[ClaimType] = Query(None, description="Filter by claim type"),
    priority: Optional[ClaimPriority] = Query(None, description="Filter by priority"),
    customer_id: Optional[int] = Query(None, description="Filter by customer ID"),
    policy_id: Optional[int] = Query(None, description="Filter by policy ID"),
    adjuster: Optional[str] = Query(None, description="Filter by adjuster name"),
    incident_date_from: Optional[date] = Query(None, description="Filter claims from incident date"),
    incident_date_to: Optional[date] = Query(None, description="Filter claims to incident date"),
    include_customer: bool = Query(False, description="Include customer information"),
    include_policy: bool = Query(False, description="Include policy information"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> List[ClaimResponse]:
    """Get claims with optional filtering and pagination."""
    
    # Build query
    query = db.query(Claim)
    
    # Include related data if requested
    if include_customer:
        query = query.options(joinedload(Claim.customer))
    if include_policy:
        query = query.options(joinedload(Claim.policy))
    
    # Apply filters
    if status:
        query = query.filter(Claim.status == status)
    
    if claim_type:
        query = query.filter(Claim.type == claim_type)
    
    if priority:
        query = query.filter(Claim.priority == priority)
    
    if customer_id:
        query = query.filter(Claim.customer_id == customer_id)
    
    if policy_id:
        query = query.filter(Claim.policy_id == policy_id)
    
    if adjuster:
        query = query.filter(Claim.adjuster_name.ilike(f"%{adjuster}%"))
    
    if incident_date_from:
        query = query.filter(Claim.incident_date >= incident_date_from)
    
    if incident_date_to:
        query = query.filter(Claim.incident_date <= incident_date_to)
    
    # Order by priority and creation date
    query = query.order_by(Claim.priority.desc(), Claim.created_at.desc())
    
    # Apply pagination
    claims = query.offset(skip).limit(limit).all()
    
    # Log the read operation
    create_audit_log(
        db, 
        current_user.id, 
        "read", 
        details=f"Retrieved {len(claims)} claims with filters"
    )
    
    return [ClaimResponse.model_validate(claim) for claim in claims]


@router.get("/{claim_id}", response_model=ClaimResponse)
async def get_claim(
    claim_id: int,
    include_customer: bool = Query(False, description="Include customer information"),
    include_policy: bool = Query(False, description="Include policy information"),
    include_documents: bool = Query(False, description="Include claim documents"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> ClaimResponse:
    """Get specific claim by ID with optional related data."""
    
    # Build query with optional eager loading
    query = db.query(Claim)
    
    if include_customer:
        query = query.options(joinedload(Claim.customer))
    if include_policy:
        query = query.options(joinedload(Claim.policy))
    if include_documents:
        query = query.options(joinedload(Claim.documents))
    
    claim = query.filter(Claim.id == claim_id).first()
    
    if not claim:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Claim with ID {claim_id} not found"
        )
    
    # Log the read operation
    create_audit_log(
        db, 
        current_user.id, 
        "read", 
        str(claim.id),
        f"Retrieved claim: {claim.claim_number}"
    )
    
    return ClaimResponse.model_validate(claim)


@router.post("/", response_model=ClaimResponse)
async def create_claim(
    claim_data: ClaimCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> ClaimResponse:
    """Create a new claim."""
    
    # Check if claim number already exists
    existing_claim = db.query(Claim).filter(
        Claim.claim_number == claim_data.claim_number
    ).first()
    
    if existing_claim:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Claim number {claim_data.claim_number} already exists"
        )
    
    # Verify customer exists
    customer = db.query(Customer).filter(Customer.id == claim_data.customer_id).first()
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Customer with ID {claim_data.customer_id} not found"
        )
    
    # Verify policy exists and belongs to customer
    policy = db.query(Policy).filter(
        Policy.id == claim_data.policy_id,
        Policy.customer_id == claim_data.customer_id
    ).first()
    if not policy:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Policy with ID {claim_data.policy_id} not found for customer {claim_data.customer_id}"
        )
    
    # Validate dates
    if claim_data.incident_date > claim_data.reported_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incident date cannot be after reported date"
        )
    
    # Create new claim
    db_claim = Claim(**claim_data.model_dump())
    db.add(db_claim)
    db.commit()
    db.refresh(db_claim)
    
    # Log the creation
    create_audit_log(
        db, 
        current_user.id, 
        "create", 
        str(db_claim.id),
        f"Created new claim: {db_claim.claim_number} for policy {policy.policy_number}",
        new_values=claim_data.model_dump()
    )
    
    return ClaimResponse.model_validate(db_claim)


@router.put("/{claim_id}", response_model=ClaimResponse)
async def update_claim(
    claim_id: int,
    claim_data: ClaimUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> ClaimResponse:
    """Update an existing claim."""
    
    # Get existing claim
    claim = db.query(Claim).filter(Claim.id == claim_id).first()
    if not claim:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Claim with ID {claim_id} not found"
        )
    
    # Store old values for audit log
    old_values = {
        "status": claim.status.value,
        "priority": claim.priority.value,
        "approved_amount": float(claim.approved_amount) if claim.approved_amount else None,
        "settlement_amount": float(claim.settlement_amount) if claim.settlement_amount else None
    }
    
    # Update claim fields
    update_data = claim_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(claim, field, value)
    
    claim.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(claim)
    
    # Store new values for audit log
    new_values = {
        "status": claim.status.value,
        "priority": claim.priority.value,
        "approved_amount": float(claim.approved_amount) if claim.approved_amount else None,
        "settlement_amount": float(claim.settlement_amount) if claim.settlement_amount else None
    }
    
    # Log the update
    create_audit_log(
        db, 
        current_user.id, 
        "update", 
        str(claim.id),
        f"Updated claim: {claim.claim_number}",
        old_values=old_values,
        new_values=new_values
    )
    
    return ClaimResponse.model_validate(claim)


@router.post("/{claim_id}/approve")
async def approve_claim(
    claim_id: int,
    approved_amount: float = Query(..., description="Approved settlement amount"),
    adjuster_notes: Optional[str] = Query(None, description="Adjuster notes"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> dict:
    """Approve a claim for settlement."""
    
    # Get existing claim
    claim = db.query(Claim).filter(Claim.id == claim_id).first()
    if not claim:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Claim with ID {claim_id} not found"
        )
    
    if claim.status not in [ClaimStatus.UNDER_REVIEW, ClaimStatus.INVESTIGATING]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Claim {claim.claim_number} is not in a state that can be approved"
        )
    
    # Validate approved amount
    if approved_amount <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Approved amount must be greater than 0"
        )
    
    if approved_amount > float(claim.claimed_amount):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Approved amount cannot exceed claimed amount"
        )
    
    # Update claim
    old_status = claim.status.value
    claim.status = ClaimStatus.APPROVED
    claim.approved_amount = approved_amount
    claim.settlement_amount = approved_amount - (float(claim.deductible_amount) if claim.deductible_amount else 0)
    claim.review_date = date.today()
    claim.adjuster_name = f"{current_user.first_name} {current_user.last_name}"
    
    if adjuster_notes:
        if claim.internal_notes:
            claim.internal_notes += f"\n\nApproval Notes ({date.today()}): {adjuster_notes}"
        else:
            claim.internal_notes = f"Approval Notes ({date.today()}): {adjuster_notes}"
    
    db.commit()
    
    # Log the approval
    create_audit_log(
        db, 
        current_user.id, 
        "approve", 
        str(claim.id),
        f"Approved claim: {claim.claim_number} for ${approved_amount}",
        old_values={"status": old_status, "approved_amount": None},
        new_values={"status": claim.status.value, "approved_amount": approved_amount}
    )
    
    return {
        "message": f"Claim {claim.claim_number} has been approved",
        "claim_id": claim.id,
        "claim_number": claim.claim_number,
        "approved_amount": approved_amount,
        "settlement_amount": float(claim.settlement_amount),
        "adjuster": claim.adjuster_name
    }


@router.post("/{claim_id}/deny")
async def deny_claim(
    claim_id: int,
    reason: str = Query(..., description="Reason for denial"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> dict:
    """Deny a claim."""
    
    # Get existing claim
    claim = db.query(Claim).filter(Claim.id == claim_id).first()
    if not claim:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Claim with ID {claim_id} not found"
        )
    
    if claim.status in [ClaimStatus.APPROVED, ClaimStatus.DENIED, ClaimStatus.CLOSED]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Claim {claim.claim_number} cannot be denied in {claim.status.value} status"
        )
    
    # Update claim
    old_status = claim.status.value
    claim.status = ClaimStatus.DENIED
    claim.review_date = date.today()
    claim.closed_date = date.today()
    claim.adjuster_name = f"{current_user.first_name} {current_user.last_name}"
    
    # Add denial reason to internal notes
    denial_note = f"Claim denied ({date.today()}): {reason}"
    if claim.internal_notes:
        claim.internal_notes += f"\n\n{denial_note}"
    else:
        claim.internal_notes = denial_note
    
    db.commit()
    
    # Log the denial
    create_audit_log(
        db, 
        current_user.id, 
        "reject", 
        str(claim.id),
        f"Denied claim: {claim.claim_number}. Reason: {reason}",
        old_values={"status": old_status},
        new_values={"status": claim.status.value}
    )
    
    return {
        "message": f"Claim {claim.claim_number} has been denied",
        "claim_id": claim.id,
        "claim_number": claim.claim_number,
        "status": claim.status.value,
        "reason": reason,
        "adjuster": claim.adjuster_name
    }


@router.post("/{claim_id}/close")
async def close_claim(
    claim_id: int,
    notes: Optional[str] = Query(None, description="Closing notes"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> dict:
    """Close a settled claim."""
    
    # Get existing claim
    claim = db.query(Claim).filter(Claim.id == claim_id).first()
    if not claim:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Claim with ID {claim_id} not found"
        )
    
    if claim.status not in [ClaimStatus.APPROVED, ClaimStatus.PENDING_PAYMENT]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Claim {claim.claim_number} cannot be closed in {claim.status.value} status"
        )
    
    # Update claim
    old_status = claim.status.value
    claim.status = ClaimStatus.CLOSED
    claim.closed_date = date.today()
    claim.settlement_date = date.today()
    
    if notes:
        if claim.internal_notes:
            claim.internal_notes += f"\n\nClosure Notes ({date.today()}): {notes}"
        else:
            claim.internal_notes = f"Closure Notes ({date.today()}): {notes}"
    
    db.commit()
    
    # Log the closure
    create_audit_log(
        db, 
        current_user.id, 
        "update", 
        str(claim.id),
        f"Closed claim: {claim.claim_number}",
        old_values={"status": old_status},
        new_values={"status": claim.status.value}
    )
    
    return {
        "message": f"Claim {claim.claim_number} has been closed",
        "claim_id": claim.id,
        "claim_number": claim.claim_number,
        "status": claim.status.value,
        "settlement_amount": float(claim.settlement_amount) if claim.settlement_amount else None,
        "closed_date": claim.closed_date
    }


@router.get("/urgent")
async def get_urgent_claims(
    limit: int = Query(50, ge=1, le=200, description="Maximum number of urgent claims to return"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get urgent claims requiring immediate attention."""
    
    # Get high priority or urgent claims that are still active
    urgent_claims = db.query(Claim).filter(
        Claim.priority.in_([ClaimPriority.HIGH, ClaimPriority.URGENT]),
        Claim.status.in_([ClaimStatus.SUBMITTED, ClaimStatus.UNDER_REVIEW, ClaimStatus.INVESTIGATING, ClaimStatus.PENDING_DOCS])
    ).order_by(
        Claim.priority.desc(),
        Claim.created_at.asc()
    ).limit(limit).all()
    
    # Log the read operation
    create_audit_log(
        db, 
        current_user.id, 
        "read", 
        details=f"Retrieved {len(urgent_claims)} urgent claims"
    )
    
    return {
        "urgent_claims": [
            {
                "id": claim.id,
                "claim_number": claim.claim_number,
                "customer_name": f"{claim.customer.first_name} {claim.customer.last_name}",
                "type": claim.type.value,
                "priority": claim.priority.value,
                "status": claim.status.value,
                "claimed_amount": float(claim.claimed_amount),
                "incident_date": claim.incident_date,
                "reported_date": claim.reported_date,
                "days_open": (date.today() - claim.reported_date).days,
                "adjuster_name": claim.adjuster_name
            }
            for claim in urgent_claims
        ],
        "total_urgent": len(urgent_claims)
    }