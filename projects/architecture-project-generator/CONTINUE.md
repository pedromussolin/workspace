Status: em andamento
Data: 08/12/2026
Tags: pessoal, arquitetura, regras-de-ia

# Continuar em outro chat

Leia antes: o `AGENTS.md` da raiz, o `CLAUDE.md` desta pasta, a tabela de Tarefas do `README.md` e o `decisions.md`.

## Onde parei

08/12/2026: o repo foi criado vazio no GitHub pessoal (formato de objetos SHA-256, local e remoto)
e ligado ao workspace: `[gate]` libera o push na `main` sem caixa, `[board.repos]` deixa o repo
fora do board e `instructions/company-repos.md` diz que lá valem só as regras globais.

## Branches e worktrees

- `architecture-project-generator`: `main`, sem commits, acompanhando `origin/main`; sem worktrees.

## Próximo passo

Num chat aberto em `~/repos` (o projeto pode envolver mais de um repo), começar o desenho do
`architecture-project-generator`: entender o produto (o que gera, para quem, primeiro uso real), depois arquitetura, ferramentas e regras de IA,
cada decisão num ADR em `docs/adr/`. O primeiro commit é o esqueleto (README, `AGENTS.md`,
`CLAUDE.md` e os ADRs).
