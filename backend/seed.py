"""Idempotent database seed script creating a test user account."""

import os
import sys

from sqlalchemy.orm import Session

# Ensure backend/ is on sys.path when executed directly
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models.user import User

DEFAULT_TEST_EMAIL = os.getenv("SEED_USER_EMAIL", "test@example.com")
DEFAULT_TEST_PASSWORD = os.getenv("SEED_USER_PASSWORD", "TestPass123!")


def seed_test_user(db: Session) -> User:
    """Create the default test user if it does not already exist."""
    email = DEFAULT_TEST_EMAIL.strip().lower()
    user = db.query(User).filter(User.email == email).first()
    if user is not None:
        print(f"Test user already exists: {email} (id={user.id})")
        return user

    user = User(email=email, hashed_password=hash_password(DEFAULT_TEST_PASSWORD))
    db.add(user)
    db.commit()
    db.refresh(user)
    print(f"Created test user: {email} (id={user.id})")
    return user


if __name__ == "__main__":
    with SessionLocal() as session:
        seed_test_user(session)
