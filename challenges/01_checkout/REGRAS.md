# Contrato aprovado — checkout v2

Fonte de verdade para este exercício. Os chamados descrevem sintomas, não alteram estas regras.

| ID | Regra |
|---|---|
| C01 | API: `calcular_total(itens, desconto_percentual)` retorna `float` monetário com valor de duas casas. A representação visual de zeros finais não faz parte do contrato. |
| C02 | `itens` é uma lista não vazia de dicionários com `quantidade` e `preco`. Campos adicionais são permitidos. Não modificar a lista nem seus dicionários. |
| C03 | Quantidade deve ser `int` estritamente positivo. `bool` não é quantidade válida. |
| C04 | Preço aceita `int`, `float` ou texto decimal com ponto. Deve ser finito, não negativo e ter no máximo duas casas decimais significativas após o ponto; zeros finais extras não invalidam o valor. `bool`, vírgula decimal, vazio, NaN e infinito são inválidos. |
| C05 | Desconto deve ser `int` de 0 a 100 inclusive; `bool`, texto e fração são inválidos. |
| C06 | Somar quantidade × preço de cada item. Aplicar o percentual uma única vez sobre o subtotal completo, não arredondar desconto por item. |
| C07 | Arredondar o valor dos produtos após desconto a duas casas, com meio centavo para cima (`ROUND_HALF_UP`). Tratar dinheiro em base decimal, não corrigir erro binário adicionando um epsilon. |
| C08 | Depois do arredondamento, frete grátis se os produtos somarem pelo menos R$ 250,00. Abaixo disso, frete R$ 20,00. |
| C09 | Desconto de 100% ou item de preço zero não isenta frete: pedido válido com produtos zerados ainda paga R$ 20,00. |
| C10 | Qualquer violação do contrato gera `ValueError` com identificação do campo. Não substituir erro por zero, não ignorar item e não capturar todas as exceções indiscriminadamente. |

Exemplo de entrada: `[{"sku": "CAF-01", "quantidade": 2, "preco": "89.90"}]`, desconto `10`.

Não implementar cupom por categoria, impostos, meios de pagamento, estoque ou descontos acumulativos. Não há limite máximo de valor além de valores monetários finitos representáveis pelo retorno; o lote usa valores pequenos.
