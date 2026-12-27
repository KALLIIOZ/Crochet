from fastapi import APIRouter, HTTPException, status
from sqlmodel import select
from database import SessionDep
from schemas.product_schema import ShoppinCartRequest, ShoppinCartResponse
from models.product import Crochet
from services.pricing import calculate_prices
router = APIRouter()

# ----------------Global Variables--------------------
taxes = {
    "IVA": 0.16,
    "IEPS": 0.08
}
# ----------------Global Variables--------------------

@router.get("/getCart", response_model=ShoppinCartResponse)
async def get_cart(session: SessionDep, data: ShoppinCartRequest):
    response = session.exec(select(Crochet).where(data.productId == Crochet.id))
    result = response.first()

    if result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
    if not result.disponible:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Item is not available")

    if not data.shippment:
        total = calculate_prices(price=result.precio, impuestos=taxes, shippment=False)
        return total

    total = calculate_prices(price=result.precio, impuestos=taxes, shippment=True)
    return total

    


    