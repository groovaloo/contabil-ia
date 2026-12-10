import unittest
from unittest import mock

from faturas_ia.store import ApprovalRefused

from contabil import faturas

from tests.ajuda import NIF_A, NIF_B, ComPastaTemporaria, fatura


def extrator_fixo(dados):
    return lambda _texto: (dados, {})


class TestFaturasPorCliente(ComPastaTemporaria):
    def setUp(self):
        super().setUp()
        self.registo.criar(NIF_A, "Cliente A")
        self.registo.criar(NIF_B, "Cliente B")
        patcher = mock.patch("faturas_ia.pipeline.read_text", lambda path: ("texto", "teste"))
        patcher.start()
        self.addCleanup(patcher.stop)

    def _por_na_caixa(self, nif, nome="f1.pdf"):
        (self.registo.pasta(nif) / "faturas" / "caixa" / nome).write_bytes(b"%PDF-teste")

    def test_fatura_do_cliente_sem_alertas_de_cliente(self):
        self._por_na_caixa(NIF_A)
        feitos = faturas.processar_caixa(self.registo, NIF_A, extrator_fixo(fatura(NIF_A)))
        self.assertEqual(len(feitos), 1)
        self.assertFalse((self.registo.pasta(NIF_A) / "faturas" / "caixa" / "f1.pdf").exists())
        self.assertTrue((self.registo.pasta(NIF_A) / "faturas" / "processadas" / "f1.pdf").exists())
        [p] = faturas.pendentes(self.registo, NIF_A)
        self.assertEqual(p["erros"], [])
        self.assertEqual(p["total"], "35.20")

    def test_fatura_passada_a_outro_nif_e_erro_e_trava_aprovacao(self):
        self._por_na_caixa(NIF_A)
        faturas.processar_caixa(self.registo, NIF_A, extrator_fixo(fatura(NIF_B)))
        [p] = faturas.pendentes(self.registo, NIF_A)
        self.assertTrue(any(NIF_B in e for e in p["erros"]))
        livro = faturas.livro(self.registo, NIF_A)
        with self.assertRaises(ApprovalRefused):
            livro.approve(p["id"], "Revisora")
        livro.approve(p["id"], "Revisora", acknowledge_errors=True)  # só com confirmação explícita
        self.assertEqual(len(livro.ledger()), 1)

    def test_fatura_sem_nif_do_adquirente_e_aviso(self):
        self._por_na_caixa(NIF_A)
        faturas.processar_caixa(self.registo, NIF_A, extrator_fixo(fatura(None)))
        [p] = faturas.pendentes(self.registo, NIF_A)
        self.assertEqual(p["erros"], [])
        self.assertTrue(any("adquirente" in a for a in p["avisos"]))

    def test_ignora_ficheiros_que_nao_sao_faturas(self):
        (self.registo.pasta(NIF_A) / "faturas" / "caixa" / "nota.txt").write_text("x")
        self.assertEqual(faturas.processar_caixa(self.registo, NIF_A, extrator_fixo(fatura(NIF_A))), [])

    def test_clientes_nao_se_misturam(self):
        self._por_na_caixa(NIF_A)
        faturas.processar_caixa(self.registo, NIF_A, extrator_fixo(fatura(NIF_A)))
        self.assertEqual(len(faturas.pendentes(self.registo, NIF_A)), 1)
        self.assertEqual(faturas.pendentes(self.registo, NIF_B), [])

    def test_resumo_so_conta_aprovadas(self):
        for i, data in enumerate(["2026-11-03", "2026-11-20", "2026-12-01"], 1):
            self._por_na_caixa(NIF_A, f"f{i}.pdf")
            faturas.processar_caixa(self.registo, NIF_A,
                                    extrator_fixo(fatura(NIF_A, numero=f"FT 2026/{i}", data=data)))
        livro = faturas.livro(self.registo, NIF_A)
        ids = [p["id"] for p in faturas.pendentes(self.registo, NIF_A)]
        livro.approve(ids[0], "Revisora")
        livro.approve(ids[1], "Revisora")
        r = faturas.resumo(self.registo, NIF_A)
        self.assertEqual(r["aprovadas"], 2)
        self.assertEqual(r["por_rever"], 1)
        self.assertEqual(r["por_mes"], {"2026-11": {"faturas": "2", "base": "60.00",
                                                    "iva": "10.40", "total": "70.40"}})
        self.assertEqual(r["base_por_taxa_iva"], {"23%": "40.00", "6%": "20.00"})


if __name__ == "__main__":
    unittest.main()
