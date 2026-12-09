# Artemis V2 — Planejamento

Pasta de trabalho da V2 do Projeto Artemis: um arquivo por tarefa, com o
problema, as evidências, a proposta, os riscos e como vamos provar que
funcionou. O objetivo é estressar as ideias **antes** de abrir branch.

- Início do desenvolvimento: 05/10/2026 (Pietro Nett e Heitor Shim).
- Ata da reunião de descoberta: [minutes-2026-09-23.md](minutes-2026-09-23.md).
- Escopo inicial: tela de **lotes de liquidação** (fake e reais) da
  platform-cessao, ou seja, todo o fechamento e a conciliação dos lotes.
- Ponto principal: **performance**. A DBA revisa as queries; a parte de
  aplicação fica com a gente.
- Desde 04/11/2026: absorver a liquidação do Mercato Libero, que o Rafael
  Frankl rodava sozinho fora dos repositórios e que passa para nós com a
  saída dele ([tarefa 13](../vm-migration/tasks/13-mercato-libero-settlement.md)).

## Como ler esta pasta

> Valores sensíveis (hosts, IPs, usuários de banco) e os nomes reais por trás
> dos análogos usados aqui ficam fora do repo, em
> `~/.config/workspace/private/artemis-v2.md` (local). Ver o `CLAUDE.md`.

| Arquivo | Para que serve |
|---|---|
| [decisions.md](decisions.md) | Decisões tomadas e pendentes, com quem decide |
| [evidence/baseline-datadog-2026-10-05.md](evidence/baseline-datadog-2026-10-05.md) | Números de produção antes de qualquer mudança, e as consultas para medir de novo |
| [evidence/real-batches-datadog-2026-10-14.md](evidence/real-batches-datadog-2026-10-14.md) | Lotes reais depois da réplica: 19,5% de 500, causa nos lotes irmãos |
| [evidence/sweep-datadog-2026-10-14.md](evidence/sweep-datadog-2026-10-14.md) | Varredura com 4 chaves e 1 rodada: fim das chamadas longas, saldo ainda inconclusivo |
| [evidence/mercato-libero-ec2-calls-2026-11-04.md](evidence/mercato-libero-ec2-calls-2026-11-04.md) | O que a EC2 de automações chama na cessão (14 dias até 04/11): ponto de partida da tarefa 13 |
| [bugs-found.md](bugs-found.md) | Bugs achados no mapeamento que ainda não viraram tarefa |
| [after-v2.md](after-v2.md) | Melhorias adiadas para depois da V2, com o que falta para retomar |
| `tasks/` | Uma tarefa por arquivo (lista abaixo) |
| `attachments/` | Protótipos e SQL citados nas tarefas |

Todas as referências de código (`arquivo:linha`) apontam para estes commits:

| Repositório | Commit (origin/master em 05/10/2026) |
|---|---|
| platform-cessao | `9ddb97f` (é a imagem `prod-9ddb97f` em produção) |
| apl-credit-whitelabel-api (BFF) | `d8512aa` |
| apl-credit-whitelabel (front) | `e49c9b6` |
| genius-sftp-listener | `9b3b19c` |
| westworld | `195e01e` (tag 1.36.5, a versão usada pela cessão) |

## Tarefas

