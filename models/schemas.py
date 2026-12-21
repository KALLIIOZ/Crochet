from pydantic import BaseModel

class CrochetCreate(BaseModel):
    nombre : str
    descripcion : str
    precio : float
    disponible : bool = True

class CrochetRead(BaseModel):
    imageUrl : str | None = None
    disponible: bool
    precio: float

    class Config:
        from_attributes = True

class CrochetGET(BaseModel):
    nombre: str
    descripcion: str
    precio: float
    disponible: bool
    imageUrl: str

class AdminGET(BaseModel):
    id: int
    nombre: str
    descripcion: str
    precio: float
    imageUrl: str | None=None
    disponible: bool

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