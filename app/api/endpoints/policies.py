"""
Policy management endpoints for AI-powered insurance CRM system.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
from datetime import date

from app.models import (
    Policy, PolicyCreate, PolicyUpdate, PolicyResponse, PolicyStatus, PolicyType,
    Customer, User, AuditLog, AuditAction, AuditEntityType
)
from app.models.database import get_db
from app.core.security import get_current_user

router = APIRouter()


def create_audit_log(db: Session, user_id: int, action: str, entity_id: str = None, details: str = "", success: bool = True, old_values: dict = None, new_values: dict = None):
    """Create audit log entry for policy operations."""
    audit_log = AuditLog(
        user_id=user_id,
        action=AuditAction(action),
        entity_type=AuditEntityType.POLICY,
        entity_id=entity_id,
        description=details,
        old_values=old_values,
        new_values=new_values,
        success="true" if success else "false",
        module="policies",
        endpoint="/api/policies"
    )
    db.add(audit_log)
    db.commit()


@router.get("/", response_model=List[PolicyResponse])
async def get_policies(
    skip: int = Query(0, ge=0, description="Number of policies to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of policies to return"),
    status: Optional[PolicyStatus] = Query(None, description="Filter by policy status"),
    policy_type: Optional[PolicyType] = Query(None, description="Filter by policy type"),
    customer_id: Optional[int] = Query(None, description="Filter by customer ID"),
    underwriter: Optional[str] = Query(None, description="Filter by underwriter"),
    expiring_soon: Optional[bool] = Query(False, description="Show policies expiring within 30 days"),
    include_customer: bool = Query(False, description="Include customer information"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> List[PolicyResponse]:
    """Get policies with optional filtering and pagination."""
    
    # Build query
    query = db.query(Policy)
    
    # Include related data if requested
    if include_customer:
        query = query.options(joinedload(Policy.customer))
    
    # Apply filters
    if status:
        query = query.filter(Policy.status == status)
    
    if policy_type:
        query = query.filter(Policy.type == policy_type)
    
    if customer_id:
        query = query.filter(Policy.customer_id == customer_id)
    
    if underwriter:
        query = query.filter(Policy.underwriter.ilike(f"%{underwriter}%"))
    
    if expiring_soon:
        # Policies expiring within 30 days
        from datetime import timedelta
        thirty_days_from_now = date.today() + timedelta(days=30)
        query = query.filter(Policy.expiration_date <= thirty_days_from_now)
    
    # Apply pagination
    policies = query.offset(skip).limit(limit).all()
    
    # Log the read operation
    create_audit_log(
        db, 
        current_user.id, 
        "read", 
        details=f"Retrieved {len(policies)} policies with filters"
    )
    
    return [PolicyResponse.model_validate(policy) for policy in policies]


@router.get("/{policy_id}", response_model=PolicyResponse)
async def get_policy(
    policy_id: int,
    include_customer: bool = Query(False, description="Include customer information"),
    include_claims: bool = Query(False, description="Include policy claims"),
    include_documents: bool = Query(False, description="Include policy documents"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> PolicyResponse:
    """Get specific policy by ID with optional related data."""
    
    # Build query with optional eager loading
    query = db.query(Policy)
    
    if include_customer:
        query = query.options(joinedload(Policy.customer))
    if include_claims:
        query = query.options(joinedload(Policy.claims))
    if include_documents:
        query = query.options(joinedload(Policy.documents))
    
    policy = query.filter(Policy.id == policy_id).first()
    
    if not policy:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Policy with ID {policy_id} not found"
        )
    
    # Log the read operation
    create_audit_log(
        db, 
        current_user.id, 
        "read", 
        str(policy.id),
        f"Retrieved policy: {policy.policy_number} ({policy.product_name})"
    )
    
    return PolicyResponse.model_validate(policy)


@router.post("/", response_model=PolicyResponse)
async def create_policy(
    policy_data: PolicyCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> PolicyResponse:
    """Create a new policy."""
    
    # Check if policy number already exists
    existing_policy = db.query(Policy).filter(
        Policy.policy_number == policy_data.policy_number
    ).first()
    
    if existing_policy:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Policy number {policy_data.policy_number} already exists"
        )
    
    # Verify customer exists
    customer = db.query(Customer).filter(Customer.id == policy_data.customer_id).first()
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Customer with ID {policy_data.customer_id} not found"
        )
    
    # Validate dates
    if policy_data.effective_date >= policy_data.expiration_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Effective date must be before expiration date"
        )
    
    # Create new policy
    db_policy = Policy(**policy_data.model_dump())
    db.add(db_policy)
    db.commit()
    db.refresh(db_policy)
    
    # Log the creation
    create_audit_log(
        db, 
        current_user.id, 
        "create", 
        str(db_policy.id),
        f"Created new policy: {db_policy.policy_number} for customer {customer.customer_number}",
        new_values=policy_data.model_dump()
    )
    
    return PolicyResponse.model_validate(db_policy)


@router.put("/{policy_id}", response_model=PolicyResponse)
async def update_policy(
    policy_id: int,
    policy_data: PolicyUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> PolicyResponse:
    """Update an existing policy."""
    
    # Get existing policy
    policy = db.query(Policy).filter(Policy.id == policy_id).first()
    if not policy:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Policy with ID {policy_id} not found"
        )
    
    # Store old values for audit log
    old_values = {
        "status": policy.status.value,
        "premium_amount": float(policy.premium_amount),
        "coverage_amount": float(policy.coverage_amount),
        "underwriter": policy.underwriter
    }
    
    # Update policy fields
    update_data = policy_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(policy, field, value)
    
    db.commit()
    db.refresh(policy)
    
    # Store new values for audit log
    new_values = {
        "status": policy.status.value,
        "premium_amount": float(policy.premium_amount),
        "coverage_amount": float(policy.coverage_amount),
        "underwriter": policy.underwriter
    }
    
    # Log the update
    create_audit_log(
        db, 
        current_user.id, 
        "update", 
        str(policy.id),
        f"Updated policy: {policy.policy_number}",
        old_values=old_values,
        new_values=new_values
    )
    
    return PolicyResponse.model_validate(policy)


@router.post("/{policy_id}/approve")
async def approve_policy(
    policy_id: int,
    underwriter_notes: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> dict:
    """Approve a pending policy."""
    
    # Get existing policy
    policy = db.query(Policy).filter(Policy.id == policy_id).first()
    if not policy:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Policy with ID {policy_id} not found"
        )
    
    if policy.status != PolicyStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Policy {policy.policy_number} is not in pending status"
        )
    
    # Update policy status
    old_status = policy.status.value
    policy.status = PolicyStatus.ACTIVE
    policy.underwriter = f"{current_user.first_name} {current_user.last_name}"
    
    if underwriter_notes:
        policy.special_provisions = underwriter_notes
    
    db.commit()
    
    # Log the approval
    create_audit_log(
        db, 
        current_user.id, 
        "approve", 
        str(policy.id),
        f"Approved policy: {policy.policy_number}",
        old_values={"status": old_status},
        new_values={"status": policy.status.value, "underwriter": policy.underwriter}
    )
    
    return {
        "message": f"Policy {policy.policy_number} has been approved",
        "policy_id": policy.id,
        "status": policy.status.value,
        "underwriter": policy.underwriter
    }


@router.post("/{policy_id}/cancel")
async def cancel_policy(
    policy_id: int,
    reason: str = Query(..., description="Reason for cancellation"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> dict:
    """Cancel an active policy."""
    
    # Get existing policy
    policy = db.query(Policy).filter(Policy.id == policy_id).first()
    if not policy:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Policy with ID {policy_id} not found"
        )
    
    if policy.status not in [PolicyStatus.ACTIVE, PolicyStatus.PENDING]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Policy {policy.policy_number} cannot be cancelled in {policy.status.value} status"
        )
    
    # Check for active claims
    active_claims = [c for c in policy.claims if c.status.value not in ["closed", "denied"]]
    if active_claims:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot cancel policy with {len(active_claims)} active claims"
        )
    
    # Update policy status
    old_status = policy.status.value
    policy.status = PolicyStatus.CANCELLED
    
    # Add cancellation reason to special provisions
    if policy.special_provisions:
        policy.special_provisions += f"\n\nCancellation reason: {reason}"
    else:
        policy.special_provisions = f"Cancellation reason: {reason}"
    
    db.commit()
    
    # Log the cancellation
    create_audit_log(
        db, 
        current_user.id, 
        "update", 
        str(policy.id),
        f"Cancelled policy: {policy.policy_number}. Reason: {reason}",
        old_values={"status": old_status},
        new_values={"status": policy.status.value}
    )
    
    return {
        "message": f"Policy {policy.policy_number} has been cancelled",
        "policy_id": policy.id,
        "status": policy.status.value,
        "reason": reason
    }


@router.get("/{policy_id}/claims")
async def get_policy_claims(
    policy_id: int,
    status: Optional[str] = Query(None, description="Filter claims by status"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all claims for a specific policy."""
    
    # Check if policy exists
    policy = db.query(Policy).filter(Policy.id == policy_id).first()
    if not policy:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Policy with ID {policy_id} not found"
        )
    
    claims = policy.claims
    
    # Filter by status if provided
    if status:
        claims = [c for c in claims if c.status.value == status]
    
    # Log the read operation
    create_audit_log(
        db, 
        current_user.id, 
        "read", 
        str(policy.id),
        f"Retrieved {len(claims)} claims for policy: {policy.policy_number}"
    )
    
    return {
        "policy_id": policy_id,
        "policy_number": policy.policy_number,
        "product_name": policy.product_name,
        "claims": claims,
        "total_claims": len(claims)
    }


@router.get("/expiring-soon")
async def get_expiring_policies(
    days: int = Query(30, ge=1, le=365, description="Number of days to look ahead"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get policies expiring within specified number of days."""
    
    from datetime import timedelta
    cutoff_date = date.today() + timedelta(days=days)
    
    expiring_policies = db.query(Policy).filter(
        Policy.status == PolicyStatus.ACTIVE,
        Policy.expiration_date <= cutoff_date,
        Policy.expiration_date >= date.today()
    ).all()
    
    # Log the read operation
    create_audit_log(
        db, 
        current_user.id, 
        "read", 
        details=f"Retrieved {len(expiring_policies)} policies expiring within {days} days"
    )
    
    return {
        "cutoff_date": cutoff_date,
        "days_ahead": days,
        "expiring_policies": [
            {
                "id": p.id,
                "policy_number": p.policy_number,
                "customer_name": f"{p.customer.first_name} {p.customer.last_name}",
                "product_name": p.product_name,
                "expiration_date": p.expiration_date,
                "days_until_expiry": (p.expiration_date - date.today()).days,
                "premium_amount": float(p.premium_amount)
            }
            for p in expiring_policies
        ],
        "total_expiring": len(expiring_policies)
    }