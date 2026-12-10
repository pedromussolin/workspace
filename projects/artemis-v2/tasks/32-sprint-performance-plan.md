# Sprint de performance (até 15/12): plano de implementação (índice)

> Para quem executa: os três desenhos foram aprovados em 09/12, então os cards seguem do brief ao
> código sem parar no plano; param só onde o desenho manda (lista de rotas do cache, estudo da L4).
> Execução por agentes em worktree própria, um card por agente (`docs/conventions/agents.md`),
> revisão e merge pelo controlador. Briefs e entregas na pasta privada do projeto,
> `agents/sprint-20261209/`.

**Objetivo:** entregar nesta sprint os desenhos de performance da Artemis V2: a D43 (nova tentativa,
conferência dos avulsos e gatilhos de fechamento), o lote do dia e a TS-5733 (totais guardados e cache
da configuração), começando pela B-R1.

**Desenhos:** [04](04-hot-data-and-config-cache-design.md) (TS-5733, seção 10),
[13-d43](13-d43-retry-and-reconciliation-design.md) (seção 6),
[30](30-daily-open-batch-design.md) (seção 8). Decisões D43 a D46 em [decisions.md](../decisions.md).

**Por que vários planos:** os três desenhos somam 20 cards em quatro repositórios. Cada card entrega
software testável sozinho; este arquivo fixa a ordem, quem é dono de cada arquivo em cada onda, a fila
das migrations e o que sobe em cada release.

Código contra a cessão `origin/master` **be154bb6a** (08/12/2026).

## Condições para começar

1. ~~Aprovação dos três desenhos pelo Pietro~~: aprovados em 09/12, com os itens "[minha decisão]".
2. ~~Validação da D43 com o negócio~~: o código não espera (09/12, pergunta 2).
3. **DBA antes de produção** (não antes do código): seção 12 do 04 para o schema `totals` (P14), a
   migration do `dia` (P6) e o índice dos avulsos (P9).

## Restrições de todos os cards

- Migration existente nunca muda; a nova vai em sequência, com uma cabeça só no Alembic (fila abaixo).
- Lock: toda migration com `lock_timeout`; índice com `CREATE INDEX CONCURRENTLY IF NOT EXISTS`.
- Testes de integração no Postgres, no molde de `test_lote_aberto_integracao.py` (o CI da cessão não
  sobe Postgres): rodar local antes de entregar.
- Log é evento: mensagem fixa, o que varia no `extra`; um INFO por execução, um ERROR por item.
- Nomes em PT-BR na cessão, dizendo o processo; testes Python em inglês.
- Variável de ambiente só no Parameter Store; agendamento só pelo scheduler em tabela (TS-5569).
- Nada roda no banco a cada gravação de pagamento (23a); a gravação principal nunca espera a tarefa
  de cálculo nem falha por ela (04, objetivo 4).
- Front: brief pelo `templates/briefs/front-screen.md`, revisão por `review-screen` com agente novo.
- Alertas são internos, por monitor do Datadog (08/12, pergunta 6). O Pietro cria os monitores à mão:
  o MCP do Datadog aqui não grava. Cada card que cria evento entrega a definição do monitor.

## Os cards

P = número provisório até o `/card`. Horas: estimativa [H] do tempo do Pietro no card (brief,
revisão do diff, teste local, sandbox, PR e deploy); o código é dos agentes. Modelo: o mais leve que o
card permite, esforço padrão; sobe um nível se voltar com defeito que o agente devia ter pego.

