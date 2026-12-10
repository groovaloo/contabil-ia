"""Linha de comandos.

    python -m contabil cliente-novo NIF "Nome do cliente"
    python -m contabil clientes
    python -m contabil processar NIF      # caixa do cliente -> fila de revisão (precisa do LLM local)
    python -m contabil rever NIF          # ecrã de revisão: só aqui se aprova uma fatura
    python -m contabil resumo NIF
    python -m contabil portais NIF        # ativa Finanças + Segurança Social no trataki-mcp
    python -m contabil servidor           # servidor MCP (stdio)

Os dados ficam em ./data (ou CONTABIL_DATA). A pasta data/ nunca vai para o Git.
"""
from __future__ import annotations

import argparse
import json

from . import faturas, portais
from .clientes import Registo
from .ferramentas import Ferramentas


def _mostrar(dados) -> None:
    print(json.dumps(dados, ensure_ascii=False, indent=2, default=str))


def main(argv=None) -> None:
    p = argparse.ArgumentParser(prog="contabil", description="IA para gabinetes de contabilidade.")
    sub = p.add_subparsers(dest="comando", required=True)
    novo = sub.add_parser("cliente-novo")
    novo.add_argument("nif")
    novo.add_argument("nome")
    sub.add_parser("clientes")
    for nome in ("processar", "resumo", "portais"):
        sub.add_parser(nome).add_argument("nif")
    rever = sub.add_parser("rever")
    rever.add_argument("nif")
    rever.add_argument("--porta", type=int, default=8000)
    sub.add_parser("servidor")
    args = p.parse_args(argv)

    registo = Registo()
    if args.comando == "cliente-novo":
        _mostrar(registo.criar(args.nif, args.nome))
    elif args.comando == "clientes":
        _mostrar(registo.listar())
    elif args.comando == "processar":
        _mostrar(Ferramentas(registo).processar_faturas(args.nif))
    elif args.comando == "resumo":
        _mostrar(faturas.resumo(registo, args.nif))
    elif args.comando == "portais":
        _mostrar(portais.ativar(registo, args.nif))
    elif args.comando == "rever":
        from faturas_ia.app import serve
        from faturas_ia.extract import LLMExtractor
        ficha = registo.obter(args.nif)
        store = faturas.livro(registo, ficha["nif"])
        extrator = LLMExtractor()
        caixa = registo.pasta(ficha["nif"]) / "faturas" / "caixa"
        servidor = serve(store, args.porta, inbox=caixa,
                         ingest_file=lambda _caixa: len(
                             faturas.processar_caixa(registo, ficha["nif"], extrator, extrator.name)))
        print(f"Revisão das faturas de {ficha['nome']}: http://127.0.0.1:{args.porta}")
        try:
            servidor.serve_forever()
        except KeyboardInterrupt:
            pass
    else:
        from .servidor import main as servidor_main
        servidor_main()


if __name__ == "__main__":
    main()
