Status: em andamento
Data: 11/12/2026
Tags: pessoal, arquitetura, regras-de-ia

# architecture-project-generator

## Visão geral

Acompanhamento do repo pessoal `~/repos/architecture-project-generator`, criado vazio em
08/12/2026. O produto é um app que monta um projeto de arquitetura completo: plantas 2D, 3D, tour,
escolha de móveis e materiais, quantidades e o máximo de detalhamento. A primeira versão serve ao
próprio usuário, num apartamento novo real, e depois vêm os perfis pessoal e profissional (D4 a D16
no `decisions.md`). A frente atual é o desenho: arquitetura, ferramentas e as regras de IA do repo
(`AGENTS.md` e `CLAUDE.md`).

Esta pasta guarda só a continuidade entre chats: onde parei, o próximo passo, as passagens de chat
(handoff) e as decisões sobre como o repo se liga ao workspace. As decisões do produto ficam no
próprio repo, em ADRs (registros curtos de decisão de arquitetura) em `docs/adr/`.

## Tarefas

Uma tarefa por arquivo em `tasks/`; esta tabela é o índice, preenchida por `ws item table`. O projeto
é pessoal e não tem card no Jira.

<!-- ws:items -->
| # | Tarefa | Card | Tipo | Responsável | Status |
|---|---|---|---|---|---|
<!-- /ws:items -->

## Situação

08/12/2026: repo vazio, ligado ao workspace (gate, board e instruções de `~/repos`); o desenho
começa num chat aberto dentro do repo.

11/12/2026: produto e estrutura decididos. A proposta de arquitetura saiu de um debate de três
agentes (síntese nos dados locais), e um teste de um dia com IfcOpenShell sem Blender confirmou a
proposta. O documento de desenho e os ADRs estão no repo e aguardam a aprovação do usuário.
