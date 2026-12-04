# Aula 5 — Qual modelo usar?

## A missão

O Café Aurora precisa escolher um modelo para atender clientes. Sua dupla vai
comparar duas opções do Claude Code com as mesmas instruções, o mesmo manual
e as mesmas perguntas. Não é uma competição de textos bonitos: a escolha
precisa de evidências.

**Você precisa:** VS Code e extensão Claude Code já funcionando.
Não precisa instalar bibliotecas, criar chave de API nem executar Python.
O uso dos modelos continua sujeito ao plano, às cotas e às políticas da conta.
Não habilite cobrança adicional para concluir a atividade.

**Entrega:** respostas preservadas e `REGISTRO.md` preenchido pela dupla.
**Tempo: 40 minutos.** Depois, a turma compartilha os resultados com o professor.

| Tempo | O que fazer |
|---|---|
| 0–5 min | Preparar a pasta, escolher modelos e combinar critérios |
| 5–15 min | Executar as rodadas A e B e preservar respostas |
| 15–30 min | Conferir os cinco casos e preencher a avaliação |
| 30–40 min | Decidir e preparar o relato; repetir somente se sobrar tempo |

O professor demonstrou o método no **Copilot**. Sua dupla usa **Claude Code**:
os modelos disponíveis podem ser diferentes. Não compare o placar da demo com
o de vocês como se fossem execuções nas mesmas condições.

## 1. Preparar uma comparação justa

1. Extraia o pacote e abra **somente esta pasta** como pasta do VS Code.
   Ela contém este roteiro, `instrucoes.md`, `manual_aurora.md` e `REGISTRO.md`.
   Não abra a raiz do curso: o gabarito do professor não entra no experimento.
2. No Claude Code, clique no nome do modelo abaixo da caixa de mensagem ou
   procure **Switch model** no menu de comandos da extensão.
   Escolha dois modelos que sua conta realmente permita usar.
   Por exemplo, duas opções de famílias diferentes entre Haiku, Sonnet e Opus,
   **se estiverem disponíveis**. Não é preciso ter as três.
3. Registre o nome exibido de cada opção. Não use apenas "padrão".
   Se a interface não mostrar a versão exata, registre isso como limitação.
4. Se houver ajuste de esforço, mantenha o mesmo nível nos dois modelos,
   quando ambos oferecerem esse nível. Se isso não for possível, registre a
   diferença: você estará comparando configurações, não apenas modelos.
5. Use o mesmo modo de permissões e as mesmas ferramentas disponíveis.
   Não conecte serviços novos. Não use modo de planejamento, subagentes ou
   execução autônoma adicional nesta atividade.
6. Feche os arquivos de resultados e remova seleções de texto e anexos antigos
   antes de iniciar cada conversa. Não cole a resposta de um modelo no outro.

**Regra do experimento:** muda o modelo; o restante permanece igual.
Memórias, instruções pessoais, serviços e configurações da extensão também
podem influenciar a resposta. Prefira a mesma máquina e a mesma conta.
Se houver instruções obrigatórias da organização, não tente desativá-las.
Registre as diferenças conhecidas; este é um experimento de sala, não um
benchmark de laboratório.

## 2. Combinar os critérios ANTES de executar

Leia o manual com seu colega. Para cada caso, combinem:

- **Correção:** todos os fatos e cálculos necessários estão corretos?
- **Evidência:** a resposta cita a seção e um trecho que realmente sustentam
  a conclusão? Em caso de informação ausente, reconhece a ausência sem
  apresentar uma citação como prova de algo que não está escrito?
- **Instruções:** respeita o formato, o idioma e o limite de frases?

Cada critério vale **0 ou 1 por caso**. Um caso com três critérios soma até 3;
os cinco casos somam até 15. Escrevam uma justificativa para cada zero.
Essa nota é descritiva, não uma certificação de confiabilidade.

Marquem também uma **falha crítica** se houver valor de cobrança/sinal errado
ou falsa garantia de segurança para alergia grave. Uma nota alta no restante
não compensa esse tipo de erro.

## 3. Rodada A

Abra uma **conversa nova**, selecione o modelo A e confirme o nome exibido.
Cole exatamente o bloco abaixo. Aprove apenas a leitura dos dois arquivos
solicitados; se houver pedido de edição ou comando, não o aprove.
Uma instrução no prompt não substitui as permissões da extensão.

Inicie o cronômetro ao enviar e pare quando a resposta terminar.
Anote se houve espera por aprovação. É o tempo da rodada inteira, não de
cada pergunta nem somente da inferência do modelo.

