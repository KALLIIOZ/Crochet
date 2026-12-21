from sqlmodel import Field, SQLModel

class Crochet(SQLModel, table=True):
    id : int | None = Field(default=None, primary_key=True)
    nombre : str = Field(max_length=15)
    descripcion : str | None = Field(default=None, max_length=500)
    precio : float = Field(gt=0, max_digits=8, decimal_places=2)
    imageUrl : str | None = Field(default=None,max_length=100)
    disponible : bool = Field(default=True)

