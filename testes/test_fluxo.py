import unittest

from src.leitor_pdf import LeitorExemplo
from src.organizador import organizar
from src.regras import aplicar_regras, resumir


class TestFluxoExemplo(unittest.TestCase):
    def test_contagens_do_case(self):
        itens = aplicar_regras(organizar(LeitorExemplo().ler()))
        self.assertEqual(
            resumir(itens), {"total": 104, "ok": 96, "conferir": 8}
        )


if __name__ == "__main__":
    unittest.main()
