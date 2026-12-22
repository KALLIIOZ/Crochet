import unittest
from unittest.mock import Mock
from routes.products import *
from models.product import Crochet
from schemas.product_schema import CrochetUpdate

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
        self.assertEqual(resultado.nombre,"Bufanda")
        self.assertEqual(resultado.descripcion,"Bufanda de lana")
        self.assertEqual(resultado.precio,25.0)
        self.assertTrue(resultado.disponible)
        self.assertEqual(resultado.imageUrl,"bufanda.jpg")

    def test_product_update(self):
        session=Mock()
        producto = Crochet(
                id=1,
                nombre="Bufanda",
                descripcion="Bufanda de lana",
                precio=25.0,
                disponible=True,
                imageUrl="bufanda.jpg",
            )
        session.get.return_value=producto

        newData=CrochetUpdate(
            nombre="Bufanda gruesa",
            descripcion="Bufanda de lana gruesa",
            precio=35.0,
            disponible=False
        )
        resultado=updateProduct(1, newData, session)

        self.assertIs(resultado, producto)
        self.assertEqual(resultado.nombre, "Bufanda gruesa")
        self.assertEqual(resultado.descripcion, "Bufanda de lana gruesa")
        self.assertEqual(resultado.precio, 35.0)
        self.assertFalse(resultado.disponible)

    def test_product_update_error(self):
        session = Mock()

        newData=CrochetUpdate(
            nombre="Bufanda gruesa",
            descripcion="Bufanda de lana gruesa",
            precio=35.0,
            disponible=False
        )

        session.get.return_value = None
        
        with self.assertRaises(HTTPException) as error:
            updateProduct(1, newData, session)
        
        self.assertEqual(error.exception.status_code, 404)
        self.assertEqual(error.exception.detail, "Product not found")