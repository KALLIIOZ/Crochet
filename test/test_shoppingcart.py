import unittest

from fastapi.testclient import TestClient
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine

from database import get_session
from main import app
from models.product import Crochet
from routes.shopping_cart import MAX_QUANTITY

# How to execute test
# python -m pytest test\test_shoppingcart.py -v
# python -m unittest discover -s test -p "test_shoppingcart.py" -v

test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)


def override_get_session():
    """Sustituye la sesión real por una sesión de la BD en memoria."""
    with Session(test_engine) as session:
        yield session


def make_product(id=1, nombre="Amigurumi", precio=100.0, disponible=True):
    """Crea un producto de prueba para insertarlo en la BD en memoria."""
    return Crochet(
        id=id,
        nombre=nombre,
        descripcion="Producto de prueba",
        precio=precio,
        imageUrl="prueba.jpg",
        disponible=disponible,
    )


class CartEndpointTestCase(unittest.TestCase):
    """Base: BD en memoria limpia y TestClient de la app real."""

    def setUp(self):
        SQLModel.metadata.drop_all(test_engine)
        SQLModel.metadata.create_all(test_engine)
        app.dependency_overrides[get_session] = override_get_session
        self.addCleanup(app.dependency_overrides.pop, get_session, None)
        self.client = TestClient(app)

    def add_products(self, *products):
        with Session(test_engine) as session:
            session.add_all(products)
            session.commit()


class TestGetCartReturns(CartEndpointTestCase):
    """Respuesta y lógica de POST /getCart cuando la petición es válida."""

    def test_multiple_products_with_shipping(self):
        self.add_products(
            make_product(id=1, nombre="Amigurumi", precio=100.0),
            make_product(id=2, nombre="Bufanda", precio=250.50),
        )
        payload = {
            "items": [
                {"productId": 1, "quantity": 2},
                {"productId": 2, "quantity": 1},
            ],
            "shippment": True,
        }

        response = self.client.post("/getCart", json=payload)

        esperado = {
            "items": [
                {
                    "productId": 1,
                    "nombre": "Amigurumi",
                    "precioUnitario": 100.0,
                    "quantity": 2,
                    "subtotal": 200.0,
                    "impuesto": 48.0,
                    "totalLinea": 248.0,
                },
                {
                    "productId": 2,
                    "nombre": "Bufanda",
                    "precioUnitario": 250.5,
                    "quantity": 1,
                    "subtotal": 250.5,
                    "impuesto": 60.12,
                    "totalLinea": 310.62,
                },
            ],
            "subtotal": 450.5,
            "impuestos": 108.12,
            "envio": 50.0,
            "totalPrice": 608.62,
            "totalUnits": 3,
        }
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), esperado)

    def test_without_shipping(self):
        self.add_products(make_product(id=1, precio=100.0))
        payload = {
            "items": [{"productId": 1, "quantity": 1}],
            "shippment": False,
        }

        response = self.client.post("/getCart", json=payload)

        esperado = {
            "items": [
                {
                    "productId": 1,
                    "nombre": "Amigurumi",
                    "precioUnitario": 100.0,
                    "quantity": 1,
                    "subtotal": 100.0,
                    "impuesto": 24.0,
                    "totalLinea": 124.0,
                }
            ],
            "subtotal": 100.0,
            "impuestos": 24.0,
            "envio": 0.0,
            "totalPrice": 124.0,
            "totalUnits": 1,
        }
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), esperado)

    def test_shipping_defaults_to_true(self):
        self.add_products(make_product(id=1, precio=100.0))
        # Sin la clave "shippment": el esquema tiene shippment=True por defecto
        payload = {"items": [{"productId": 1, "quantity": 1}]}

        response = self.client.post("/getCart", json=payload)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["envio"], 50.0)
        self.assertEqual(response.json()["totalPrice"], 174.0)

    def test_empty_cart_returns_zeroes(self):
        payload = {"items": []}

        response = self.client.post("/getCart", json=payload)

        esperado = {
            "items": [],
            "subtotal": 0.0,
            "impuestos": 0.0,
            "envio": 0.0,
            "totalPrice": 0.0,
            "totalUnits": 0,
        }
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), esperado)

    def test_repeated_product_is_grouped_in_one_line(self):
        self.add_products(make_product(id=1, precio=100.0))
        payload = {
            "items": [
                {"productId": 1, "quantity": 2},
                {"productId": 1, "quantity": 3},
            ],
            "shippment": False,
        }

        response = self.client.post("/getCart", json=payload)

        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(len(body["items"]), 1)
        self.assertEqual(body["items"][0]["quantity"], 5)
        self.assertEqual(body["items"][0]["subtotal"], 500.0)
        self.assertEqual(body["items"][0]["impuesto"], 120.0)
        self.assertEqual(body["items"][0]["totalLinea"], 620.0)
        self.assertEqual(body["subtotal"], 500.0)
        self.assertEqual(body["totalUnits"], 5)
        self.assertEqual(body["totalPrice"], 620.0)

    def test_totals_are_rounded_to_two_decimals(self):
        self.add_products(make_product(id=1, precio=33.33))
        payload = {
            "items": [{"productId": 1, "quantity": 3}],
            "shippment": False,
        }

        response = self.client.post("/getCart", json=payload)

        # 33.33 * 3 = 99.99 ; impuestos = 99.99 * 0.24 = 23.9976 -> 24.00
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(body["subtotal"], 99.99)
        self.assertEqual(body["impuestos"], 24.0)
        self.assertEqual(body["totalPrice"], 123.99)


