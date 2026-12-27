from markdown_it.rules_block import table
from dataclasses import field
from sqlmodel import Field, SQLModel
from typing import Annotated

class User(SQLModel, table=True):
    id : Annotated[int | None, Field(primary_key=True, default=None)]
    nombre : Annotated[str, Field(min_length=5,max_length=15)]
    user: Annotated[str, Field(max_length=20, min_length=5, unique=True)]
    passwordHash: Annotated[str, Field(min_length=5)]
    isAdmin: Annotated[bool, Field(default=True)]

class ShoppingCart(SQLModel, table=True):
    id: Annotated[int | None, Field(primary_key=True, default=None)]
    productId: Annotated[int | None, Field(foreign_key="crochet.id")]
    clientId: Annotated[int | None, Field(foreign_key="user.id")]
    itemAmount: Annotated[int, Field(gt=0, max_digits=1)]
    