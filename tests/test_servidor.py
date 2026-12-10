import asyncio
import json
import re
import unittest
from pathlib import Path

from mcp import types

from contabil.ferramentas import ESQUEMAS, Ferramentas
from contabil.servidor import criar_servidor, lista_de_ferramentas

from tests.ajuda import NIF_A, ComPastaTemporaria

PROIBIDAS = re.compile(r"aprov|approv|rejeit|apag|elimin|delet|pag|pay|entreg|submet|envi", re.I)


class TestServidor(ComPastaTemporaria):
    def _chamar(self, nome, argumentos):
        servidor = criar_servidor(Ferramentas(self.registo))
        pedido = types.CallToolRequest(method="tools/call",
                                       params=types.CallToolRequestParams(name=nome, arguments=argumentos))
        resposta = asyncio.run(servidor.request_handlers[types.CallToolRequest](pedido))
        return resposta.root.content[0].text

    def test_nenhuma_ferramenta_aprova_paga_ou_apaga(self):
        nomes = [t.name for t in lista_de_ferramentas()]
        self.assertEqual(sorted(nomes), sorted(ESQUEMAS))
        for nome in nomes:
            self.assertIsNone(PROIBIDAS.search(nome), nome)

    def test_criar_e_listar_clientes(self):
        json.loads(self._chamar("criar_cliente", {"nif": NIF_A, "nome": "Cliente A"}))
        self.assertEqual(json.loads(self._chamar("listar_clientes", {})),
                         [{"nif": NIF_A, "nome": "Cliente A"}])

    def test_erros_chegam_como_texto(self):
        self.assertIn("NIF inválido", self._chamar("criar_cliente", {"nif": "123", "nome": "X"}))
        self.assertIn("Não há nenhum cliente", self._chamar("resumo_cliente", {"nif": NIF_A}))
        self.assertIn("desconhecida", self._chamar("aprovar_fatura", {"id": "x"}))


class TestSemDadosPessoaisNoCodigo(unittest.TestCase):
    def test_codigo_sem_emails_nem_caminhos_pessoais(self):
        raiz = Path(__file__).resolve().parent.parent
        for ficheiro in list((raiz / "contabil").glob("*.py")) + list((raiz / "tests").glob("*.py")):
            texto = ficheiro.read_text(encoding="utf-8")
            self.assertIsNone(re.search(r"[\w.+-]+@[\w-]+\.\w+", texto), ficheiro.name)
            self.assertIsNone(re.search(r"/(Users|home)/[a-z]", texto.replace("(Users|home)", "")),
                              ficheiro.name)


if __name__ == "__main__":
    unittest.main()
