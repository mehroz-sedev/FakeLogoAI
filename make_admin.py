
import sys

from app.database import SessionLocal
from app.models import User

if len(sys.argv) != 2:
    print("Usage: python make_admin.py user@example.com")
    raise SystemExit(1)

email = sys.argv[1].strip().lower()

db = SessionLocal()

try:
    user = db.query(User).filter(User.email == email).first()

    if not user:
        print("User not found. Register this account first.")
        raise SystemExit(1)

    user.is_admin = True
    db.commit()

    print(f"Admin access enabled for {user.email}")

finally:
    db.close()
