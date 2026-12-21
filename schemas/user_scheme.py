from pydantic import BaseModel

class UserRead(BaseModel):
    user: str
    isAdmin: bool

class UserCreate(BaseModel):
    nombre: str
    user: str
    password: str
    isAdmin: bool

class UserLogin(BaseModel):
    user: str
    password: str