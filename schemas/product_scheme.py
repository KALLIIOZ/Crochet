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

class CrochetUpdate(BaseModel):
    id: int