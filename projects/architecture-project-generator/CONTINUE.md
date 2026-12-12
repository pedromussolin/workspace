Status: em andamento
Data: 11/12/2026
Tags: pessoal, arquitetura, regras-de-ia

# Continuar em outro chat

Leia antes: o `AGENTS.md` da raiz, o `CLAUDE.md` desta pasta, a tabela de Tarefas do `README.md` e o `decisions.md`.

## Onde parei

08/12/2026: o repo foi criado vazio no GitHub pessoal (formato de objetos SHA-256, local e remoto)
e ligado ao workspace: `[gate]` libera o push na `main` sem caixa, `[board.repos]` deixa o repo
fora do board e `instructions/company-repos.md` diz que lá valem só as regras globais.

11/12/2026: produto definido e estrutura escolhida (D4 a D16 no `decisions.md`).
- Três agentes debateram a estrutura, cada um com uma lente: caminho mais curto, produto e
  evolução, e domínio de arquitetura.
- A síntese está nos dados locais, em `debate-20261211/3-sintese.md`, com as decisões técnicas, a
  ordem de construção e os riscos. A mudança central, aceita pelo usuário: a biblioteca de
  operações grava o IFC pela IfcOpenShell, e o Blender só abre o arquivo.
- Documentos do imóvel, analisados localmente: a planta da construtora é PDF vetorial (paredes em
  linhas; cotas, áreas e códigos de esquadria em texto). O memorial diz que o prédio é de alvenaria
  estrutural e traz a tabela de pontos elétricos por ambiente.
- O teste de um dia (modelo IFC sem Blender, regras, planta SVG cotada, 3D em glb, cópia IFC 2x3,
  git SHA-256) passou nos 7 itens. O resultado e as surpresas da API 0.9 estão na seção 10 do
  `3-sintese.md`. Falta abrir o visualizador num navegador e o IFC no Bonsai.
- Passagem para um chat novo: `~/.local/share/workspace/projects/architecture-project-generator/HANDOFF-20261211-desenho-app-arquitetura.md`.

11/12/2026, à tarde: primeiro commit do repo, com push na `main`.
- O documento de desenho está em
  `docs/superpowers/specs/2026-12-11-architecture-app-design.md`. Passou pela verificação de um
  construtor: 12 perguntas, das quais 8 foram resolvidas no documento como decisão minha e
  marcadas "design call", e 4 foram respondidas pelo usuário.
- As respostas do usuário: ele desenha no visualizador, com edições simples feitas como
  operações, e a importação de edições do Bonsai fica para depois; idioma; ferramentas (P3); regras
  de IA no modelo do workspace (P4).
- O repo tem os ADRs 0001 a 0009 em `docs/adr/`. O 0003 (dados ao lado do IFC) e o 0007 (nível
  limitado pelos dados) estão como `proposed` até a aprovação.
- O repo tem também o README, o `AGENTS.md` (regras com a forma de verificação) e o `CLAUDE.md`.
- O usuário aprovou o desenho (D20), e os ADRs 0003 e 0007 passaram a `accepted`.
- O desenho foi corrigido: a leitura de PDF não usa o PyMuPDF, que tem licença AGPL.
- O plano do passo 1 (esqueleto) está em `docs/superpowers/plans/2026-12-11-step-1-skeleton.md`,
  com 12 tarefas. O usuário aprovou o plano e escolheu a execução por subagentes, num chat novo.
- Passagem para o chat da execução: `~/.local/share/workspace/projects/architecture-project-generator/HANDOFF-20261211-execucao-passo-1-esqueleto.md`.

11/12/2026, execução do passo 1 por subagentes:
- O registro da execução (modelos por tarefa, varredura prévia do plano e as decisões R1 a R15
  sobre conflitos do plano) está em `.superpowers/sdd/2026-12-11-step-1-skeleton/progress.md`,
  dentro do repo e fora do git.
- Tarefa 1 (ferramentas do Python, `scripts/check`): revisada e na `main` em `895a462`, com push.
- Tarefas 2 (acesso ao IFC) e 3 (banco), feitas em paralelo: revisadas e na `main` em `7caba67`,
  com push. A revisão da 2 pediu dois testes a mais (parede girada e filtro de elementos), já
  feitos. 15 testes passando.
- Tarefa 4 (pasta do projeto e registro de operações): revisada e na `main` em `1c10933`.
- Tarefa 5 (transação, desfazer e recuperação): na `main` em `1d60126`, com push; 53 testes. A
  revisão achou que uma falha comum no meio da gravação deixava o modelo trocado sem o banco e o
  registro até a próxima operação; agora a gravação é desfeita na hora (decisão R12 no registro da
  execução).
- Tarefa 6 (registro de operações e limites com fonte): na `main` em `3daac09`. A revisão pediu
  que um erro interno de operação também fique no registro (R14).
- Tarefa 7 (operações de parede, pilar, shaft, ambiente e porta): na `main` em `05e1fc8`, com
  push; 136 testes. A revisão achou que apagar aceitava qualquer id, até o do pavimento, e que uma
  porta em parede fixa podia sair pela IA; os dois foram corrigidos (R15).
- Pergunta aberta para o passo 4 (O1 no registro): se a regra "não mexer em parede encostada em
  elemento fixo" vale também para as paredes estruturais, ou só para pilares e shafts.
- Passagem para um chat novo, que retoma da tarefa 8: `~/.local/share/workspace/projects/architecture-project-generator/HANDOFF-20261211-execucao-passo-1-tarefa-8.md`.
- Tarefa 8 (planta SVG cotada, 3D em glb e cache por versão do modelo): na `main` em `58a1cd8`,
  com push; 161 testes. A revisão pediu a classe `dim` nas linhas de cota; junto entraram o cache
  gravado por arquivo temporário único (a API vai pedir em paralelo) e o erro em português para
  modelo sem pavimento.
- Tarefa 9 (linha de comando `archgen`): na `main` em `4107bab`, com push; 183 testes. As decisões
  R16 a R18 fixaram os códigos de saída que o plano deixava em aberto, e a R20 pôs em português os
  erros de uso que o `argparse` escrevia em inglês. A revisão aprovou sem achado importante.
- Tarefa 10 (API local) despachada a partir de `4107bab`, com a R19 (desfazer como dono, códigos
  de erro e pasta do visualizador).
- Contrato do imóvel lido: a conclusão sobre alterações e prazos está só nos dados locais, em
  `apartment/analysis/contrato-alteracoes.md`.

## Branches e worktrees

- `architecture-project-generator`: `main` em `4107bab`, igual a `origin/main`; worktree
  `task-10` aberto (branch `agent/task-10`).
- Worktrees dos agentes em `~/.local/share/workspace/projects/architecture-project-generator/worktrees/task-N`,
  branch `agent/task-N`; cada um é removido depois que a tarefa entra na `main`.
- Dados locais, fora do git, em `~/.local/share/workspace/projects/architecture-project-generator/`:
  - `debate-20261211/`: contexto, relatórios e síntese;
  - `spike-ifc/`: teste descartável, com `pyproject.toml` próprio;
  - `apartment/`: cópia dos documentos do imóvel e a análise da planta. O caminho de origem está no
    arquivo privado.

## Próximo passo

Revisar a tarefa 10 (API) quando o agente entregar, juntar na `main` e seguir para a 11 e a 12 e
a revisão final, pelo registro da execução. Antes da tarefa 11, o
usuário instala o mise.
