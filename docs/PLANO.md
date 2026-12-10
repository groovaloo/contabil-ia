# Plano (início: 10/12/2026)

Alvo: contabilistas certificados que trabalham sozinhos ou com poucos funcionários.
Ideia: tirar-lhes o trabalho repetitivo (lançar faturas, ir aos portais) sem tirar a decisão.

## Feito (10/12)
1. Repositório com faturas-ia, trataki-mcp e carreira-rag como submódulos.
2. Ficha de clientes, faturas por cliente (verificação do NIF do adquirente), resumo por mês e taxa de IVA.
3. Portais por cliente: só Finanças e Segurança Social.
4. Servidor MCP sem ferramentas de aprovar, pagar, apagar ou entregar. 18 testes.

## A ideia (10/12, do Nuno)
O projeto é um **estagiário de contabilidade feito com IA**: o contabilista é o patrono, a IA prepara.
Funções do estagiário, segundo a Ordem e um gabinete real, e o que já temos: [`ESTAGIARIO.md`](ESTAGIARIO.md).

## Pesquisa (10/12)
O Nuno não tem contacto com contabilistas: pesquisa na web em [`PESQUISA-MERCADO.md`](PESQUISA-MERCADO.md).
Resultado: ler faturas e conferir com o e-Fatura já existe (TOConline da Ordem, ARTSOFT, Cegid, Sage).
O espaço provável está nas **pendências por cliente** e nos **pedidos ao cliente**.

## Próximos passos (um de cada vez)
1. **Pendências por cliente**: uma lista do que falta a cada cliente no mês (fatura no e-Fatura sem documento entregue, mensagens novas da AT e da Segurança Social). Usa o que o trataki já lê.
2. **Pedido ao cliente**: rascunho claro (documento, período, data limite). Uma pessoa revê e envia; a IA nunca envia.
3. **Movimentos do banco sem fatura**: extrato (CSV) contra as faturas; o que não bate entra nas pendências.
4. **Ler o programa do gabinete por MCP, só leitura**: primeiro TOConline (API aberta; reaproveitar o MCP comunitário só com ferramentas de leitura), quando houver uma conta para testar. Depois Primavera. Ver `PESQUISA-MERCADO.md`.
5. **Documentos do cliente com citações** (carreira-rag).
6. **Calendário de obrigações** por cliente.
7. Validar com contabilistas reais assim que houver contacto (ex.: publicar no LinkedIn e pedir opinião).

## Por decidir
- Como o contabilista entra nos portais dos clientes (credenciais do cliente ou acesso próprio de contabilista). O login continua sempre a ser feito por uma pessoa.
- Licença e se o repositório fica público.
