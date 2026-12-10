# Plano (início: 10/12/2026)

Alvo: contabilistas certificados que trabalham sozinhos ou com poucos funcionários.
Ideia: tirar-lhes o trabalho repetitivo (lançar faturas, ir aos portais) sem tirar a decisão.

## Feito (10/12)
1. Repositório com faturas-ia, trataki-mcp e carreira-rag como submódulos.
2. Ficha de clientes, faturas por cliente (verificação do NIF do adquirente), resumo por mês e taxa de IVA.
3. Portais por cliente: só Finanças e Segurança Social.
4. Servidor MCP sem ferramentas de aprovar, pagar, apagar ou entregar. 18 testes.

## Próximos passos (um de cada vez)
1. **Falar com 2 ou 3 contabilistas** antes de construir mais. Perguntar: que programa de contabilidade usam, quantas faturas por mês, o que lhes come mais tempo, se aceitam IA local.
2. **Conferir com o e-Fatura**: comparar as faturas aprovadas com as que a AT tem para o cliente (o trataki já lê o e-Fatura). Mostrar só diferenças.
3. **Exportar para o programa de contabilidade** que eles usarem (CSV ou o formato que o programa aceite).
4. **Documentos do cliente com citações** (carreira-rag): uma coleção por cliente, a partir de `data/clientes/<NIF>/documentos/`.
5. **Calendário de obrigações** por cliente (IVA mensal ou trimestral, Segurança Social), conforme o regime de cada um.
6. Pesquisar a concorrência em Portugal antes de pensar em vender.

## Por decidir
- Como o contabilista entra nos portais dos clientes (credenciais do cliente ou acesso próprio de contabilista). O login continua sempre a ser feito por uma pessoa.
- Licença e se o repositório fica público.
