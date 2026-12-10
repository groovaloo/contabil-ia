"""O trabalho de estagiário: o que falta a cada cliente neste mês, e o pedido ao cliente.

Cruza o e-Fatura (o que a AT tem) com os documentos que o cliente já entregou ao gabinete
(na fila de revisão ou já aprovados). Nada é enviado: o pedido é um rascunho para uma pessoa rever.
"""
from __future__ import annotations

import json
import re
from decimal import Decimal
from pathlib import Path

from faturas_ia.model import money

from . import efatura, faturas
from .clientes import Registo

TOLERANCIA = Decimal("0.01")


class MesInvalido(ValueError):
    pass


def _validar_mes(mes: str) -> str:
    if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", mes or ""):
        raise MesInvalido(f"Mês inválido: {mes!r}. Usar AAAA-MM, por exemplo 2026-11.")
    return mes


def ficheiro_efatura(registo: Registo, nif, mes: str) -> Path:
    return registo.pasta(registo.obter(nif)["nif"]) / "efatura" / f"{_validar_mes(mes)}.csv"


def documentos_entregues(registo: Registo, nif) -> list[dict]:
    """Documentos que o gabinete já tem deste cliente: na fila de revisão e já aprovados."""
    livro = faturas.livro(registo, nif)
    docs = []
    for item in livro.pending():
        d = item["extracted"]
        docs.append({**_campos(d), "estado": "por rever"})
    for linha in livro.ledger():
        d = json.loads(linha["data_json"])
        docs.append({**_campos(d), "estado": "aprovada"})
    return docs


def _campos(d: dict) -> dict:
    return {"nif_emitente": re.sub(r"\D", "", str(d.get("supplier_nif") or "")),
            "nome_emitente": d.get("supplier_name") or "", "numero": d.get("invoice_number") or "",
            "data": d.get("invoice_date"), "total": money(d.get("total"))}


def pendencias(registo: Registo, nif, mes: str) -> dict:
    ficha = registo.obter(nif)
    caminho = ficheiro_efatura(registo, ficha["nif"], mes)
    if not caminho.exists():
        return {"cliente": ficha["nome"], "mes": mes, "estado": "sem_efatura",
                "nota": f"Falta o ficheiro do e-Fatura deste mês: {caminho.relative_to(registo.raiz)}"}
    na_at = [f for f in efatura.ler_csv(caminho) if (f["data"] or "").startswith(mes)]
    entregues = [d for d in documentos_entregues(registo, ficha["nif"]) if (d["data"] or "").startswith(mes)]

    por_chave = {(d["nif_emitente"], efatura.numero_normalizado(d["numero"])): d for d in entregues}
    usados: set[int] = set()
    em_falta, valores_diferentes = [], []
    for f in na_at:
        d = por_chave.get((f["nif_emitente"], efatura.numero_normalizado(f["numero"])))
        if d is None:  # número escrito de outra forma: mesmo NIF, mesma data, mesmo total
            d = next((e for e in entregues if id(e) not in usados and e["nif_emitente"] == f["nif_emitente"]
                      and e["data"] == f["data"] and e["total"] is not None
                      and abs(e["total"] - f["total"]) <= TOLERANCIA), None)
        if d is None:
            em_falta.append(_saida(f))
            continue
        usados.add(id(d))
        if d["total"] is None or abs(d["total"] - f["total"]) > TOLERANCIA:
            valores_diferentes.append({**_saida(f), "total_no_documento": str(d["total"]),
                                       "estado_documento": d["estado"]})
    fora = [_saida(d) | {"estado_documento": d["estado"]} for d in entregues if id(d) not in usados]
    return {
        "cliente": ficha["nome"], "mes": mes, "estado": "ok",
        "no_efatura": len(na_at), "entregues": len(entregues),
        "em_falta": em_falta,
        "valores_diferentes": valores_diferentes,
        "entregues_sem_efatura": fora,
        "nota": "Em falta: está no e-Fatura mas o cliente não entregou o documento. "
                "Sem e-Fatura: o cliente entregou, mas não aparece na AT; confirmar com o fornecedor.",
    }


def _saida(f: dict) -> dict:
    return {"fornecedor": f["nome_emitente"], "nif_fornecedor": f["nif_emitente"],
            "numero": f["numero"], "data": f["data"],
            "total": str(f["total"]) if f["total"] is not None else None}


_MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto",
          "setembro", "outubro", "novembro", "dezembro"]


def _euros(valor: str | None) -> str:
    if valor is None:
        return "valor por confirmar"
    q = Decimal(valor).quantize(Decimal("0.01"))
    inteiro, dec = f"{q:.2f}".split(".")
    inteiro = f"{int(inteiro):,}".replace(",", " ")
    return f"{inteiro},{dec} €"


def _data_pt(iso: str | None) -> str:
    if not iso:
        return "data por confirmar"
    a, m, d = iso.split("-")
    return f"{d}/{m}/{a}"


def rascunho_pedido(registo: Registo, nif, mes: str, data_limite: str, assinatura: str = "O gabinete") -> dict:
    """Texto para pedir ao cliente os documentos em falta. Não envia nada."""
    p = pendencias(registo, nif, mes)
    if p["estado"] != "ok":
        return {"estado": p["estado"], "nota": p["nota"]}
    if not p["em_falta"]:
        return {"estado": "nada_a_pedir", "nota": f"Não falta nenhum documento de {p['cliente']} em {mes}."}
    ano, m = mes.split("-")
    n = len(p["em_falta"])
    quantos = "este documento, que aparece" if n == 1 else f"estes {n} documentos, que aparecem"
    linhas = ["Olá,", "",
              f"Para fecharmos a contabilidade de {_MESES[int(m) - 1]} de {ano}, faltam-nos "
              f"{quantos} no e-Fatura:", ""]
    for i, f in enumerate(p["em_falta"], 1):
        linhas.append(f"{i}. Fatura {f['numero']} de {f['fornecedor'] or 'NIF ' + f['nif_fornecedor']}, "
                      f"de {_data_pt(f['data'])}, {_euros(f['total'])}.")
    linhas += ["", f"Pode enviar-nos até {data_limite}? Uma foto ou o PDF chegam.", "",
               "Obrigado,", assinatura]
    return {"estado": "rascunho", "cliente": p["cliente"], "documentos": len(p["em_falta"]),
            "texto": "\n".join(linhas),
            "nota": "Rascunho para uma pessoa rever e enviar. A IA não envia mensagens."}
