# Cinco desafios reais com IA no VS Code

## A missão

Escolha **um** problema e entregue uma solução executada e verificada em **40–50 minutos**, usando o VS Code com a extensão Claude Code.

Não é uma competição de quem cria mais agentes ou escreve mais código. Você será avaliado pela resolução do problema, pelas decisões e pelas evidências.

Os arquivos já estão em `challenges`, na raiz deste projeto. Não é necessário copiar exemplos do enunciado nem gerar dados. Os cinco pacotes são independentes do laboratório de MCP e usam somente dados fictícios.

## Escolha seu desafio

| Desafio / pasta em `challenges` | Problema real | Material disponível |
|---|---|---|
| **1. O checkout cobra errado** — `01_checkout` | Corrigir frete, arredondamento e validações sem quebrar a API | Código Python com defeitos, testes antigos, seis incidentes, 36 pedidos e resultados de produção |
| **2. A demanda chegou confusa** — `02_requisitos` | Transformar fontes conflitantes em uma especificação implementável | Sete documentos com 67 referências, backlog de 16 itens e 18 solicitações |
| **3. O indicador não fecha** — `03_indicadores` | Reconstruir receita, ticket, metas e crescimento | 540 pedidos em 652 snapshots, 1.372 linhas de itens, 41 linhas de devolução e cadastros auxiliares |
| **4. O fechamento não bate** — `04_conciliacao` | Conciliar dois bancos sem esconder valores em aberto e pagamentos a maior | 150 títulos, 205 movimentos em dois leiautes e resumo anterior contestado |
| **5. A fila de atendimento explodiu** — `05_atendimento` | Priorizar e responder com base em política, histórico e evidência | 36 chamados distintos, oito atualizações, incidentes, base de conhecimento e oito chamados de reteste |

Cada pasta possui seu próprio `README.md`, arquivos de entrada, regras de negócio, critérios de aceite e uma extensão opcional.

## Como começar

1. Abra **somente a pasta do desafio escolhido** no VS Code. Isso reduz contexto desnecessário e evita ler respostas de outros materiais.
2. Leia o `README.md` e as fontes de verdade indicadas.
3. Decida qual abordagem utilizar e como vai verificar o resultado.
4. Execute o núcleo obrigatório; deixe a extensão para depois.
5. Salve as entregas em `entrega`, dentro da pasta escolhida.

O desafio 1 requer Python 3.9+. Nos demais, código é opcional: documentos e planilhas com etapas reproduzíveis também são aceitos. Se usar scripts, Python com biblioteca padrão é suficiente; não há dependência externa obrigatória. CSV pode ser aberto no Excel, importando IDs como texto e respeitando o separador do arquivo.

## Regras comuns

- Não criar, instalar nem conectar MCP. Não usar integrações externas.
- Não acessar sistemas reais, dados pessoais, credenciais ou recursos em nuvem.
- Não comprar serviços. Usar o Claude Code já disponível.
- Pode criar prompts, skills, agentes personalizados e ferramentas locais. **Não precisa criar todos.**
- Um script executado no terminal é uma ferramenta local válida; não precisa registrá-lo em MCP.
- Só chamar algo de agente ou skill se estiver configurado e tiver sido efetivamente usado. Um arquivo de instruções não executado é apenas uma proposta.
- Preservar entradas; não “corrigir” os arquivos originais para os resultados fecharem. No desafio 1, alterar o código e os testes faz parte da missão.
- Não basta responder no chat: salvar os artefatos e demonstrar pelo menos uma validação independente.
- A afirmação do modelo de que “está correto” não é evidência suficiente. Usar teste, cálculo manual, conferência ou rastreabilidade até a fonte.
- Não esconder exceções com zero, exclusão silenciosa ou escolha arbitrária da primeira linha.

## Escolha sua abordagem

