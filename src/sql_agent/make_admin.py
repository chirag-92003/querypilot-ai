import sys

from sqlalchemy import select, func
import asyncio

from sql_agent.database.database_conn import SessionLocal, User


async def make_admin(email: str) -> None:
    async with SessionLocal() as db:
        user = await db.scalar(
            select(User).where(func.lower(User.email) == email.strip().lower())
        )

        if user is None:
            print(f"No user found with email {email}. Register first.")
            return

        user.access_role = "admin"
        await db.commit()
        print(f"{user.email} is now an admin.")


async def main():
    if len(sys.argv) != 2:
        print("Usage: python -m sql_agent.make_admin <email>")
        sys.exit(1)

    await make_admin(sys.argv[1])


asyncio.run(main())
