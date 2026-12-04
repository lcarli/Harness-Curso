# Regras aprovadas do fechamento

| ID | Regra |
|---|---|
| B01 | Para cada pedido, usar a maior `versao` numérica. Se houver snapshots idênticos nessa versão, contar uma vez; se divergirem nos campos de negócio, colocar o pedido inteiro e seus dependentes em quarentena. `extraido_em` não é campo de negócio. |
| B02 | Só venderam pedidos cujo snapshot selecionado tem `status=concluido`. `cancelado` e `pendente` não são venda. |
| B03 | Um `item_id` repetido com conteúdo idêntico conta uma vez. Não deduplicar por produto nem por pedido. Item sem pedido ou produto conhecido é exceção, não venda. |
| B04 | Receita de vendas = soma de `quantidade × preco_unitario − desconto_item` dos itens elegíveis, pelo mês de `data_pedido`. Usar preço histórico, não o cadastro atual. |
| B05 | Só devolução `aprovada`, ligada a item elegível, reduz receita e unidades. Devolução pendente fica separada como não efetivada. Evento sem item elegível é exceção. |
| B06 | Deduplicar `devolucao_id` idêntico. O total de quantidades aprovadas por item não pode exceder a quantidade vendida. Se exceder, colocar todas as devoluções aprovadas daquele item em quarentena; manter a venda original. |
| B07 | Devolução é contabilizada no mês de `data_efetivacao`, no canal e produto da venda original. Não recalcular seu valor a partir do preço: usar `valor_reembolsado`. |
| B08 | Receita líquida = receita de vendas − reembolsos aprovados elegíveis. Unidades líquidas = unidades vendidas − unidades devolvidas elegíveis no mês. |
| B09 | Pedidos = contagem distinta dos pedidos concluídos elegíveis com pelo menos um item elegível. Ticket médio = receita de vendas / pedidos, antes de devoluções. |
| B10 | Crescimento = (receita líquida de novembro / receita líquida de outubro − 1) × 100. Base zero: resultado não calculável, nunca crescimento zero por conveniência. |
| B11 | Atingimento = receita líquida do canal / meta do canal × 100. Meta zero: não calculável. Não replicar a meta ao juntar itens. |
| B12 | Classificar por valor não arredondado de percentuais; exibir BRL e percentuais com duas casas (`ROUND_HALF_UP`). Se houver empate entre líderes, informar todos. |

As exportações contêm reimportações, snapshots e registros órfãos. Rejeições devem aparecer em qualidade com arquivo, identidade e motivo. Não é necessário listar cancelamentos e pendências legítimos como erros, mas seus volumes devem ser informados.

Para duplicatas de item/devolução, não há conteúdos conflitantes nesses arquivos; o conflito de mesma versão existe nos snapshots de pedidos. Valores e quantidades dos registros não órfãos são válidos, exceto a devolução excessiva que deve ser detectada. Assim, não é necessário criar um framework genérico de saneamento.
