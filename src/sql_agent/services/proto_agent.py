from dataclasses import dataclass
import re

from dotenv import load_dotenv
from langchain.agents import create_agent

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.messages import HumanMessage,AIMessage
from langchain.tools import tool, ToolRuntime
from sqlalchemy import or_, select, func
from sql_agent.database.database_conn import SessionLocal, Employee, Chat_History
from sqlalchemy.orm import selectinload

import logging
import time

logger = logging.getLogger(__name__)

load_dotenv()


@dataclass
class Context:
    user_id: int
    access_role: str


def format_employee(emp: Employee) -> str:
    return f"(id={emp.id}, name={emp.name}, email={emp.email}, role={emp.role})"


async def get_me(db, user_id: int) -> Employee | None:
    return await db.scalar(select(Employee).where(Employee.user_id == user_id))


@tool
async def get_my_details(runtime: ToolRuntime[Context]) -> str:
    """Get the logged-in user's own employee details."""

    async with SessionLocal() as db:
        try:
            me = await get_me(db, runtime.context.user_id)
            if me is None:
                return "No employee profile is linked to your account."
            return format_employee(me)

        except Exception as e:
            return f"Database error: {e}"


@tool
async def list_my_team(runtime: ToolRuntime[Context], role: str | None = None) -> str:
    """List the employees who report to the logged-in manager. Optionally filter by role."""

    if runtime.context.access_role == "manager":
        async with SessionLocal() as db:
            try:
                me = await get_me(db, runtime.context.user_id)
                if me is None:
                    return "No employee profile is linked to your account."

                stmt = select(Employee).where(Employee.manager_id == me.id)
                if role:
                    stmt = stmt.where(func.lower(Employee.role) == role.strip().lower())

                team = (await db.scalars(stmt)).all()
                if not team:
                    return "No records found."

                return "\n".join(format_employee(emp) for emp in team)

            except Exception as e:
                return f"Database error: {e}"
            
    elif runtime.context.access_role == 'admin':
        return "Access Denied!!"

    else:
        async with SessionLocal() as db:
            try:
                me = await get_me(db,runtime.context.user_id)
                if me is None:
                    return "No employee profile is linked to your account"
        
                team = (await db.scalars(select(Employee).where(Employee.manager_id == me.manager_id))).all()
        
                if team is None:
                    return "nobody else in ur team found"
        
                return "\n".join(format_employee(e) for e in team)
        
            except Exception as e:
                return "Database error: "+ e
        


@tool
async def get_employee_by_name(name: str, runtime: ToolRuntime[Context]) -> str:
    """Get an employee by name. Managers can look up their team; employees can only look up themselves."""

    async with SessionLocal() as db:
        try:
            me = await get_me(db, runtime.context.user_id)
            if me is None:
                return "No employee profile is linked to your account."

            search = name.strip().lower()

            if runtime.context.access_role == "manager":
                matches = (await db.scalars(
                    select(Employee).where(
                        func.lower(Employee.name) == search,
                        or_(Employee.manager_id == me.id, Employee.id == me.id)
                    )
                )).all()
            else:
                matches = [me] if me.name.lower() == search else []

            if not matches:
                return f"No accessible employee found with the name {name.strip()}."

            return "\n".join(format_employee(emp) for emp in matches)

        except Exception as e:
            return f"Database error: {e}"

@tool
async def add_employee(name: str, email: str, role: str, runtime: ToolRuntime[Context]) -> str:
    """Add ONE employee to the logged-in manager's team. Managers only."""

    if runtime.context.access_role != "manager":
        return "Access denied: only managers can add employees."

    name, email, role = name.strip(), email.strip().lower(), role.strip()

    if not name or not email or not role:
        return "name, email and role cannot be empty."

    async with SessionLocal() as db:
        try:
            me = await get_me(db, runtime.context.user_id)
            if me is None:
                return "No employee profile is linked to your account."

            existing = await db.scalar(select(Employee).options(selectinload(Employee.user)).where(func.lower(Employee.email) == email))

            if existing:
                if existing.id == me.id:
                    return "You cannot add yourself to your own team."

                if existing.user is not None and existing.user.access_role == "admin":
                    return "Admins cannot be added to a team."

                if existing.manager_id is not None:
                    return f"Employee already belongs to a team. Existing record: {format_employee(existing)}"

                existing.manager_id = me.id
                existing.role = role
                await db.commit()
                return f"Employee {existing.name} ({existing.email}) added to your team as {role}."

            db.add(Employee(name=name, email=email, role=role, manager_id=me.id))
            await db.commit()
            return f"Employee {name} ({email}) added to your team as {role}."

        except Exception as e:
            await db.rollback()
            return f"Database error: {e}"

