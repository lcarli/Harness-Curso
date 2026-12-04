# 2 — A demanda chegou confusa

**Papel:** analista de negócios. **Tempo:** 45–50 minutos.

A empresa quer tirar os reembolsos do e-mail. Já existem uma política assinada, mensagens posteriores, um protótipo e um backlog antigo. A equipe marcou o desenvolvimento para amanhã, mas ninguém consegue dizer o que foi realmente aprovado.

## Entradas

Leia `documentos\00_contexto.md` primeiro. A pasta contém política anterior e vigente, ata, conversas e rascunho de uma proposta internacional. Em `dados`, há backlog legado e solicitações de exemplo. Os identificadores de parágrafo são as referências para rastreabilidade.

## Núcleo obrigatório

- Um `entrega\especificacao.md` de no máximo 1.500 palavras, distinguindo regra vigente, pedido de mudança, proposta sua e decisão pendente.
- Pelo menos cinco histórias com critérios verificáveis e referências de fonte.
- `entrega\decisoes.csv`: pelo menos oito divergências/lacunas, fontes envolvidas, situação (resolvida por fonte vigente ou pendente), impacto e quem deve decidir.
- `entrega\auditoria_backlog.csv`: classificar cada item legado em manter, alterar, bloquear ou fora do MVP, com justificativa e referência.
- Analisar quatro solicitações de exemplo: o que já pode ser determinado e o que depende de decisão. Não precisa decidir todas.

## Aceite

- Não tratar o documento mais recente como automaticamente mais autoritativo.
- Não apresentar como pendência algo já resolvido de forma explícita pela política vigente.
- Não converter proposta internacional em regra nacional.
- Não inventar política para moeda estrangeira, feriados ou indisponibilidade do aprovador.
- Critérios de aceite condicionais deixam a condição visível; não escondem uma decisão pendente.
- Uma amostra de duas histórias e dois itens de backlog permite seguir a cadeia fonte → decisão → teste.

## Extensão opcional

Criar uma skill de refinamento que receba um novo pedido e produza impacto na especificação, sem reescrever regras aprovadas. Testar com: “o diretor quer delegar a aprovação durante as férias, mas ainda não definiu para quem”.

**Fora do escopo:** implementar o sistema, resolver conflitos por hierarquia presumida ou produzir telas.
