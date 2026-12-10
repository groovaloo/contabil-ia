"""Ferramentas que um assistente de IA pode usar. Só leem, criam fichas, põem faturas na fila ou fazem rascunhos.

De propósito, NÃO há ferramenta para aprovar, rejeitar, apagar, pagar ou entregar nada:
aprovar uma fatura só se faz no ecrã de revisão, por uma pessoa (`python -m contabil rever NIF`).
"""
from __future__ import annotations

from . import efatura, faturas, pendencias, portais, setores
from .clientes import Registo

ESQUEMAS = {
    "listar_clientes": ("Lista os clientes do gabinete (NIF e nome).", {}, []),
    "criar_cliente": ("Cria a ficha de um cliente novo e as suas pastas.",
                      {"nif": {"type": "string"}, "nome": {"type": "string"}}, ["nif", "nome"]),
    "processar_faturas": ("Lê as faturas novas na caixa do cliente e põe-nas na fila de revisão. "
                          "Não aprova nada.", {"nif": {"type": "string"}}, ["nif"]),
    "faturas_por_rever": ("Faturas do cliente à espera de revisão, com erros e avisos.",
                          {"nif": {"type": "string"}}, ["nif"]),
    "resumo_cliente": ("Totais das faturas já aprovadas por uma pessoa, por mês e por taxa de IVA.",
                       {"nif": {"type": "string"}}, ["nif"]),
    "pendencias_cliente": ("O que falta ao cliente num mês: faturas no e-Fatura que o cliente não entregou, "
                           "valores diferentes e documentos que não aparecem na AT.",
                           {"nif": {"type": "string"}, "mes": {"type": "string", "description": "AAAA-MM"}},
                           ["nif", "mes"]),
    "rascunho_pedido_cliente": ("Rascunho de mensagem a pedir ao cliente os documentos em falta. "
                                "Não manda nada: uma pessoa revê e envia.",
                                {"nif": {"type": "string"}, "mes": {"type": "string", "description": "AAAA-MM"},
                                 "data_limite": {"type": "string", "description": "ex.: 15/12"},
                                 "assinatura": {"type": "string"}},
                                ["nif", "mes", "data_limite"]),
    "setores_efatura": ("Faturas 'Pendente' do e-Fatura do cliente (CSV exportado num mês) com o setor de dedução "
                        "proposto, a certeza e o motivo. Não classifica nada no portal: uma pessoa confere e classifica.",
                        {"nif": {"type": "string"}, "mes": {"type": "string", "description": "AAAA-MM"},
                         "tem_atividade": {"type": "boolean",
                                           "description": "o cliente tem atividade por conta própria"}},
                        ["nif", "mes"]),
    "portais_cliente": ("Diz que user_id usar no trataki-mcp para este cliente e que portais tem ativos.",
                        {"nif": {"type": "string"}}, ["nif"]),
}


class Ferramentas:
    def __init__(self, registo: Registo | None = None, extractor=None):
        self.registo = registo or Registo()
        self._extractor = extractor

    def _extrator(self):
        if self._extractor is None:
            from faturas_ia.extract import LLMExtractor
            self._extractor = LLMExtractor()
        return self._extractor

    def listar_clientes(self):
        return [{"nif": c["nif"], "nome": c["nome"]} for c in self.registo.listar()]

    def criar_cliente(self, nif, nome):
        return self.registo.criar(nif, nome)

    def processar_faturas(self, nif):
        extrator = self._extrator()
        feitos = faturas.processar_caixa(self.registo, nif, extrator, getattr(extrator, "name", ""))
        return {"na_fila": len(feitos), "faturas": feitos,
                "proximo_passo": f"Uma pessoa revê e aprova em: python -m contabil rever {nif}"}

    def faturas_por_rever(self, nif):
        return faturas.pendentes(self.registo, nif)

    def resumo_cliente(self, nif):
        return faturas.resumo(self.registo, nif)

    def pendencias_cliente(self, nif, mes):
        return pendencias.pendencias(self.registo, nif, mes)

    def rascunho_pedido_cliente(self, nif, mes, data_limite, assinatura="O gabinete"):
        return pendencias.rascunho_pedido(self.registo, nif, mes, data_limite, assinatura)

    def setores_efatura(self, nif, mes, tem_atividade=False):
        caminho = pendencias.ficheiro_efatura(self.registo, nif, mes)
        if not caminho.exists():
            return {"estado": "sem_efatura", "ficheiro_esperado": str(caminho)}
        return setores.propostas(efatura.ler_csv(caminho), tem_atividade)

    def portais_cliente(self, nif):
        return portais.estado(self.registo, nif)

    def chamar(self, nome: str, argumentos: dict | None):
        if nome not in ESQUEMAS:
            raise KeyError(f"Ferramenta desconhecida: {nome}")
        return getattr(self, nome)(**(argumentos or {}))