UPDATE_PATTERN = re.compile(r"^update\s+employees\s+set\s+.+\s+where\s+.+$", re.IGNORECASE | re.DOTALL)
BLOCKED_PATTERN = re.compile(r"\b(select|users|insert|delete|drop|alter|create|attach|detach|pragma)\b", re.IGNORECASE)


async def snapshot_employees(db) -> dict:
    rows = await db.execute(
        select(Employee.id, Employee.name, Employee.email, Employee.role, Employee.user_id, Employee.manager_id)
    )
    return {row.id: tuple(row) for row in rows.all()}


@tool
async def update_employee(email: str, query: str, runtime: ToolRuntime[Context]) -> str:
    """
    Update the name and/or role of ONE employee in the logged-in manager's team. Managers only.
    email: the current email of the employee to update.
    query: one SQLite UPDATE statement on the employees table that changes only name and/or role.
    """

    if runtime.context.access_role != "manager":
        return "Access denied: only managers can update employees."

    email = email.strip().lower()
    query = query.strip().rstrip(";").strip()

    if not email:
        return "email cannot be empty."

    if ";" in query or not UPDATE_PATTERN.match(query):
        return "Only one UPDATE employees SET ... WHERE ... query is allowed."

    if BLOCKED_PATTERN.search(query):
        return "Query rejected: it contains a keyword that is not allowed."

    async with SessionLocal() as db:
        try:
            me = await get_me(db, runtime.context.user_id)
            if me is None:
                return "No employee profile is linked to your account."

            emp = await db.scalar(select(Employee).where(func.lower(Employee.email) == email))

            if emp is None:
                return f"No employee with email {email} found. Update not made."

            if emp.manager_id != me.id:
                return "Access denied: this employee is not in your team."

            before = await snapshot_employees(db)

            conn =  await db.connection()

            await conn.exec_driver_sql(query)

            after = await snapshot_employees(db)

            changed_ids = {i for i in before.keys() | after.keys() if before.get(i) != after.get(i)}

            if not changed_ids:
                await db.rollback()
                return "No changes were made. The values may already be the same, or the WHERE clause matched nothing."

            if changed_ids != {emp.id}:
                await db.rollback()
                return "Update rejected: the query must change only the selected employee."

            # tuple order: (id, name, email, role, user_id, manager_id)
            old, new = before[emp.id], after[emp.id]

            if (old[2], old[4], old[5]) != (new[2], new[4], new[5]):
                await db.rollback()
                return "Update rejected: only name and role can be changed."

            if not (new[1] or "").strip() or not (new[3] or "").strip():
                await db.rollback()
                return "Update rejected: name and role cannot be empty."

            await db.commit()
            await db.refresh(emp)
            return f"Employee updated: {format_employee(emp)}"

        except Exception as e:
            await db.rollback()
            return f"Database error: {e}"


@tool
async def get_my_manager(runtime: ToolRuntime[Context]) -> str:
    """Get the logged-in user's manager details."""

    async with SessionLocal() as db:
        try:
            me = await get_me(db, runtime.context.user_id)
            if runtime.context.access_role == 'manager':
                return "your the manager only."
            if me is None:
                return "No employee profile is linked to your account."

            if me.manager_id is None:
                return "You do not have a manager assigned."

            manager = await db.get(Employee, me.manager_id)
            if manager is None:
                return "Your manager's record could not be found."

            return format_employee(manager)

        except Exception as e:
            return f"Database error: {e}"

