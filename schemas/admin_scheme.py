from pydantic import BaseModel

class AdminGET(BaseModel):
    id: int
    nombre: str
    descripcion: str
    precio: float
    imageUrl: str | None=None
    disponible: bool

    class Config:
        from_attributes = True
