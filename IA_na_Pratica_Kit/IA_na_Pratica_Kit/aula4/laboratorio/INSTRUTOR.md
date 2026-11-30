# Guia do instrutor — Aula 4

## Antes da aula

Distribua `aurora-lab-aula4.zip`, não a pasta inteira do seu repositório. O ZIP
contém PDFs, Markdown, pontos de partida, soluções e índices; não contém seu
`.env`, tokens, ambiente Python nem caminhos absolutos da sua máquina.

Para os alunos: baixar, extrair, abrir a pasta no VS Code, seguir LABORATORIO.md.
O caminho normal faz o aluno construir; os atalhos `usar_solucao.py --etapa mcp`
e `--etapa rag` recuperam a turma sem exigir que todos terminem a implementação.

## Seu laboratório no VS Code + GitHub Copilot (sem Claude Code)

Este fluxo é **exclusivo do professor**, no repositório completo. Os arquivos de
`aula4\professor` e o iniciador abaixo não entram no ZIP dos alunos. Você não
precisa instalar Claude Code, configurar Azure ou obter uma nova chave de API
para conversar pelo GitHub Copilot já autenticado no VS Code.

### 1. Subir MCP e RAG com um comando

No PowerShell, a partir da **raiz do repositório**:

```powershell
.\IA_na_Pratica_Kit\IA_na_Pratica_Kit\aula4\iniciar-professor.ps1
```

Se já estiver na raiz do kit, use `.\aula4\iniciar-professor.ps1`.
O script prepara a `.venv` da aula 4 se necessário, instala dependências apenas
quando ausentes, valida/reconstrói os índices e sobe o MCP em
**http://127.0.0.1:8767/mcp**. Deixe esse terminal aberto; **Ctrl+C** encerra.
Porta ocupada? Use `-Porta 8768`; a configuração do workspace acompanha a porta.

**Não são dois servidores:** o MCP publica `ler_manual_completo` e
`buscar_no_manual`. A segunda ferramenta usa o índice RAG local. A geração da
resposta fica a cargo do GitHub Copilot. Não há agente Python nem chamada de
modelo pelo servidor. O serviço reutiliza as mesmas soluções e PDFs dos alunos.

### 2. Abrir o workspace correto e conectar no GitHub Copilot

Em **outra janela local do VS Code**, use **Arquivo > Abrir Pasta** e abra:

```text
IA_na_Pratica_Kit\IA_na_Pratica_Kit\aula4\professor
```

Ou, em outro terminal na raiz do repositório:

```powershell
code --new-window .\IA_na_Pratica_Kit\IA_na_Pratica_Kit\aula4\professor
```

Abra **GitHub Copilot Chat**, autenticado na sua conta. Se existir o seletor
**Session Target/harness**, escolha **Copilot**, não Claude nem o antigo Local.
Os agentes estão em `.github\agents`, não em `.claude`.

O iniciador gera **`professor\.mcp.json`** com `mcpServers.manualAurora`, no
formato nativo do Copilot. Não altera seu MCP global, o `.mcp.json` dos alunos
nem a configuração do workspace principal. Esta configuração usa HTTP, não
inicia outro processo stdio. O terminal do passo 1 é quem mantém o serviço vivo.

Na paleta **Ctrl+Shift+P**, abra **Chat: Open Customizations > MCP Servers**
ou **MCP: List Servers**, localize **manualAurora** e conecte/inicie a conexão.
Confirme a confiança no servidor local quando solicitado. Devem aparecer
`ler_manual_completo` e `buscar_no_manual`. Se não aparecerem, confirme a pasta
aberta e use **Developer: Reload Window**, mantendo o terminal do servidor ativo.
Não abra a URL no navegador como se fosse uma página Web: é um endpoint MCP.

### 3. Fazer os três testes com agentes prontos

