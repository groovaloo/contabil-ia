"""Acesso aos portais (Finanças e Segurança Social) por cliente, através do trataki-mcp.

O trataki-mcp corre como servidor MCP à parte e isola tudo por `user_id`. Aqui só se decide
que cada cliente do gabinete é um `user_id` próprio e que só tem os módulos de um contabilista.
O login no portal é sempre feito por uma pessoa; o trataki nunca guarda palavras-passe.
"""
from __future__ import annotations

from diane.tools import modulos as trataki_modulos

from .clientes import Registo

MODULOS_CONTABILISTA = ("financas", "seguranca_social")


class ModuloNaoPermitido(ValueError):
    pass


def user_id(nif: str) -> str:
    return f"cliente_{nif}"


def ativar(registo: Registo, nif, modulos=MODULOS_CONTABILISTA) -> dict:
    ficha = registo.obter(nif)
    modulos = list(dict.fromkeys(modulos))
    proibidos = [m for m in modulos if m not in MODULOS_CONTABILISTA]
    if proibidos:
        raise ModuloNaoPermitido(
            f"Módulos fora do âmbito de um gabinete: {', '.join(proibidos)}. "
            f"Permitidos: {', '.join(MODULOS_CONTABILISTA)}.")
    uid = user_id(ficha["nif"])
    trataki_modulos.definir_modulos_do_utilizador(uid, modulos)
    return estado(registo, ficha["nif"])


def estado(registo: Registo, nif) -> dict:
    ficha = registo.obter(nif)
    uid = user_id(ficha["nif"])
    return {"cliente": ficha["nome"], "user_id": uid,
            "modulos": sorted(trataki_modulos.modulos_do_utilizador(uid)),
            "nota": "Usar este user_id nas ferramentas do servidor trataki-mcp. "
                    "O login no portal é feito por uma pessoa."}
