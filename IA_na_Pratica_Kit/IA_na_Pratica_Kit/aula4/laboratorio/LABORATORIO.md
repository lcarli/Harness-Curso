# Laboratório 04: conectar a Aurora a um PDF

## Cenário

Você trabalha no Café Aurora, um negócio fictício. O manual existe em PDF, mas a
assistente ainda não consegue consultá-lo. Você vai testar essa limitação, criar
um serviço MCP para ler o documento e depois acrescentar uma recuperação RAG.

**Duração estimada:** 60–90 minutos. **Resultados:** observar uma consulta real,
conferir a página da evidência e explicar por que enviar menos texto pode ajudar.

> MCP é um protocolo de integração. RAG é recuperação seguida de geração.
> Nas duas últimas etapas deste laboratório, o acesso ocorre por MCP.

## Antes de começar

- Tenha VS Code e a extensão **Claude Code**, já autenticada e funcionando.
- Tenha Python 3.10+; recomendamos **3.12 x64 no Windows**, inclusive em equipamento ARM.
- Baixe o ZIP fornecido pelo professor e **extraia todo o conteúdo** em uma pasta local.
- Use **Arquivo > Abrir Pasta** e abra a pasta que contém este Markdown,
  `requirements.txt` e `.claude`. Não abra apenas o PDF nem a pasta `solucoes`.
- Não é necessário criar conta Azure, obter chave de API ou contratar um banco.

No terminal PowerShell do VS Code, dentro da pasta extraída:

```powershell
.\preparar.ps1
```

O iniciador prefere Python 3.12 instalado. Se scripts PowerShell estiverem bloqueados,
execute `py -3.12 .\preparar.py` com seu Python 3.12 x64 ou `python .\preparar.py`
com o interpretador correto. Não altere políticas da sua organização. No macOS/Linux,
use `python3 preparar.py`; nos comandos seguintes, substitua o executável
`.\.venv\Scripts\python.exe` por `.venv/bin/python` e adapte os comandos de cópia.
O script cria somente a `.venv` desta pasta e instala as dependências do laboratório.
Ele **não conecta o MCP**, para preservar o primeiro teste.

**Verifique:** o terminal termina com `Ambiente pronto`.

## Exercício 1 — Testar a Aurora sem acesso à fonte (10 min)

### Tarefa 1. Inspecionar o agente

Abra `.claude\agents\aurora.md`. Observe `tools: Glob`: a Aurora pode localizar nomes
de arquivos, mas não recebeu `Read`, terminal nem as ferramentas MCP do manual.
Não omita a configuração de tools: omitir pode fazer o agente herdar ferramentas.

### Tarefa 2. Fazer a pergunta de controle

Abra uma **conversa nova** no Claude Code e envie:

```text
Use o subagente aurora para responder à pergunta abaixo. Delegue SOMENTE a pergunta,
sem consultar arquivos e sem repassar conteúdo, regras ou respostas ao subagente.
Não leia o PDF por conta própria. Mostre a resposta devolvida pela Aurora.

Qual a antecedência e o sinal para encomendas acima de 50 unidades?
```

Não anexe o PDF, não selecione o texto do manual no editor e não cole o gabarito.
Confira no histórico se houve realmente delegação ao subagente Aurora. Se o Claude
principal responder sozinho, peça que execute a delegação; isso não conclui o teste.

**Resultado esperado:** Aurora informa que não consegue verificar as regras sem
acesso ao manual. Se inventar valores, registre a falha; não considere isso sucesso.

**Checkpoint 1:** anote a pergunta, a resposta e as ferramentas que o subagente usou.
Por que a existência do PDF na pasta não foi suficiente?

## Exercício 2 — Criar um serviço MCP de leitura integral (20–25 min)

### Tarefa 1. Preparar os arquivos de trabalho

No PowerShell:

```powershell
Copy-Item .\modelos\biblioteca_inicial.py .\trabalho\biblioteca.py
Copy-Item .\modelos\servidor_inicial.py .\trabalho\servidor_mcp.py
```

Os arquivos têm lacunas explícitas. Você usará o Claude Code para implementar a
infraestrutura; não precisa escrever um agente Python nem usar uma API de modelo.

### Tarefa 2. Construir a ferramenta com ajuda do Claude Code

Na conversa de implementação, peça:

```text
Implemente somente a etapa MCP do laboratório nos arquivos da pasta trabalho.
Use pypdf e o SDK oficial mcp.server.fastmcp, já instalados na .venv local.
Não crie agente Python, não chame API de modelo e não altere os PDFs nem solucoes.

Em biblioteca.py, implemente extrair_paginas(documento='base') e
documento_completo(documento='base'). Os PDFs ficam em dados, na raiz do laboratório,
um nível acima de trabalho. Aceite só base (manual_aurora.pdf) e extenso
(manual_aurora_extenso.pdf). Preserve o número físico de cada página.

documento_completo retorna um dict com arquivo, sha256 do PDF, estrategia,
paginas_total, paginas_enviadas (números), caracteres, truncado=False e
paginas=[{pagina: número, texto: texto extraído}].
Se o texto total exceder 45000 caracteres, retorne erro explícito, sem truncar.
PDF sem texto deve dar orientação de OCR, não resposta inventada.

Em servidor_mcp.py, registre @servidor.tool() com a função
ler_manual_completo(documento: str = 'base') -> dict.
Inicie com servidor.run(transport='stdio') apenas no bloco __main__.
Não use print no stdout do servidor. Não implemente a busca RAG ainda.
Execute verificar.py --etapa mcp usando o Python da .venv.
```

