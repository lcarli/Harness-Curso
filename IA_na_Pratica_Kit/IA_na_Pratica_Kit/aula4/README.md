# Aula 4 — Raio-X da Aurora

Painel local para **demonstração do professor**: a mesma pergunta sem consulta,
com leitura de uma página Web, com estoque via MCP e com RAG sobre o manual.
Para assistir à demonstração, os alunos não precisam instalar nada. Para fazer o
novo laboratório, usam Claude Code e um MCP local, sem obter uma chave de API.

O painel não substitui os agentes Markdown da aula 3. Python é apenas a
infraestrutura desta demonstração visual.

## Novo laboratório: PDF → MCP → RAG

Distribua [aurora-lab-aula4.zip](downloads/aurora-lab-aula4.zip).
O aluno extrai, abre a pasta no VS Code e segue [LABORATORIO.md](laboratorio/LABORATORIO.md).
O pacote inclui um PDF de 24 páginas, outro de 120, agentes Markdown, skill,
esqueletos de implementação, soluções completas e índices locais prontos.

O percurso é **sem fonte → leitura integral por MCP → RAG pelo mesmo MCP**.
Os atalhos `usar_solucao.py --etapa mcp` e `--etapa rag` recuperam quem não terminar.
Python implementa as ferramentas; o agente continua sendo um arquivo Markdown.

Para deixar sua demonstração preparada, na raiz do kit:

```powershell
.\aula4\iniciar-demo.ps1
```

Verifica o pacote, os índices e a conexão MCP antes de abrir o painel real com
Azure CLI. Use `-Simular` para o plano B, `-Porta 8767` para outra porta e **Ctrl+C**
para encerrar. As dependências devem estar instaladas no ambiente da aula 4.
Veja o [guia do instrutor](laboratorio/INSTRUTOR.md).

**Professor com VS Code + GitHub Copilot:** execute
`.\aula4\iniciar-professor.ps1` para subir MCP HTTP e RAG locais; depois abra
`aula4\professor` em outra janela do VS Code. O workspace tem três agentes prontos
em `.github\agents` (sem fonte, MCP integral e RAG) e uma skill. Não usa Claude
Code nem o Foundry para esse chat. O guia do instrutor detalha conexão, pergunta
de controle e inspeção das chamadas. Esses arquivos do professor ficam fora do ZIP.

Na aba **Comparar contexto**, as duas estratégias usam o mesmo PDF, pergunta,
modelo e catálogo de ferramentas. Avance até **Contexto enviado** antes de gerar
as respostas: compare texto retornado, páginas, tokens totais de entrada e tokens
da chamada final. O PDF extenso ultrapassa o limite da leitura integral, com erro
explícito; essa falha não é exibida como economia. MCP não é o contrário de RAG.

## Iniciar nesta máquina

No PowerShell, a partir da **raiz do repositório**:

```powershell
cd .\IA_na_Pratica_Kit\IA_na_Pratica_Kit
.\aula4\iniciar-painel.ps1
```

Abre **http://127.0.0.1:8766** no navegador, em modo simulado.
Para encerrar, use **Ctrl+C** no terminal. Para trocar de modo, encerre e inicie novamente.

Para usar o Foundry real já configurado no `.env` local desta aula:

```powershell
.\aula4\iniciar-painel.ps1 -Real -AzureCli
```

É necessário ter uma sessão válida na Azure CLI (`az login`) com acesso ao recurso.
O painel obtém e renova o token Entra em memória; não grava o token no `.env`.
Não é necessário habilitar autenticação por chave no Foundry.

O servidor só aceita acesso da própria máquina. Não abra `painel.html` diretamente:
as consultas precisam do servidor Python. Porta ocupada? Use `-Porta 8767`.
Para não abrir o navegador automaticamente, acrescente `-SemAbrir`.

## Roteiro sugerido de demonstração