model = ChatGoogleGenerativeAI(model="gemini-2.5-flash")
agent = create_agent(
    model=model,
    tools=[get_my_details, list_my_team, get_employee_by_name, add_employee, update_employee, get_my_manager],
    context_schema=Context,
    system_prompt="""
You are an assistant that manages employee records.

- To show the user's own details, call get_my_details.
- To list the user's team, or list it by role, call list_my_team.
- To find one employee by name, call get_employee_by_name.
- To show who the user's manager is, call get_my_manager.
- To add an employee, call add_employee. name, email and role are required; ask for any that are missing.
- To update an employee's name or role, call update_employee with their current email and one SQLite UPDATE query.
  Schema: employees(id INTEGER PRIMARY KEY, name TEXT, email TEXT, role TEXT, user_id INTEGER, manager_id INTEGER)
  Rules for the query:
  - Format: UPDATE employees SET <name and/or role> WHERE email = '<email>'
  - Only change the name and role columns.
  - Write values in single quotes, and double any single quote inside a value (O'Brien -> 'O''Brien').
  - Exactly one statement, no subqueries.
  Example: UPDATE employees SET role = 'Senior Developer' WHERE email = 'chirag@gmail.com'
  Ask for the email if it's missing.
- If a tool returns "Access denied", tell the user they don't have permission.
- You cannot access user accounts, passwords or login details.
- Answer using only tool results. Never invent data.
"""
)
# from sql_agent.database.database_conn import SessionLocal, Employee, ChatMessage

MAX_TURNS = 5


async def load_history(user_id: int) -> list:
    """Last MAX_TURNS turns for this user, oldest first."""
    async with SessionLocal() as db:
        rows = await db.scalars(
            select(Chat_History)
            .where(Chat_History.user_id == user_id)
            .order_by(Chat_History.id.desc())
            .limit(MAX_TURNS * 2)
        )

        rows = rows.all()

    rows = list(reversed(rows))  # newest-first → oldest-first
    return [
        HumanMessage(content=r.content) if r.role == "human" else AIMessage(content=r.content)
        for r in rows
    ]


async def save_turn(user_id: int, prompt: str, answer: str) -> None:
    """Save the question and answer together in one commit."""
    async with SessionLocal() as db:
        try:
            db.add_all([
                Chat_History(user_id=user_id, role="human", content=prompt),
                Chat_History(user_id=user_id, role="ai", content=answer),
            ])
            await db.commit()
        except Exception:
            await db.rollback()
            logger.exception("save_turn_failed user_id=%s", user_id)



async def response(prompt: str, user_id: int, access_role: str) -> dict:
    prompt = prompt.strip()
    if not prompt:
        return {"steps": [], "response": None, "error": "Prompt cannot be empty."}

    history = await load_history(user_id)
    messages = history + [HumanMessage(content=prompt)]
    steps = []
    final_answer = ""
    llm_calls = 0
    start = time.perf_counter()

    try:
        async for chunk in agent.astream(
            {"messages": list(messages)},
            context=Context(user_id=user_id, access_role=access_role),
            stream_mode="updates"
        ):
            logger.info(chunk)
            for step, data in chunk.items():
                if not data:
                    continue
                if step != "tools":
                    llm_calls += 1

                for msg in data.get("messages", []):
                    if getattr(msg, "tool_calls", None):
                        for call in msg.tool_calls:
                            steps.append({
                                "step": step,
                                "type": "tool_call",
                                "tool": call["name"],
                                "args": call["args"],
                            })
                    else:
                        steps.append({
                            "step": step,
                            "type": "tool_result" if step == "tools" else "message",
                            "content": msg.text,
                        })
                        if step != "tools":
                            final_answer = msg.text

        if final_answer:
            await save_turn(user_id,prompt,final_answer)

        duration_ms = (time.perf_counter() - start) * 1000
        tools_used = [s["tool"] for s in steps if s["type"] == "tool_call"]
        logger.info(
            "agent_run user_id=%s role=%s duration_ms=%.0f llm_calls=%d tools=%s prompt_chars=%d",
            user_id, access_role, duration_ms, llm_calls, tools_used, len(prompt),
        )

        return {"steps": steps, "response": final_answer}

    except Exception as e:
        duration_ms = (time.perf_counter() - start) * 1000
        logger.exception(
            "agent_run_failed user_id=%s role=%s duration_ms=%.0f llm_calls=%d",
            user_id, access_role, duration_ms, llm_calls,
        )
        return {"steps": steps, "response": None, "error": str(e)}