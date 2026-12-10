"""Ficha de clientes do gabinete. Cada cliente tem a sua pasta; nada é partilhado entre clientes."""
from __future__ import annotations

import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

from faturas_ia.checks import nif_valid


class ClienteInvalido(ValueError):
    pass


class ClienteDesconhecido(KeyError):
    def __str__(self) -> str:  # KeyError põe aspas à volta da mensagem
        return str(self.args[0]) if self.args else ""


def normalizar_nif(nif) -> str:
    return re.sub(r"\D", "", str(nif or ""))


def raiz_dados() -> Path:
    return Path(os.environ.get("CONTABIL_DATA", "data"))


class Registo:
    """Lista de clientes em `<raiz>/clientes.json` e uma pasta por cliente em `<raiz>/clientes/<NIF>/`."""

    def __init__(self, raiz: str | Path | None = None):
        self.raiz = Path(raiz) if raiz is not None else raiz_dados()
        self.raiz.mkdir(parents=True, exist_ok=True)
        self._ficheiro = self.raiz / "clientes.json"

    def _ler(self) -> dict:
        if not self._ficheiro.exists():
            return {}
        return json.loads(self._ficheiro.read_text(encoding="utf-8"))

    def _gravar(self, dados: dict) -> None:
        tmp = self._ficheiro.with_suffix(".tmp")
        tmp.write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(self._ficheiro)

    def criar(self, nif, nome: str) -> dict:
        nif = normalizar_nif(nif)
        nome = (nome or "").strip()
        if not nif_valid(nif):
            raise ClienteInvalido(f"NIF inválido: {nif or '(vazio)'}")
        if not nome:
            raise ClienteInvalido("Falta o nome do cliente.")
        dados = self._ler()
        if nif in dados:
            raise ClienteInvalido(f"O cliente {nif} já existe ({dados[nif]['nome']}).")
        ficha = {"nif": nif, "nome": nome,
                 "criado_em": datetime.now(timezone.utc).isoformat(timespec="seconds")}
        dados[nif] = ficha
        self._gravar(dados)
        for sub in ("faturas/caixa", "faturas/processadas", "efatura", "documentos"):
            (self.pasta(nif) / sub).mkdir(parents=True, exist_ok=True)
        return ficha

    def listar(self) -> list[dict]:
        return sorted(self._ler().values(), key=lambda c: c["nome"].lower())

    def obter(self, nif) -> dict:
        nif = normalizar_nif(nif)
        ficha = self._ler().get(nif)
        if ficha is None:
            raise ClienteDesconhecido(f"Não há nenhum cliente com o NIF {nif or '(vazio)'}.")
        return ficha

    def pasta(self, nif) -> Path:
        return self.raiz / "clientes" / normalizar_nif(nif)
