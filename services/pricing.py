import math

def calculate_prices(price: float, impuestos: dict[str, float], shippment: bool)->float:
    totalTaxes = 0.0
    shipmentPrice = 50

    for name, rate in impuestos.items():
        amount = price * rate
        totalTaxes += amount

    if shippment:
        return price + totalTaxes + shipmentPrice
    return price + totalTaxes
