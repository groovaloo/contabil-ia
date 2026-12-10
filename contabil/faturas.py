"""Faturas por cliente, por cima do faturas-ia.

O faturas-ia lê a fatura, confere as contas e só grava com aprovação de uma pessoa.
Aqui acrescenta-se o que um gabinete precisa a mais: cada cliente tem o seu livro, e
uma fatura passada a outro NIF não entra no livro deste cliente sem uma pessoa o confirmar.
"""
from __future__ import annotations

import json
import os
import shutil
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

from faturas_ia.checks import Issue
from faturas_ia.extract import IMAGE_SUFFIXES
from faturas_ia.model import Invoice
from faturas_ia.pipeline import Extractor, ingest
from faturas_ia.store import Store

from .clientes import Registo

SUPORTADOS = IMAGE_SUFFIXES | {".pdf"}


def verificar_cliente(fatura: Invoice, nif_cliente: str) -> list[Issue]:
    """A fatura é mesmo deste cliente?"""
    if not fatura.customer_nif:
        return [Issue("cliente_sem_nif", "warning",
                      "A fatura não mostra o NIF do adquirente. Confirmar antes de lançar.")]
    if fatura.customer_nif != nif_cliente:
        return [Issue("cliente_outro_nif", "error",
                      f"A fatura foi passada ao NIF {fatura.customer_nif}, não ao NIF deste "
                      f"cliente ({nif_cliente}).")]
    return []


class LivroCliente(Store):
    """O livro de faturas de um cliente. As verificações do cliente valem também na aprovação."""

    def __init__(self, path: str | Path, nif_cliente: str):
        super().__init__(path)
        self.nif_cliente = nif_cliente

    def review_issues(self, invoice: Invoice) -> list[Issue]:
        return super().review_issues(invoice) + verificar_cliente(invoice, self.nif_cliente)


def livro(registo: Registo, nif) -> LivroCliente:
    ficha = registo.obter(nif)
    pasta = registo.pasta(ficha["nif"]) / "faturas"
    pasta.mkdir(parents=True, exist_ok=True)
    return LivroCliente(pasta / "livro.db", ficha["nif"])


def processar_caixa(registo: Registo, nif, extractor: Extractor, nome_extrator: str = "") -> list[dict]:
    """Tira cada fatura nova da caixa do cliente e põe-na na fila de revisão. Não aprova nada."""
    ficha = registo.obter(nif)
    base = registo.pasta(ficha["nif"]) / "faturas"
    caixa, processadas = base / "caixa", base / "processadas"
    caixa.mkdir(parents=True, exist_ok=True)
    processadas.mkdir(parents=True, exist_ok=True)
    store = livro(registo, ficha["nif"])
    feitos = []
    for path in sorted(caixa.iterdir()):
        if path.suffix.lower() not in SUPORTADOS:
            continue
        destino = processadas / path.name
        if destino.exists():
            destino = processadas / f"{path.stem}-{os.urandom(3).hex()}{path.suffix}"
        shutil.move(str(path), destino)
        pendente_id = ingest(destino, extractor, store, nome_extrator)
        item = store.get_pending(pendente_id)
        feitos.append({"id": pendente_id, "ficheiro": destino.name,
                       "alertas": [i["message"] for i in item["issues"]] + item["parse_problems"]})
    return feitos


def pendentes(registo: Registo, nif) -> list[dict]:
    store = livro(registo, nif)
    saida = []
    for item in store.pending():
        dados = item["extracted"]
        saida.append({
            "id": item["id"], "ficheiro": Path(item["source_file"]).name,
            "fornecedor": dados.get("supplier_name"), "nif_fornecedor": dados.get("supplier_nif"),
            "numero": dados.get("invoice_number"), "data": dados.get("invoice_date"),
            "total": dados.get("total"),
            "erros": [i["message"] for i in item["issues"] if i["severity"] == "error"]
                     + item["parse_problems"],
            "avisos": [i["message"] for i in item["issues"] if i["severity"] != "error"],
        })
    return saida


def resumo(registo: Registo, nif) -> dict:
    """Totais das faturas APROVADAS por uma pessoa, por mês e por taxa de IVA."""
    ficha = registo.obter(nif)
    store = livro(registo, ficha["nif"])
    por_mes: dict[str, dict] = defaultdict(lambda: {"faturas": 0, "base": Decimal(0),
                                                     "iva": Decimal(0), "total": Decimal(0)})
    base_por_taxa: dict[str, Decimal] = defaultdict(Decimal)
    aprovadas = store.ledger()
    for linha in aprovadas:
        fatura, _ = Invoice.from_dict(json.loads(linha["data_json"]))
        mes = (fatura.invoice_date or "sem data")[:7]
        m = por_mes[mes]
        m["faturas"] += 1
        m["base"] += fatura.net_total or Decimal(0)
        m["iva"] += fatura.vat_total or Decimal(0)
        m["total"] += fatura.total or Decimal(0)
        for l in fatura.lines:
            if l.vat_rate is not None and l.line_total is not None:
                base_por_taxa[f"{l.vat_rate.normalize():f}%"] += l.line_total
    return {
        "cliente": ficha,
        "aprovadas": len(aprovadas),
        "por_rever": len(store.pending()),
        "por_mes": {k: {c: str(v) for c, v in d.items()} for k, d in sorted(por_mes.items())},
        "base_por_taxa_iva": {k: str(v) for k, v in sorted(base_por_taxa.items())},
        "nota": "Só conta faturas aprovadas por uma pessoa. Não é uma declaração de IVA.",
    }
