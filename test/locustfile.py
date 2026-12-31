"""Prueba de estrés de POST /getCart con Locust.

Uso (desde C:\\Users\\user\\Documents\\Crochet, con el backend corriendo en :8000):

    python -m locust -f test\\locustfile.py --host http://localhost:8000

Modo sin interfaz (headless), por ejemplo 20 usuarios durante 30 segundos:

    python -m locust -f test\\locustfile.py --headless -u 20 -r 5 -t 30s --host http://localhost:8000

Los productos se descubren con GET /getProductos al arrancar cada usuario, así que
la prueba sirve con el catálogo real que haya en la base de datos. Si el catálogo
está vacío no habrá peticiones válidas: agrega productos antes de la prueba
(o define CART_PRODUCT_IDS=1,2,3 para forzar los IDs).
"""
import logging
import os
import random

from locust import HttpUser, between, task

logger = logging.getLogger(__name__)

MAX_QUANTITY = 10
MAX_ITEMS_PER_CART = 4
# Con timeout, una petición colgada se registra como fallo en vez de quedarse
# esperando hasta que termine la prueba y desaparecer de las estadísticas.
REQUEST_TIMEOUT = float(os.environ.get("CART_REQUEST_TIMEOUT", "5"))


class ShoppingCartUser(HttpUser):
    """Cliente que cotiza carritos en POST /getCart."""

    wait_time = between(1, 3)

    def on_start(self):
        """Descubre una sola vez, por usuario, los productos del catálogo."""
        self.available_ids = []
        self.unavailable_ids = []

        env_ids = os.environ.get("CART_PRODUCT_IDS", "").strip()
        if env_ids:
            self.available_ids = [
                int(x) for x in env_ids.split(",") if x.strip()
            ]
            return

        respuesta = self.client.get(
            "/getProductos",
            name="GET /getProductos [setup]",
            timeout=REQUEST_TIMEOUT,
        )
        productos = respuesta.json() if respuesta.status_code == 200 else []

        self.available_ids = [
            p["id"] for p in productos if p.get("disponible")
        ]
        self.unavailable_ids = [
            p["id"] for p in productos if not p.get("disponible")
        ]

        if not self.available_ids:
            logger.warning(
                "No hay productos disponibles en /getProductos: los carritos "
                "válidos no enviarán peticiones. Agrega productos al catálogo "
                "o define CART_PRODUCT_IDS=1,2,3."
            )

    def _cart_payload(self, ids):
        return {
            "items": [
                {"productId": pid, "quantity": random.randint(1, MAX_QUANTITY)}
                for pid in ids
            ],
            "shippment": random.choice([True, False]),
        }

    @task(6)
    def quote_valid_cart(self):
        """Carrito válido con 1 a 4 productos distintos."""
        if not self.available_ids:
            return

        cantidad = random.randint(
            1, min(MAX_ITEMS_PER_CART, len(self.available_ids))
        )
        ids = random.sample(self.available_ids, cantidad)
        payload = self._cart_payload(ids)

        with self.client.post(
            "/getCart",
            json=payload,
            name="POST /getCart [válido]",
            catch_response=True,
            timeout=REQUEST_TIMEOUT,
        ) as response:
            if response.status_code != 200:
                response.failure(
                    f"esperaba 200, llegó {response.status_code}: "
                    f"{response.text[:200]}"
                )
                return

            body = response.json()
            total_calculado = round(
                body["subtotal"] + body["impuestos"] + body["envio"], 2
            )
            unidades_calculadas = sum(
                item["quantity"] for item in body["items"]
            )
            if total_calculado != body["totalPrice"]:
                response.failure(f"desglose inconsistente: {body}")
            elif unidades_calculadas != body["totalUnits"]:
                response.failure(f"totalUnits inconsistente: {body}")
            else:
                response.success()

    @task(1)
    def quote_big_cart(self):
        """Carrito grande: hasta 10 productos distintos con 10 unidades cada uno."""
        if not self.available_ids:
            return

        ids = random.sample(
            self.available_ids, min(10, len(self.available_ids))
        )
        payload = {
            "items": [
                {"productId": pid, "quantity": MAX_QUANTITY} for pid in ids
            ],
            "shippment": True,
        }

        with self.client.post(
            "/getCart",
            json=payload,
            name="POST /getCart [grande]",
            catch_response=True,
            timeout=REQUEST_TIMEOUT,
        ) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(
                    f"esperaba 200, llegó {response.status_code}: "
                    f"{response.text[:200]}"
                )

    @task(1)
    def quote_missing_product(self):
        """Producto inexistente: se espera 404."""
        payload = {"items": [{"productId": 10_000_000, "quantity": 1}]}

        with self.client.post(
            "/getCart",
            json=payload,
            name="POST /getCart [404 inexistente]",
            catch_response=True,
            timeout=REQUEST_TIMEOUT,
        ) as response:
            if response.status_code == 404:
                response.success()
            else:
                response.failure(
                    f"esperaba 404, llegó {response.status_code}"
                )

    @task(1)
    def quote_unavailable_product(self):
        """Producto agotado: se espera 400 (solo si el catálogo tiene agotados)."""
        if not self.unavailable_ids:
            return

        pid = random.choice(self.unavailable_ids)
        payload = {"items": [{"productId": pid, "quantity": 1}]}

        with self.client.post(
            "/getCart",
            json=payload,
            name="POST /getCart [400 agotado]",
            catch_response=True,
            timeout=REQUEST_TIMEOUT,
        ) as response:
            if response.status_code == 400:
                response.success()
            else:
                response.failure(
                    f"esperaba 400, llegó {response.status_code}"
                )

    @task(1)
    def quote_invalid_quantity(self):
        """Cantidad fuera de rango (0 u 11): se espera 422."""
        pid = random.choice(self.available_ids) if self.available_ids else 1
        payload = {
            "items": [
                {
                    "productId": pid,
                    "quantity": random.choice([0, MAX_QUANTITY + 1]),
                }
            ]
        }

        with self.client.post(
            "/getCart",
            json=payload,
            name="POST /getCart [422 cantidad]",
            catch_response=True,
            timeout=REQUEST_TIMEOUT,
        ) as response:
            if response.status_code == 422:
                response.success()
            else:
                response.failure(
                    f"esperaba 422, llegó {response.status_code}"
                )
