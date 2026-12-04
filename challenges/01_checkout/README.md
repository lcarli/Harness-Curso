# 1 — O checkout cobra errado

**Papel:** pessoa desenvolvedora de um e-commerce. **Tempo:** 45 minutos.

Na segunda-feira, o atendimento abriu seis incidentes: há clientes com frete gratuito indevido, diferenças de centavos e pedidos absurdos aceitos pelo checkout. Sua missão é corrigir o componente existente sem construir uma loja nova.

## O que você recebeu

| Arquivo | Conteúdo |
|---|---|
| `checkout.py` | Implementação em produção, com defeitos |
| `test_checkout.py` | Testes antigos, que passam mas são insuficientes |
| `REGRAS.md` | Contrato aprovado, fonte de verdade |
| `dados\incidentes.md` | Seis chamados com pedidos reproduzíveis |
| `dados\pedidos.json` | Lote de pedidos válidos e inválidos |
| `dados\execucoes_producao.csv` | Resultado observado na implementação antiga, não um gabarito |

## Núcleo obrigatório

1. Execute os testes antigos e reproduza pelo menos dois incidentes antes da alteração.
2. Corrija `calcular_total` mantendo nome, assinatura e retorno público.
3. Acrescente testes para frete pós-desconto, limite exato, arredondamento e rejeição de entradas inválidas.
4. Processe o lote e gere `entrega\auditoria.csv`, com `pedido_id`, resultado corrigido ou erro explícito, resultado anterior e indicação de divergência. Um pedido inválido não pode interromper os demais nem ser tratado como total zero.
5. Registre a causa raiz e o comando de execução em `entrega\relato.md`.

**Comando inicial**, no terminal desta pasta:

```powershell
python -m unittest -v
```

Os testes existentes são um retrato da cobertura antiga, não a especificação completa.

## Aceite

- Todos os pedidos do lote são auditados exatamente uma vez.
- Erros de validação são `ValueError` com mensagem útil.
- A implementação não altera os itens recebidos nem usa estado acumulado entre chamadas.
- Os testes antigos continuam passando; os novos falhariam com o código original.
- A demonstração explica a ordem de desconto, arredondamento e frete.

## Extensão opcional

Crie uma ferramenta de auditoria reutilizável que aceite outro JSON pelo terminal e tenha código de saída distinto para lote inválido e falha de leitura. Não transforme isso em aplicação web.
