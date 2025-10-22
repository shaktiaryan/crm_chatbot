from app.models.database import SessionLocal
from app.models.user import User
from app.core.security import get_password_hash

def create_admin_user():
    db = SessionLocal()
    # Try to find by email first
    admin = db.query(User).filter(User.email == "admin@insurance.com").first()
    if admin:
        admin.hashed_password = get_password_hash("admin12345")
        admin.updated_at = datetime.utcnow()
        db.commit()
        print("Admin password reset to admin12345 for existing email admin@insurance.com")
        db.close()
        return

    # If not found by email, try to find existing 'admin' username and update it
    admin_by_username = db.query(User).filter(User.username == "admin").first()
    if admin_by_username:
        admin_by_username.email = "admin@insurance.com"
        admin_by_username.hashed_password = get_password_hash("admin12345")
        admin_by_username.updated_at = datetime.utcnow()
        db.commit()
        print("Updated existing 'admin' user with new admin@insurance.com email and password")
        db.close()
        return

    # Otherwise create a new admin user with a unique username
    base_username = "admin"
    username = base_username
    counter = 1
    while db.query(User).filter(User.username == username).first():
        username = f"{base_username}{counter}"
        counter += 1

    admin = User(
        email="admin@insurance.com",
        username=username,
        first_name="System",
        last_name="Administrator",
        role="ADMIN",
        status="ACTIVE",
        phone="+1-555-0001",
        department="IT",
        hashed_password=get_password_hash("admin12345"),
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    db.add(admin)
    db.commit()
    print(f"Admin user created: admin@insurance.com / admin12345 (username: {username})")
    db.close()

if __name__ == "__main__":
    from datetime import datetime
    create_admin_user()
