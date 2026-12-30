from fastapi import APIRouter, HTTPException, UploadFile, Form, File, status
from sqlmodel import select
from models.product import Crochet
from database import SessionDep
from schemas.product_schema import *
from schemas.admin_schema import *
from typing import Annotated
from services.store import save_image
from sqlalchemy.exc import SQLAlchemyError
from utils.redis_utilities import cache_response, products_cache_key
from config.cache import delete_cache

router = APIRouter()

@router.get("/product", response_model=CrochetGET)
async def get_products(productId: int, session: SessionDep):
    statement = select(Crochet).where(Crochet.id == productId)
    result = await session.execute(statement)
    product = result.scalars().first()
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Product not found')
    else:
        return product

@router.post('/productRegister', response_model=CrochetRead, status_code=201)
async def create_products(data: Annotated[CrochetCreate, Form()], session: SessionDep, image: UploadFile = File(...)):
    imageUrl = await save_image(image)

    nuevoProducto = Crochet(**data.model_dump(), imageUrl=imageUrl)
    try:
        session.add(nuevoProducto)
        await session.commit()
        await session.refresh(nuevoProducto)
    except SQLAlchemyError:
        await session.rollback()
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail='No se pudo guardar el producto')
    return nuevoProducto

@router.get("/getProductos", response_model=list[AdminGET])
@cache_response(products_cache_key, ttl=300)
async def getAllProducts(session: SessionDep):
    statement = select(Crochet)
    result = await session.execute(statement)
    products = result.scalars().all()
    if not products:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='No products in database')
    return products

@router.put("/products/{productId}", response_model=AdminGET)
async def updateProduct(productId: int, product: CrochetUpdate, session: SessionDep):
    productDb = await session.get(Crochet, productId)
    if productDb is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    productDb.nombre = product.nombre
    productDb.descripcion = product.descripcion
    productDb.precio = product.precio
    productDb.disponible = product.disponible
    try:
        session.add(productDb)
        await session.commit()
        await session.refresh(productDb)
    except SQLAlchemyError:
        await session.rollback()
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")

    await delete_cache("products:all")
    return productDb


@router.delete("/delete_product/{productId}", response_model=CrochetDeleteResponse)
async def deleteProduct(productId: int, session: SessionDep):
    product=await session.get(Crochet, productId)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    try:
        await session.delete(product)
        await session.commit()
    except SQLAlchemyError:
        await session.rollback()
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error")

    await delete_cache("products:all")
    return {
        'success': True,
        'message': "Deleted product"
    }