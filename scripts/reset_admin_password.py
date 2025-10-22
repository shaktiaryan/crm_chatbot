from app.core.database import SessionLocal
from app.models.user import User
from app.core.security import get_password_hash

# Set new password for admin user
NEW_PASSWORD = "admin123"

if __name__ == "__main__":
    db = SessionLocal()
    admin = db.query(User).filter(User.email == "admin@insurancecrm.com").first()
    if admin:
        admin.hashed_password = get_password_hash(NEW_PASSWORD)
        db.commit()
        print("Admin password reset to 'admin123'.")
    else:
        print("Admin user not found.")
    db.close()
