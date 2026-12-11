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

## Branches e worktrees

- `architecture-project-generator`: `main`, sem commits, acompanhando `origin/main`; sem worktrees.
- Dados locais, fora do git, em `~/.local/share/workspace/projects/architecture-project-generator/`:
  - `debate-20261211/`: contexto, relatórios e síntese;
  - `spike-ifc/`: teste descartável, com `pyproject.toml` próprio;
  - `apartment/`: cópia dos documentos do imóvel e a análise da planta. O caminho de origem está no
    arquivo privado.

## Próximo passo

Ler o `REPORT.md` em `spike-ifc/` e mostrar o resultado ao usuário. Se o teste passar: escrever o
documento de desenho no repo (`docs/superpowers/specs/`) e os ADRs em `docs/adr/` a partir do
`3-sintese.md`, pedir a aprovação e depois fazer o plano de implementação. O primeiro commit do repo
é esse esqueleto. Se algum item falhar, principalmente a planta SVG cotada, levar a decisão ao
usuário antes do desenho.