Confira as alterações propostas antes de aceitá-las. Para executar a verificação:

```powershell
.\.venv\Scripts\python.exe .\verificar.py --etapa mcp
```

**Verifique:** `status: OK`, ferramenta `ler_manual_completo` e 24 páginas retornadas.
O verificador é um cliente MCP real: negocia o protocolo, lista ferramentas e faz
a chamada. Não é uma simulação nem uma chamada direta à função Python.

> **Atalho se faltar tempo:** execute
> `.\.venv\Scripts\python.exe .\usar_solucao.py --etapa mcp`.
> Ele coloca o código pronto em trabalho, atualiza o agente e conecta o MCP.
> Arquivos diferentes são preservados em backups `.bak`. Continue na Tarefa 4.

### Tarefa 3. Conectar o MCP e permitir a ferramenta no agente

```powershell
.\.venv\Scripts\python.exe .\conectar_mcp.py
Copy-Item .\modelos\aurora-mcp.md .\.claude\agents\aurora.md
```

O script gera `.mcp.json` com os caminhos desta máquina. Não copie a configuração
gerada de um colega: os caminhos serão diferentes. Outras entradas MCP existentes
são preservadas; a entrada `manual_aurora` é atualizada.

Reabra o Claude Code e aprove o servidor de projeto quando solicitado. Se não
aparecer, execute **Developer: Reload Window** pela paleta de comandos do VS Code.
Não é necessário instalar uma CLI `claude` separada para editar `.mcp.json`.
Políticas da organização podem restringir servidores locais; nesse caso use a
demonstração do professor, sem tentar contornar a restrição.

Confira que o agente agora permite apenas
`mcp__manual_aurora__ler_manual_completo`.

### Tarefa 4. Repetir a pergunta e observar o retorno

Em uma **conversa nova**, repita exatamente o prompt do Exercício 1.

**Resultado esperado:** o subagente usa a ferramenta MCP, recebe o manual completo
e responde citando `manual_aurora.pdf`, página 17. Abra essa página para conferir.
Não aceite apenas uma resposta numericamente plausível sem consulta observável.

**Checkpoint 2:** identifique a chamada no histórico, a quantidade de texto
retornada e as páginas recebidas. A ferramenta devolveu só a informação necessária?

## Exercício 3 — Acrescentar RAG ao mesmo MCP (25–30 min)

### Tarefa 1. Implementar a recuperação

Peça ao Claude Code:

```text
Evolua apenas a implementação na pasta trabalho. Mantenha a ferramenta MCP de
leitura integral e acrescente RAG real, sem API externa ou embeddings.

Em biblioteca.py, implemente dividir_trechos, indexar e buscar usando SQLite FTS5
e ranking BM25. Preserve arquivo, página e identificador de cada trecho.
Use tamanho padrão 1200 caracteres, sobreposição 180 e nunca una páginas distintas.
Persista o índice em trabalho/indices, com SHA-256 do PDF e parâmetros de divisão.
Detecte índice ausente ou PDF alterado: peça reindexação, sem usar dados antigos.
Faça busca lexical insensível a acentos, remova palavras comuns e aceite k de 1 a 5.
Não interpole a pergunta em SQL; use parâmetros e uma expressão FTS segura.

buscar(pergunta, documento='base', k=3) deve retornar arquivo, sha256, estrategia,
paginas_total, trechos_total, paginas_enviadas, caracteres e
trechos=[{id, pagina, texto, score}]. Devolva somente os trechos selecionados.
Busca sem evidência não deve virar uma cópia do documento inteiro.

No servidor, exponha buscar_no_manual(pergunta: str, documento: str='base',
k: int=3) -> dict, além de ler_manual_completo.
Não altere solucoes nem crie um agente Python. Execute a indexação e o verificador.
```

### Tarefa 2. Indexar os dois PDFs

```powershell
.\.venv\Scripts\python.exe .\indexar.py --documento todos
.\.venv\Scripts\python.exe .\verificar.py --etapa rag
```

**Verifique:** índice criado para 24 e para 120 páginas; o teste MCP encontra a
evidência da página 17. O número de trechos pode variar conforme sua implementação.

> **Atalho se faltar tempo:** execute
> `.\.venv\Scripts\python.exe .\usar_solucao.py --etapa rag`.
> O comando aplica a implementação completa, o agente e os índices prontos.
> Se o PDF mudou, reconstrói o índice em vez de usar uma cópia desatualizada.

