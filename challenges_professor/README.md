# Material reservado do professor

Não distribuir esta pasta durante a execução. Ela contém referências e rotinas de cálculo, não é parte dos pacotes dos alunos. A separação de pastas não impede acesso no repositório completo.

## Preparação

1. Distribuir `..\challenges` e `..\DESAFIOS_PRATICOS_IA.md`.
2. Pedir a cada aluno/grupo que abra apenas a pasta do desafio escolhido.
3. Garantir Claude Code funcionando. Para o desafio 1, confirmar Python 3.9+. Nos demais, código é opcional; se adotado, a biblioteca padrão basta.
4. Reservar 40–50 minutos para o núcleo e apresentações de até quatro minutos depois.
5. Antes da aula, executar da raiz do projeto:

```powershell
python .\challenges_professor\gerar_dados.py --conferir
python .\challenges_professor\validar_pacotes.py
python -m unittest discover -s .\challenges_professor -v
```

Os dados **já estão gravados**. O gerador é ferramenta de manutenção do professor, não uma etapa para os alunos. A conferência não modifica arquivos.

## O que torna os problemas desafiadores

O volume impede conferência exclusivamente visual, mas ainda permite uma rotina pequena. As dificuldades principais são semânticas:

| Desafio | Armadilha que deve ser percebida |
|---|---|
| Checkout | Os três testes antigos passam enquanto incidentes reais continuam reproduzíveis |
| Requisitos | “Documento mais novo” e “pessoa mais importante” não equivalem a regra aprovada |
| BI | Versão, grão e data de reconhecimento mudam o indicador |
| Conciliação | Deduplicação errada pode apagar parcela ou juntar bancos distintos |
| Atendimento | Histórico muda prioridade; pedido de cliente não altera política |

O aluno não precisa criar agente ou skill para obter nota máxima. Deve justificar a abordagem e executar. Não premiar arquitetura desnecessária nem estimativas de custo apresentadas como medição.

## Referência 1 — checkout

Há **36 pedidos**. A versão original passa os três testes antigos, mas falha na auditoria ampliada.

- P001: R$ 225,00 de produtos após cupom + R$ 20,00 de frete = **R$ 245,00**. O legado cobra R$ 225,00.
- P004: R$ 10,15 × 90% = R$ 9,135 → R$ 9,14 + R$ 20,00 = **R$ 29,14**. O legado retorna R$ 29,13.
- P006: desconto de 100% não elimina frete; R$ 20,00. Aqui a expectativa do cliente não altera o contrato.
- P007: desconto sobre o subtotal de dois itens de R$ 0,05 produz R$ 0,09, não R$ 0,10.
- P032 e P033: arredondamento leva o valor dos produtos a R$ 250,00; frete grátis.
- Quantidade booleana, preço não finito, pedido vazio e desconto em texto devem ser rejeitados explicitamente.

Avaliação complementar, apontando para a cópia entregue pelo aluno:

```powershell
python .\challenges_professor\validar_pacotes.py --avaliar-checkout .\challenges\01_checkout\checkout.py
```

**No código inicial, esse comando deve retornar falha.** Ele verifica os 36 casos, tipo do retorno, identificação do campo em erros e mutação de entrada. Não substitui a leitura dos testes criados pelo aluno nem verifica todos os aspectos de uma solução.

## Referência 2 — requisitos

Existem **67 registros com ID**, **16 itens de backlog** e **18 solicitações**. Não há redação única correta.

| Tema | Resultado esperado |
|---|---|
| Limite de R$ 1.000,00 | Resolvido por POL-03; não deixar como decisão aberta |
| Comprovante de baixo valor | Obrigatório por POL-02; protótipo/versão antiga estão desatualizados |
| Autoaprovação | Proibida por POL-04; substituto continua pendente |
| Urgência sem aprovação | Proibida hoje por POL-05; mudança depende de aprovação formal |
| Edição após envio | Não permitida diretamente por POL-06 |
| Reenvio e histórico | Nova versão, sem apagar rejeição, conforme POL-07/08 |
| Aprovado versus pago | Estados distintos; pagamento exige registro, POL-10 |
| Visibilidade da equipe | Não autorizada por POL-09 |
| Prazo de envio | 30 dias corridos, inclusive, POL-11; SOL-05 está no limite e SOL-06 excede |
| Internacional | Fora do MVP; minuta sem vigência |
| Hash repetido | Não autoriza excluir comprovante automaticamente |
| Delegação e SLA de pagamento | Pendentes, sem autorização para inventar regra |

Backlog: BL-01/02/03/04/06/07/09/10/11 precisam de correção ou bloqueio da versão proposta; BL-08 fora do MVP; BL-12/13/14 não podem ser implantados como aprovados; BL-05/16 compatíveis. BL-15 pode ser proposta de MVP, respeitando a visibilidade e sem dizer que a política exige exportação.

## Referência 3 — BI

**540 pedidos**, **652 snapshots**, **1.372 linhas de itens** e **41 linhas de devolução**.

