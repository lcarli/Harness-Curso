# 3 — O indicador não fecha

**Papel:** analista de BI. **Tempo:** 45–50 minutos.

A reunião comercial começa em uma hora. O painel antigo mostra crescimento, mas o financeiro questiona os números. Você recebeu exportações de pedidos, itens, devoluções e metas; não recebeu uma tabela pronta para somar.

## Entradas

`dados` contém centenas de pedidos e mais de mil itens em outubro e novembro de 2026. Leia `DICIONARIO.md` e `REGRAS.md` antes de fazer joins. `relatorio_legado.csv` é uma evidência contestada, não uma resposta esperada.

## Núcleo obrigatório

1. Criar uma rotina reproduzível ou planilha com etapas documentadas para selecionar versões, remover apenas duplicatas legítimas e identificar exceções.
2. Gerar `entrega\indicadores_mensais.csv` com receita de vendas, devoluções, receita líquida, pedidos concluídos, ticket médio e crescimento da receita líquida.
3. Gerar `entrega\novembro_por_canal.csv` com receita líquida, meta e atingimento.
4. Informar produtos líderes em novembro por unidades líquidas e por receita líquida, distinguindo as métricas.
5. Produzir `entrega\qualidade.csv` com registros excluídos e motivo rastreável.
6. Explicar, em até uma página, por que o relatório legado diverge e fazer duas conferências independentes.

## Aceite

- Nenhum join multiplica valores de pedido ou meta pelo número de itens.
- Versão antiga, cancelamento e reimportação não viram nova venda.
- Devolução entra no mês de efetivação, mesmo que a venda seja de outubro.
- Data de extração não substitui data de negócio.
- Meta é mensal por canal, não por pedido.
- O denominador do ticket segue a definição; receita líquida não é usada no lugar de receita de vendas.
- Dados desconhecidos geram exceção, não somem silenciosamente.

## Extensão opcional

Explique o efeito de atribuir devoluções ao mês de venda em vez do mês de efetivação e proponha dois controles automáticos para impedir regressão.

**Fora do escopo:** Power BI instalado, dashboard, DAX, banco, APIs ou apresentação visual.
