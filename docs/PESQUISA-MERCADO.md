# Pesquisa: o que custa aos contabilistas e o que já existe (10/12/2026)

O Nuno não tem como falar com contabilistas. Pesquisa feita na web em vez disso.
**Limite:** não encontrei fóruns de contabilistas portugueses indexados (nada no Reddit; os grupos de
Facebook não aparecem na pesquisa). As fontes são a Ordem, relatórios de estágio e blogues de fabricantes
de software, que têm interesse em vender. Falta validar com contabilistas reais.

## O que lhes custa tempo
1. **Documentos que o cliente não manda a tempo.** Um extrato em falta trava a reconciliação; os pedidos
   ao cliente são genéricos (sem dizer que documento, de que período, até quando); as pendências ficam
   espalhadas por vários ficheiros. (Sage, blogue, 2026; Jasmin, blogue)
2. **Saltar entre portais** (AT, Segurança Social, e-Fatura) para descarregar documentos e conferir
   dados ponto a ponto. (Cegid, blogue)
3. **Abrir e verificar fatura a fatura**, porque o lançamento automático erra nas exceções.
   (Kangoroo Files, PME Magazine, 2026)
4. **Saldos por esclarecer**: diferenças com clientes e fornecedores, reconciliações bancárias por acabar.
   (Sage, blogue, 2026)
5. Pressão de prazos: a Ordem divulga vários inquéritos académicos sobre burnout e workaholism
   nos contabilistas (2026). Sem resultados publicados.

## O que já existe (concorrência forte)
| Produto | O que já faz |
|---|---|
| **TOConline** (software da própria Ordem) | OCR e classificação de compras, importação do e-Fatura, lançamentos sugeridos para o contabilista confirmar |
| **ARTSOFT CC** (desde 23 €/mês) | Importação de documentos dos clientes, conciliação com o e-Fatura, reconciliação bancária |
| **Cegid** (Business for Accountants, Primavera) | Recolha automática do e-Fatura, descarga de documentos dos portais, envio de declarações, painel da carteira |
| **Sage for Accountants** | IA no lançamento contabilístico |
| **InvoiceXpress** | Servidor MCP para faturação com o Claude |

**Conclusão:** ler faturas e conferir com o e-Fatura **já está feito** pelos programas que os gabinetes
usam, e a Ordem tem o seu próprio. Competir aí não faz sentido.

## Onde pode haver espaço (hipótese, por validar)
O que o software trata mal é o **trabalho à volta**, que é trabalho de estagiário:
1. **Pendências por cliente num só sítio:** o que falta a cada cliente este mês (fatura no e-Fatura sem
   documento entregue, movimento no banco sem fatura, mensagens novas da AT ou da Segurança Social).
2. **Pedido claro ao cliente:** rascunho com o documento, o período e a data limite. A pessoa revê e envia.
3. **Funciona ao lado de qualquer programa** (TOConline, Sage, Cegid...), em local, sem substituir nada.

Mesmo que não se venda, é um projeto de portfólio forte para a procura de emprego (implementação de IA
com regras de segurança num processo real).

## Fontes
- Ordem: https://www.occ.pt/tocoline_landing_page/toconline-lp.html ; https://occ.pt/sites/default/files/public/2024-01/PLIMA.pdf
- Sage: https://www.sage.com/pt-pt/blog/organizacao-clientes-escritorio-contabilidade/
- Cegid: https://www.cegid.com/ib/pt/blog/obrigacoes-fiscais-como-simplificar-gestao/
- Kangoroo: https://pmemagazine.sapo.pt/a-decisao-profissional-continua-a-pertencer-ao-contabilista-kangoroo-files/
- ARTSOFT: https://www.artsoft.pt/software-contabilidade/
- Jasmin: https://www.jasminsoftware.pt/blog/gestao-de-tempo-contabilistas/
- InvoiceXpress: https://pplware.sapo.pt/?p=1126668
- Inquéritos na Ordem: https://www.occ.pt/index.php/pt-pt/noticias/inquerito-sobre-o-workaholism-e-burnout-dos-trabalhadores

## Ligar por MCP aos programas que os gabinetes já usam (10/12/2026)
| Programa | Ligação possível | Notas |
|---|---|---|
| **TOConline** | API aberta (OpenAPI, OAuth): https://api-docs.toconline.pt | Cobre **faturação**: clientes, fornecedores, documentos de venda e compra, pagamentos. **Não aparece contabilidade** (lançamentos, plano de contas) nem e-Fatura. Já existe um MCP comunitário, alpha, MIT: https://github.com/themiguelamador/toconline-mcp |
| **Primavera (Cegid) v10** | Web API REST, inclui o módulo de Contabilidade | Instalada no servidor do cliente e **licenciada à parte**. Cloud (Jasmin/ROSE): REST com OAuth 2.0 |
| **Sage 50c** | API "Windows Desktop" (add-on em C# / interop) | Mais difícil; não é um serviço web |
| **ARTSOFT** | Não encontrei API pública | |

**O MCP do TOConline que já existe pode escrever**: apagar, finalizar e anular documentos e comunicar à AT,
com um simples `confirm=true` que a própria IA pode passar. Se for usado, só com as ferramentas de leitura.

**Vantagem:** ler o que o gabinete já tem no programa torna as pendências mais certeiras
(ex.: compra no e-Fatura que ainda não está no programa) e o contabilista não muda de software.
**Limites:** uma ligação diferente por programa; precisa de credenciais de cada empresa e de uma conta
para testar; escrever no programa do gabinete fica proibido (regra do projeto).