| # | Tarefa | Repos | Depende de | Status | TS |
|---|---|---|---|---|---|
| 12 | [Lotes reais: buscar os lotes antes dos valores](tasks/12-real-batches-before-values.md) | cessão | D21 | **prioridade máxima** (14/10); mapeada | a definir |
| 01 | [Réplica de leitura no init do SQLAlchemy](tasks/01-read-replica.md) | cessão | — | **concluída** (PR #2628, 07/10; variável no Parameter Store) | TS-5279 |
| 02 | [Dois modos de fechamento: chave ou proc_id](tasks/02-close-batch-by-proc-id.md) | cessão, BFF, front | D7 (D3 adiada) | em sandbox (PRs de 27/10); [plano](tasks/02-03-implementation-plan.md) | TS-5435 |
| 03 | [Fechamento: mais rápido, sem espera e sem 429](tasks/03-async-closing-and-429.md) | cessão, BFF, front, argocd | — | em produção (cessão 19/10, BFF e front 20/10); fase 2 em sandbox (27/10); [casos](tasks/03-post-production-cases.md) e [plano](tasks/02-03-implementation-plan.md) | TS-5377 |
| 04 | [Performance das listagens de lotes](tasks/04-listing-performance.md) | cessão, front | revisão da DBA | mapeado | a definir |
| 05 | [Tipo de baixa na tabela de pagamentos](tasks/05-settlement-type.md) | cessão, front | — | mapeado | a definir |
| 06 | [Nome do CNAB na tela](tasks/06-cnab-name-on-screen.md) | cessão, BFF, front | decisão D4 | mapeado | a definir |
| 07 | [Filtro por identificador de contrato](tasks/07-contract-identifier-filter.md) | cessão, BFF, front | — | mapeado | a definir |
| 08 | [Genius: reenvio e logs de erro](tasks/08-genius-resend-and-logs.md) | cessão, westworld, listener | D12–D16 | mapeado (revisado 13/10) | a definir |
| 09 | [Lote automático da Voltis](tasks/09-voltis-automatic-batch.md) | cessão | configs do produto | aguardando dados | a definir |
| 11 | [Fechamento automático por horário de corte, com bypass](tasks/11-closing-by-cutoff-time.md) | cessão, BFF, front | 02, D8 | ideia; núcleo da 13 desde 04/11 | a definir |
| 10 | [Fluxo da Genius para a Dayvale](tasks/10-dayvale-administrator.md) | cessão, westworld | APIs Dayvale, TS-5207 | aguardando descoberta | a definir |
| 13 | [Absorver a liquidação do Mercato Libero](../vm-migration/tasks/13-mercato-libero-settlement.md) | cessão (do sistema em diante; a chegada dos dados fica com o time) | 11, D25 | cards com planos em `tasks/13-plan.md`; quase todos com branch enviada; TS-5620 em andamento; release única quando todos estiverem prontos (13/11) | a definir |
| 14 | [Esteira de baixa que não aguenta lote gigante](tasks/14-giant-batch-pipeline.md) | cessão, argocd | pré-requisito da migração da 13 | desenho da Fase 0 em `tasks/14-phase0-design.md` (12/11); teto em rodadas decidido; D39 aberta; sem card | a definir |

<!-- ws:items -->
| # | Tarefa | Card | Tipo | Responsável | Status |
|---|---|---|---|---|---|
| 01 | [Réplica de leitura no init do SQLAlchemy](tasks/01-read-replica.md) | TS-5279 | Tarefa | dev-ae95329f82 | concluída |
| 02 | [Dois modos de fechamento: por chave ou por proc_id](tasks/02-close-batch-by-proc-id.md) | TS-5435 | Tarefa | dev-ae95329f82 | concluída |
| 03 | [Fechamento de lote: mais rápido, sem espera e sem 429](tasks/03-async-closing-and-429.md) | TS-5377 | Tarefa | dev-ae95329f82 | concluída |
| 04 | [Performance das listagens de lotes](tasks/04-listing-performance.md) | TS-5733 | Melhoria | dev-ae95329f82 | a fazer |
| 05 | [Tipo de baixa na tabela de pagamentos](tasks/05-settlement-type.md) | TS-5734 | Melhoria | dev-ae95329f82 | a fazer |
| 06 | [Nome do CNAB na tela](tasks/06-cnab-name-on-screen.md) | TS-5735 | Melhoria | dev-ae95329f82 | a fazer |
| 07 | [Filtro por identificador de contrato](tasks/07-contract-identifier-filter.md) | TS-5736 | Melhoria | dev-ae95329f82 | a fazer |
| 08 | [Genius: reenvio e logs de erro](tasks/08-genius-resend-and-logs.md) | TS-5379 | Melhoria | dev-a0893bc9a2 | a fazer |
| 09 | [Lote de liquidação automático da Voltis](tasks/09-voltis-automatic-batch.md) | — | — | — | cancelada |
| 10 | [Fluxo da Genius para a Dayvale](tasks/10-dayvale-administrator.md) | — | — | — | a fazer |
| 11 | [Fechamento automático por horário de corte, com bypass](tasks/11-closing-by-cutoff-time.md) | — | — | — | cancelada |
| 12 | [Lotes reais: buscar os lotes antes dos valores](tasks/12-real-batches-before-values.md) | TS-5383 | Tarefa | dev-ae95329f82 | concluída |
| 13 | [TS-5624: tela de configuração do produto (Cessão e Liquidação) — plano de implementação](tasks/13-plan-tela-config-produto.md) | TS-5624 | Nova função | dev-ae95329f82 | concluída |
| 13 | [TS-5567: lote aberto como padrão (D34) — plano de implementação](tasks/13-plan-ts-5567.md) | TS-5567 | Melhoria | dev-ae95329f82 | concluída |
| 13 | [TS-5568: `POST /liquidacao/` no fechamento novo (rota única de fechamento) — plano de implementação](tasks/13-plan-ts-5568.md) | TS-5568 | Melhoria | dev-ae95329f82 | concluída |
| 13 | [TS-5569: scheduler da cessão em tabela — plano de implementação](tasks/13-plan-ts-5569.md) | TS-5569 | Nova função | dev-ae95329f82 | concluída |
| 13 | [TS-5570: fechamento automático por horário por produto — plano de implementação](tasks/13-plan-ts-5570.md) | TS-5570 | Nova função | dev-ae95329f82 | concluída |
| 13 | [TS-5571: aprovação de lote antes do corte da conciliação — plano de implementação](tasks/13-plan-ts-5571.md) | TS-5571 | Nova função | dev-ae95329f82 | concluída |
| 13 | [TS-5572: fechamento automático em tempo de execução no fluxo novo — plano de implementação](tasks/13-plan-ts-5572.md) | TS-5572 | Melhoria | dev-ae95329f82 | concluída |
| 13 | [TS-5583: fechamento de lote em duas colunas (gatilho × agrupamento) — plano de implementação](tasks/13-plan-ts-5583.md) | TS-5583 | Melhoria | dev-ae95329f82 | concluída |
| 13 | [TS-5584: Excel anexo gerado pela shared a partir de dados no envio de e-mails — plano de implementação](tasks/13-plan-ts-5584.md) | TS-5584 | Nova função | dev-ae95329f82 | concluída |
| 13 | [TS-5585: resumo diário dos lotes de liquidação por e-mail com Excel e aviso de horário depois do corte — plano de implementação](tasks/13-plan-ts-5585.md) | TS-5585 | Nova função | dev-ae95329f82 | concluída |
| 14 | [Esteira de baixa que não aguenta lote gigante](tasks/14-giant-batch-pipeline.md) | TS-5737 | Melhoria | dev-ae95329f82 | concluída |
| 15 | [Entender e resolver lotes de liquidação parados](tasks/15-ts-5150-plan.md) | TS-5150 | Bug | dev-ae95329f82 | a fazer |
| 16 | [Desenvolver rota para reprocessar pagamentos](tasks/16-ts-5151.md) | TS-5151 | Melhoria | dev-ae95329f82 | a fazer |
| 17 | [Investigar comportamento da geração de CNAB de liquidação](tasks/17-ts-5152.md) | TS-5152 | Melhoria | dev-ae95329f82 | a fazer |
| 18 | [Contrato com cedente concluído não sai de liberando por título sem callbacks](tasks/18-ts-5537.md) | TS-5537 | Bug | dev-ae95329f82 | concluída |
| 19 | [Documentação do fechamento de lotes de liquidação no repositório](tasks/19-ts-5566.md) | TS-5566 | Tarefa | dev-ae95329f82 | a fazer |
| 20 | [Impedir que lotes de liquidação vazios sigam na esteira](tasks/20-ts-5582-plan.md) | TS-5582 | Bug | dev-ae95329f82 | concluída |
| 21 | [Limpar os lotes de liquidação vazios que já existem](tasks/21-ts-5596-plan.md) | TS-5596 | Tarefa | dev-ae95329f82 | concluída |
| 22 | [Limpeza pós-deploy do fechamento de lotes de liquidação](tasks/22-ts-5612-plan.md) | TS-5612 | Tarefa | dev-ae95329f82 | concluída |
| 23 | [Operar liquidação de Omnis e Lemans 2 sem o Atlas](tasks/23-ts-5620.md) | TS-5620 | Nova função | dev-ae95329f82 | em andamento |
| 24 | [Fechar as parcelas restantes de contrato cancelado](tasks/24-ts-5748.md) | TS-5748 | Nova função | dev-ae95329f82 | concluída |
| 25 | [Baixa automática de parcelas de valor zero](tasks/25-ts-5749.md) | TS-5749 | Nova função | dev-ae95329f82 | concluída |
| 26 | [Fechar linha de agrupamento antigo não mistura origens](tasks/26-close-stale-grouping-line-mixes-origins.md) | TS-5873 | Melhoria | dev-ae95329f82 | a fazer |
| 27 | [Agendamentos por produto na aba Liquidação](tasks/27-product-schedules-settlement-tab.md) | — | Melhoria | dev-ae95329f82 | — |
| 28 | [Zeradas: buscar só o que mudou desde a rodada anterior](tasks/28-zero-installments-window.md) | TS-6054 | HotFix | dev-ae95329f82 | concluída |
| 29 | [Contagem do fechamento de lote fake com OFFSET 0](tasks/29-fake-batch-closing-count-offset0.md) | — | Bug | dev-ae95329f82 | — |
| 31 | [Zeradas: rodada agendada sem reler o dia anterior](tasks/31-zero-installments-window-no-reread.md) | TS-6115 | Melhoria | dev-ae95329f82 | a fazer |
| 33 | [B-R1: lista de pagamentos da linha do lote aberto em duas consultas indexadas](tasks/33-open-batch-row-payments-list.md) | TS-6122 | Bug | dev-ae95329f82 | — |
| 34 | [Soma dos lotes abertos pelo índice do lote, sem o cadastro (L2)](tasks/34-open-batch-sum-without-registry.md) | TS-6123 | Melhoria | dev-ae95329f82 | — |
| 35 | [D43: envio à administradora logo depois do commit e reenvio do lote parado](tasks/35-send-after-commit-and-stuck-batch-resend.md) | TS-6124 | Melhoria | dev-ae95329f82 | — |
| 36 | [D43: nova tentativa do pagamento que não entrou no lote aberto](tasks/36-open-batch-entry-retry.md) | TS-6125 | Melhoria | dev-ae95329f82 | — |
| 37 | [D43 passo 4a: rodada por horário só com lotes do dia com pagamento](tasks/37-scheduled-round-current-day-window.md) | TS-6126 | Melhoria | dev-ae95329f82 | — |
| 38 | [Lote do dia: o pagamento entra no lote aberto do dia de chegada](tasks/38-daily-open-batch.md) | TS-6127 | Melhoria | dev-ae95329f82 | — |
| 39 | [Lote do dia: marcação com data fecha um lote por dia de chegada](tasks/39-daily-batch-dated-closing.md) | TS-6128 | Nova função | dev-ae95329f82 | — |
| 40 | [D43 passo 2: conferência dos avulsos de hora em hora e diária](tasks/40-unbatched-payments-reconciliation.md) | TS-6129 | Nova função | dev-ae95329f82 | — |
| 41 | [D43 passo 4b: fechamento com os avulsos do dia e marcação de até 3 meses](tasks/41-closing-window-and-three-month-mark.md) | TS-6130 | Melhoria | dev-ae95329f82 | — |
| 42 | [D43 passo 4c: retardatário de remessa e guardas do vigente](tasks/42-late-shipment-payments-and-current-guards.md) | TS-6131 | Melhoria | dev-ae95329f82 | — |
| 43 | [D43: remessa automática com o duplicado fora do total e alerta de remessa presa](tasks/43-automatic-shipment-duplicates-and-stuck-alert.md) | TS-6132 | Melhoria | dev-ae95329f82 | — |
| 44 | [D43: troca de gatilho ou de agrupamento com avisos e fechar e trocar](tasks/44-trigger-or-grouping-switch-warnings.md) | TS-6133 | Melhoria | dev-ae95329f82 | — |
| 45 | [D43: lote que fica vazio vira descartado e travas do fechamento](tasks/45-emptied-batch-discarded-and-closing-locks.md) | TS-6134 | Melhoria | dev-ae95329f82 | — |
| 46 | [TS-5733 card 3: base dos totais guardados dos lotes de liquidação](tasks/46-settlement-batch-totals-base.md) | TS-6135 | Melhoria | dev-ae95329f82 | — |
| 47 | [TS-5733 card 4b: pagamentos do lote de arquivo grande com a consulta reescrita](tasks/47-large-file-batch-payments-rewrite.md) | TS-6136 | Melhoria | dev-ae95329f82 | — |
| 48 | [TS-5733 card 5: remessas do lote paginadas e números do arquivo indisponíveis](tasks/48-paginated-batch-shipments.md) | TS-6137 | Melhoria | dev-ae95329f82 | — |
| 49 | [TS-5733 card 6: totais guardados na listagem de lotes de cessão](tasks/49-assignment-batch-totals.md) | TS-6138 | Melhoria | dev-ae95329f82 | — |
| 50 | [TS-5733 card 7: cache da configuração nas rotas mais chamadas da API](tasks/50-config-cache-in-api.md) | TS-6139 | Melhoria | dev-ae95329f82 | — |
| 51 | [TS-5733 card 8: recarga manual do cache da configuração](tasks/51-config-cache-manual-reload.md) | TS-6140 | Nova função | dev-ae95329f82 | — |
<!-- /ws:items -->

## Fases propostas

A ordem prioriza o que tira carga do banco e o que causa erro em produção.
É uma proposta para discutir, não um compromisso.

0. **Antes de tudo (14/10):** 12 Lotes reais, lotes antes dos valores. A aba
   de lotes reais continua falhando em 19,5% das cargas mesmo com a réplica.
1. **Estancar a carga no banco**
   - 01 Réplica de leitura, com `statement_timeout` na conexão da réplica.
   - 02 Fechar por proc_id: além de corrigir o comportamento, elimina a
     consulta que mais consome o banco (88 h em 7 dias).
   - 04 Revisão das listagens junto com a DBA.
2. **Fechamento confiável**
   - 03 Fechamento mais rápido e assíncrono, sem 429 nem 500 por clique repetido.
   - 11 Fechamento por horário de corte, com bypass.
   - Bugs B1–B5 de [bugs-found.md](bugs-found.md).
3. **Acabamento da tela**
   - 05 Tipo de baixa, 06 nome do CNAB, 07 filtro por contrato.
4. **Integrações com as ADMs**
   - 08 Reenvio da Genius, 09 Voltis, 10 Dayvale.
5. **Absorver a liquidação do Mercato Libero (desde 04/11)**
   - 13 com a 11: o fechamento automático por horário de corte substitui a
     varredura do Rafael Frankl; a chegada dos dados fica com o time. O prazo
     é a saída dele.

## Glossário

- **Lote fake:** pagamentos já processados que ainda não têm
  `liquidacao_lote_id`. Não existe tabela; o agrupamento é calculado na
  consulta.
- **Lote real:** registro em `liquidacao_lote_processo`, criado ao fechar.
- **proc_id:** identificador de uma remessa (um arquivo ou envio do parceiro).
- **ADM:** administrador do fundo (Genius, Dayvale, BGT...), quem recebe o
  CNAB e devolve o retorno.
- **Conciliação:** checagem do lote contra o saldo da conta do fundo antes do
  envio à ADM.
- **Réplica de leitura:** cópia do banco atualizada com atraso pelo primário,
  que só aceita leitura.
- **Atraso de replicação (lag):** tempo entre o commit no primário e o dado
  aparecer na réplica.
- **p50 / p95:** metade / 95% das requisições terminam abaixo desse tempo.
- **504:** o BFF desistiu de esperar a cessão (o limite em produção é 120 s).