No seletor de agentes do chat, use as opções abaixo. Para **cada teste**, crie
uma **conversa nova**, selecione o agente correspondente e mantenha o mesmo
modelo. Não precisa pedir delegação a um subagente. Não anexe PDF, gabarito ou
este guia; retire seleções de texto e contexto de editor que revelem a resposta.

Envie exatamente a mesma pergunta nas três conversas:

```text
Qual a antecedência e o sinal para encomendas acima de 50 unidades?
```

| Agente selecionado | Ferramentas solicitadas no agente | O que observar |
|---|---|---|
| **Aurora 00 - Sem fonte** | `tools: []` | Reconhece a falta de evidência; não faz consulta |
| **Aurora 01 - MCP integral** | `manualAurora/ler_manual_completo` | Chamada MCP retorna as 24 páginas; resposta apoiada na página 17 |
| **Aurora 02 - RAG** | `manualAurora/buscar_no_manual` | Chamada MCP retorna até 3 trechos; resposta com arquivo, página e ID |

Confira as ferramentas **efetivamente disponíveis** no seletor de ferramentas
de cada agente, não apenas o YAML. A etapa sem fonte não deve ter ferramentas de
consulta; a integral não deve usar busca RAG e a RAG não deve ler o PDF completo.
Se a interface acrescentar outras ferramentas, ajuste a seleção antes do teste.
Não habilite `read`, `search`, terminal, Web ou outros agentes para compensar uma
falha de descoberta do MCP: isso descaracteriza a comparação.

Na etapa 01, aprove a chamada de `ler_manual_completo`, expanda o resultado e
confira `paginas_total: 24`, `paginas_enviadas` e `caracteres`. Na etapa 02,
expanda `buscar_no_manual`: confira `trechos`, `pagina`, `id` e `caracteres`.
Uma resposta correta sem chamada observável não confirma a consulta.
O agente RAG também tem a skill em `.github\skills\consultar-manual\SKILL.md`;
ela orienta consulta e citação, mas não sobe o servidor nem cria o índice.

No agente RAG, em conversas novas, teste também:

```text
Quem desenhou o logotipo?
```

```text
Use documento extenso e k=1. Qual a antecedência e o sinal para encomendas acima de 50 unidades?
```

A primeira pergunta não tem evidência no manual; a segunda deve pesquisar o PDF
de 120 páginas e trazer um trecho pertinente. Para ver o limite da leitura
integral, faça o pedido do documento extenso no agente **Aurora 01 - MCP integral**:
o erro de tamanho é esperado e não deve ser apresentado como economia.

### 4. Usar o painel visual em paralelo (opcional)

Para mostrar comparação controlada de tokens, abra **outro terminal**, na raiz do kit:

```powershell
.\aula4\iniciar-demo.ps1
```

Esse iniciador verifica dependências e índices, depois abre o painel **real** com
Azure CLI. Seu endpoint/modelo continuam no `.env` local da aula 4, fora do ZIP.
Use `-Simular` para demonstração sem modelo/internet e `-Porta 8767` se necessário.
O modelo é simulado nesse modo; os PDFs e a recuperação continuam locais e reais,
mas não há tráfego MCP. A tela identifica essa diferença.

O painel usa a porta **8766**, independente do MCP HTTP **8767**. O Copilot usa
seu modelo e sua conta do GitHub; o painel real usa o Foundry do `.env`. São duas
experiências diferentes: o painel abre suas próprias conexões MCP stdio e não
depende do serviço HTTP. Não compare o consumo total do chat do VS Code com uma
chamada isolada do painel como se fossem a mesma execução.

Faça a preparação uma vez antes do dia da aula: instalar requirements-painel.txt,
confirmar `az login`, conferir permissões do endpoint e abrir uma comparação real.
Durante a aula não será necessário instalar Node, gerar PDFs ou reconstruir índices.
Os processos MCP stdio são iniciados pelo cliente a cada operação; não é necessário
deixar terminais stdio abertos nem publicar endpoints. Para o teste no VS Code,
mantenha aberto o terminal **HTTP** do passo 1; para o painel, mantenha também
o terminal do painel aberto.

