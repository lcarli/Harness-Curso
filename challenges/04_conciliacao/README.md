# 4 — O fechamento não bate

**Papel:** analista financeiro. **Tempo:** 45–50 minutos.

Há títulos de novembro, recebimentos em dois bancos e uma planilha do fechamento anterior. O saldo líquido parece pequeno, mas pode esconder cobrança em aberto e pagamento a maior. Seu trabalho é produzir uma conciliação auditável, não “ajustar” o total.

## Entradas

| Arquivo | Origem |
|---|---|
| `dados\titulos.csv` | Contas a receber do ERP |
| `dados\banco_aurora.csv` | Banco A: CSV brasileiro com ponto e vírgula |
| `dados\banco_horizonte.csv` | Banco B: CSV com vírgula e decimal com ponto |
| `dados\fechamento_anterior.csv` | Resumo contestado pelo financeiro |
| `LEIAUTE_E_REGRAS.md` | Mapeamento de campos e regras de conciliação |

## Núcleo obrigatório

1. Consolidar os bancos e conciliar por título até **30/11/2026, inclusive**.
2. Gerar `entrega\conciliacao.csv`: título, devido, recebido líquido, saldo, situação e pendência de revisão.
3. Gerar `entrega\excecoes.csv`: arquivo, linha física incluindo cabeçalho, transação, motivo e ação necessária.
4. Gerar resumo separando: devido, conciliado líquido, em aberto, pago a maior, recebimentos não associados e movimentos após o corte.
5. Documentar como tratou parcelas, duplicatas, conflitos e estornos.
6. Conferir manualmente três títulos de perfis diferentes e demonstrar que executar duas vezes não acumula pagamentos.

## Aceite

- Todos os títulos ativos aparecem, inclusive sem pagamento.
- Identificadores preservam zeros à esquerda.
- Mesmo código de transação em bancos diferentes não é duplicata.
- Conflito não é resolvido escolhendo a primeira ou a última linha.
- Estorno não vira novo recebimento e não pode ser aplicado duas vezes.
- Valor inválido não vira zero; recebimento em título cancelado não quita outro título.
- O saldo líquido não substitui a exposição bruta de valores em aberto e pagos a maior.
- Arquivos originais ficam intactos.

## Extensão opcional

Criar uma skill de fechamento que receba uma nova data de corte e compare os saldos, explicando movimentos que passaram a entrar. Não integrar banco nem enviar cobranças.
