from fastapi import APIRouter, HTTPException, status
from sqlmodel import select
from models.users import User
from database import SessionDep
from schemas.user_scheme import UserCreate, UserRead, UserLogin
from services.hashing import getPasswordhash, verifyPassword
from sqlalchemy.exc import SQLAlchemyError

router = APIRouter()

@router.post("/login", response_model=UserRead)
def login(data: UserLogin, session: SessionDep):
    result = session.exec(select(User).where(data.user==User.usuario))
    user=result.first()
    if not user or not verifyPassword(data.password, User.passwordHash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Invalid credentials')
    return user

@router.post("/createUser", response_model=UserRead)
def createUser(data: UserCreate, session: SessionDep):
    passwordHashing = getPasswordhash(data.password)

    newUser=User( #type: ignore
        nombre=data.nombre,
        usuario=data.user,
        passwordHash=passwordHashing,
        isAdmin=data.isAdmin
    )

    try:
        session.add(newUser)
        session.commit()
        session.refresh(newUser)
    except SQLAlchemyError:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")

    return newUser