1. **Sem consulta.** Selecione esse cenário e pergunte: “Qual a antecedência e o sinal para encomendas acima de 50 unidades?”. Clique em **Preparar pergunta**, depois em **Próxima etapa**. Mostre o contexto sem documentos e avance até a resposta. A instrução é reconhecer a falta de evidência, não inventar regras.
2. **RAG.** Selecione **Regra de encomenda**, prepare e avance. Na aba **RAG por dentro**, mostre os trechos, os pontos e os selecionados. Em **Contexto**, mostre que apenas os trechos selecionados entram no resultado da ferramenta. Avance para a resposta: 24 horas e sinal de 30% acima de 50 unidades.
3. **Variação do RAG.** Repita com máximo de 1 e depois 3 trechos. Compare o conteúdo recuperado e a aba **Tokens e API**. Mais trechos não significam necessariamente melhor resposta; podem acrescentar ruído e custo.
4. **Informação ausente.** Use **Não está no manual**: “Quem desenhou o logotipo?”. Mostre a seleção vazia e a limitação da resposta. Zero correspondências lexicais não prova que qualquer pergunta será tratada corretamente; este é um caso de demonstração.
5. **MCP.** Use **Estoque para 30**. No modo real, avance pela descoberta: `initialize` e `tools/list`. Depois mostre `tools/call`, a leitura do CSV e a resposta: há 18 pães de queijo; faltam 12 para 30 pessoas. MCP é a integração, não o estoque nem o modelo.
6. **Web.** Use **Consultar a web**. Mostre a URL escolhida, o texto lido e a resposta fundamentada nessa página. É leitura de uma página pública permitida, **não um mecanismo de busca**.
7. **Combinação.** Use **Combinar fontes**. No modo real, o modelo decide quais ferramentas solicitar. A pergunta pede estoque para 60 pessoas e a regra de encomenda: 18 disponíveis, faltam 42; a antecedência é de 24 horas e o sinal se aplica a pedidos acima de 50 unidades, não automaticamente a uma encomenda de 42.

**Próxima etapa** permite explicar cada operação antes de continuar.
**Executar tudo** percorre o fluxo; **Pausar após etapa** interrompe antes da próxima.
Cada pergunta começa uma execução independente, sem herdar respostas anteriores.

Para mostrar atualização de dados no modo real, edite a quantidade em
`aula3\dados\estoque.csv`, salve e prepare a pergunta novamente. O MCP relê o CSV
em cada consulta. Para o RAG, edite `aula4\docs\manual_aurora.md` e repita:
o manual também é relido. Anote os valores originais para restaurá-los ao fim da aula.
**Alterar o CSV não muda o estoque mock do modo simulado.**

## O que é real e o que é simulado?

| Componente | Modo simulado | Modo real |
|---|---|---|
| Modelo | Respostas e decisões por regras, identificadas na tela | Chat Completions no provedor configurado |
| Web | Texto preparado, marcado como snapshot didático | HTTP para uma página pública permitida |
| MCP | Mock fixo, sem iniciar servidor nem ler CSV | SDK MCP oficial, cliente e servidor em processos distintos, transporte stdio |
| RAG | Recuperação lexical real no manual; resposta por regras | Mesma recuperação, seguida de geração pelo modelo |
| Tokens | Aproximação por caracteres, identificada como estimativa | `usage` informado pelo provedor; ausência aparece como não informado |
| Custo | Estimativa opcional | Estimativa opcional com os preços inseridos pelo professor |

Todos os dados do café são fictícios, inclusive quando a consulta é real.
O RAG usa palavras-chave/prefixos, **sem embeddings nem banco vetorial**.
Os pontos não são probabilidades nem similaridade vetorial. RAG não garante acerto.

O cenário automático usa regras no simulado e tool calling no real. Os cenários
guiados impõem a fonte para facilitar a comparação; o modelo real escolhe os argumentos.
Falhas do modo real aparecem como erro, **sem substituição silenciosa por mock**.

