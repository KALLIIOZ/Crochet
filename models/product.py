from sqlmodel import Field, SQLModel
from typing import Annotated

class Crochet(SQLModel, table=True):
    id : Annotated[int | None, Field(default=None, primary_key=True)]
    nombre : Annotated[str, Field(max_length=15)]
    descripcion : Annotated[str | None, Field(default=None, max_length=500)]
    precio : Annotated[float, Field(gt=0, max_digits=8, decimal_places=2)]
    imageUrl : Annotated[str | None, Field(default=None,max_length=100)]
    disponible : Annotated[bool, Field(default=True)]

