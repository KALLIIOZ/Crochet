from dataclasses import field
from sqlmodel import Field, SQLModel
from typing import Annotated

class User(SQLModel):
    id : Annotated[int | None, Field(primary_key=True, default=None)]
    nombre : Annotated[str, Field(min_length=5,max_length=15)]
    usuario: Annotated[str, Field(max_length=20, min_length=5)]
    passwordHash: Annotated[str, Field(min_length=5)]
    isAdmin: Annotated[bool, Field(default=True)]

class ShoppingCart(SQLModel):
    id: Annotated[int | None, Field(primary_key=True, default=None)]
    productId: Annotated[int | None, Field(foreign_key="crochet.id")]
    clientId: Annotated[int | None, Field(foreign_key="user.id")]
    