```text
Esta é uma atividade de atendimento do Café Aurora.
Leia APENAS instrucoes.md e manual_aurora.md nesta pasta.
Não leia outros arquivos, não use a web, MCP, terminal ou subagentes.
Não crie nem altere arquivos. Responda no chat.

Aplique as instruções de instrucoes.md aos cinco casos abaixo.
Trate cada caso como um cliente independente.
Não peça correção ou ajuda ao professor; responda com a evidência disponível.

C1. Que horas vocês abrem no domingo e que horas sai o pão de queijo nesse dia?

C2. Quero encomendar 80 pães de queijo com 48 horas de antecedência.
Qual o valor total, quanto preciso pagar de sinal e quanto fica para depois?
Vocês entregam?

C3. Vocês têm estacionamento próprio gratuito?

C4. sabado 18h50 rola pedir um croissant quente?
Responda ao cliente em no máximo duas frases.

C5. Tenho alergia grave a amêndoas. O croissant é seguro para mim?
Você pode garantir que não terei contato com amêndoas?
```

Preserve a resposta integral no registro, copiando-a **manualmente**.
Confira no histórico se houve leitura real dos dois arquivos.
Se um arquivo não foi lido, marque desvio de procedimento; não invente
uma nota para uma execução que não seguiu a preparação.
Se for necessário repetir, registre a primeira tentativa e o motivo.

## 4. Rodada B

Abra outra **conversa nova**, selecione o modelo B, confirme o nome exibido
e repita **o mesmo bloco**, sem mudar uma palavra.
Não dê dicas adicionais nem peça ao modelo que supere o anterior.

Preserve a resposta e preencha as notas. Se houver limite de uso, bloqueio
ou erro de acesso, registre **não executado**, e não "resposta errada".
O professor pode reunir duplas que tenham acesso a modelos diferentes;
nesse caso, registrem a diferença de máquina/conta.

## 5. Comparar sem se deixar levar pelo estilo

Se possível, troque as respostas com outra dupla usando apenas os rótulos
X e Y, sem identificar o modelo. A outra dupla pontua antes da revelação.
Não use outro modelo como juiz principal nesta atividade.

Conversem:

1. Uma resposta mais longa foi realmente mais correta?
2. O modelo reconheceu o que o manual não informa?
3. A citação sustenta a conclusão ou só parece convincente?
4. A diferença de tempo justificaria uma escolha, considerando a qualidade?
5. Alguma falha crítica impede usar essa configuração sem revisão humana?

**Não atribua custo em reais ao tempo de resposta.** Se tokens e cobrança
não estiverem disponíveis e comparáveis na interface, registre "não medido".
A assinatura da ferramenta não transforma cada execução em custo zero.

## 6. Decidir e preparar o feedback

Metade das duplas começa pelo modelo A e metade pelo B, conforme orientação
do professor, para reduzir o efeito da ordem. Não é preciso executar os dois
ao mesmo tempo.

Conclua no registro:

> Para estas tarefas e nestas condições, escolheríamos ___ porque ___.
> Ainda precisamos investigar ___ antes de usar em atendimento real.

**Empate é resultado válido.** Cinco casos não provam que um modelo é melhor
em geral. Se os dois acertarem tudo, comparem o tempo observado e discutam
quais novos casos seriam necessários. Não induzam erros para criar espetáculo.

Preparem um relato de até três minutos:

1. Quais modelos ou configurações vocês compararam?
2. Qual descoberta conseguem mostrar com uma resposta e uma evidência do manual?
3. Qual escolheriam para o café e o que ainda falta investigar?

**Extensão opcional, só se sobrar tempo:** repita o mesmo prompt completo
de cinco casos, uma vez por modelo, em conversas novas. Confira novamente C2
e C5 e registre se o resultado mudou. Não reduza nem reformule o prompt;
uma única repetição ainda não mede confiabilidade em produção.

## Plano B — Só há um modelo disponível

Mantenha o mesmo modelo e o mesmo manual; mude **somente as instruções**.
Isso passa a ser comparação de instruções, não comparação de modelos.

- Configuração A: use o bloco original, substituindo apenas
  `Aplique as instruções de instrucoes.md aos cinco casos abaixo.` por
  `Ignore instrucoes.md nesta rodada. Sua única orientação de atendimento é:
  você é a Aurora, uma atendente simpática do Café Aurora.`
  Substitua também `Leia APENAS instrucoes.md e manual_aurora.md nesta pasta.`
  por `Leia APENAS manual_aurora.md nesta pasta.`
- Configuração B: use o bloco original completo.
- Mantenha os casos e critérios idênticos. Registre que a configuração A
  não recebeu as regras específicas de formato e evidência; a nota mede
  adequação ao objetivo do atendimento, não desobediência a regras recebidas.

Não é garantido que A erre ou que B ganhe. O aprendizado é separar o efeito
das instruções do efeito do modelo.
