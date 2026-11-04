import os
import sys

# Add backend directory to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.security import get_password_hash
from app.db.database import SessionLocal
from app.db.models import AdminUser


def seed_admin():
    db = SessionLocal()
    try:
        admin_email = "admin@govschemes.local"
        admin = db.query(AdminUser).filter(AdminUser.email == admin_email).first()
        if admin:
            print(f"Admin user {admin_email} already exists.")
            return

        new_admin = AdminUser(
            email=admin_email,
            hashed_password=get_password_hash("Admin@123"),
            full_name="System Administrator",
            is_active=True
        )
        db.add(new_admin)
        db.commit()
        print(f"Successfully created default admin: {admin_email} / Admin@123")
    except Exception as e:
        print(f"Error seeding admin: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_admin()
