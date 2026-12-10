import unittest
from unittest import mock

from contabil import faturas, pendencias

from tests.ajuda import NIF_A, NIF_FORNECEDOR, ComPastaTemporaria, fatura

CABECALHO = "NIF Emitente;Nome Emitente;Nº Fatura;Data Emissão;Total\n"


class TestPendencias(ComPastaTemporaria):
    def setUp(self):
        super().setUp()
        self.registo.criar(NIF_A, "Cliente A")
        patcher = mock.patch("faturas_ia.pipeline.read_text", lambda path: ("texto", "teste"))
        patcher.start()
        self.addCleanup(patcher.stop)

    def _entregar(self, numero, data, total=None, aprovar=False):
        dados = fatura(NIF_A, numero=numero, data=data)
        if total is not None:
            dados["total"] = total
        caixa = self.registo.pasta(NIF_A) / "faturas" / "caixa"
        (caixa / f"{numero.replace('/', '-').replace(' ', '')}.pdf").write_bytes(b"%PDF")
        [feito] = faturas.processar_caixa(self.registo, NIF_A, lambda _t: (dados, {}))
        if aprovar:
            faturas.livro(self.registo, NIF_A).approve(feito["id"], "Revisora", acknowledge_errors=True)

    def _efatura(self, linhas, mes="2026-11"):
        (self.registo.pasta(NIF_A) / "efatura" / f"{mes}.csv").write_text(CABECALHO + linhas, encoding="utf-8")

    def test_cruza_efatura_com_documentos_entregues(self):
        self._entregar("FT 2026/1", "2026-11-03", aprovar=True)        # bate (número com espaços diferentes)
        self._entregar("FT 2026/2", "2026-11-10", total="40.00")       # valor diferente
        self._entregar("FT 2026/9", "2026-11-20")                      # entregue, não está no e-Fatura
        self._entregar("FT 2026/8", "2026-10-31")                      # outro mês: ignorado
        self._efatura(f"{NIF_FORNECEDOR};Papelaria;FT2026/1;03/11/2026;35,20\n"
                      f"{NIF_FORNECEDOR};Papelaria;FT 2026/2;10/11/2026;35,20\n"
                      f"{NIF_FORNECEDOR};Papelaria;FT 2026/3;15/11/2026;12,30\n"
                      f"{NIF_FORNECEDOR};Papelaria;FT 2026/4;02/12/2026;99,00\n")
        p = pendencias.pendencias(self.registo, NIF_A, "2026-11")
        self.assertEqual(p["no_efatura"], 3)
        self.assertEqual(p["entregues"], 3)
        self.assertEqual([f["numero"] for f in p["em_falta"]], ["FT 2026/3"])
        [dif] = p["valores_diferentes"]
        self.assertEqual((dif["numero"], dif["total"], dif["total_no_documento"]), ("FT 2026/2", "35.20", "40.00"))
        self.assertEqual([f["numero"] for f in p["entregues_sem_efatura"]], ["FT 2026/9"])

    def test_numero_escrito_de_outra_forma_bate_por_nif_data_e_total(self):
        self._entregar("FT 2026/1", "2026-11-03")
        self._efatura(f"{NIF_FORNECEDOR};Papelaria;FT A2026/0001;03/11/2026;35,20\n")
        p = pendencias.pendencias(self.registo, NIF_A, "2026-11")
        self.assertEqual((p["em_falta"], p["entregues_sem_efatura"]), ([], []))

    def test_sem_ficheiro_do_efatura_diz_o_que_falta(self):
        p = pendencias.pendencias(self.registo, NIF_A, "2026-11")
        self.assertEqual(p["estado"], "sem_efatura")
        self.assertIn("2026-11.csv", p["nota"])

    def test_mes_invalido(self):
        for mes in ("11-2026", "2026-13", "2026/11", ""):
            with self.assertRaises(pendencias.MesInvalido):
                pendencias.pendencias(self.registo, NIF_A, mes)

    def test_rascunho_do_pedido_ao_cliente(self):
        self._efatura(f"{NIF_FORNECEDOR};Papelaria Exemplo;FT 2026/3;15/11/2026;1234,5\n"
                      f"{NIF_FORNECEDOR};;FR 9;20/11/2026;7\n")
        r = pendencias.rascunho_pedido(self.registo, NIF_A, "2026-11", "15/12", "Gabinete Exemplo")
        self.assertEqual(r["estado"], "rascunho")
        self.assertEqual(r["documentos"], 2)
        texto = r["texto"]
        self.assertIn("novembro de 2026", texto)
        self.assertIn("estes 2 documentos, que aparecem no e-Fatura", texto)
        self.assertIn("1. Fatura FT 2026/3 de Papelaria Exemplo, de 15/11/2026, 1 234,50 €.", texto)
        self.assertIn(f"2. Fatura FR 9 de NIF {NIF_FORNECEDOR}, de 20/11/2026, 7,00 €.", texto)
        self.assertIn("até 15/12", texto)
        self.assertTrue(texto.endswith("Gabinete Exemplo"))

    def test_um_documento_no_singular(self):
        self._efatura(f"{NIF_FORNECEDOR};Papelaria;FT 2026/3;15/11/2026;5\n")
        texto = pendencias.rascunho_pedido(self.registo, NIF_A, "2026-11", "15/12")["texto"]
        self.assertIn("este documento, que aparece no e-Fatura", texto)

    def test_nada_a_pedir(self):
        self._entregar("FT 2026/1", "2026-11-03")
        self._efatura(f"{NIF_FORNECEDOR};Papelaria;FT 2026/1;03/11/2026;35,20\n")
        r = pendencias.rascunho_pedido(self.registo, NIF_A, "2026-11", "15/12")
        self.assertEqual(r["estado"], "nada_a_pedir")


if __name__ == "__main__":
    unittest.main()
