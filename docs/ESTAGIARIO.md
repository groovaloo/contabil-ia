# A ideia: um estagiário de contabilidade feito com IA

O contabilista certificado é o **patrono**; a IA é o **estagiário**. Faz o trabalho preparatório,
o contabilista revê e decide. É o mesmo modelo do estágio da Ordem dos Contabilistas Certificados (OCC).

## O que diz a Ordem (Regulamento n.º 363/2024)
Fonte: https://occ.pt/en/node/1353227 (lido a 10/12/2026)

- O estágio cobre, no mínimo (art. 10.º): a) organização da contabilidade, da receção dos documentos
  à classificação, registo e arquivo; b) controlo interno; c) apuramento de contribuições e impostos e
  preenchimento das declarações; d) atos declarativos para a Segurança Social e salários; e) fecho de
  contas, demonstrações financeiras e dossiê fiscal; f) informação para gestão; g) acompanhar questões
  com os serviços (AT, Segurança Social); h) pareceres; i) representação dos contribuintes; j) ética.
- O estagiário **não pode assumir funções reservadas** aos contabilistas certificados efetivos (art. 11.º, d)
  e identifica-se como estagiário em qualquer ato profissional (art. 11.º, c).
- O patrono orienta, dirige e avalia o estágio (art. 16.º).

## O que um estagiário faz num gabinete (exemplo real)
Fonte: relatório de estágio de mestrado, Universidade da Madeira, setembro de 2025
(https://digituma.uma.pt/bitstreams/e3eb987c-1f46-4df5-b530-caab31420b2b/download)

- Arquivar documentos por diário (caixa, bancos, compras, vendas, diversos).
- Lançar faturas de compra a partir do e-Fatura, conferindo valor, fornecedor e NIF.
- Reconciliações bancárias (extrato contra a conta de bancos), com os pendentes numa folha.
- Conferência de contas de fornecedores com os extratos deles.
- Verificações cruzadas das contas.
- Software: Sage, e-Fatura, GestObrig, Excel. Outros anúncios pedem TOConline, CEGID ou Primavera.

## Tarefa a tarefa: o que já temos e o que falta

| Tarefa do estagiário | Estado no contabil-ia |
|---|---|
| Receber e ler documentos de compra | **Feito** (faturas-ia: lê, confere NIF, IVA e somas) |
| Confirmar que a fatura é do cliente | **Feito** (NIF do adquirente) |
| Conferir com o e-Fatura | **Falta ligar** (o trataki já lê o e-Fatura) |
| Arquivar por diário (compras, vendas, bancos, caixa) | Falta |
| Reconciliação bancária | Falta |
| Conferência de contas de fornecedores | Falta |
| Apurar IVA (preparar, nunca entregar) | **Início** (resumo por taxa de IVA) |
| Ler mensagens e alertas da AT e da Segurança Social | **Falta ligar** (o trataki já tem estas ferramentas) |
| Salários e declarações à Segurança Social | Fora do âmbito por agora |
| Fecho de contas e dossiê fiscal | Fora do âmbito por agora |
| Passar os lançamentos ao programa do gabinete | Falta (saber qual programa usam) |

## Regras que vêm do estágio (iguais às do projeto)
- O estagiário prepara; **o contabilista decide e assina**. A IA nunca entrega, paga ou aprova.
- Tudo o que a IA faz fica identificado como trabalho dela (registo de auditoria do faturas-ia).
