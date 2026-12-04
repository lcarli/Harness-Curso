# Leiaute e regras aprovadas

Todos os arquivos são UTF-8. O separador faz parte do contrato; não substituir vírgulas globalmente.

## Campos

| Origem | Separador / formato | Mapeamento para o modelo comum |
|---|---|---|
| ERP | `;`, BRL `1.250,00`, data `DD/MM/AAAA` | `titulo`, `cliente`, `vencimento`, `valor_devido`, `situacao` |
| Banco A (`aurora`) | `;`, BRL `1.250,00`, data `DD/MM/AAAA` | `transacao`, `titulo`, `data`, `tipo`, `valor`, `referencia` |
| Banco B (`horizonte`) | `,`, BRL `1250.00`, data `AAAA-MM-DD` | `transaction_id`→transação, `invoice_id`→título, `posted_at`→data, `kind`→tipo, `amount`→valor, `original_id`→referência |

Banco A: tipos `CREDITO` e `ESTORNO`. Banco B: `payment` e `reversal`, respectivamente. `valor`/`amount` deve ser estritamente positivo e ter centavos válidos; o tipo determina o sinal. Remover apenas espaços externos dos identificadores, preservando zeros.

## Ordem de processamento

| ID | Regra |
|---|---|
| F01 | A chave de movimento é `(banco, transação)`. Validar identidade antes de somar. Comparar conteúdo já normalizado no leiaute comum. |
| F02 | Duplicatas idênticas contam uma vez; registrar as ocorrências extras como exceção, com linha de origem. |
| F03 | Se a mesma chave tem conteúdos diferentes, colocar **todas** as ocorrências em quarentena. Não usar nenhuma delas, nem como referência de estorno. |
| F04 | Registro com data inválida ou valor inválido vai para exceções, sem valor imputado. O título conhecido fica marcado para revisão. |
| F05 | Após as validações, separar movimentos posteriores ao corte. Não afetam o saldo de novembro nem são “erro”; mostrar contagem e valor nominal separadamente, por tipo. |
| F06 | Considerar apenas títulos com `situacao=ativo`. Movimento de título inexistente ou cancelado é não associado, não receita conciliada. Informar título e valor. |
| F07 | Crédito elegível é positivo. Parcelas com chaves distintas somam normalmente. |
| F08 | Estorno é negativo, exige referência a crédito válido do mesmo banco, mesmo título, no corte e com data não posterior ao estorno. Pode ser parcial. |
| F09 | Soma de estornos elegíveis de um crédito não pode superar o valor do crédito. Se superar, colocar todos esses estornos em quarentena, sem retirar o crédito. Estorno sem referência elegível é exceção, não recebimento não associado. |
| F10 | Saldo = devido − créditos elegíveis + estornos elegíveis. Saldo zero: quitado; positivo: em aberto; negativo: pago a maior. Arredondamento monetário decimal em centavos. |
| F11 | Títulos ativos com movimentos em quarentena ficam com `revisao=sim`, ainda que o saldo calculável seja zero. Saldo é provisório enquanto houver pendência; não ocultar o problema. |

O lote inclui colisão de códigos entre bancos, parcelas, pagamentos em dezembro e estornos parciais. O vencimento serve para contexto; não exclui título ativo do fechamento. Não há câmbio, taxas, juros ou correspondência por nome/valor aproximado.

O resumo anterior usou uma regra simplificada e pode estar errado. Não utilizá-lo como meta de ajuste. Não é obrigatório oferecer `.xlsx`; CSV e procedimento reproduzível são suficientes.
