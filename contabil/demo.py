"""Demonstração com dados fictícios: `python -m contabil demo`.

Corre numa pasta temporária (nunca toca em ./data), não precisa de LLM nem de internet e não
envia nada. Mostra as duas tarefas de estagiário já feitas:

1. Empresa: e-Fatura do mês contra os documentos que o cliente entregou, e o rascunho do pedido.
2. Particular: setor de dedução proposto para cada fatura "Pendente" do e-Fatura.
"""
from __future__ import annotations

import tempfile
from pathlib import Path

from faturas_ia.model import Invoice

from . import faturas, pendencias, setores
from .clientes import Registo
from .efatura import ler_csv


def nif_ficticio(oito_digitos: str) -> str:
    """Acrescenta o dígito de controlo (módulo 11): o NIF é válido mas inventado."""
    soma = sum(int(d) * (9 - i) for i, d in enumerate(oito_digitos))
    resto = soma % 11
    return oito_digitos + str(0 if resto < 2 else 11 - resto)


EMPRESA = nif_ficticio("50000001")
PARTICULAR = nif_ficticio("20000001")
PAPELARIA = nif_ficticio("50999991")
GRAFICA = nif_ficticio("50999992")
ELETRICIDADE = nif_ficticio("50999993")

CABECALHO_REAL = ('﻿"Setor";"Emitente";"Nº Fatura / ATCUD";"Tipo";"Data Emissão";"Total";"IVA";'
                  '"Base Tributável";"Situação";"Comunicação  Emitente";"Comunicação  Adquirente"\n')


def _linha(nif, nome, numero, tipo, data, total, situacao):
    return f'"";"{nif} - {nome}";"{numero}";"{tipo}";"{data}";"{total} €";"";"";"{situacao}";"X";""\n'


def _documento(numero, nif, nome, data, total):
    """Documento como o faturas-ia o deixa depois de ler a fatura (aqui sem LLM)."""
    return {"supplier_name": nome, "supplier_nif": nif, "customer_nif": EMPRESA,
            "invoice_number": numero, "invoice_date": data, "lines": [], "total": total}


def preparar(raiz: Path) -> Registo:
    registo = Registo(raiz)

    # 1. Empresa: 4 faturas no e-Fatura de novembro, 3 documentos entregues pelo cliente.
    registo.criar(EMPRESA, "Café Exemplo, Lda")
    livro = faturas.livro(registo, EMPRESA)
    for doc in (_documento("FT A/101", PAPELARIA, "Papelaria Exemplo, Lda", "2026-11-03", "35.20"),
                _documento("FT 2026/77", GRAFICA, "Gráfica Exemplo, Lda", "2026-11-12", "140.00"),
                _documento("FS 9/12", PAPELARIA, "Papelaria Exemplo, Lda", "2026-11-28", "8.90")):
        invoice, problemas = Invoice.from_dict(doc)
        livro.add_pending(f"{doc['invoice_number']}.pdf", doc, problemas, livro.review_issues(invoice))
    (registo.pasta(EMPRESA) / "efatura" / "2026-11.csv").write_text(
        CABECALHO_REAL
        + _linha(PAPELARIA, "Papelaria Exemplo, Lda", "FT A/101 / ABCD1234-101", "Fatura", "2026-11-03", "35,20", "Registado")
        + _linha(GRAFICA, "Gráfica Exemplo, Lda", "FT 2026/77 / EFGH5678-77", "Fatura", "2026-11-12", "145,00", "Registado")
        + _linha(ELETRICIDADE, "Eletricidade Exemplo, SA", "FT E/5521 / IJKL9012-5521", "Fatura", "2026-11-18", "212,36", "Registado")
        + _linha(PAPELARIA, "Papelaria Exemplo, Lda", "FT A/118 / ABCD1234-118", "Fatura", "2026-11-25", "61,50", "Registado"),
        encoding="utf-8")

    # 2. Particular: e-Fatura do ano com faturas "Pendente" (emitentes com vários CAE).
    registo.criar(PARTICULAR, "Ana Exemplo")
    pendentes = [("Supermercado Exemplo, SA", "FS 1/2001", "2026-03-04", "54,12"),
                 ("Farmácia Exemplo, Lda", "FR F/310", "2026-04-19", "18,75"),
                 ("Restaurante Exemplo, Lda", "FS R/88", "2026-05-02", "31,00"),
                 ("Ginásio Exemplo, Lda", "FR G/12", "2026-06-01", "35,00"),
                 ("Oficina Exemplo, Lda", "FT O/450", "2026-07-15", "189,90"),
                 ("Comércio Geral Exemplo, Lda", "FS C/9", "2026-09-09", "12,40")]
    csv = CABECALHO_REAL
    for i, (nome, numero, data, total) in enumerate(pendentes):
        csv += _linha(nif_ficticio(f"5099990{i}"), nome, numero, "Fatura simplificada", data, total, "Pendente")
    csv += _linha(PAPELARIA, "Papelaria Exemplo, Lda", "FS 9/40", "Fatura simplificada", "2026-10-01", "4,10", "Registado")
    (registo.pasta(PARTICULAR) / "efatura" / "2026.csv").write_text(csv, encoding="utf-8")
    return registo