**Problemas no teste do professor:** conexão recusada pede conferir o terminal
HTTP e a porta no `.mcp.json`; agentes ausentes pedem abrir a pasta `professor`
como raiz e recarregar a janela; ferramenta ausente pede conferir o servidor e
o prefixo `manualAurora/` no agente. Não use os nomes `mcp__manual_aurora__...`
dos agentes Claude no Copilot. Se o índice acusar alteração do PDF, encerre e
rode novamente `iniciar-professor.ps1` para reconstruí-lo. Os PDFs devem ter
texto selecionável. Respeite as permissões de MCP da sua organização.

Referências oficiais: [MCP no VS Code](https://code.visualstudio.com/docs/agent-customization/mcp-servers),
[configuração nativa do Copilot](https://code.visualstudio.com/docs/agents/reference/mcp-configuration)
e [agentes personalizados](https://code.visualstudio.com/docs/agent-customization/custom-agents).

## Demonstração de 12–15 minutos

1. Em **Consultas**, escolha Sem consulta e faça a pergunta de encomenda.
2. Em **Comparar contexto**, mantenha PDF base e a mesma pergunta. Prepare e avance.
3. Mostre a descoberta MCP nos dois lados: ambas as estratégias usam o mesmo protocolo
   e o mesmo catálogo de duas ferramentas. O apresentador impõe a ferramenta para a comparação.
4. Avance até os resultados. À esquerda entram todas as páginas; à direita, top-k trechos.
5. Abra **Contexto enviado**: o payload é o que será enviado ao modelo, sem autenticação.
6. Finalize. Compare texto retornado e tokens de entrada, incluindo seleção e geração.
   Diferencie os tokens totais dos tokens da última chamada. Cache e preços afetam custo;
   a diferença de tokens não é uma promessa universal de economia monetária.
7. Abra o PDF na página 17: antecedência de 24 horas, sinal de 30% somente acima de 50
   unidades, exatamente 50 não entra na regra. Confira se o modelo citou corretamente.
8. Pergunte “Quem desenhou o logotipo?”: não existe autor no material. Busca lexical
   pode falhar ou trazer ruído; RAG não garante acerto.
9. Troque para o PDF extenso. A leitura integral retorna limite explícito; o RAG busca
   as 120 páginas. Não apresente uma falha integral como uma comparação de custo válida.
10. Baixe o ZIP pelo link do painel ou distribua a cópia da pasta downloads.

## Evidências e respostas de controle

| Pergunta | Evidência esperada |
|---|---|
| Antecedência e sinal acima de 50 unidades | Página 17: 24 horas, 30% |
| Pedido de exatamente 50 unidades precisa do sinal dessa regra? | Página 17: não |
| Há entrega de encomendas? | Página 17: retirada no balcão, sem entrega |
| Quem desenhou o logotipo? | Não consta |
| Estoque atual de pão de queijo | PDF não é fonte de estoque atual; usar CSV da demonstração original |

Os dois PDFs são originais e fictícios. O de 24 páginas cabe no limite didático da
leitura integral. O de 120 adiciona fichas operacionais, mantendo as políticas das
primeiras 24 páginas. A extração preserva a página física exibida no leitor PDF.

## Manutenção dos materiais (não é etapa dos alunos)

Para alterar os PDFs, edite `aula4\ferramentas\gerar_manuais.cjs`. Na pasta ferramentas,
execute `npm ci` e `npm run pdf`. Depois, com o Python do painel:

```powershell
.\aula4\.venv\Scripts\python.exe .\aula4\laboratorio\indexar.py --referencia --documento todos
.\aula4\.venv\Scripts\python.exe .\aula4\empacotar_laboratorio.py
```

Faça isso antes da aula. Se alterar um PDF sem reconstruir o índice, a busca falha
explicitamente em vez de usar evidência desatualizada. O empacotador rejeita índices
antigos e só inclui uma lista conhecida de arquivos do laboratório.
