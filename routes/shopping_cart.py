from fastapi import APIRouter, HTTPException, status
from sqlmodel import select, col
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

@router.post("/getCart", response_model=ShoppinCartResponse)  # Recomendado POST por el body
def get_cart(session: SessionDep, data: list[ShoppinCartRequest]):
    if not data:
        return calculate_prices(price=0, impuestos=taxes, shippment=False)

    product_ids = set()
    for item in data:
        product_ids.add(item.productId)
        
    statement = select(Crochet).where(col(Crochet.id).in_(product_ids))
    products_db = session.exec(statement).all()

    products_map = {}
    for product in products_db:
        products_map[product.id] = product

    subtotal = 0

    for item in data:
        product = products_map.get(item.productId)

        if product is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Item {item.productId} not found"
            )

        if not product.disponible:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Item {product.id} is not available"
            )
       
        qty = getattr(item, "quantity", 1)
        subtotal += product.precio * qty

    total = calculate_prices(price=subtotal, impuestos=taxes, shippment=True)
    return total

    


    