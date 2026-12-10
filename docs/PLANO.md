# Plano (início: 10/12/2026)

Alvo: contabilistas certificados que trabalham sozinhos ou com poucos funcionários.
Ideia: tirar-lhes o trabalho repetitivo (lançar faturas, ir aos portais) sem tirar a decisão.

## Feito (10/12)
1. Repositório com faturas-ia, trataki-mcp e carreira-rag como submódulos.
2. Ficha de clientes, faturas por cliente (verificação do NIF do adquirente), resumo por mês e taxa de IVA.
3. Portais por cliente: só Finanças e Segurança Social.
4. Servidor MCP sem ferramentas de aprovar, pagar, apagar ou entregar. 18 testes.
6. (10/12, casa) **Primeiro CSV verdadeiro do e-Fatura** (do Nuno, fica em `data/`, fora do Git). O leitor recusou-o com razão: o e-Fatura junta "NIF - Nome" numa só coluna e "número / ATCUD" noutra. Leitor corrigido (lê também Tipo e Situação), 32/32 faturas lidas, teste novo com o formato real e dados fictícios. 31 testes.
   - Atenção: a **nota de crédito vem com total positivo**; quem somar tem de a subtrair pelo Tipo.
7. (10/12, casa) **Faturas "Pendente" do e-Fatura**: o que são, prazo e setores em [`E-FATURA-PENDENTES.md`](E-FATURA-PENDENTES.md). `contabil/setores.py` propõe o setor de cada pendente com certeza e motivo (supermercado → provável; farmácia, desconhecido ou cliente com atividade → perguntar); ferramenta MCP `setores_efatura`; nada é submetido no portal. Nas 17 pendentes do Nuno: 17 prováveis (Despesas Gerais Familiares), prazo 28/02/2027. 39 testes.
8. (10/12, casa) **Primeiro trabalho real de estagiário, com o OK do Nuno:** 69 pendentes do e-Fatura dele classificadas em Despesas Gerais Familiares (Pingo Doce, Continente, Worten, um emitente desconhecido que ele mandou pôr em gerais). Depois, a loja de saúde: IVA 0,17 € em 2,98 € = 6 % (medicamento) → Saúde, com o OK do Nuno (dedução de saúde +0,45 €). Fica só 1 pendente de propósito: uma nota de crédito que o próprio vai tratar. Uma compra de farmácia a 23 % sem receita fica fora da saúde (lei). Como funciona o ecrã: `E-FATURA-PENDENTES.md`.
9. (10/12, noite) **Versão 1 para publicar:** `python -m contabil demo` (café e particular fictícios, pasta temporária, sem LLM); README em inglês com os números verdadeiros (CSV real: 32/32 lidas, 17 pendentes, 17 propostas confirmadas; ano todo: 70 classificadas com OK); licença MIT. 42 testes.
5. (10/12, tarde) **Pendências por cliente** e **rascunho do pedido ao cliente** (passos 1 e 2 abaixo). 30 testes.

## A ideia (10/12, do Nuno)
O projeto é um **estagiário de contabilidade feito com IA**: o contabilista é o patrono, a IA prepara.
Funções do estagiário, segundo a Ordem e um gabinete real, e o que já temos: [`ESTAGIARIO.md`](ESTAGIARIO.md).

## Pesquisa (10/12)
O Nuno não tem contacto com contabilistas: pesquisa na web em [`PESQUISA-MERCADO.md`](PESQUISA-MERCADO.md).
Resultado: ler faturas e conferir com o e-Fatura já existe (TOConline da Ordem, ARTSOFT, Cegid, Sage).
O espaço provável está nas **pendências por cliente** e nos **pedidos ao cliente**.

## Próximos passos (um de cada vez)
1. ~~Pendências por cliente~~ (feito: e-Fatura em CSV contra documentos entregues). Testado com um CSV verdadeiro (10/12). Falta: acrescentar as mensagens novas da AT e da Segurança Social (o trataki já as lê, precisa de login real).
2. ~~Pedido ao cliente~~ (feito: rascunho; uma pessoa revê e envia).
3. **Movimentos do banco sem fatura**: extrato (CSV) contra as faturas; o que não bate entra nas pendências.
4. **Ler o programa do gabinete por MCP, só leitura**: primeiro TOConline (API aberta; reaproveitar o MCP comunitário só com ferramentas de leitura), quando houver uma conta para testar. Depois Primavera. Ver `PESQUISA-MERCADO.md`.
5. **Documentos do cliente com citações** (carreira-rag).
6. **Calendário de obrigações** por cliente.
7. Validar com contabilistas reais assim que houver contacto (ex.: publicar no LinkedIn e pedir opinião).

## Por decidir
- Como o contabilista entra nos portais dos clientes (credenciais do cliente ou acesso próprio de contabilista). O login continua sempre a ser feito por uma pessoa.
- Licença e se o repositório fica público.
