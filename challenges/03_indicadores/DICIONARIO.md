# Dicionário das exportações

CSV UTF-8, separador `,`, decimal `.`, datas ISO. IDs são texto. Valores monetários em BRL. Cabeçalho é a linha 1.

| Arquivo | Grão e campos |
|---|---|
| `pedidos.csv` | Snapshot de pedido: `pedido_id`, `versao`, `data_pedido`, `status`, `canal_id`, `extraido_em`. A mesma identidade tem versões diferentes. |
| `itens.csv` | Item de pedido: `item_id`, `pedido_id`, `produto_id`, `quantidade`, `preco_unitario`, `desconto_item`. Desconto é valor total da linha, não percentual nem valor unitário. |
| `produtos.csv` | Cadastro atual: `produto_id`, `nome`, `categoria`, `preco_atual`. O preço atual não reescreve venda histórica. |
| `canais.csv` | Cadastro: `canal_id`, `nome`. |
| `devolucoes.csv` | Evento: `devolucao_id`, `item_id`, `data_efetivacao`, `status`, `quantidade`, `valor_reembolsado`. Valor total efetivamente devolvido, não preço unitário. |
| `metas.csv` | Uma meta por `mes` e `canal_id`, campo `meta_receita_liquida`. |
| `relatorio_legado.csv` | Resumo antigo: `mes`, `faturamento_reportado`, `pedidos_reportados`. Sem garantia de correção. |

Não há custo, imposto nem frete. As únicas reduções são desconto do item e devolução aprovada. Não há necessidade de inferir margem.
