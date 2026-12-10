# contabil-ia

**An AI accounting intern for small Portuguese accounting offices: it prepares the work, the accountant reviews and decides.**

![tests](https://github.com/groovaloo/contabil-ia/actions/workflows/tests.yml/badge.svg)

*Em português: um estagiário de contabilidade feito com IA. A documentação de trabalho, em [`docs/`](docs/), está em português.*

## The problem

A small accounting office spends hours every month on repetitive work for each client: comparing
what the Tax Authority's e-Fatura portal shows with the documents the client actually delivered,
writing to clients to ask for what is missing, and, at IRS time, sorting each person's "Pending"
e-Fatura invoices into the right deduction sector before the deadline. In Portugal, a certified
accountant trains an intern to do exactly this kind of preparatory work
([`docs/ESTAGIARIO.md`](docs/ESTAGIARIO.md)). This project builds that intern with AI, under the
same rule: **the intern prepares, the accountant decides**.

## What I built

One file per client of the office, around tools that already exist and are tested on their own:

| Tool (Git submodule in `vendor/`) | What it does here |
|---|---|
| [faturas-ia](https://github.com/groovaloo/faturas-ia) | A local AI model reads invoices (PDF or photo); code checks tax number, VAT and totals; nothing is saved without a person's approval |
| [trataki-mcp](https://github.com/groovaloo/trataki-mcp) | Reads the Tax Authority and Social Security portals; a person always does the login |
| [carreira-rag](https://github.com/groovaloo/carreira-rag) | Search in documents with the source quoted (not connected yet) |

What this repository adds:

- **Client records** ([`clientes.py`](contabil/clientes.py)): validated tax number (NIF), one folder per client, nothing shared between clients.
- **Invoices per client** ([`faturas.py`](contabil/faturas.py)): each client has their own ledger. An invoice issued to **another NIF** is an error and only goes in if a person confirms it.
- **What is missing, per client** ([`pendencias.py`](contabil/pendencias.py)): crosses the month's e-Fatura export with the documents the client delivered: missing documents, different amounts, and documents the Tax Authority does not show. Then writes the **draft message to the client**. A person reviews and sends it.
- **Deduction sector for "Pending" invoices** ([`setores.py`](contabil/setores.py)): for each pending invoice, a proposed sector, how sure it is ("likely" or "ask the client") and why, with the legal rule when there is one (health only counts at 0 % or 6 % VAT, or at 23 % with a prescription: Personal Income Tax Code, art. 78-C). These are plain rules, not a model, so every proposal can be explained. Research and sources: [`docs/E-FATURA-PENDENTES.md`](docs/E-FATURA-PENDENTES.md).
- **MCP server** ([`servidor.py`](contabil/servidor.py)) with 9 tools for an AI assistant. **None of them approves, rejects, deletes, pays, sends or submits anything**, and a test makes sure of it.

## Try it (fictitious data, no AI model needed)

```bash
git clone --recurse-submodules https://github.com/groovaloo/contabil-ia
cd contabil-ia
pip install -r requirements.txt
python -m contabil demo
```

It runs in a temporary folder and shows, for a fictitious café and a fictitious person:

```
1. Café Exemplo, Lda: e-Fatura de novembro contra os documentos entregues
   No e-Fatura: 4 faturas. Entregues pelo cliente: 3.

   Em falta        FT E/5521   Eletricidade Exemplo, SA   212,36 €
   Em falta        FT A/118    Papelaria Exemplo, Lda     61,50 €
   Valor diferente FT 2026/77  Gráfica Exemplo, Lda       AT 145,00 € / documento 140,00 €
   Sem e-Fatura    FS 9/12     Papelaria Exemplo, Lda     8,90 €

   Rascunho do pedido ao cliente (uma pessoa revê e envia): ...

2. Ana Exemplo: faturas "Pendente" no e-Fatura (IRS)
   6 pendentes; prazo para classificar: 28/02/2027.

   Supermercado Exemplo, SA       54,12 €  Despesas Gerais Familiares      provável
   Farmácia Exemplo, Lda          18,75 €  Saúde                           perguntar
   ...
   3 prováveis, 3 para perguntar ao cliente.
   Proposta para uma pessoa conferir e classificar no e-Fatura. Nada foi submetido.
```

## Tested on real data

With the owner's permission, on one person's real e-Fatura (December 2026). The data stays in
`data/`, which never goes to Git.

- **Reading the real export:** the first real CSV was rejected by the reader, correctly: the portal
  joins "NIF - Name" and "number / ATCUD" in single columns. The reader was fixed, and a test with
  the real layout and fictitious values was added. Result: 32 of 32 invoices read.
- **Sector proposals:** 17 pending invoices in that export; all 17 proposed as general family
  expenses ("likely"); all 17 confirmed by the person.
- **The whole year, in the portal:** 70 pending invoices classified by the person, after approving
  each group (69 general family expenses, 1 health purchase after checking its 6 % VAT).
  A pharmacy purchase at 23 % VAT without a prescription stayed out of health, as the law says.
  One credit note was left pending on purpose, for the person to deal with.
- **Not yet tested in an accounting office.** Next steps: [`docs/PLANO.md`](docs/PLANO.md).

## Use with your own data

```bash
python -m contabil cliente-novo 500000018 "Cliente Exemplo, Lda"
# invoices in data/clientes/500000018/faturas/caixa/
python -m contabil processar 500000018     # needs a local LLM (see faturas-ia)
python -m contabil rever 500000018         # review screen at http://127.0.0.1:8000
python -m contabil resumo 500000018
python -m contabil portais 500000018       # Tax Authority + Social Security in trataki-mcp
# the month's e-Fatura CSV in data/clientes/500000018/efatura/2026-11.csv
python -m contabil pendencias 500000018 2026-11
python -m contabil pedido 500000018 2026-11 --ate 15/12   # draft only; sends nothing
```

Connect it to an AI assistant (for example Claude Code), next to the portals server:

```bash
claude mcp add contabil-ia -- python3 -m contabil servidor
claude mcp add trataki -e TRATAKI_MASTER_KEY=$(openssl rand -base64 32) -- python3 vendor/trataki-mcp/server.py
```

Data lives in `./data` (or `CONTABIL_DATA`), only on the office's computer, and never goes to Git.

## Tests

```bash
python -m unittest discover -s tests -t . -v
```

42 tests, all with fictitious tax numbers: client records, isolation between clients, an invoice
issued to another NIF, totals only from approved invoices, reading the e-Fatura CSV (real layout;
files and lines it cannot read are refused, not skipped), e-Fatura against delivered documents, the
draft message, deduction sectors and the deadline, allowed portal modules, an MCP server with no
tool to approve, pay or send, no personal email or path in the code, and the demo.

## License

[MIT](LICENSE). The tools in `vendor/` keep their own licenses (all MIT).