| P | Card | Desenho | Repos | Depende de | Horas [H] | Modelo |
|---|---|---|---|---|---|---|
| P1 | **B-R1**: lista da linha do lote aberto em duas consultas indexadas (`UNION ALL`: lote pelo índice do lote, avulsos pelo índice parcial) e teto de 25 s em `/fake-batches/payments` | 30 4.6; 04 seção 10 | cessão | nada | 2 | sonnet |
| P2 | Card 1 da TS-5733: soma do lote aberto (L2) pelo índice do lote, sem a cadeia; mesmo critério na lista da P1 | 04 8.8 | cessão | P1 | 2 | sonnet |
| P3 | D43: envio logo depois do commit e reenvio do lote parado | 13-d43 5.3.1-5.3.3 | cessão | P2 (arquivo) | 3 | opus |
| P4 | D43: nova tentativa na entrada, eventos, aviso da D9, monitores de "esgotou" e "falha ao publicar" | 13-d43 5.1 | cessão | P3 | 3 | opus |
| P5 | D43 passo 4a: rodada por horário com a janela do dia corrente, só lotes `pendente` com pagamento | 13-d43 5.2.8 | cessão | P4 (arquivo) | 1,5 | sonnet |
| P6 | Lote do dia, cessão: migration do `dia`, entrada com interruptor, fechamento por dia, listagem e lista da linha (forma definitiva da P1) | 30 4.1-4.6, 8 itens 1-4 | cessão, front | P5, P14 (migration) | 5 | opus |
| P7 | Lote do dia, marcação por dia: prévia, pedido e job; duas rotas no BFF; diálogo, progresso e "tentar de novo" | 30 4.10 | cessão, BFF, front | P9 | 4 | opus |
| P8 | D43 passo 2: conferência de hora em hora e diária pelo agendador em tabela, com o rótulo na aba Liquidação | 13-d43 5.3.5-5.3.6 | cessão, front | P4 | 3 | sonnet |
| P9 | D43 passo 4b: fechamento e tela com a janela, marcação de até 3 meses, predicado único, índice dos avulsos | 13-d43 5.2 | cessão, BFF, front | P6 | 4 | opus |
| P10 | D43 passo 4c: retardatário com alerta, `fechando` como `fechada`, guarda do par, gancho, linha `origem:` sem pagamento de remessa | 13-d43 5.1.11, 5.3.7-8, 5.5.3-4 | cessão | P9 | 3 | sonnet |
| P11 | D43: remessa automática, duplicado fora do total e remessa presa com alerta | 13-d43 5.5.1-2 | cessão | P10 (arquivo) | 2 | sonnet |
| P12 | D43: troca de gatilho ou de agrupamento, com os avisos | 13-d43 5.6 | cessão, BFF, front | P20 (arquivo) | 3 | sonnet |
| P13 | D43: lote vazio pelo `descartado` e travas do fechamento | 13-d43 5.7-5.8 | cessão | P11 (arquivo) | 2 | sonnet |
| P14 | Card 3 da TS-5733: schema `totals`, interruptor, tabela de totais, listener, tarefa na réplica com a cerca pela geração (a de LSN não roda no Aurora, 10/12), conferência noturna, marca no fechamento do vigente, reenvio fechando o vigente antes | 04 8.3-8.7, seção 10 item 3 | cessão, argocd | aprovação | 5 | opus |
| P15 | Card 4 da TS-5733: invalidação nos caminhos da seção 5, carga inicial, leitura na L1 e na L3 pela D46 (d) | 04 8.2-8.7, 8.9 item 4 | cessão | P14 | 5 | opus |
| P16 | Card 4b: L3 do 1901, consulta reescrita (começa medindo a leitura em ordem) | 04 seção 10 item 4b | cessão | P15 | 3 | opus |
| P17 | Card 5: remessas do lote paginadas, escopo "indisponível" na L3 | 04 seção 10 item 5 | cessão, BFF, front | P15 (mesmo deploy) | 3 | sonnet |
| P18 | Card 6: totais dos lotes de cessão (L4), começando pelo estudo dos caminhos que o listener em `Contrato` não vê | 04 seção 10 item 6 | cessão | P14 | 4 | estudo sonnet, código opus |
| P19 | Card 7: cache da configuração na API (começa pela medição no DBM e pela lista de rotas, aprovada pelo Pietro) | 04 9.2 | cessão, argocd | nada | 3 | sonnet |
| P20 | Card 8: recarga manual do cache (rota, permissão `product-settings-cache:run`, botão, papel no Azure) | 04 9.3 | cessão, BFF, front | P19 | 3 | sonnet |

