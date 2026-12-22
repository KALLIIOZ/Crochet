from pydantic import BaseModel

class UserRead(BaseModel):
    user: str
    isAdmin: bool

    class Config:
        from_attributes = True

class UserCreate(BaseModel):
    nombre: str
    user: str
    password: str
    isAdmin: bool

    class Config:
        from_attributes = True

class UserLogin(BaseModel):
    user: str
    password: str
    
    class Config:
        from_attributes = True
