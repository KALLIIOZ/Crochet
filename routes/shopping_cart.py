from fastapi import APIRouter, HTTPException, status
from sqlmodel import select, col
from database import SessionDep
from schemas.product_schema import ShoppinCartResponse, ShoppingCartLine, ShoppinCartQuoteRequest
from models.product import Crochet
from services.pricing import SHIPMENT_PRICE, calculateLine, roundMoney
from collections import Counter

router = APIRouter()

"""
    To do list in here: Create a CRUD version of de shopping cart

    [x] Create the GET (using POST) version of the shoppin cart
    [ ] Create the DELETE version of the shopping cart
    [ ] Create the EDIT (using PUT or PATH) version of the shopping cart

    Aproximate time to complete this:
        2 weeks

    Comments:
        I think that at the end of this part of the project God will be the only one who knows how
        this work (or maybe also the AI)


    Now a time counter of the time i spent here doing this, cause i think is some kind of suffering

    Hours spent = 5
"""

# ----------------Global Variables--------------------
"""
    Txes in here are just a way to prove if this works, they are not meant to be here.
    If i leave this here that means that i just want to remember how this shit works
"""
taxes = {
    "IVA": 0.16,
    "IEPS": 0.08
} 

MAX_QUANTITY = 10
# ----------------Global Variables--------------------

@router.post("/getCart", response_model=ShoppinCartResponse)
async def get_cart(session: SessionDep, data: ShoppinCartQuoteRequest):
    if not data:
        return ShoppinCartResponse(items=[],subtotal=0.0, impuestos=0.0, envio=0.0, totalPrice=0.0, totalUnits=0.0)

    quantities: Counter[int] = Counter()
    for item in data.items:
        quantities[item.productId] += item.quantity

    if any(quantity > MAX_QUANTITY for quantity in quantities.values()):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=f"La cantidad máxima por producto es {MAX_QUANTITY}.",
        )

    statement = select(Crochet).where(col(Crochet.id).in_(quantities.keys()))
    result = await session.execute(statement)
    products = result.scalars().all()
    
    
    products_map = {product.id: product for product in products}

    lines: list[ShoppingCartLine] = []
    subtotal = 0.0
    total_taxes = 0.0
    total_units = 0

    for product_id, quantity in quantities.items():
        product = products_map.get(product_id)
        if product is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Item {product_id} not found",
            )
        if not product.disponible:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Item {product_id} is not available",
            )

        line_subtotal, line_taxes, line_total = calculateLine(product.precio, quantity, taxes)
        subtotal = roundMoney(subtotal + line_subtotal)
        total_taxes = roundMoney(total_taxes + line_taxes)
        total_units += quantity

        lines.append(
            ShoppingCartLine(
                productId=product_id,
                nombre=product.nombre,
                precioUnitario=roundMoney(product.precio),
                quantity=quantity,
                subtotal=line_subtotal,
                impuesto=line_taxes,
                totalLinea=line_total,
            )
        )

    envio = SHIPMENT_PRICE if data.shippment else 0.0
    total = roundMoney(subtotal + total_taxes + envio)

    return ShoppinCartResponse(
        items=lines,
        subtotal=subtotal,
        impuestos=total_taxes,
        envio=envio,
        totalPrice=total,
        totalUnits=total_units,
    )
    


    