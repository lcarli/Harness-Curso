# Chamados da segunda-feira

Não pressupor que o resultado esperado pelo cliente é correto: conferir `..\REGRAS.md`.

| Chamado | Pedido | Relato |
|---|---|---|
| INC-01 | P001 | “Produto de 250 com cupom de 10% ganhou frete grátis. A regra dizia outra coisa.” |
| INC-02 | P004 | “Um item de 10,15 com desconto de 10% fechou um centavo diferente do financeiro.” |
| INC-03 | P012 | “O checkout aceitou quantidade negativa e reduziu o total.” |
| INC-04 | P014 | “O sistema aceitou desconto de 110%.” |
| INC-05 | P017 | “Uma integração mandou `true` em quantidade; o pedido foi aceito.” |
| INC-06 | P006 | “Com desconto de 100%, o cliente diz que o frete também deveria zerar.” |

A correção não deve seguir automaticamente o que o cliente pede. Explique qual incidente corresponde a comportamento correto segundo o contrato.
