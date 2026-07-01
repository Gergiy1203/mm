import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.crud import create_user, get_user_by_email
from app.database import SessionLocal


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a dashboard user")
    parser.add_argument("--email", required=True)
    parser.add_argument("--password", required=True)
    args = parser.parse_args()

    db = SessionLocal()
    try:
        if get_user_by_email(db, args.email):
            print(f"User already exists: {args.email}")
            return
        user = create_user(db, args.email, args.password)
        print(f"Created user #{user.id}: {user.email}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
