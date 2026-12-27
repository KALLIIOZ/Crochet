from pydantic import BaseModel, ConfigDict

class UserRead(BaseModel):
    id: int
    user: str
    isAdmin: bool

    model_config=ConfigDict(from_attributes=True)

class UserCreate(BaseModel):
    nombre: str
    user: str
    password: str
    isAdmin: bool

    model_config=ConfigDict(from_attributes=True)

class UserLogin(BaseModel):
    user: str
    password: str

    model_config=ConfigDict(from_attributes=True)
