from fastapi import APIRouter, HTTPException, status
from sqlmodel import select
from models.user import User
from database import SessionDep
from schemas.user_schema import UserCreate, UserRead, UserLogin
from services.hashing import getPasswordhash, verifyPassword
from sqlalchemy.exc import SQLAlchemyError

router = APIRouter()

@router.post("/login", response_model=UserRead)
async def login(data: UserLogin, session: SessionDep):
    statement = select(User).where(data.user==User.user)
    result = await session.execute(statement)
    user=result.scalars().first()
    if not user or not verifyPassword(data.password, user.passwordHash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Invalid credentials')
    return user

@router.post("/createUser", response_model=UserRead)
async def createUser(data: UserCreate, session: SessionDep):
    passwordHashing = getPasswordhash(data.password)

    newUser=User( #type: ignore
        nombre=data.nombre,
        user=data.user,
        passwordHash=passwordHashing,
        isAdmin=data.isAdmin
    )

    try:
        session.add(newUser)
        await session.commit()
        await session.refresh(newUser)
    except SQLAlchemyError:
        await session.rollback()
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")

    return newUser