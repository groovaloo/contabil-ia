import os
import unittest
from unittest import mock

from contabil import demo


class TestDemo(unittest.TestCase):
    def test_demo_mostra_as_duas_tarefas_sem_tocar_nos_dados_reais(self):
        with mock.patch.dict(os.environ, {"CONTABIL_DATA": "/caminho/que/nao/existe"}):
            texto = demo.correr()
        self.assertIn("No e-Fatura: 4 faturas. Entregues pelo cliente: 3.", texto)
        self.assertEqual(texto.count("Em falta "), 2)
        self.assertIn("AT 145,00 € / documento 140,00 €", texto)
        self.assertIn("Sem e-Fatura    FS 9/12", texto)
        self.assertIn("faltam-nos estes 2 documentos", texto)
        self.assertIn("6 pendentes; prazo para classificar: 28/02/2027.", texto)
        self.assertIn("3 prováveis, 3 para perguntar ao cliente.", texto)
        self.assertIn("Nada foi submetido.", texto)
        self.assertFalse(os.path.exists("/caminho/que/nao/existe"))

    def test_nif_ficticios_sao_validos(self):
        for nif in (demo.EMPRESA, demo.PARTICULAR, demo.PAPELARIA):
            d = [int(c) for c in nif]
            resto = sum(d[i] * (9 - i) for i in range(8)) % 11
            self.assertEqual(d[8], 0 if resto < 2 else 11 - resto)


if __name__ == "__main__":
    unittest.main()