| Opção | Quando pode fazer sentido | O que demonstrar |
|---|---|---|
| Prompt estruturado | Trabalho pontual, com contexto delimitado | Prompt salvo, regras explícitas e resultado conferido |
| Skill reutilizável | Procedimento repetido com novas entradas | Configuração e uso em uma segunda entrada |
| Agente especializado | Papel com responsabilidade e limites claros | Configuração, execução e benefício concreto |
| Script ou ferramenta local | Cálculo determinístico, volume e repetição | Comando executável, tratamento de erro e resultado reproduzível |

As opções podem ser combinadas. Mais componentes não significam uma solução melhor.

## RPI: pesquisar, planejar e implementar

Decida se vai separar as etapas ou usar um ciclo curto. Justifique em duas ou três frases.

- **Pesquisar:** inspecionar dados, código e regras fornecidas. Não exige internet.
- **Planejar:** definir entregas, hipóteses, ambiguidades, riscos e verificações.
- **Implementar:** executar a solução, verificar e corrigir.

Não gastar toda a sessão planejando. O resultado precisa existir e funcionar.

## Tempo sugerido

| Etapa | Tempo |
|---|---|
| Escolher o desafio e ler as entradas | 5 min |
| Pesquisar e planejar | 8 min |
| Implementar o núcleo | 20 min |
| Verificar e corrigir | 7 min |
| Preparar a demonstração | 5 min |

Total: **45 minutos**. Em 40 minutos, reduza a implementação para 15; em 50, use os cinco extras para conferir mais casos. Apresentações podem ocorrer depois desse tempo.

## Entrega comum

Além dos arquivos exigidos no seu desafio, inclua:

1. Prompt principal e configurações realmente utilizadas.
2. Instruções para reproduzir o resultado.
3. Evidências de validação e pelo menos uma limitação ou decisão relevante.
4. Registro de consumo e retrabalho, conforme a tabela abaixo.

## Apresentação final — até quatro minutos

| Tempo | O que mostrar |
|---|---|
| 30 s | Problema e resultado esperado |
| 45 s | Abordagem escolhida e uso ou não de RPI |
| 90 s | Solução funcionando e principal validação |
| 45 s | Erro, conflito ou tentativa que precisou ser corrigida |
| 30 s | Consumo observado e o que faria diferente |

## Registro de consumo e decisões

Preencha somente com informações efetivamente disponíveis na ferramenta. Não envie dados para outros serviços para medir consumo.

| Campo | Registro do aluno |
|---|---|
| Desafio e modelo utilizado | |
| Tempo aproximado de execução | |
| Abordagem e justificativa | |
| Artefatos criados e realmente usados | |
| Quantidade de interações enviadas por você | |
| Tokens de entrada, saída e cache, se disponíveis | |
| Custo exibido pela ferramenta, se disponível | |
| Fonte e escopo da medição: sessão, conta ou período | |
| Retrabalho e causa principal | |
| Como reduzir consumo sem perder qualidade | |

Se tokens ou custo não estiverem disponíveis, registre **“não disponível”**. Mensagens não equivalem a tokens. Não rateie a mensalidade como se fosse custo medido da execução. Estimativa posterior deve informar modelo, preços e data usados.

## Avaliação sugerida

| Critério | Pontos |
|---|---|
| Resolve o problema e atende às regras | 35 |
| Execução e validação com evidências | 25 |
| Escolha da abordagem e qualidade das instruções | 15 |
| Tratamento de ambiguidades, exceções e limites | 15 |
| Transparência sobre consumo, retrabalho e limitações | 10 |

Não premiar o menor número de tokens isoladamente. Comparar eficiência entre soluções corretas e de escopo equivalente, considerando o modelo utilizado.

## Orientação ao professor

As respostas não estão neste roteiro. O material reservado está em `challenges_professor`, separado dos cinco pacotes: guia de aplicação, gabarito calculado e verificadores.

Para aplicação sem consulta ao gabarito, distribua somente este roteiro e `challenges`. Peça aos alunos para abrir apenas a pasta escolhida. A separação de pastas não é controle de acesso se o repositório inteiro for compartilhado.
