from app.models.database import SessionLocal
from app.models.user import User
from app.core.security import get_password_hash

def reset_emma_password():
    db = SessionLocal()
    emma = db.query(User).filter(User.email == "emma.davis@insurancecrm.com").first()
    if emma:
        emma.hashed_password = get_password_hash("emma12345")
        db.commit()
        print("Emma Davis password reset to emma12345")
    else:
        print("Emma Davis user not found!")
    db.close()

if __name__ == "__main__":
    reset_emma_password()
