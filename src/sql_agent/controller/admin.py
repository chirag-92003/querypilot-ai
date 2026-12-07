from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from sql_agent.database.database_conn import get_db, User, Employee
from sql_agent.security.dependencies import require_role
from sql_agent.schemas.schemes import (
    UpdateRoleRequest, UserResponse, UpdateJobRoleForManager, AdminUserRow
)

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/users", response_model=list[AdminUserRow])
def list_users(
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_role("admin"))
):
    rows = db.execute(
        select(
            User.id, User.name, User.email, User.access_role,
            Employee.id.label("employee_id"),
            Employee.role.label("job_role"),
        )
        .outerjoin(Employee, Employee.user_id == User.id)
        .order_by(User.id)
    ).all()

    return [AdminUserRow(**row._mapping) for row in rows]


@router.patch("/users/{user_id}/role", response_model=UserResponse)
def update_role(
    user_id: int,
    request: UpdateRoleRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_role("admin"))
):
    if user_id == current_user["user_id"]:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You cannot change your own role")

    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    user.access_role = request.access_role
    db.commit()
    db.refresh(user)

    return user


@router.patch("/emp/{emp_id}/jobrole")
def update_manager_job_role(
    emp_id: int,
    req: UpdateJobRoleForManager,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_role("admin"))
):
    emp = db.get(Employee, emp_id)
    if emp is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found")

    if emp.user_id == current_user["user_id"]:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You cannot change your own role")

    user = db.get(User, emp.user_id) if emp.user_id else None
    if user is None or user.access_role != "manager":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin can only update a manager's job role")

    job_role = req.job_role.strip()
    if not job_role:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Job role cannot be empty")

    emp.role = job_role
    db.commit()

    return {"message": "Manager job role updated", "job_role": emp.role}