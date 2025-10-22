from app.models.database import SessionLocal
from app.models.user import User
from app.core.security import get_password_hash

def reset_admin_password():
    db = SessionLocal()
    admin = db.query(User).filter(User.email == "admin@insurancecrm.com").first()
    if admin:
        admin.hashed_password = get_password_hash("admin123")
        db.commit()
        print("Admin password reset to admin123")
    else:
        print("Admin user not found!")
    db.close()

if __name__ == "__main__":
    reset_admin_password()
