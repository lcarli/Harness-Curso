import unittest

from checkout import calcular_total


class TestCheckoutLegado(unittest.TestCase):
    def test_pedido_pequeno(self):
        self.assertEqual(
            calcular_total([{"quantidade": 2, "preco": "50.00"}], 0), 120.0
        )

    def test_frete_gratis_sem_cupom(self):
        self.assertEqual(
            calcular_total([{"quantidade": 1, "preco": 250}], 0), 250.0
        )

    def test_desconto_sem_cruzar_limite(self):
        self.assertEqual(
            calcular_total([{"quantidade": 1, "preco": 500}], 10), 450.0
        )


if __name__ == "__main__":
    unittest.main()
