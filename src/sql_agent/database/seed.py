from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

import asyncio
from sql_agent.database.database_conn import Department, Project


async def seed_departments(db: AsyncSession):

    departments = [
        {"name": "IT"},
        {"name": "Human Resources"},
        {"name": "Finance"},
        {"name": "Marketing"},
        {"name": "Sales"},
        {"name": "Operations"},
        {"name": "Research and Development"},
        {"name": "Legal"},
        {"name": "Administration"},
        {"name": "Customer Support"},
    ]

    stmt = (
        insert(Department)
        .values(departments)
        .on_conflict_do_nothing(index_elements=["name"])
    )

    await db.execute(stmt)


async def seed_projects(db: AsyncSession):

    projects = [
        {
            "name": "Enterprise Resource Planning",
            "client": "Microsoft",
        },
        {
            "name": "Cloud Migration",
            "client": "Amazon",
        },
        {
            "name": "Media Management System",
            "client": "Warner Bros.",
        },
        {
            "name": "Banking Automation",
            "client": "HSBC",
        },
        {
            "name": "Customer Analytics",
            "client": "Walmart",
        },
        {
            "name": "AI Document Processing",
            "client": "Deloitte",
        },
        {
            "name": "Supply Chain Management",
            "client": "Toyota",
        },
        {
            "name": "Employee Management System",
            "client": "Internal",
        },
    ]

    stmt = (
        insert(Project).values(projects).on_conflict_do_nothing(index_elements=["name"])
    )

    await db.execute(stmt)


async def seed_database(db: AsyncSession):

    try:
        await seed_departments(db)
        await seed_projects(db)

        await db.commit()

        print("Database seeded successfully")

    except Exception:
        await db.rollback()
        raise


async def main():
    from sql_agent.database.database_conn import get_db

    async for db in get_db():
        await seed_database(db)


if __name__ == "__main__":
    asyncio.run(main())
