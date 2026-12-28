from pydantic.color import float_to_255
from operator import ge
from dataclasses import Field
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
    model_config = ConfigDict(from_attributes=True)

class ShoppinCartRequest(BaseModel):
    productId: int
    quantity: int = Field(gt=0, le=10) #type: ignore

class ShoppinCartQuoteRequest(BaseModel):
    items: list[ShoppinCartRequest]
    shippment: bool = True

class ShoppingCartLine(BaseModel):
    productId: int
    nombre: str
    precioUnitario: float
    quantity: int
    subtotal: float
    impuesto: float
    totalLinea: float

class ShoppinCartResponse(BaseModel):
    items: list[ShoppingCartLine]
    subtotal: float
    impuestos: float
    envio: float
    totalPrice: float
    totalUnits: int
    