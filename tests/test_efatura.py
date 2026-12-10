import unittest
from decimal import Decimal

from contabil.efatura import FicheiroInvalido, ler_csv, numero_normalizado

from tests.ajuda import NIF_FORNECEDOR, ComPastaTemporaria


class TestLerEFatura(ComPastaTemporaria):
    def _csv(self, texto, codificacao="utf-8"):
        caminho = self.tmp / "efatura.csv"
        caminho.write_bytes(texto.encode(codificacao))
        return caminho

    def test_ponto_e_virgula_virgula_decimal_e_data_portuguesa(self):
        c = self._csv("NIF Emitente;Nome Emitente;Nº Fatura / ATCUD;Data Emissão;Total\n"
                      f"{NIF_FORNECEDOR};Papelaria Exemplo;FT 2026/7;05/11/2026;1.234,50\n")
        [f] = ler_csv(c)
        self.assertEqual(f["nif_emitente"], NIF_FORNECEDOR)
        self.assertEqual(f["numero"], "FT 2026/7")
        self.assertEqual(f["data"], "2026-11-05")
        self.assertEqual(f["total"], Decimal("1234.50"))

    def test_virgula_e_cabecalho_diferente_em_cp1252(self):
        c = self._csv("Fornecedor,NIF do Fornecedor,Documento,Data,Valor\n"
                      f"Café Ção,{NIF_FORNECEDOR},FR A/12,2026-11-30,9.99\n", "cp1252")
        [f] = ler_csv(c)
        self.assertEqual(f["nome_emitente"], "Café Ção")
        self.assertEqual(f["total"], Decimal("9.99"))

    def test_formato_real_do_efatura(self):
        # cabeçalho e forma das linhas copiados de uma exportação real (10/12/2026); dados fictícios
        cab = ('"Setor";"Emitente";"Nº Fatura / ATCUD";"Tipo";"Data Emissão";"Total";"IVA";'
               '"Base Tributável";"Situação";"Comunicação  Emitente";"Comunicação  Adquirente"\n')
        c = self._csv("﻿" + cab +
                      f'"Outros";"{NIF_FORNECEDOR} - Papelaria Exemplo Lda";"FR SE1/40 / ABCD1234-40";'
                      '"Fatura-recibo";"2026-10-16";"1.030,90 €";"5,78 €";"25,12 €";"Registado";"X";""\n'
                      f'"";"{NIF_FORNECEDOR} - Papelaria Exemplo Lda";"NC A/7";"Nota de crédito";'
                      '"2026-10-20";"6,32 €";"0,36 €";"5,96 €";"Pendente";"X";""')
        a, nc = ler_csv(c)
        self.assertEqual((a["nif_emitente"], a["nome_emitente"]), (NIF_FORNECEDOR, "Papelaria Exemplo Lda"))
        self.assertEqual((a["numero"], a["atcud"]), ("FR SE1/40", "ABCD1234-40"))
        self.assertEqual((a["tipo"], a["situacao"]), ("Fatura-recibo", "Registado"))
        self.assertEqual(a["total"], Decimal("1030.90"))
        self.assertEqual((nc["numero"], nc["atcud"], nc["tipo"]), ("NC A/7", "", "Nota de crédito"))

    def test_recusa_ficheiro_sem_colunas_essenciais(self):
        with self.assertRaises(FicheiroInvalido):
            ler_csv(self._csv("Nome;Morada\nA;B\n"))

    def test_linha_ilegivel_nao_desaparece(self):
        c = self._csv("NIF Emitente;Nº Fatura;Data;Total\n"
                      f"{NIF_FORNECEDOR};FT 1;05/11/2026;10,00\n"
                      f"{NIF_FORNECEDOR};FT 2;sem data;20,00\n")
        with self.assertRaises(FicheiroInvalido) as erro:
            ler_csv(c)
        self.assertIn("linha 3", str(erro.exception))

    def test_numero_normalizado(self):
        self.assertEqual(numero_normalizado(" ft 2026 / 7 "), "FT2026/7")


if __name__ == "__main__":
    unittest.main()
