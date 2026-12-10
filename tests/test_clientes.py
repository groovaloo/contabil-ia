import unittest

from contabil.clientes import ClienteDesconhecido, ClienteInvalido

from tests.ajuda import NIF_A, NIF_B, ComPastaTemporaria


class TestClientes(ComPastaTemporaria):
    def test_cria_ficha_e_pastas(self):
        ficha = self.registo.criar(f"{NIF_A[:3]} {NIF_A[3:6]} {NIF_A[6:]}", "  Café Central, Lda ")
        self.assertEqual(ficha["nif"], NIF_A)
        self.assertEqual(ficha["nome"], "Café Central, Lda")
        for sub in ("faturas/caixa", "faturas/processadas", "documentos"):
            self.assertTrue((self.registo.pasta(NIF_A) / sub).is_dir(), sub)

    def test_recusa_nif_invalido(self):
        errado = NIF_A[:-1] + str((int(NIF_A[-1]) + 1) % 10)
        for nif in (errado, "12345", "", None):
            with self.assertRaises(ClienteInvalido):
                self.registo.criar(nif, "X")

    def test_recusa_nome_vazio_e_duplicado(self):
        with self.assertRaises(ClienteInvalido):
            self.registo.criar(NIF_A, "  ")
        self.registo.criar(NIF_A, "A")
        with self.assertRaises(ClienteInvalido):
            self.registo.criar(NIF_A, "Outra vez")

    def test_lista_por_nome_e_cliente_desconhecido(self):
        self.registo.criar(NIF_B, "Zeta")
        self.registo.criar(NIF_A, "alfa")
        self.assertEqual([c["nome"] for c in self.registo.listar()], ["alfa", "Zeta"])
        with self.assertRaises(ClienteDesconhecido):
            self.registo.obter("999999990")


if __name__ == "__main__":
    unittest.main()
