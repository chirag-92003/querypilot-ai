import sys

from sqlalchemy import select, func

from sql_agent.database.database_conn import SessionLocal, User


def make_admin(email: str) -> None:
    with SessionLocal() as db:
        user = db.scalar(select(User).where(func.lower(User.email) == email.strip().lower()))

        if user is None:
            print(f"No user found with email {email}. Register first.")
            return

        user.access_role = "admin"
        db.commit()
        print(f"{user.email} is now an admin.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python -m sql_agent.make_admin <email>")
        sys.exit(1)

    make_admin(sys.argv[1])