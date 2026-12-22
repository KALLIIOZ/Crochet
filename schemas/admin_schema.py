from pydantic import BaseModel, ConfigDict

class AdminGET(BaseModel):
    id: int
    nombre: str
    descripcion: str
    precio: float
    imageUrl: str | None=None
    disponible: bool

    model_config=ConfigDict(from_attributes=True)
