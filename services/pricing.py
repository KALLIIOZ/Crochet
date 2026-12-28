from sqlalchemy import DECIMAL
from decimal import Decimal, ROUND_HALF_UP

CENT = Decimal("0.01")
SHIPMENT_PRICE = 50.0

def roundMoney(value: float)-> float:
    return float(Decimal(str(value)).quantize(CENT,rounding=ROUND_HALF_UP))

def tax_rate(impuestos: dict[str, float])->float:
    return sum(impuestos.values())

def calculateLine(price: float, quantity: int, impuestos: dict[str, float])->tuple[float,float,float]:
    subtotal: float=roundMoney(price * quantity)
    taxes: float = roundMoney(subtotal * tax_rate(impuestos=impuestos))
    return subtotal, taxes, roundMoney(subtotal+taxes)

def calculate_prices(price: float, impuestos: dict[str, float], shippment: bool)->float:
    shipmentCost: float = 0.0
    tax: float = price * tax_rate(impuestos=impuestos)
    
    if shippment:
        shipmentCost = SHIPMENT_PRICE
    return roundMoney(price+tax+shipmentCost)

    