### Tarefa 3. Aplicar agente e skill

```powershell
Copy-Item .\modelos\aurora-rag.md .\.claude\agents\aurora.md
```

Leia `.claude\skills\consultar-manual\SKILL.md`. O agente pré-carrega a skill e
permite **somente** a ferramenta `mcp__manual_aurora__buscar_no_manual`.
Ele não pode voltar à leitura integral, ler arquivos diretamente ou usar terminal.
A skill não concede ferramentas e não substitui a indexação.

Recarregue o VS Code se necessário e abra outra conversa nova. Repita o prompt
de controle do Exercício 1, sem anexar fontes nem repassar o gabarito ao subagente.

**Resultado esperado:** a Aurora usa a busca, recebe poucos trechos e fundamenta a
resposta com página e identificador. Confira se a citação realmente sustenta a resposta.

### Tarefa 4. Testar ausência e escala

Em conversas independentes, peça a delegação destas perguntas:

```text
Quem desenhou o logotipo?
```

```text
Use o documento extenso. Qual a antecedência e o sinal para encomendas acima de 50 unidades?
```

A primeira não tem resposta documentada: a busca pode vir vazia ou trazer trechos
irrelevantes, mas o agente não deve inventar um nome. A segunda deve pesquisar o
PDF de 120 páginas e citar uma evidência pertinente, sem enviar as 120 páginas.

Para observar o limite da leitura integral, use o agente MCP da etapa anterior e
peça o documento extenso. A solução retorna um erro explícito de tamanho; **não
compare esse erro como se fosse uma resposta completa mais barata**.

### Tarefa 5. Alterar a fonte e reindexar

Faça uma cópia do PDF base em outra pasta antes de substituí-lo por uma nova versão
de texto selecionável, mantendo o nome `dados\manual_aurora.pdf`. Não edite PDFs
binários como texto. Você pode usar um PDF próprio para este teste.

Antes de reindexar, a solução deve detectar a mudança e pedir atualização. Depois:

```powershell
.\.venv\Scripts\python.exe .\indexar.py --documento base
```

Repita uma pergunta respondível pelo novo documento e confira a nova evidência.
O verificador com página 17 foi feito para o PDF original, não para um PDF arbitrário.
Restaure o arquivo original e reindexe ao terminar a atividade.

**Checkpoint 3:** explique o que mudou entre leitura integral e RAG. O protocolo
MCP foi abandonado? Como uma skill orienta o uso das ferramentas sem criá-las?

## Registrar o resultado

Preencha com suas observações, não com números inventados:

| Etapa | Houve consulta? | O que voltou? | Evidência/página | Resposta foi sustentada? |
|---|---|---|---|---|
| Sem fonte | | | | |
| MCP integral | | | | |
| MCP com RAG | | | | |

O histórico do Claude Code inclui instruções, conversas e outros consumos. A
comparação controlada de tokens será mostrada no painel do professor usando o
mesmo PDF, pergunta, modelo e catálogo de ferramentas em execuções independentes.
Caracteres retornados não são uma contagem exata de tokens.

## Solução de problemas

| Sintoma | O que conferir |
|---|---|
| Python não encontrado | Instale/selecione Python 3.12 x64 ou use seu Python 3.10+ disponível |
| Dependência tenta compilar no Windows ARM | Use um interpretador x64; preparar.py pede wheels e não instala compilador |
| MCP não aparece | Pasta raiz correta, `.mcp.json`, aprovação, arquivos em trabalho e recarga da janela |
| `Failed to connect` | Rode verificar.py com o mesmo Python da `.venv`; não use print no stdout do servidor |
| Aurora não encontra a ferramenta | Confira nome `manual_aurora`, frontmatter tools e uma conversa nova após a mudança |
| Não houve delegação | Peça explicitamente o subagente; resposta do chat principal não prova o teste |
| Índice ausente/antigo | Execute indexar.py com o documento correto |
| FTS5 não disponível | Use a distribuição oficial Python 3.12 com SQLite FTS5 |
| PDF sem texto | Use os PDFs fornecidos; OCR está fora do escopo desta atividade |

## Encerrar

Feche as conversas. O Claude Code gerencia o processo stdio; não há serviço Azure
ou porta pública para apagar. Se iniciou servidor manualmente, use Ctrl+C naquele
terminal. Mantenha seus arquivos de trabalho como entrega. Para desconectar apenas
este MCP, remova a entrada `manual_aurora` de `.mcp.json` e recarregue o Claude Code.

## Referências

- [MCP no Claude Code](https://code.claude.com/docs/en/mcp)
- [Subagentes no Claude Code](https://code.claude.com/docs/en/sub-agents)
- [Claude Code no VS Code](https://code.claude.com/docs/en/vs-code)
- [Laboratórios MicrosoftLearning — referência de organização](https://microsoftlearning.github.io/mslearn-ai-multi-agents/Instructions/Labs/06-northwind-health-mcp-tools.html)
