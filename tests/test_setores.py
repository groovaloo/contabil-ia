import unittest
from datetime import date

from contabil import setores
from contabil.ferramentas import Ferramentas
from contabil.pendencias import ficheiro_efatura

from tests.ajuda import NIF_A, NIF_FORNECEDOR, ComPastaTemporaria


def f(nome, situacao="Pendente", data="2026-11-06", total="9.99"):
    return {"nif_emitente": NIF_FORNECEDOR, "nome_emitente": nome, "numero": "FS 1/1",
            "data": data, "total": total, "tipo": "Fatura simplificada", "situacao": situacao}


class TestSetores(unittest.TestCase):
    def test_so_as_pendentes_e_por_data(self):
        r = setores.propostas([f("Pingo Doce Exemplo Sa", data="2026-11-30"), f("Loja X", "Registado"),
                               f("Supermercado Exemplo", data="2026-10-01")])
        self.assertEqual(r["pendentes"], 2)
        self.assertEqual([p["data"] for p in r["propostas"]], ["2026-10-01", "2026-11-30"])
        self.assertEqual(r["prazo"], {"2026": "2027-02-28"})
        self.assertIn("Nada foi submetido", r["aviso"])

    def test_supermercado_e_provavel_e_avisa_do_restaurante(self):
        p = setores.propor(f("Pingo Doce Distribuicao Alimentar Sa"))
        self.assertEqual((p["setor_proposto"], p["certeza"], p["atividade_profissional"]),
                         ("Despesas Gerais Familiares", "provável", "Não"))
        self.assertIn("restaurante", p["motivo"])

    def test_farmacia_e_desconhecido_perguntam(self):
        self.assertEqual(setores.propor(f("Farmácia Central Lda"))["certeza"], "perguntar")
        p = setores.propor(f("Empresa Desconhecida Lda"))
        self.assertIsNone(p["setor_proposto"])
        self.assertEqual(p["certeza"], "perguntar")

    def test_loja_de_saude_de_supermercado_e_farmacia(self):
        p = setores.propor(f("Pharmacontinente - Saude e Higiene S A"))
        self.assertEqual((p["setor_proposto"], p["certeza"]), ("Saúde", "perguntar"))

    def test_palavra_a_meio_nao_conta(self):
        self.assertIsNone(setores.propor(f("Transpar Lda"))["setor_proposto"])  # não é "spar"

    def test_cliente_com_atividade_pergunta_sempre(self):
        p = setores.propor(f("Continente Hipermercados S A"), tem_atividade=True)
        self.assertIsNone(p["atividade_profissional"])
        self.assertEqual(p["certeza"], "perguntar")

    def test_prazo_em_ano_bissexto(self):
        self.assertEqual(setores.prazo(2027), date(2028, 2, 29))

    def test_setores_propostos_estao_na_lista_oficial(self):
        for _, setor, _, _ in setores.REGRAS:
            self.assertIn(setor, setores.SETORES)


class TestFerramenta(ComPastaTemporaria):
    def test_ferramenta_le_o_csv_do_cliente(self):
        fer = Ferramentas(self.registo)
        fer.criar_cliente(NIF_A, "Cliente A")
        self.assertEqual(fer.setores_efatura(NIF_A, "2026-11")["estado"], "sem_efatura")
        caminho = ficheiro_efatura(self.registo, NIF_A, "2026-11")
        caminho.parent.mkdir(parents=True, exist_ok=True)
        caminho.write_text('"Setor";"Emitente";"Nº Fatura / ATCUD";"Tipo";"Data Emissão";"Total";"Situação"\n'
                           f'"";"{NIF_FORNECEDOR} - Lidl Exemplo";"FS 9/9 / ABCD1234-9";"Fatura simplificada";'
                           '"2026-11-02";"4,10 €";"Pendente"\n', encoding="utf-8")
        r = fer.setores_efatura(NIF_A, "2026-11")
        self.assertEqual(r["pendentes"], 1)
        self.assertEqual(r["propostas"][0]["setor_proposto"], "Despesas Gerais Familiares")


if __name__ == "__main__":
    unittest.main()
