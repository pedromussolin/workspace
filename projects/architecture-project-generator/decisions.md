Status: em andamento
Data: 11/12/2026
Tags: pessoal, arquitetura, regras-de-ia

# Decisões

Uma decisão por linha, com dono e data. Quando uma pendente fechar, ela vai para "Tomadas" com o motivo.
As decisões do produto são ADRs no repo (`docs/adr/`); aqui ficam as da ligação com o workspace e,
quando um ADR fechar uma pendente, uma linha que aponta para ele. Enquanto o repo não tem ADRs, as
decisões do produto tomadas em conversa ficam registradas aqui e viram ADRs no primeiro commit.

## Pendentes

Em "Quem", quem decide.

| # | Decisão | Quem | Data | Motivo |
|---|---|---|---|---|
| P2 | Arquitetura da primeira versão: peças, fronteiras e o que fica fora | usuário | 08/12/2026 | o teste de um dia passou; o desenho está no repo (`docs/superpowers/specs/2026-12-11-architecture-app-design.md`) e aguarda a aprovação; os ADRs 0003 e 0007 estão como `proposed` |
| P5 | Esta pasta guarda a continuidade e as decisões do produto ficam nos ADRs do repo (proposta, já em uso no `CLAUDE.md` desta pasta) | usuário | 08/12/2026 | uma fonte da verdade por assunto |

## Tomadas

Em "Quem", quem decidiu.

| # | Decisão | Quem | Data | Motivo |
|---|---|---|---|---|
| D1 | O repo é pessoal: valem lá só `~/.claude/CLAUDE.md` e o `CLAUDE.md` dele, sem as seções da empresa nem "Cards e horas" | usuário | 08/12/2026 | repo pessoal; escolha "só as regras globais" |
| D2 | Commit e push direto na `main`, sem pedir (`[gate] push_without_asking` e `push_remotes`) | usuário | 08/12/2026 | o mesmo fluxo do workspace |
| D3 | As regras de sigilo do workspace não valem no repo | usuário | 08/12/2026 | escolha "só as regras globais" |
| D4 | O produto monta um projeto de arquitetura completo: plantas 2D, 3D, tour, escolha de móveis e materiais, quantidades e o máximo de detalhamento. A primeira versão é para o próprio usuário, sem arquiteto, num imóvel real; depois vêm os perfis pessoal e profissional | usuário | 11/12/2026 | fecha a P1 |
| D5 | O primeiro caso real é um apartamento novo; a casa usa o mesmo modelo e entra depois | usuário | 11/12/2026 | define o recorte da primeira versão |
| D6 | O app gera tudo, ou o usuário desenha, ou os dois; desenhar é sempre opcional, e ajustes podem ser pedidos na conversa | usuário | 11/12/2026 | gerar é um caminho completo, não um extra |
| D7 | Entradas: planta da construtora em PDF, memorial descritivo, contrato, fotos e vídeos. As medidas reais chegam em cerca de um mês, e os projetos de elétrica e hidráulica da construtora só depois da obra pronta | usuário | 11/12/2026 | cada medida e cada ponto guardam a origem e são reconciliados quando o dado real chega |
| D8 | Móveis e materiais são itens genéricos, cada um ligável a um produto real de loja | usuário | 11/12/2026 | o projeto não depende do catálogo para existir |
| D9 | Tudo numa versão só; a ordem de construção é técnica | usuário | 11/12/2026 | escolha consciente de um prazo maior |
| D10 | Front em React | usuário | 11/12/2026 | preferência do usuário |
| D11 | IA: o próprio Claude Code na assinatura do usuário agora; no produto com perfis, chave de API | usuário | 11/12/2026 | o login de assinatura é para uso próprio |
| D12 | Estrutura: modelo único em IFC, gravado por uma biblioteca de operações nossa em Python (IfcOpenShell) que confere as regras antes de gravar. Blender e Bonsai só abrem o arquivo (olhar, editar à mão, render). Plantas e pranchas por gerador próprio; visualizador React | usuário | 11/12/2026 | o usuário escolheu a estrutura ajustada e, depois do debate, aceitou tirar o Blender do caminho principal |
| D13 | Imagens finais no D5 Render, no outro computador do usuário. Reserva: render do Blender e o tour no visualizador | usuário | 11/12/2026 | o D5 exige placa com ray tracing, e esta máquina tem vídeo integrado |
| D14 | Um profissional confere e assina o projeto. O app mira "executivo para conferência", com o nível em cada saída e a lista de pendências para o responsável técnico | usuário | 11/12/2026 | a norma de reforma em condomínio pede responsável técnico (a confirmar no texto da norma) |
| D15 | Dependências declaradas no projeto (`pyproject.toml`, depois `package.json`), nada instalado solto na máquina; o teste de um dia já segue isso | usuário | 11/12/2026 | pedido do usuário |
| D16 | Atualizar esta pasta a cada passo do trabalho no repo, com o checkpoint | usuário | 11/12/2026 | pedido do usuário |
| D17 | O usuário desenha no visualizador, com edições simples feitas como operações; o Bonsai só abre o arquivo até o passo 10: ADR 0004 do repo | usuário | 11/12/2026 | as paredes do apartamento são estruturais, então desenhar é mexer no layout |
| D18 | Ferramentas e idioma (fecha a P3): ADR 0008 do repo | usuário | 11/12/2026 | o mesmo padrão do workspace no Python |
| D19 | Regras de IA do repo no modelo do workspace (fecha a P4): ADR 0009 do repo | usuário | 11/12/2026 | modelo que o usuário já usa |