Total: ~64 h do Pietro, contra ~37 h que sobram da sprint (hoje à tarde e 10, 11, 14 e 15/12, a 8,8 h
por dia), antes do suporte. Tudo entra nesta sprint mesmo assim (09/12, pergunta 3).

**No Jira (09/12):** P1 TS-6122, P2 TS-6123, P3 TS-6124, P4 TS-6125, P5 TS-6126, P6 TS-6127, P7
TS-6128, P8 TS-6129, P9 TS-6130, P10 TS-6131, P11 TS-6132, P12 TS-6133, P13 TS-6134, P14 TS-6135,
P15 TS-5733 (o card que já existia, editado), P16 TS-6136, P17 TS-6137, P18 TS-6138, P19 TS-6139,
P20 TS-6140. Itens 33 a 51 deste projeto; o TS-5733 segue no item 04. Estimativas no Jira com a
folga de 20%.

## Raias e arquivos

Agentes em paralelo só com arquivos disjuntos. Quase tudo da D43, do lote do dia e da marca do P14
passa por `cessao/api/liquidacao/refact.py` (4.719 linhas): essa raia anda em fila.

| Raia | Dono de | Cards, em ordem |
|---|---|---|
| A, fechamento | `refact.py`, `cessao/tasks/liquidacao_lote.py`, `cessao/tasks/liquidacao.py`, `cessao/dataclass.py` | P1 → P2 → P3 → P14b → P4 → P5 → P6 → P9 → P10 → P11 → P13 |
| B, totais | módulos novos do `totals`; depois `cessao/api/liquidacao/repository.py`, `service.py`, `schemas.py`, `viewer.py` | P14a → P15 + P17 (cessão) → P16 |
| C, cache | `cessao/database/cache_configuracao.py`, `cessao/decorators.py`, `cessao/api/produto/viewer.py`, leituras migradas | P19 → P20 (cessão) → P12 (cessão) |
| D, telas | BFF e front de cada card, depois do contrato da cessão fechado no plano do card | P20, P17, P6, P9, P7, P12 (BFF e front) |
| E, estudos e L4 | `cessao/api/cessao/repository/cessao.py` | P18 (estudo já; código depois do P14) |

- **P14 em duas partes:** P14a (arquivos novos, raia B, já na onda 1) e P14b (a marca no fechamento
  do vigente em `refact.py` e o reenvio em `tasks/liquidacao_lote.py`, raia A, logo depois do P3).
  Uma branch só, continuada.
- **P8** (conferência) é módulo novo: entra na vaga da raia C na onda 3, depois do P3.
- `cessao/database/models.py`: P6 (o `dia` no vigente) e P13 (estados); o modelo do `totals` vai
  em arquivo novo. Os dois estão na raia A.
- Front: a tela "Fechar lotes" (P6, P9, P7, nessa ordem), a tabela de pagamentos e o diálogo de CNAB
  (P17) e a configuração do produto (P20, P12) são áreas separadas.

## Fila das migrations

Uma cabeça só. Cada card com migration sai da branch do anterior (empilhada por merge, como no
[13-plan](13-plan.md)) e a PR entra nessa ordem:

1. P14: schema `totals`, GRANT ao usuário da aplicação, interruptores e totais.
2. P6: `dia` no vigente, com `lock_timeout`.
3. P9: índice dos avulsos, `CONCURRENTLY`, a mesma definição de produção.

## Ondas

| Onda | Quando | Raia A | Raia B | Raia C | Raia D | Raia E |
|---|---|---|---|---|---|---|
| 1 | 09/12 noite e 10/12 | P1, P2 | P14a | P19 (medição) | | P18 estudo |
| 2 | 10 e 11/12 | P3, P14b, P4 | P15 + P17 cessão | P19 código, P20 cessão | P20 BFF e front | |
| 3 | 11 e 14/12 | P5, P6 | P16 | P8 | P17 BFF e front, P6 front | P18 código |
| 4 | 14 e 15/12 | P9, P10, P11, P13 | | P12 cessão | P9, P7, P12 BFF e front | |

