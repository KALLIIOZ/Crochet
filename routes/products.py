from fastapi import APIRouter, HTTPException, UploadFile, Form, File, status
from sqlmodel import select
from models.product import Crochet
from database import SessionDep
from schemas.product_scheme import *
from schemas.admin_scheme import *
from typing import Annotated
from services.store import save_image
from sqlalchemy.exc import SQLAlchemyError

router = APIRouter()

@router.get("/product", response_model=CrochetGET)
def get_products(productId: int, session: SessionDep):
    product = session.exec(select(Crochet).where(Crochet.id == productId)).first()
    if product is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Product not found')
    else:
        return product

@router.post('/productRegister', response_model=CrochetRead, status_code=201)
async def create_products(data: Annotated[CrochetCreate, Form()], session: SessionDep, image: UploadFile = File(...)):
    imageUrl = await save_image(image)

    nuevoProducto = Crochet(**data.model_dump(), imageUrl=imageUrl)
    try:
        session.add(nuevoProducto)
        session.commit()
        session.refresh(nuevoProducto)
    except SQLAlchemyError:
        session.rollback()
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail='No se pudo guardar el producto')
    return nuevoProducto

@router.get("/getProductos", response_model=list[AdminGET])
def getAllProducts(session: SessionDep):
    products = session.exec(select(Crochet)).all()
    if products is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='No products in database')
    return products

@router.put("/products/{productId}", response_model=AdminGET)
def updateProduct(data: CrochetUpdate, product: Crochet, session: SessionDep):
    productDb = session.get(Crochet, data)
    if productDb is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    productDb.nombre = product.nombre
    productDb.descripcion = product.descripcion
    productDb.precio = product.precio
    productDb.disponible = product.disponible
    try:
        session.add(productDb)
        session.commit()
        session.refresh(productDb)
    except SQLAlchemyError:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")
    return productDb