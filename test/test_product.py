import unittest
from unittest.mock import Mock
from routes.products import *
from models.product import Crochet

# How to execute test
# python -m pytest test\test_product.py -v


class TestProductReturns(unittest.TestCase):
    def test_product_get_error(self):
        session = Mock()
        
        # Simula que la consulta no encontró ningún producto
        session.exec.return_value.first.return_value = None

        with self.assertRaises(HTTPException) as error:
            get_products(1, session)

        self.assertEqual(error.exception.status_code, 404)
        self.assertEqual(error.exception.detail, "Product not found")

    def test_product_get(self):
        session = Mock()
    
        producto = Crochet(
                id=1,
                nombre="Bufanda",
                descripcion="Bufanda de lana",
                precio=25.0,
                disponible=True,
                imageUrl="bufanda.jpg",
            )
    
        session.exec.return_value.first.return_value = producto
    
        resultado = get_products(1, session)
    
        self.assertIs(resultado, producto)