No fim de cada onda: o controlador revisa, junta as branches e roda a suíte; o Pietro revisa o diff por
card e commita.

**Mudou em 10/12 (Pietro):** as ondas 2 a 4 saem juntas, com cada raia encadeada (o card seguinte sai
na hora em que o anterior entrega), e o controlador commita cada entrega depois da própria revisão e da
suíte; o Pietro revisa no PR da release. A raia A segue em fila no `refact.py`, salvo a P14b, que roda
junto com a P4 em funções diferentes. Feitos até 10/12: P1, P2, P3, P14a, P18, P19 e P20; a P14b ficou
de fora da P14 e entrou nesta leva.

## Releases (proposta)

- **B-R1 sozinha, já** (bug de produção: Bug, `intruder-issue-bug`, RTB): sandbox em 10/12 e
  produção em 11/12, com a P2 se der.
- **Release de 14/12:** P2, P3, P4, P5. Monitores dos eventos novos antes do deploy.
- **Release depois da DBA:** P14 → P15 + P17 (mesmo deploy, com aviso à operação: os lotes recusados
  inteiros passam a mostrar a recusa) → P16. Leitura dos totais desligada até a carga e a conferência
  baterem.
- **Lote do dia (P6) e a janela (P9):** sandbox com o interruptor ligado antes de produção; a ordem é
  migration, código desligado, ligar.
- Ordem de deploy de sempre: shared, BFF, front; o front só depois do BFF novo sem erro no Datadog.

## Casos que nenhum teste dos desenhos pega (Review Focus)

Cada linha vira teste no card dono:

1. **Deploy em rolagem com pods velhos fechando lote** (P14, P15): o pod velho não marca o total como
   velho. A leitura dos totais só liga com todos os pods no P14; teste: fechamento sem a marca seguido
   da conferência acusa e corrige.
2. **Lote com exatamente 20 e 21 remessas, com 0 remessas e com menos de 100 pagamentos** (P15): a
   regra da D46 muda no 21; a amostra de 100 não pode tratar um lote pequeno como "mais de 20".
3. **Réplica atrasada ou consulta cancelada pela recuperação** (P14): a tarefa desiste sem gravar total
   velho, e o lote fica "sem total" (soma na hora), nunca com o número errado.
4. **BFF velho recebendo o escopo novo** (P17): sem o parâmetro do front novo, a cessão devolve números,
   nunca `null` (o BFF de hoje recusa `null` num `float`, `schemas.py:283`).
5. **Virada do dia em Brasília no meio de um fechamento** (P6): pagamento das 23:59 e das 00:01 com o
   fechamento da linha do dia rodando; cada um no lote do seu dia (30, testes 1 e 3, mais este).

## Fora desta sprint

Já registrados como propostas para a próxima sprint (04, seção 10): plano da L4 em aberto,
`tem_pagamento` com `exists()`, índice `(liquidacao_lote_id, id)`, métricas da L3 uma vez por
abertura, bug do retorno por callback HTTP em dois commits; correção da L4 em aberto por fundo (card
próprio). A TS-6115 (rodada que não relê o dia anterior) não entra neste plano.

## Perguntas ao Pietro

1. **Aprovação dos desenhos 04, 13-d43 e 30, com os itens "[minha decisão]"?** Respondida em 09/12:
   aprovados os três, depois do resumo.
2. **Validação da D43 com o negócio:** respondida em 09/12: codar já; o código não espera o aceite
   (opção (a)).
3. **O que entra até 15/12:** respondida em 09/12, "Queria que tudo entrasse nessa sprint" (opção (c)).
   Com a aprovação, os agentes saem em paralelo pelas ondas acima, até 5 de cada vez.