O inspetor mostra operações observáveis, não raciocínio interno. Citações geradas
pelo modelo devem ser conferidas nas fontes. A estimativa de custo não é fatura
e não aplica descontos de cache.

## Preparar em outra máquina

Os cenários originais simulados usam apenas a biblioteca padrão do **Python 3.10+**.
A comparação PDF também precisa de `pypdf`; instale os requisitos abaixo para a
demonstração completa. O novo laboratório recomenda Python 3.12 x64.

```powershell
python .\aula4\painel.py --simular
```

Para a demonstração completa, prepare um ambiente isolado e instale os requisitos:

```powershell
python -m venv .\aula4\.venv
.\aula4\.venv\Scripts\python.exe -m pip install -r .\aula4\requirements-painel.txt
```

No Windows ARM, algumas dependências podem não ter wheel nativa. Nesse caso,
crie o ambiente com um **Python x64**, como o Python 3.12 x64 usado nesta máquina.
O iniciador prefere `aula4\.venv`; na ausência dele, tenta a `.venv` do kit e depois `python`.

Configure `aula4\.env` **ou** o `.env` da raiz do kit; o primeiro arquivo encontrado
é usado. Variáveis já definidas no processo têm prioridade. Não coloque credenciais no HTML.

Exemplo para um endpoint compatível com OpenAI:

```dotenv
BASE_URL=https://SEU-RECURSO.openai.azure.com/openai/v1/
MODEL=NOME-DO-DEPLOYMENT
```

Com Entra, use `-Real -AzureCli`. Opcionalmente acrescente
`AZURE_SUBSCRIPTION_ID` ao `.env` para escolher explicitamente a assinatura.
Com chave de outro provedor, acrescente `API_KEY` ao `.env` e use apenas `-Real`.
O modelo precisa suportar **tool calling** para os cenários com fontes.
Credenciais ficam no backend; o navegador recebe payloads sem autenticação.

Alternativa sem o iniciador PowerShell:

```powershell
.\aula4\.venv\Scripts\python.exe .\aula4\painel.py --real --azure-cli
```

## Arquivos e manutenção

| Arquivo | Função |
|---|---|
| `painel.py` / `painel.html` | Servidor local e interface |
| `motor_painel.py` | Etapas, provedor, leitura Web, cliente MCP e simulação |
| `mcp_estoque.py` | Servidor MCP somente leitura sobre o CSV da aula 3 |
| `busca_manual.py` | Recuperação lexical compartilhada com `rag_aurora.py` |
| `docs\manual_aurora.md` | Corpus local do RAG |
| `laboratorio\` / `downloads\aurora-lab-aula4.zip` | Roteiro, fontes e soluções distribuíveis |
| `pdf_lab.py` | Adaptador das mesmas soluções PDF usadas pelos alunos |
| `empacotar_laboratorio.py` | Gera ZIP com lista explícita de arquivos e manifesto SHA-256 |
| `iniciar-demo.ps1` / `verificar_demo.py` | Preparação e verificação do professor |
| `test_painel.py` | Testes locais; integração MCP quando o SDK está instalado |
| `test_laboratorio.py` | PDFs, índices, MCP e integridade do pacote |

Os scripts antigos `rag_aurora.py` e `rag_como_ferramenta.py` continuam disponíveis.
Eles mantêm suas dependências originais; o painel não depende do SDK OpenAI.
Não há implantação de recursos Azure, alterações de rede ou gravação no estoque.

Para conferir o painel sem fazer chamadas ao modelo ou à internet:

```powershell
.\aula4\.venv\Scripts\python.exe -m unittest discover -s .\aula4 -p 'test_*.py' -v
```

**Problemas comuns:** 401 pede renovar login/credencial; 403 pode indicar falta
de permissão ou bloqueio de rede no recurso; erro MCP pede conferir o SDK no
mesmo interpretador do painel. Se uma página Web estiver indisponível, mostre o
erro ou reinicie explicitamente no modo simulado — os modos não se misturam automaticamente.