class TestGetCartProductNotFound(CartEndpointTestCase):
    """El productId no existe en la BD -> 404."""

    def test_missing_product_returns_404(self):
        # Existe el producto 1, pero el carrito pide el 99
        self.add_products(make_product(id=1))
        payload = {"items": [{"productId": 99, "quantity": 1}]}

        response = self.client.post("/getCart", json=payload)

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json(), {"detail": "Item 99 not found"})


class TestGetCartProductNotAvailable(CartEndpointTestCase):
    """El producto existe pero está agotado -> 400."""

    def test_unavailable_product_returns_400(self):
        self.add_products(
            make_product(id=3, nombre="Funda", disponible=False)
        )
        payload = {"items": [{"productId": 3, "quantity": 1}]}

        response = self.client.post("/getCart", json=payload)

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json(), {"detail": "Item 3 is not available"}
        )


class TestGetCartMaxQuantity(CartEndpointTestCase):
    """La suma de cantidades de un mismo producto supera MAX_QUANTITY -> 422."""

    def test_grouped_quantity_over_limit_returns_422(self):
        self.add_products(make_product(id=1))
        # Cada línea pasa la validación (<= 10), pero juntas suman 12
        payload = {
            "items": [
                {"productId": 1, "quantity": 6},
                {"productId": 1, "quantity": 6},
            ]
        }

        response = self.client.post("/getCart", json=payload)

        self.assertEqual(response.status_code, 422)
        self.assertEqual(
            response.json(),
            {"detail": f"La cantidad máxima por producto es {MAX_QUANTITY}."},
        )


class TestGetCartRequestValidation(CartEndpointTestCase):
    """Pydantic rechaza el cuerpo antes de ejecutar la lógica del carrito."""

    def test_quantity_zero_is_rejected(self):
        payload = {"items": [{"productId": 1, "quantity": 0}]}

        response = self.client.post("/getCart", json=payload)

        self.assertEqual(response.status_code, 422)
        detalle = response.json()["detail"][0]
        self.assertEqual(detalle["loc"], ["body", "items", 0, "quantity"])
        self.assertEqual(detalle["type"], "greater_than")

    def test_quantity_over_max_is_rejected(self):
        payload = {
            "items": [{"productId": 1, "quantity": MAX_QUANTITY + 1}]
        }

        response = self.client.post("/getCart", json=payload)

        self.assertEqual(response.status_code, 422)
        detalle = response.json()["detail"][0]
        self.assertEqual(detalle["loc"], ["body", "items", 0, "quantity"])
        self.assertEqual(detalle["type"], "less_than_equal")

    def test_missing_items_field_is_rejected(self):
        payload = {"shippment": True}

        response = self.client.post("/getCart", json=payload)

        self.assertEqual(response.status_code, 422)
        detalle = response.json()["detail"][0]
        self.assertEqual(detalle["loc"], ["body", "items"])
        self.assertEqual(detalle["type"], "missing")
