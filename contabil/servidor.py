"""Servidor MCP (stdio) com as ferramentas do gabinete.

Corre ao lado do servidor trataki-mcp (portais): o cliente MCP liga-se aos dois.
"""
from __future__ import annotations

import asyncio
import json

import mcp.server.stdio
from mcp import types
from mcp.server import NotificationOptions, Server
from mcp.server.models import InitializationOptions

from .clientes import ClienteDesconhecido, ClienteInvalido
from .efatura import FicheiroInvalido
from .pendencias import MesInvalido
from .ferramentas import ESQUEMAS, Ferramentas
from .portais import ModuloNaoPermitido


def lista_de_ferramentas() -> list[types.Tool]:
    return [types.Tool(name=nome, description=descricao,
                       inputSchema={"type": "object", "properties": props, "required": obrigatorios})
            for nome, (descricao, props, obrigatorios) in ESQUEMAS.items()]


def criar_servidor(ferramentas: Ferramentas | None = None) -> Server:
    servidor = Server("contabil-ia")
    ferramentas = ferramentas or Ferramentas()

    @servidor.list_tools()
    async def _listar() -> list[types.Tool]:
        return lista_de_ferramentas()

    @servidor.call_tool()
    async def _chamar(nome: str, argumentos: dict | None) -> list[types.TextContent]:
        try:
            resultado = await asyncio.to_thread(ferramentas.chamar, nome, argumentos)
            texto = json.dumps(resultado, ensure_ascii=False, indent=2, default=str)
        except (ClienteDesconhecido, ClienteInvalido, ModuloNaoPermitido, FicheiroInvalido, MesInvalido,
                KeyError, TypeError) as erro:
            texto = f"Não foi possível: {erro}"
        except Exception as erro:  # uma falha tem de chegar à pessoa, não desaparecer
            texto = f"Erro: {type(erro).__name__}: {erro}"
        return [types.TextContent(type="text", text=texto)]

    return servidor


async def _main() -> None:
    servidor = criar_servidor()
    async with mcp.server.stdio.stdio_server() as (leitura, escrita):
        await servidor.run(leitura, escrita, InitializationOptions(
            server_name="contabil-ia", server_version="0.1.0",
            capabilities=servidor.get_capabilities(NotificationOptions(), {})))


def main() -> None:
    asyncio.run(_main())
