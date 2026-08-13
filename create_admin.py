"""
Script to create a Super Admin user for initial setup.
Run this once to create your first Super Admin account.
"""

import sys
from app.models.database import db, User, UserRole, UserStatus
from app.services.auth import hash_password, generate_user_id
from datetime import datetime

def create_super_admin(email: str, password: str, full_name: str):
    """Create a Super Admin user"""
    try:
        # Initialize database tables
        db.create_tables()
        print("✓ Database tables created/verified")
        
        # Get a database session
        session = db.SessionLocal()
        
        try:
            # Check if admin already exists
            existing_admin = session.query(User).filter(User.email == email.lower()).first()
            if existing_admin:
                print(f"✗ Admin with email {email} already exists")
                return False
            
            # Create Super Admin
            admin = User(
                id=generate_user_id(),
                email=email.lower(),
                hashed_password=hash_password(password),
                full_name=full_name,
                role=UserRole.SUPER_ADMIN,
                status=UserStatus.APPROVED,  # Super Admins are auto-approved
                is_active=1,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            
            session.add(admin)
            session.commit()
            
            print(f"\n✓ Super Admin created successfully!")
            print(f"  Email: {email}")
            print(f"  Name: {full_name}")
            print(f"  Role: SUPER_ADMIN")
            print(f"\nYou can now login at: http://localhost:5173/admin/login")
            
            return True
            
        except Exception as e:
            session.rollback()
            print(f"✗ Error creating admin: {e}")
            return False
        finally:
            session.close()
            
    except Exception as e:
        print(f"✗ Database error: {e}")
        return False


if __name__ == "__main__":
    print("=" * 60)
    print("Create Super Admin User")
    print("=" * 60)
    
    # Get admin details
    print("\nEnter Super Admin details:")
    email = input("Email: ").strip()
    password = input("Password: ").strip()
    full_name = input("Full Name: ").strip()
    
    if not email or not password or not full_name:
        print("\n✗ All fields are required")
        sys.exit(1)
    
    # Validate password
    if len(password) < 8:
        print("\n✗ Password must be at least 8 characters")
        sys.exit(1)
    
    # Create admin
    print(f"\nCreating Super Admin...")
    success = create_super_admin(email, password, full_name)
    
    if success:
        print("\n" + "=" * 60)
        print("Setup complete! You can now start the application.")
        print("=" * 60)
    else:
        sys.exit(1)