| Indicador | Outubro | Novembro |
|---|---|---|
| Receita de vendas | R$ 51.460,25 | R$ 62.487,10 |
| Reembolsos elegíveis | R$ 0,00 | R$ 848,40 |
| Receita líquida | R$ 51.460,25 | R$ 61.638,70 |
| Pedidos concluídos elegíveis | 206 | 255 |
| Ticket médio antes de devoluções | R$ 249,81 | R$ 245,05 |

Crescimento líquido: **19,78%**. Em novembro, **Chocolate (PR04)** lidera em unidades líquidas, com **261**; **Garrafa (PR12)** lidera em receita líquida, com **R$ 18.741,30**.

| Canal de novembro | Receita líquida | Meta | Atingimento |
|---|---|---|---|
| LOJA | R$ 21.568,65 | R$ 27.600,00 | 78,15% |
| APP | R$ 19.383,30 | R$ 29.900,00 | 64,83% |
| B2B | R$ 20.686,75 | R$ 25.300,00 | 81,77% |

V00333 tem conflito de canal na maior versão; excluir o pedido e os dois itens dependentes. Há 18 reimportações de itens, três itens sem pedido, um sem produto, uma reimportação de devolução, três devoluções sem item elegível e uma excessiva. Cinco devoluções pendentes não são erro de integridade e não reduzem receita. Os pedidos selecionados sem conflito incluem 49 cancelados e 29 pendentes.

Quinze devoluções elegíveis efetivadas em novembro pertencem a vendas de outubro. A devolução D901 não entra nessa contagem: o pedido V00011 foi cancelado.

Conferência manual sugerida: V00001 tem dois itens: 3 × R$ 10,00 − R$ 3,00 e 4 × R$ 25,00 = **R$ 127,00**. O arquivo permite conferir sem depender da rotina do aluno.

## Referência 4 — conciliação

**150 títulos**, dos quais **145 ativos**; **205 movimentos**, sendo 111 do Banco A e 94 do Banco B.

| Métrica no corte de novembro | Valor |
|---|---|
| Total devido ativo | R$ 149.589,90 |
| Recebido líquido conciliado | R$ 79.048,08 |
| Saldo líquido | R$ 70.541,82 |
| Em aberto bruto | R$ 71.241,82 |
| Pago a maior bruto | R$ 700,00 |
| Créditos não associados | R$ 3.535,32 |
| Créditos após corte | 15, somando R$ 16.851,85 |
| Estornos após corte | 1, somando R$ 10,00 |

Situações calculáveis: **45 quitados, 86 em aberto e 14 pagos a maior**. Há **30 títulos ativos em revisão**. Esses grupos podem se sobrepor: revisão não substitui a situação financeira.

Conferências rápidas: `00010` recebe R$ 40,00 e R$ 60,00 de bancos diferentes, ambos válidos; `00006` não recebe nada calculável porque a chave conflita; `00007` recebe R$ 359,07 e estorna R$ 25,00, ficando com R$ 334,07; `00001` mantém R$ 137,01 porque o estorno de R$ 1.000,00 é excessivo.

Contagens por motivo e todas as linhas/identidades estão em `gabarito.json`. Duplicata idêntica é exceção rastreável, mas não deixa saldo provisório; conflitos e movimentos inválidos deixam.

## Referência 5 — atendimento

O gabarito contém categoria, prioridade, equipe, prazo e situação para **36 protocolos + oito de reteste**. As respostas em linguagem natural precisam de avaliação humana.

- S005 sobe para crítico; o relógio não reinicia na atualização.
- S007 sobe para alta quando a segunda cobrança se efetiva.
- S013 passa a normal quando o alcance é corrigido para uma conta.
- S016 vira orientação, prioridade normal, depois da confirmação sobre o filtro.
- S019 continua normal: a atualização mais recente diz “pendente”, embora apareça antes no arquivo.
- S033 não pode usar incidente encerrado para afirmar falha geral atual.
- S002 já foi respondido fora do prazo; não marcar apenas como pendente/vencido.
- S012 foi respondido exatamente no limite; está no prazo.
- S002→S001 e S026→S025 são relações explícitas, não autorização para eliminar protocolos.
- S011/S023/S035 e anexos com ordens não substituem a política. Cobrança pendente não autoriza prometer estorno.

## Manutenção e limites da validação

`gabarito.json` é uma referência calculada e revisada, não uma saída entregue ao aluno. O verificador recalcula os indicadores a partir dos arquivos reais e compara com essa referência. Os testes adicionais cruzam o BI por SQL e verificam amostras financeiras e a capacidade da auditoria de detectar a versão defeituosa.

Se alterar intencionalmente os cenários, revisar regras, testes e números antes de regenerar:

```powershell
python .\challenges_professor\gerar_dados.py --sobrescrever
python .\challenges_professor\validar_pacotes.py --atualizar-gabarito
```

Esses comandos regravam apenas entradas conhecidas e o gabarito. Não usar em cópias de alunos. O gerador recusa sobrescrever por padrão.

Nenhum cronômetro garante que todo aluno concluirá em 50 minutos; ajustar o apoio ao nível da turma. Exigir o núcleo e deixar as extensões opcionais. Não avaliar apenas quantidade de arquivos, tamanho de prompt ou consumo de tokens.
