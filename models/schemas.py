from pydantic import BaseModel

class CrochetCreate(BaseModel):
    nombre : str
    descripcion : str
    precio : float
    disponible : bool = True

class CrochetRead(BaseModel):
    id : int
    imageUrl : str | None = None
    disponible: bool
    precio: float

    class Config:
        from_attributes = True

class CrochetGET(BaseModel):
    id: int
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