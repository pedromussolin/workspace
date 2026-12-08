Status: em andamento
Data: 08/12/2026
Tags: pessoal, arquitetura, regras-de-ia

# Decisões

Uma decisão por linha, com dono e data. Quando uma pendente fechar, ela vai para "Tomadas" com o motivo.
As decisões do produto são ADRs no repo (`docs/adr/`); aqui ficam as da ligação com o workspace e,
quando um ADR fechar uma pendente, uma linha que aponta para ele.

## Pendentes

Em "Quem", quem decide.

| # | Decisão | Quem | Data | Motivo |
|---|---|---|---|---|
| P1 | O que o produto faz, para quem e qual é o primeiro uso real | usuário | 08/12/2026 | define a arquitetura e as ferramentas |
| P2 | Arquitetura da primeira versão: peças, fronteiras e o que fica fora | usuário | 08/12/2026 | vira ADR no repo |
| P3 | Ferramentas: linguagem, pacotes, testes, lint e formatação, CI, idioma do código e da documentação | usuário | 08/12/2026 | vira ADR no repo; cada uma precisa funcionar num repo SHA-256 |
| P4 | Regras de IA do repo (`AGENTS.md`, `CLAUDE.md`, convenções e como cada regra é verificada) | usuário | 08/12/2026 | vira ADR no repo |
| P5 | Esta pasta guarda a continuidade e as decisões do produto ficam nos ADRs do repo (proposta, já em uso no `CLAUDE.md` desta pasta) | usuário | 08/12/2026 | uma fonte da verdade por assunto |

## Tomadas

Em "Quem", quem decidiu.

| # | Decisão | Quem | Data | Motivo |
|---|---|---|---|---|
| D1 | O repo é pessoal: valem lá só `~/.claude/CLAUDE.md` e o `CLAUDE.md` dele, sem as seções da empresa nem "Cards e horas" | usuário | 08/12/2026 | repo pessoal; escolha "só as regras globais" |
| D2 | Commit e push direto na `main`, sem pedir (`[gate] push_without_asking` e `push_remotes`) | usuário | 08/12/2026 | o mesmo fluxo do workspace |
| D3 | As regras de sigilo do workspace não valem no repo | usuário | 08/12/2026 | escolha "só as regras globais" |
