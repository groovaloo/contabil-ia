# Faturas pendentes no e-Fatura: o que são e o que o estagiário faz

Escrito a 10/12/2026 para o modelo e para quem retomar. Confirmar sempre as datas no Portal das Finanças antes de cada campanha de IRS.

## O que é uma fatura "Pendente"
No e-Fatura (Faturação › Adquirente), cada fatura tem uma **Situação**. "Pendente" quer dizer que a AT **não sabe em que setor de dedução a pôr** e precisa que o adquirente (o cliente) diga. Acontece em dois casos (fonte oficial: página e-Fatura do Portal das Finanças):
1. **O emitente tem várias atividades** (vários CAE em setores diferentes). Ex.: um supermercado que também tem restaurante; uma loja que vende livros e eletrónica.
2. **O adquirente tem atividade por conta própria** (trabalhador independente). Aí **todas** as faturas ficam pendentes, porque tem de dizer se a despesa é da atividade profissional.

"Registado" quer dizer que já está classificada (pela AT ou pelo cliente). As outras situações (anulado, duplicado, etc.) não pedem nada.

## O que se escolhe em cada pendente
- **Setor**: só os que o e-Fatura oferece para aquele emitente. Lista oficial dos setores:
  Despesas Gerais Familiares (Outros); Saúde; Educação; Habitação (Imóveis); Lares; Reparação de Automóveis; Reparação de Motociclos; Restauração e Alojamento; Cabeleireiros e Institutos de beleza; Atividades Veterinárias; Transportes públicos coletivos (passes); Ginásios; Jornais e Revistas; Trabalho Doméstico; Livros (estabelecimentos especializados); Espetáculos (teatro, música, dança...); Museus e monumentos; Bibliotecas e arquivos.
- **"Despesa no âmbito da atividade profissional?"**: Sim totalmente / Sim parcialmente / Não. Só faz sentido a quem tem atividade aberta.
- **Saúde e IVA (CIRS art. 78.º-C, lido a 10/12/2026):** conta como saúde o que é isento de IVA ou à taxa reduzida (6 %), de emitentes de saúde (CAE 86, farmácias 47730, produtos médicos 47740, ótica 47782). O que é à **taxa normal (23 %)** só conta **com receita médica**, e a pessoa tem de a associar no e-Fatura ("Associar Receita"). Sem receita, a parte a 23 % não entra na saúde. Dedução: 15 %, limite global de 1 000 €.
  Fonte: https://info.portaldasfinancas.gov.pt/pt/informacao_fiscal/codigos_tributarios/cirs_rep/Pages/irs78c.aspx

## Prazo e o que acontece se ninguém fizer nada
- Prazo oficial: **até ao fim de fevereiro do ano seguinte** (faturas de 2026: até 28/02/2027). Em alguns anos a AT prolongou; confirmar.
- Se não forem classificadas, segundo vários guias (CGD, e-konomista, Doutor Finanças; a página oficial não o diz), acabam em **Despesas Gerais Familiares**, que tem teto (250 € por sujeito passivo). Perde-se a dedução que seria noutro setor (ex.: saúde, restauração).
- Depois: a partir de 15 de março vê-se o que a AT considerou; até 31 de março pode reclamar-se.

## Como o estagiário (contabil-ia) trata disto
1. O cliente (ou o contabilista) faz login e exporta o CSV em Faturação › Adquirente › "Obter dados para Excel". O ficheiro fica em `data/`, nunca no Git.
2. `contabil/setores.py` lê as **pendentes** e **propõe** um setor para cada uma, com o motivo e a certeza:
   - **provável**: regra conhecida (ex.: supermercado → Despesas Gerais Familiares);
   - **perguntar**: não há regra segura (ex.: farmácia, porque pode ser saúde ou não; emitente desconhecido; cliente com atividade aberta).
3. Uma **pessoa** confere a proposta e classifica no e-Fatura. O contabil-ia **não submete nada** no portal (regra do projeto: portais só leitura).
4. O que ficar em "perguntar" passa a pergunta ao cliente (rascunho, como em `pendencias.py`).

## Códigos de setor que a página do e-Fatura usa (visto a 10/12/2026)
A tabela da página tem, por fatura, `actividadeEmitente` (vazio nas pendentes) e `estadoBeneficioDesc` (Pendente/Registado). Códigos vistos com emitentes reais:
- **C05** = Saúde (farmácias); **C06** = Educação (escola de condução); **C99** = Outros / Despesas Gerais Familiares (eletrónica, telecomunicações, Via Verde, bancos).
O CSV exportado traz o mesmo em palavras na coluna "Setor" (vazia nas pendentes).
O período por omissão da pesquisa são só os últimos meses: para o ano todo, mudar "Data Início" para 1 de janeiro antes de exportar.

## O ecrã "Resolver Pendências" (visto a 10/12/2026)
- Endereço: `faturas.portaldasfinancas.gov.pt/efatura/adquirente/resolver-pendencias` (painel do adquirente › "Complementar Informação Faturas").
- Mostra todas as pendentes de todos os anos abertos, com caixa por fatura e "Selecionar Tudo"; o filtro "Qualquer palavra" (em "Critérios de Filtragem") filtra pelo nome do emitente.
- Setores em botões (SAUDE, EDUCACAO, ..., OUTRO = Despesas Gerais Familiares). "Resolver N Pendências" grava; aparece "Foram resolvidas N faturas".
- **Cuidado:** a fatura aberta no painel da direita também entra na seleção quando se escolhe o setor. Para classificar em lote sem apanhar outra: filtrar por um emitente, "Selecionar Tudo", conferir "Selecionadas: N" antes de carregar em Resolver.
- O painel inicial mostra as deduções provisórias por setor. Despesas Gerais Familiares têm teto de 250 €: se já estiver no teto, classificar mais faturas lá não muda o IRS (mas tira-as da lista de pendentes).

## Cuidados conhecidos
- Um supermercado pode ter restaurante na loja: uma refeição lá é **Restauração e Alojamento** (dedução de parte do IVA), não despesa geral. Por isso supermercado é "provável", não "certo".
- O CSV não traz os CAE do emitente nem as opções que o e-Fatura oferece; a proposta tem de ser uma das que o ecrã "Resolver pendências" mostrar.
- Nota de crédito vem com total positivo no CSV.
- Uma nota de crédito pode anular uma fatura de **outro ano**. A lista não diz qual: procurar o mesmo NIF de emitente nos anos anteriores (a pesquisa é por ano) e, para ter a certeza, pedir o PDF, que indica a fatura de origem. Notas de crédito de um fornecedor com quem o cliente tem um litígio: não classificar sem falar com o cliente.
- Lojas de saúde de cadeias de supermercado (ex.: Pharmacontinente) são outra empresa e outro NIF: tratar como farmácia (perguntar), não como supermercado.

Fontes:
- https://info.portaldasfinancas.gov.pt/pt/apoio_ao_contribuinte/Cidadaos/Rendimentos/Declaracao/e_Fatura (causas, setores, prazo)
- https://www.cgd.pt/Site/Saldo-Positivo/leis-e-impostos/Pages/fatura-validar-verificar-corrigir-faturas.aspx
- https://www.e-konomista.pt/faturas-pendentes/
- https://www.doutorfinancas.pt/impostos/irs/qual-a-importancia-do-cae-na-validacao-de-faturas-para-o-irs/
