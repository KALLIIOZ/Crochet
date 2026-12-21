from pydantic import BaseModel

class CrochetCreate(BaseModel):
    nombre : str
    descripcion : str
    precio : float

class CrochetRead(BaseModel):
    id : int
    imageUrl : str | None = None

    class Config:
        from_attributes = True
        
