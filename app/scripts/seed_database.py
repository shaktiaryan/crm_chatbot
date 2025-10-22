"""
Database seeding script with dummy data for AI-powered insurance CRM system.

This script demonstrates how to populate the database with sample data
for development and testing purposes.
"""

from sqlalchemy.orm import Session
from app.models import (
    SessionLocal, 
    User, Customer, Policy, Claim, ChatSession, ChatMessage, Document, AuditLog,
    DUMMY_USERS, DUMMY_CUSTOMERS, DUMMY_POLICIES, DUMMY_CLAIMS,
    DUMMY_CHAT_SESSIONS, DUMMY_CHAT_MESSAGES, DUMMY_DOCUMENTS, DUMMY_AUDIT_LOGS
)
from app.core.security import get_password_hash


def seed_users(db: Session):
    """Seed user data with hashed passwords."""
    print("Seeding users...")
    
    for user_data in DUMMY_USERS:
        # Check if user already exists
        existing_user = db.query(User).filter(User.email == user_data["email"]).first()
        if existing_user:
            print(f"User {user_data['email']} already exists, skipping...")
            continue
        
        # Create user with hashed password
        db_user = User(
            id=user_data["id"],
            email=user_data["email"],
            username=user_data["username"],
            hashed_password=get_password_hash("pass123"),  # Default password for demo
            first_name=user_data["first_name"],
            last_name=user_data["last_name"],
            role=user_data["role"],
            status=user_data["status"],
            phone=user_data["phone"],
            department=user_data["department"],
            last_login=user_data["last_login"],
            created_at=user_data["created_at"],
            updated_at=user_data["updated_at"]
        )
        db.add(db_user)
    
    db.commit()
    print(f"Seeded {len(DUMMY_USERS)} users")


def seed_customers(db: Session):
    """Seed customer data."""
    print("Seeding customers...")
    
    for customer_data in DUMMY_CUSTOMERS:
        # Check if customer already exists
        existing_customer = db.query(Customer).filter(
            Customer.customer_number == customer_data["customer_number"]
        ).first()
        if existing_customer:
            print(f"Customer {customer_data['customer_number']} already exists, skipping...")
            continue
        
        db_customer = Customer(**customer_data)
        db.add(db_customer)
    
    db.commit()
    print(f"Seeded {len(DUMMY_CUSTOMERS)} customers")


def seed_policies(db: Session):
    """Seed policy data."""
    print("Seeding policies...")
    
    for policy_data in DUMMY_POLICIES:
        # Check if policy already exists
        existing_policy = db.query(Policy).filter(
            Policy.policy_number == policy_data["policy_number"]
        ).first()
        if existing_policy:
            print(f"Policy {policy_data['policy_number']} already exists, skipping...")
            continue
        
        db_policy = Policy(**policy_data)
        db.add(db_policy)
    
    db.commit()
    print(f"Seeded {len(DUMMY_POLICIES)} policies")


def seed_claims(db: Session):
    """Seed claim data."""
    print("Seeding claims...")
    
    for claim_data in DUMMY_CLAIMS:
        # Check if claim already exists
        existing_claim = db.query(Claim).filter(
            Claim.claim_number == claim_data["claim_number"]
        ).first()
        if existing_claim:
            print(f"Claim {claim_data['claim_number']} already exists, skipping...")
            continue
        
        db_claim = Claim(**claim_data)
        db.add(db_claim)
    
    db.commit()
    print(f"Seeded {len(DUMMY_CLAIMS)} claims")


def seed_chat_sessions(db: Session):
    """Seed chat session data."""
    print("Seeding chat sessions...")
    
    for session_data in DUMMY_CHAT_SESSIONS:
        # Check if session already exists
        existing_session = db.query(ChatSession).filter(
            ChatSession.session_id == session_data["session_id"]
        ).first()
        if existing_session:
            print(f"Chat session {session_data['session_id']} already exists, skipping...")
            continue
        
        db_session = ChatSession(**session_data)
        db.add(db_session)
    
    db.commit()
    print(f"Seeded {len(DUMMY_CHAT_SESSIONS)} chat sessions")


def seed_chat_messages(db: Session):
    """Seed chat message data."""
    print("Seeding chat messages...")
    
    for message_data in DUMMY_CHAT_MESSAGES:
        # Check if message already exists (by session_id and timestamp)
        existing_message = db.query(ChatMessage).filter(
            ChatMessage.session_id == message_data["session_id"],
            ChatMessage.timestamp == message_data["timestamp"]
        ).first()
        if existing_message:
            continue
        
        db_message = ChatMessage(**message_data)
        db.add(db_message)
    
    db.commit()
    print(f"Seeded {len(DUMMY_CHAT_MESSAGES)} chat messages")


def seed_documents(db: Session):
    """Seed document data."""
    print("Seeding documents...")
    
    for document_data in DUMMY_DOCUMENTS:
        # Check if document already exists
        existing_document = db.query(Document).filter(
            Document.document_id == document_data["document_id"]
        ).first()
        if existing_document:
            print(f"Document {document_data['document_id']} already exists, skipping...")
            continue
        
        db_document = Document(**document_data)
        db.add(db_document)
    
    db.commit()
    print(f"Seeded {len(DUMMY_DOCUMENTS)} documents")


def seed_audit_logs(db: Session):
    """Seed audit log data."""
    print("Seeding audit logs...")
    
    for audit_data in DUMMY_AUDIT_LOGS:
        db_audit = AuditLog(**audit_data)
        db.add(db_audit)
    
    db.commit()
    print(f"Seeded {len(DUMMY_AUDIT_LOGS)} audit logs")


def seed_all_data():
    """Seed all dummy data into the database."""
    print("Starting database seeding...")
    print("=" * 50)
    
    db = SessionLocal()
    try:
        # Seed in order due to foreign key dependencies
        seed_users(db)
        seed_customers(db)
        seed_policies(db)
        seed_claims(db)
        seed_chat_sessions(db)
        seed_chat_messages(db)
        seed_documents(db)
        seed_audit_logs(db)
        
        print("=" * 50)
        print("Database seeding completed successfully!")
        print("\nSample data available:")
        print("- 5 Users (admin, manager, agents)")
        print("- 5 Customers (individual, business, corporate)")
        print("- 6 Policies (auto, home, life, business, health, umbrella)")
        print("- 5 Claims (various types and statuses)")
        print("- 3 Chat Sessions with 10 messages")
        print("- 5 Documents (photos, reports, contracts)")
        print("- 8 Audit Log entries")
        print("\nDefault login credentials:")
        print("- Username: admin, Password: password123")
        print("- Username: sarah.johnson, Password: password123")
        print("- Username: mike.chen, Password: password123")
        print("- Username: emma.davis, Password: password123")
        
    except Exception as e:
        print(f"Error seeding database: {e}")
        db.rollback()
        raise
    finally:
        db.close()


def clear_all_data():
    """Clear all data from the database (for development purposes)."""
    print("Clearing all data from database...")
    
    db = SessionLocal()
    try:
        # Delete in reverse order due to foreign key constraints
        db.query(AuditLog).delete()
        db.query(Document).delete()
        db.query(ChatMessage).delete()
        db.query(ChatSession).delete()
        db.query(Claim).delete()
        db.query(Policy).delete()
        db.query(Customer).delete()
        db.query(User).delete()
        
        db.commit()
        print("All data cleared successfully!")
        
    except Exception as e:
        print(f"Error clearing database: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    # Run seeding
    seed_all_data()