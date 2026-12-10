import unittest

from diane.tools import modulos as trataki_modulos

from contabil import portais
from contabil.clientes import ClienteDesconhecido

from tests.ajuda import NIF_A, NIF_B, ComPastaTemporaria


class TestPortais(ComPastaTemporaria):
    def setUp(self):
        super().setUp()
        self.registo.criar(NIF_A, "Cliente A")
        self.registo.criar(NIF_B, "Cliente B")

    def test_ativa_so_financas_e_seguranca_social(self):
        estado = portais.ativar(self.registo, NIF_A)
        uid = portais.user_id(NIF_A)
        self.assertEqual(estado["modulos"], ["financas", "seguranca_social"])
        self.assertTrue(trataki_modulos.tem_acesso(uid, "financas"))
        for outro in ("iefp", "sns24", "cgd", "linkedin", "icloud"):
            self.assertFalse(trataki_modulos.tem_acesso(uid, outro), outro)

    def test_recusa_modulos_fora_do_ambito(self):
        with self.assertRaises(portais.ModuloNaoPermitido):
            portais.ativar(self.registo, NIF_A, ["financas", "cgd"])
        self.assertEqual(portais.estado(self.registo, NIF_A)["modulos"], [])

    def test_cada_cliente_tem_o_seu_user_id(self):
        portais.ativar(self.registo, NIF_A, ["financas"])
        self.assertEqual(portais.estado(self.registo, NIF_A)["modulos"], ["financas"])
        self.assertEqual(portais.estado(self.registo, NIF_B)["modulos"], [])
        self.assertNotEqual(portais.user_id(NIF_A), portais.user_id(NIF_B))

    def test_cliente_desconhecido(self):
        with self.assertRaises(ClienteDesconhecido):
            portais.ativar(self.registo, "999999990")


if __name__ == "__main__":
    unittest.main()
