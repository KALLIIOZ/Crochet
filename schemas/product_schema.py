from pydantic import BaseModel, ConfigDict

class CrochetCreate(BaseModel):
    nombre : str
    descripcion : str
    precio : float
    disponible : bool = True

    model_config=ConfigDict(from_attributes=True)

class CrochetRead(BaseModel):
    imageUrl : str | None = None
    disponible: bool
    precio: float

    model_config=ConfigDict(from_attributes=True)

class CrochetGET(BaseModel):
    nombre: str
    descripcion: str
    precio: float
    disponible: bool
    imageUrl: str

    model_config=ConfigDict(from_attributes=True)

class CrochetUpdate(BaseModel):
    nombre: str
    descripcion: str
    precio: float
    disponible: bool

    model_config=ConfigDict(from_attributes=True)

class CrochetDelete(BaseModel):
    id: int

    model_config = ConfigDict(from_attributes=True)

class CrochetDeleteResponse(BaseModel):
    success: bool
    message: str

class ShoppinCartRequest(BaseModel):
    productId: int
    userId: int
    price: float
    shippment: bool
    quantity: int

class ShoppinCartResponse(BaseModel):
    totalPrice: float
    