def _euros(valor) -> str:
    return pendencias._euros(None if valor is None else str(valor))


def texto(registo: Registo) -> str:
    out = ["contabil-ia: demonstração com dados fictícios (nada é enviado nem submetido)", ""]

    p = pendencias.pendencias(registo, EMPRESA, "2026-11")
    out += [f"1. {p['cliente']}: e-Fatura de novembro contra os documentos entregues",
            f"   No e-Fatura: {p['no_efatura']} faturas. Entregues pelo cliente: {p['entregues']}.", ""]
    for f in p["em_falta"]:
        out.append(f"   Em falta        {f['numero']:<11} {f['fornecedor']:<26} {_euros(f['total'])}")
    for f in p["valores_diferentes"]:
        out.append(f"   Valor diferente {f['numero']:<11} {f['fornecedor']:<26} "
                   f"AT {_euros(f['total'])} / documento {_euros(f['total_no_documento'])}")
    for f in p["entregues_sem_efatura"]:
        out.append(f"   Sem e-Fatura    {f['numero']:<11} {f['fornecedor']:<26} {_euros(f['total'])}")
    pedido = pendencias.rascunho_pedido(registo, EMPRESA, "2026-11", "15/12", "Gabinete Exemplo")
    out += ["", "   Rascunho do pedido ao cliente (uma pessoa revê e envia):", ""]
    out += ["   | " + linha for linha in pedido["texto"].splitlines()]

    r = setores.propostas(ler_csv(registo.pasta(PARTICULAR) / "efatura" / "2026.csv"))
    ficha = registo.obter(PARTICULAR)
    out += ["", f"2. {ficha['nome']}: faturas \"Pendente\" no e-Fatura (IRS)",
            f"   {r['pendentes']} pendentes; prazo para classificar: {', '.join(pendencias._data_pt(d) for d in r['prazo'].values())}.", ""]
    for s in r["propostas"]:
        setor = s["setor_proposto"] or "?"
        out.append(f"   {s['emitente']:<28} {_euros(s['total']):>9}  {setor:<31} {s['certeza']}")
        out.append(f"   {'':<28} {'':>9}  ({s['motivo']})")
    out += ["", f"   {r['por_certeza']['provável']} prováveis, {r['por_certeza']['perguntar']} para perguntar ao cliente.",
            f"   {r['aviso']}"]
    return "\n".join(out)


def correr() -> str:
    with tempfile.TemporaryDirectory(prefix="contabil-demo-") as tmp:
        return texto(preparar(Path(tmp)))
