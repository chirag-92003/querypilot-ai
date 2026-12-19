from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sql_agent.database.database_conn import get_db, User, Employee
from sql_agent.security.jwtutil import create_token
from sql_agent.security.password_hasher import hash_password, verify_password
from sql_agent.schemas.schemes import RegisterRequest, UserResponse

router = APIRouter(tags=["Auth"])


@router.post(
    "/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED
)
async def register(request: RegisterRequest, db: AsyncSession = Depends(get_db)):
    email = request.email.strip().lower()

    existing_user = await db.scalars(
        select(User).where(func.lower(User.email) == email)
    )

    if existing_user.one_or_none():
        raise HTTPException(status_code=400, detail="Email already registered")

        # /register
    new_user = User(
        name=request.name.strip(),
        email=email,
        password=await hash_password(request.password),
    )

    try:
        db.add(new_user)
        await db.flush()

        employee = await db.scalar(
            select(Employee).where(func.lower(Employee.email) == email)
        )

        if employee is None:
            db.add(
                Employee(
                    name=new_user.name,
                    email=email,
                    role="Not assigned",
                    user_id=new_user.id,
                )
            )
        elif employee.user_id is None:
            employee.user_id = new_user.id

        await db.commit()
    except Exception:
        await db.rollback()
        raise HTTPException(status_code=500, detail="Registration failed")

    await db.refresh(new_user)
    return new_user


@router.post("/login")
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)
):
    email = form_data.username.strip().lower()

    user = await db.scalar(select(User).where(func.lower(User.email) == email))

    pwd_not_ok = user is None or not await verify_password(
        form_data.password, user.password
    )

    if pwd_not_ok:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = create_token(user.id, user.access_role)

    return {"access_token": token, "token_type": "bearer"}
