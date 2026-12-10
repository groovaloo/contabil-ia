"""Lê a lista de faturas de um cliente exportada do e-Fatura (CSV).

O ficheiro é posto por uma pessoa em `data/clientes/<NIF>/efatura/AAAA-MM.csv`.
Formato real confirmado a 10/12/2026 ("Obter dados para Excel" em Faturação › Adquirente):
UTF-8 com BOM, separador ";", e as colunas
  Setor; Emitente; Nº Fatura / ATCUD; Tipo; Data Emissão; Total; IVA; Base Tributável; Situação; ...
com "Emitente" = "NIF - Nome", "Nº Fatura / ATCUD" = "FT A/1 / ATCUD" e valores "30,90 €".
As colunas continuam a ser reconhecidas por palavras-chave (o formato pode mudar) e a leitura
recusa um ficheiro em que não encontre as colunas essenciais (nunca devolve uma lista vazia por engano).
"""
from __future__ import annotations

import csv
import io
import re
import unicodedata
from decimal import Decimal, InvalidOperation
from pathlib import Path


class FicheiroInvalido(ValueError):
    pass


def _simples(texto: str) -> str:
    texto = unicodedata.normalize("NFKD", texto or "").encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", " ", texto.lower()).strip()


# coluna -> lista de alternativas; cada alternativa é um conjunto de palavras que têm de aparecer todas
_COLUNAS = {
    "nif_emitente": [{"nif", "emitente"}, {"nif", "fornecedor"}, {"nif", "comerciante"}],
    "nome_emitente": [{"nome", "emitente"}, {"emitente"}, {"fornecedor"}, {"comerciante"}],
    "numero": [{"numero"}, {"n", "fatura"}, {"no", "fatura"}, {"n", "documento"}, {"no", "documento"},
               {"documento"}],  # "Nº" fica "no" depois de tirar os acentos
    "data": [{"data", "emissao"}, {"data"}],
    "total": [{"total"}, {"valor"}],
}
_ESSENCIAIS = ("nif_emitente", "numero", "data", "total")
_OPCIONAIS = {"tipo": [{"tipo"}], "situacao": [{"situacao"}]}
_ATCUD = re.compile(r"^[A-Z0-9]{8,}-\d+$")


def _separar_emitente(texto: str) -> tuple[str, str]:
    """'500000018 - Nome Lda' -> ('500000018', 'Nome Lda')."""
    m = re.match(r"^\s*(\d{9})\s*-\s*(.*)$", texto or "")
    return (m.group(1), m.group(2).strip()) if m else ("", (texto or "").strip())


def _separar_atcud(texto: str) -> tuple[str, str]:
    """'FR SE1/40 / ABCD1234-40' -> ('FR SE1/40', 'ABCD1234-40')."""
    numero, sep, resto = (texto or "").strip().rpartition(" / ")
    if sep and _ATCUD.match(resto.strip()):
        return numero.strip(), resto.strip()
    return (texto or "").strip(), ""


def _mapear(cabecalho: list[str]) -> dict[str, int]:
    palavras = [set(_simples(c).split()) for c in cabecalho]
    usadas: set[int] = set()
    mapa: dict[str, int] = {}
    for campo, alternativas in _COLUNAS.items():
        for alt in alternativas:
            idx = next((i for i, p in enumerate(palavras) if alt <= p and i not in usadas), None)
            if idx is not None:
                mapa[campo] = idx
                usadas.add(idx)
                break
    return mapa


def numero_normalizado(numero) -> str:
    return re.sub(r"\s+", "", str(numero or "")).upper()


def _valor(texto: str) -> Decimal | None:
    texto = re.sub(r"[^\d,.\-]", "", texto or "")
    if "," in texto and "." in texto:
        texto = texto.replace(".", "").replace(",", ".")
    elif "," in texto:
        texto = texto.replace(",", ".")
    try:
        return Decimal(texto)
    except InvalidOperation:
        return None


def _data_iso(texto: str) -> str | None:
    texto = (texto or "").strip()
    if m := re.fullmatch(r"(\d{4})-(\d{2})-(\d{2}).*", texto):
        return "-".join(m.groups())
    if m := re.fullmatch(r"(\d{2})[/-](\d{2})[/-](\d{4}).*", texto):
        return f"{m.group(3)}-{m.group(2)}-{m.group(1)}"
    return None


def ler_csv(caminho: str | Path) -> list[dict]:
    bruto = Path(caminho).read_bytes()
    for codificacao in ("utf-8-sig", "cp1252"):
        try:
            texto = bruto.decode(codificacao)
            break
        except UnicodeDecodeError:
            continue
    delimitador = ";" if texto.count(";") >= texto.count(",") else ","
    linhas = [l for l in csv.reader(io.StringIO(texto), delimiter=delimitador) if any(c.strip() for c in l)]
    if not linhas:
        raise FicheiroInvalido("O ficheiro do e-Fatura está vazio.")
    mapa = _mapear(linhas[0])
    if "nif_emitente" not in mapa and "nome_emitente" in mapa:
        mapa["nif_emitente"] = mapa["nome_emitente"]  # e-Fatura: "NIF - Nome" numa só coluna
    palavras = [set(_simples(c).split()) for c in linhas[0]]
    for campo, alternativas in _OPCIONAIS.items():
        idx = next((i for i, p in enumerate(palavras) for alt in alternativas
                    if alt <= p and i not in mapa.values()), None)
        if idx is not None:
            mapa[campo] = idx
    faltam = [c for c in _ESSENCIAIS if c not in mapa]
    if faltam:
        raise FicheiroInvalido(
            f"Não encontrei as colunas {', '.join(faltam)} no ficheiro do e-Fatura. "
            f"Cabeçalho lido: {linhas[0]}")
    faturas, problemas = [], []
    for n, linha in enumerate(linhas[1:], 2):
        def col(campo):
            i = mapa.get(campo)
            return linha[i].strip() if i is not None and i < len(linha) else ""
        nif, nome = re.sub(r"\D", "", col("nif_emitente")), col("nome_emitente")
        if mapa.get("nif_emitente") == mapa.get("nome_emitente"):
            nif, nome = _separar_emitente(col("nome_emitente"))
        numero, atcud = _separar_atcud(col("numero"))
        f = {"nif_emitente": nif, "nome_emitente": nome, "numero": numero, "atcud": atcud,
             "tipo": col("tipo"), "situacao": col("situacao"),
             "data": _data_iso(col("data")), "total": _valor(col("total"))}
        if not f["nif_emitente"] or not f["numero"] or f["data"] is None or f["total"] is None:
            problemas.append(f"linha {n}: não consegui ler ({linha})")
            continue
        faturas.append(f)
    if problemas:  # uma linha que não se leu não pode desaparecer em silêncio
        raise FicheiroInvalido("; ".join(problemas))
    return faturas
