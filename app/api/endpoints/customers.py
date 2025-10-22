"""
Customer management endpoints for AI-powered insurance CRM system.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional

from app.models import (
    Customer, CustomerCreate, CustomerUpdate, CustomerResponse, CustomerStatus, CustomerType,
    User, AuditLog, AuditAction, AuditEntityType
)
from app.models.database import get_db
from app.core.security import get_current_user

router = APIRouter()


def create_audit_log(db: Session, user_id: int, action: str, entity_id: str = None, details: str = "", success: bool = True):
    """Create audit log entry for customer operations."""
    audit_log = AuditLog(
        user_id=user_id,
        action=AuditAction(action),
        entity_type=AuditEntityType.CUSTOMER,
        entity_id=entity_id,
        description=details,
        success="true" if success else "false",
        module="customers",
        endpoint="/api/customers"
    )
    db.add(audit_log)
    db.commit()


@router.get("/", response_model=List[CustomerResponse])
async def get_customers(
    skip: int = Query(0, ge=0, description="Number of customers to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of customers to return"),
    status: Optional[CustomerStatus] = Query(None, description="Filter by customer status"),
    customer_type: Optional[CustomerType] = Query(None, description="Filter by customer type"),
    search: Optional[str] = Query(None, description="Search by name or email"),
    include_policies: bool = Query(False, description="Include customer policies"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> List[CustomerResponse]:
    """Get customers with optional filtering and pagination."""
    
    # Build query
    query = db.query(Customer)
    
    # Include related data if requested
    if include_policies:
        query = query.options(joinedload(Customer.policies))
    
    # Apply filters
    if status:
        query = query.filter(Customer.status == status)
    
    if customer_type:
        query = query.filter(Customer.type == customer_type)
    
    if search:
        search_filter = f"%{search}%"
        query = query.filter(
            (Customer.first_name.ilike(search_filter)) |
            (Customer.last_name.ilike(search_filter)) |
            (Customer.email.ilike(search_filter)) |
            (Customer.business_name.ilike(search_filter))
        )
    
    # Apply pagination
    customers = query.offset(skip).limit(limit).all()
    
    # Log the read operation
    create_audit_log(
        db, 
        current_user.id, 
        "read", 
        details=f"Retrieved {len(customers)} customers with filters: status={status}, type={customer_type}, search={search}"
    )
    
    return [CustomerResponse.model_validate(customer) for customer in customers]


@router.get("/{customer_id}", response_model=CustomerResponse)
async def get_customer(
    customer_id: int,
    include_policies: bool = Query(False, description="Include customer policies"),
    include_claims: bool = Query(False, description="Include customer claims"),
    include_documents: bool = Query(False, description="Include customer documents"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> CustomerResponse:
    """Get specific customer by ID with optional related data."""
    
    # Build query with optional eager loading
    query = db.query(Customer)
    
    if include_policies:
        query = query.options(joinedload(Customer.policies))
    if include_claims:
        query = query.options(joinedload(Customer.claims))
    if include_documents:
        query = query.options(joinedload(Customer.documents))
    
    customer = query.filter(Customer.id == customer_id).first()
    
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Customer with ID {customer_id} not found"
        )
    
    # Log the read operation
    create_audit_log(
        db, 
        current_user.id, 
        "read", 
        str(customer.id),
        f"Retrieved customer: {customer.first_name} {customer.last_name} ({customer.customer_number})"
    )
    
    return CustomerResponse.model_validate(customer)


@router.post("/", response_model=CustomerResponse)
async def create_customer(
    customer_data: CustomerCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> CustomerResponse:
    """Create a new customer."""
    
    # Check if customer number already exists
    existing_customer = db.query(Customer).filter(
        Customer.customer_number == customer_data.customer_number
    ).first()
    
    if existing_customer:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Customer number {customer_data.customer_number} already exists"
        )
    
    # Check if email already exists
    existing_email = db.query(Customer).filter(Customer.email == customer_data.email).first()
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Customer with email {customer_data.email} already exists"
        )
    
    # Create new customer
    db_customer = Customer(**customer_data.model_dump())
    db.add(db_customer)
    db.commit()
    db.refresh(db_customer)
    
    # Log the creation
    create_audit_log(
        db, 
        current_user.id, 
        "create", 
        str(db_customer.id),
        f"Created new customer: {db_customer.first_name} {db_customer.last_name} ({db_customer.customer_number})"
    )
    
    return CustomerResponse.model_validate(db_customer)


@router.put("/{customer_id}", response_model=CustomerResponse)
async def update_customer(
    customer_id: int,
    customer_data: CustomerUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> CustomerResponse:
    """Update an existing customer."""
    
    # Get existing customer
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Customer with ID {customer_id} not found"
        )
    
    # Store old values for audit log
    old_values = {
        "first_name": customer.first_name,
        "last_name": customer.last_name,
        "email": customer.email,
        "status": customer.status.value,
        "phone_primary": customer.phone_primary
    }
    
    # Update customer fields
    update_data = customer_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(customer, field, value)
    
    db.commit()
    db.refresh(customer)
    
    # Store new values for audit log
    new_values = {
        "first_name": customer.first_name,
        "last_name": customer.last_name,
        "email": customer.email,
        "status": customer.status.value,
        "phone_primary": customer.phone_primary
    }
    
    # Log the update with old and new values
    audit_log = AuditLog(
        user_id=current_user.id,
        action=AuditAction.UPDATE,
        entity_type=AuditEntityType.CUSTOMER,
        entity_id=str(customer.id),
        description=f"Updated customer: {customer.first_name} {customer.last_name} ({customer.customer_number})",
        old_values=old_values,
        new_values=new_values,
        success="true",
        module="customers"
    )
    db.add(audit_log)
    db.commit()
    
    return CustomerResponse.model_validate(customer)


@router.delete("/{customer_id}")
async def delete_customer(
    customer_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> dict:
    """Delete a customer (soft delete by changing status)."""
    
    # Get existing customer
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Customer with ID {customer_id} not found"
        )
    
    # Check if customer has active policies
    active_policies = [p for p in customer.policies if p.status.value == "active"]
    if active_policies:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot delete customer with {len(active_policies)} active policies"
        )
    
    # Soft delete by changing status to inactive
    old_status = customer.status.value
    customer.status = CustomerStatus.INACTIVE
    db.commit()
    
    # Log the deletion
    audit_log = AuditLog(
        user_id=current_user.id,
        action=AuditAction.DELETE,
        entity_type=AuditEntityType.CUSTOMER,
        entity_id=str(customer.id),
        description=f"Soft deleted customer: {customer.first_name} {customer.last_name} ({customer.customer_number})",
        old_values={"status": old_status},
        new_values={"status": customer.status.value},
        success="true",
        module="customers"
    )
    db.add(audit_log)
    db.commit()
    
    return {"message": f"Customer {customer.customer_number} has been deactivated"}


@router.get("/{customer_id}/policies")
async def get_customer_policies(
    customer_id: int,
    status: Optional[str] = Query(None, description="Filter policies by status"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all policies for a specific customer."""
    
    # Check if customer exists
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Customer with ID {customer_id} not found"
        )
    
    policies = customer.policies
    
    # Filter by status if provided
    if status:
        policies = [p for p in policies if p.status.value == status]
    
    # Log the read operation
    create_audit_log(
        db, 
        current_user.id, 
        "read", 
        str(customer.id),
        f"Retrieved {len(policies)} policies for customer: {customer.customer_number}"
    )
    
    return {
        "customer_id": customer_id,
        "customer_number": customer.customer_number,
        "customer_name": f"{customer.first_name} {customer.last_name}",
        "policies": policies,
        "total_policies": len(policies)
    }


@router.get("/{customer_id}/claims")
async def get_customer_claims(
    customer_id: int,
    status: Optional[str] = Query(None, description="Filter claims by status"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all claims for a specific customer."""
    
    # Check if customer exists
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Customer with ID {customer_id} not found"
        )
    
    claims = customer.claims
    
    # Filter by status if provided
    if status:
        claims = [c for c in claims if c.status.value == status]
    
    # Log the read operation
    create_audit_log(
        db, 
        current_user.id, 
        "read", 
        str(customer.id),
        f"Retrieved {len(claims)} claims for customer: {customer.customer_number}"
    )
    
    return {
        "customer_id": customer_id,
        "customer_number": customer.customer_number,
        "customer_name": f"{customer.first_name} {customer.last_name}",
        "claims": claims,
        "total_claims": len(claims)
    }