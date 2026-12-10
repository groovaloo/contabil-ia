# contabil-ia

**Um estagiário de contabilidade feito com IA: prepara o trabalho, o contabilista revê e decide.**

Para gabinetes pequenos. Funções do estagiário e o que já está feito: [`docs/ESTAGIARIO.md`](docs/ESTAGIARIO.md).

Junta numa ficha por cliente ferramentas que já existem e estão testadas:

| Ferramenta (em `vendor/`) | O que faz aqui |
|---|---|
| [faturas-ia](https://github.com/groovaloo/faturas-ia) | Lê faturas (PDF ou foto), confere NIF, IVA e somas, e só grava com aprovação de uma pessoa |
| [trataki-mcp](https://github.com/groovaloo/trataki-mcp) | Lê o Portal das Finanças e a Segurança Social Direta; o login é sempre feito por uma pessoa |
| [carreira-rag](https://github.com/groovaloo/carreira-rag) | Pesquisa em documentos com citação da fonte (ainda não ligado, ver `docs/PLANO.md`) |

As ferramentas entram como submódulos Git: o código não é copiado, cada uma continua no seu repositório.

## O que este repositório acrescenta

- **Ficha de clientes do gabinete** (`contabil/clientes.py`): NIF validado, uma pasta por cliente, nada partilhado entre clientes.
- **Faturas por cliente** (`contabil/faturas.py`): cada cliente tem o seu livro. Uma fatura passada a **outro NIF** é erro e não entra sem uma pessoa o confirmar; uma fatura **sem NIF do adquirente** é aviso. Resumo das faturas aprovadas por mês e por taxa de IVA.
- **Portais por cliente** (`contabil/portais.py`): cada cliente é um `user_id` próprio no trataki-mcp, só com Finanças e Segurança Social. Qualquer outro módulo é recusado.
- **Pendências por cliente** (`contabil/pendencias.py`): cruza o e-Fatura do mês (CSV exportado do portal) com os documentos que o cliente entregou. Mostra o que falta, os valores diferentes e o que foi entregue mas não aparece na AT. Faz o **rascunho do pedido ao cliente** (documento, data, valor, data limite); uma pessoa revê e envia.
- **Servidor MCP** (`contabil/servidor.py`) com 8 ferramentas para um assistente de IA. **Nenhuma aprova, rejeita, apaga, paga ou entrega nada**, e um teste garante isso. Aprovar faz-se só no ecrã de revisão.

## Usar

```bash
git clone --recurse-submodules https://github.com/groovaloo/contabil-ia
cd contabil-ia
pip install -r requirements.txt

python -m contabil cliente-novo 500000018 "Cliente Exemplo, Lda"
# pôr as faturas em data/clientes/500000018/faturas/caixa/
python -m contabil processar 500000018     # precisa de um LLM local (ver faturas-ia)
python -m contabil rever 500000018         # ecrã de revisão em http://127.0.0.1:8000
python -m contabil resumo 500000018
python -m contabil portais 500000018       # ativa Finanças + Segurança Social no trataki-mcp
# pôr o CSV do e-Fatura do mês em data/clientes/500000018/efatura/2026-11.csv
python -m contabil pendencias 500000018 2026-11
python -m contabil pedido 500000018 2026-11 --ate 15/12   # rascunho; não envia nada
```

Ligar a um assistente (ex.: Claude Code), com os dois servidores lado a lado:

```bash
claude mcp add contabil-ia -- python3 -m contabil servidor
claude mcp add trataki -e TRATAKI_MASTER_KEY=$(openssl rand -base64 32) -- python3 vendor/trataki-mcp/server.py
```

Os dados ficam em `./data` (ou `CONTABIL_DATA`), só no computador do gabinete, e nunca vão para o Git.

## Testes

```bash
python -m unittest discover -s tests -t . -v
```

30 testes, com NIF fictícios: fichas, isolamento entre clientes, fatura de outro NIF, resumo só de faturas aprovadas, leitura do CSV do e-Fatura (recusa ficheiros e linhas que não consegue ler, em vez de os ignorar), cruzamento e-Fatura contra documentos, rascunho do pedido, módulos de portal permitidos, servidor MCP sem ferramentas de aprovar, pagar ou enviar, nenhum email nem caminho pessoal no código.

## Estado

Início (10/12/2026). Ainda não foi testado num gabinete real, nem com um CSV verdadeiro do e-Fatura (as colunas são reconhecidas por palavras-chave). Próximos passos em [`docs/PLANO.md`](docs/PLANO.md).
