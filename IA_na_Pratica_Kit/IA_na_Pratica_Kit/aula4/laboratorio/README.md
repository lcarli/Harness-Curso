# Laboratório 04 — Aurora: sem fonte, MCP e RAG

**[Baixar o laboratório completo (.zip)](https://github.com/lcarli/Harness-Curso/raw/refs/heads/main/IA_na_Pratica_Kit/IA_na_Pratica_Kit/aula4/downloads/aurora-lab-aula4.zip)**

**Comece pelo [passo a passo](LABORATORIO.md).** Extraia o ZIP antes de abrir o projeto.

| Item | Descrição |
|---|---|
| Duração | 60–90 minutos; 25–35 com os atalhos de solução |
| Ferramenta do aluno | VS Code com Claude Code já autenticado |
| Infraestrutura | Python local; sem Azure, chave de API adicional ou banco externo |
| Entregável | Agente Markdown, servidor MCP local e busca sobre PDF com citações |
| Documentos | Manual base de 24 páginas e manual extenso de 120 páginas, fictícios e originais |

O agente é `.claude\agents\aurora.md`. O código Python implementa **ferramentas e
recuperação**, não um agente com loop próprio. O modelo continua sendo o Claude Code
ao qual você já tem acesso; seu uso continua sujeito ao plano da sua conta.

`modelos` contém pontos de partida. `solucoes` contém implementações completas e
índices prontos. Não é necessário instalar Node, um banco vetorial ou embeddings.
Internet é necessária para instalar dependências e utilizar o Claude Code; a leitura
dos PDFs e a busca são locais. Não é um laboratório de modelo totalmente offline.

O professor encontra o roteiro de demonstração em `INSTRUTOR.md`.
Material de ensino independente, inspirado na organização dos laboratórios públicos
MicrosoftLearning; não é um produto nem laboratório oficial da Microsoft.
