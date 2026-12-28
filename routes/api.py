from fastapi import APIRouter
from routes import (
    auth, 
    health, 
    products, 
    shopping_cart
)

router = APIRouter()

router.include_router(products.router)
router.include_router(health.router)
router.include_router(auth.router)
router.include_router(shopping_cart.router)