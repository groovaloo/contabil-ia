"""Propõe o setor de dedução das faturas "Pendente" do e-Fatura. Não classifica nada no portal.

Regras e fontes em `docs/E-FATURA-PENDENTES.md`. Uma pessoa confere a proposta e classifica no e-Fatura.
"""
from __future__ import annotations

from datetime import date

from .efatura import _simples

SETORES = (
    "Despesas Gerais Familiares", "Saúde", "Educação", "Habitação (Imóveis)", "Lares",
    "Reparação de Automóveis", "Reparação de Motociclos", "Restauração e Alojamento",
    "Cabeleireiros e Institutos de beleza", "Atividades Veterinárias", "Transportes públicos coletivos",
    "Ginásios", "Jornais e Revistas", "Trabalho Doméstico", "Livros", "Espetáculos",
    "Museus e monumentos", "Bibliotecas e arquivos",
)

PROVAVEL, PERGUNTAR = "provável", "perguntar"

# (palavras no nome do emitente, setor, certeza, motivo). A primeira que bater ganha.
REGRAS = (
    (("pingo doce", "continente", "lidl", "aldi", "intermarche", "minipreco", "mercadona", "auchan",
      "spar", "meu super", "supermercado", "hipermercado"),
     "Despesas Gerais Familiares", PROVAVEL,
     "supermercado; se foi refeição no restaurante da loja, é Restauração e Alojamento"),
    (("farmacia", "parafarmacia", "pharmacontinente", "wells"), "Saúde", PERGUNTAR,
     "farmácia: Saúde se isento ou IVA 6 %; a 23 % só com receita médica associada no e-Fatura (CIRS 78.º-C)"),
    (("restaurante", "cafe", "pastelaria", "snack", "hotel", "hostel", "alojamento"),
     "Restauração e Alojamento", PROVAVEL, "restauração ou alojamento"),
    (("ginasio", "fitness", "gym"), "Ginásios", PROVAVEL, "ginásio"),
    (("cabeleireiro", "barbearia", "estetica", "beleza"), "Cabeleireiros e Institutos de beleza", PROVAVEL,
     "cabeleireiro ou instituto de beleza"),
    (("veterinari",), "Atividades Veterinárias", PROVAVEL, "veterinário"),
    (("oficina", "pneus", "auto repar", "reparacao automovel"), "Reparação de Automóveis", PERGUNTAR,
     "oficina: confirmar se foi carro ou mota"),
    (("cp comboios", "carris", "metropolitano", "rodoviaria", "fertagus", "transtejo", "stcp"),
     "Transportes públicos coletivos", PERGUNTAR, "transporte: só contam passes ou bilhetes"),
    (("livraria", "bertrand", "almedina"), "Livros", PROVAVEL, "livraria"),
    (("escola", "colegio", "universidade", "explicacoes", "infantario", "creche"), "Educação", PERGUNTAR,
     "educação: confirmar se é propina ou atividade aceite"),
    (("worten", "fnac", "radio popular", "ikea", "leroy merlin", "decathlon"),
     "Despesas Gerais Familiares", PROVAVEL, "loja de bens de consumo"),
)


def prazo(ano: int) -> date:
    """Último dia de fevereiro do ano seguinte (regra oficial; a AT por vezes prolonga)."""
    seguinte = ano + 1
    bissexto = seguinte % 4 == 0 and (seguinte % 100 != 0 or seguinte % 400 == 0)
    return date(seguinte, 2, 29 if bissexto else 28)


def propor(fatura: dict, tem_atividade: bool = False) -> dict:
    nome = f" {_simples(fatura.get('nome_emitente', ''))} "
    setor, certeza, motivo = None, PERGUNTAR, "emitente sem regra conhecida: perguntar ao cliente o que comprou"
    for palavras, s, c, m in REGRAS:
        if any(f" {p}" in nome for p in palavras):  # palavra a começar ali
            setor, certeza, motivo = s, c, m
            break
    if tem_atividade:
        profissional = None
        certeza = PERGUNTAR
        motivo += "; cliente com atividade aberta: perguntar se é despesa da atividade"
    else:
        profissional = "Não"
    return {"nif_emitente": fatura.get("nif_emitente"), "emitente": fatura.get("nome_emitente"),
            "numero": fatura.get("numero"), "data": fatura.get("data"), "tipo": fatura.get("tipo"),
            "total": str(fatura.get("total")), "setor_proposto": setor,
            "atividade_profissional": profissional, "certeza": certeza, "motivo": motivo}


def propostas(faturas: list[dict], tem_atividade: bool = False) -> dict:
    pendentes = [f for f in faturas if _simples(f.get("situacao", "")) == "pendente"]
    lista = [propor(f, tem_atividade) for f in sorted(pendentes, key=lambda f: (f.get("data") or ""))]
    anos = sorted({int(f["data"][:4]) for f in pendentes if f.get("data")})
    return {"pendentes": len(lista),
            "prazo": {str(a): prazo(a).isoformat() for a in anos},
            "por_certeza": {c: sum(1 for p in lista if p["certeza"] == c) for c in (PROVAVEL, PERGUNTAR)},
            "propostas": lista,
            "aviso": "Proposta para uma pessoa conferir e classificar no e-Fatura. Nada foi submetido."}
