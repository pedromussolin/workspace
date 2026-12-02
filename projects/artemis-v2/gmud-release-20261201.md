# GMUD — release de 01/12/2026 (liquidação: trava do lote aberto e baixas de R$ 0)

> **Status (02/12/2026):** criada no portal como GDM-378 (Mudança não programada), janela de 01/12
> das 18:30 às 19:00. Em produção desde ~19:13 de 01/12 (fim do rollout, Datadog); validação em
> [evidence/release-2026-12-01-validation.md](evidence/release-2026-12-01-validation.md).

Tipo: Mudança não programada

## Início / Fim

01/12/2026, das 18:30 às 19:00 (horário de Brasília).

## Summary

Liquidação: pagamentos entram mais rápido no lote e baixas de R$ 0 pela cessão

## Descrição

**Contexto**
- Desde 25/11 (release de 24/11), cada pagamento que entra no lote aberto trava a linha do lote com
  uma trava exclusiva até o fim do processamento: os pagamentos do mesmo fundo e produto entram um de
  cada vez. No produto 80 do Mercato Libero, a entrada ficou em ~70 pagamentos por segundo, com
  mediana de 0,9 a 1,0 s por pagamento (Datadog, evento "Entrada no lote aberto da liquidação
  concluída", de 25/11 a 01/12; antes de 25/11 o evento não existia).
- Em 01/12, dos 776 mil pagamentos do produto 80, 95% só entraram às 12:20, depois do e-mail "Valor
  Conciliado" das 11:20, que saiu incompleto. Em 17/11, com volume parecido, tudo terminou às 10:45.
  Nenhum pagamento se perdeu.
- Desde 24/11 o produto 15 saiu dos jobs da VM de automações (migração para a cessão): as parcelas
  sem nada a receber e as que ficam abertas em contrato cancelado deixaram de receber a baixa de
  R$ 0 que fecha a parcela.

**O que muda**
- **platform-cessao** ([PR #2831](https://github.com/Capitalis/platform-cessao/pull/2831),
  `release/20261201` → `master`):
  - a entrada do pagamento no lote aberto passa a usar a trava compartilhada (`FOR SHARE`): as
    entradas do mesmo lote não esperam umas pelas outras; o fechamento, a exclusão e a criação do
    lote seguem com a trava exclusiva e ainda esperam as entradas em andamento (TS-6011,
    [#2830](https://github.com/Capitalis/platform-cessao/pull/2830));
  - job de baixa das parcelas zeradas: às 15:30 de dia útil, fecha com baixa de R$ 0 as parcelas
    abertas do produto que não têm mais nada a receber, pelo mesmo critério do valor nominal atual
    do lake. Um agendamento por produto (4, 15, 80, 81 e 581), todos desligados (TS-5749,
    [#2828](https://github.com/Capitalis/platform-cessao/pull/2828));
  - job das parcelas restantes de contrato cancelado: às 15:30 de todo dia, fecha com baixa de R$ 0
    as parcelas abertas dos contratos que receberam o cancelamento no dia; aceita rodar um dia que
    faltou. Um agendamento por produto (4, 15, 80, 81, 581 e 1406), todos desligados (TS-5748,
    [#2829](https://github.com/Capitalis/platform-cessao/pull/2829));
  - os dois jobs leem a réplica (`statement_timeout` de 120 s) e publicam pela mesma porta do
    arquivo de liquidação (`publicar_pagamentos_liquidacao`), na fila `liquidacao_lote_celery`;
  - duas migrations encadeadas (`79a0e692d29b` e `3c6d1e8f5a27`) que só inserem os 11
    agendamentos desligados e o histórico de criação deles.
- **platform-cessao-argocd:** tag nova em `asgard-production` e `viva-production`.

**O que não muda**
- A rota de entrada da liquidação, as tabelas, os estados, os lotes e os e-mails da VM.
- Nenhum job liga sozinho: só o produto 15 é ligado depois do deploy. Os demais produtos seguem nos
  jobs da VM até migrarem.
- Sem variável de ambiente, fila, worker ou dependência nova.

**Há mudança no banco:** sim, só inserção: 11 agendamentos desligados e o histórico de criação
deles, nos dois ambientes; nenhuma tabela, coluna ou índice novo.

## Prioridade

High

## Link Tarefa

- TS-6011 (link no Jira da empresa)
- TS-5749 (link no Jira da empresa)
- TS-5748 (link no Jira da empresa)

## Há mudança no banco?

Sim

## Risco

**Médio.**
- **Fechamento esperando a trava** (com entradas chegando sem parar, o fechamento pode esperar a
  trava até o limite de 30 s, `FAKE_BATCH_CLOSING_LOCK_TIMEOUT_MS`) → o fechamento falha e tenta
  de novo → segura: os fechamentos do Mercato Libero rodam das 16:00 às 20:45, com pouca entrada;
  conferir em 02/12 se algum fechamento esperou a trava (passo 7).
- **Pods antigos e novos ao mesmo tempo durante o deploy** → os antigos pedem a trava exclusiva e
  os novos a compartilhada; o banco faz as duas se respeitarem, e o fechamento continua esperando
  as duas → sem efeito além de a entrada pelos pods antigos seguir lenta até saírem.
- **Deploy no meio de uma tarefa** → o pod que sai tem 30 s para terminar e depois é morto; a
  mensagem volta à fila (`acks_late`, confirmação só depois de processar) e o pod novo refaz;
  reenvio de pagamento é recusado pelo índice único (`hash_liquidacao`, `produto_id`) → segura:
  às 18:00 o arquivo do Mercato Libero do dia já entrou.
- **Deploy junto do fechamento das 18:00 do Mercato Libero** (produto 15 fecha por horário às
  16:00, 17:00, 18:00 e 20:45) → um fechamento interrompido volta à fila e o pod novo refaz, e
  refazer é seguro porque o fechamento só pega pagamento sem lote; com o beat reiniciando, o
  disparo atrasado em até 15 min ainda sai (`AGENDAMENTO_ATRASO_TOLERADO_SEGUNDOS`) → segura: trocar
  a tag só depois do "Fechamento de lotes por horário concluído" das 18:00 (passo 2).
- **Baixa de R$ 0 em parcela que ainda tem saldo** (critério errado) → a parcela fecharia sem
  receber → segura: o critério é o do lake; 13 e 8 casos testados contra Postgres; só o produto 15
  liga; enquanto o lote não vai para a administradora, o pagamento sai com
  `DELETE /liquidacao/pagamentos` por `proc_id`.
- **Consulta pesada na réplica** (no produto 4 a das zeradas levou ~1m52s na sandbox) → passa do
  `statement_timeout` de 120 s e a execução termina em falha, sem baixa → segura: o produto 4 fica
  desligado até medir na réplica.
- **Agendamentos no `viva-production`** → as migrations inserem lá as mesmas 11 linhas, com ids de
  produto do ambiente principal; a correspondência com os produtos de lá está a confirmar → segura:
  nascem desligadas e não se ligam no `viva-production`.

## Impacto

- **Operação do Mercato Libero:** os pagamentos do dia entram no lote mais cedo, e o "Valor
  Conciliado" das 11:20 sai completo. As parcelas zeradas e as de cancelamento incompleto do
  produto 15 voltam a ser fechadas, agora pela cessão, às 15:30.
- **Banco da cessão (nos dois ambientes):** 11 linhas em `agendamento` e 11 em
  `agendamento_alteracao`. Depois de ligado, cada execução grava em `agendamento_execucao` e as
  baixas entram como pagamentos de liquidação do produto 15. Nenhuma tabela, coluna ou índice novo.
- **Infra:** os jobs rodam no `worker`, que já consome a `liquidacao_lote_celery` nos dois ambientes;
  leitura da réplica uma vez por dia por job ligado.
- **Deploy:** sem indisponibilidade prevista; job de migration da cessão; sem variável nova.

## Plano de implantação

**Antes da janela**
1. Merge da PR #2831 (`release/20261201` → `master`) e espera da imagem `prod-<merge da #2831>`
   (passo "Build & Push" do GitHub Actions; o Semgrep e o deploy automático costumam falhar e não
   afetam a imagem).

**Janela (só a cessão)**
2. Depois do "Fechamento de lotes por horário concluído" das 18:00 no Datadog, um commit no
   `platform-cessao-argocd` com a tag nova em `asgard-production` e `viva-production`. Conferir com
   `git merge-base --is-ancestor` que a tag é o merge da #2831.
3. Conferir: job de migration concluído e o Alembic (o controle de versão do banco) em
   `3c6d1e8f5a27` nos dois bancos; pods prontos; a versão nova servindo no Datadog; nenhum erro novo
   na cessão.
4. Conferir: "Agendamentos despachados" no beat (o processo que dispara os agendamentos) no
   próximo :00 ou :30, sem "nao e agendavel".

**Depois**
5. Produto 15: achar as chaves de produção dos dois agendamentos (`GET /agendamento`; são
   diferentes das da sandbox) e ligar os dois (`PATCH /agendamento/<chave>`). Conferir a próxima
   execução às 15:30.
6. Cancelamentos do produto 15: rodar `POST /agendamento/<chave>/executar` com
   `{"payload": {"dia": "AAAA-MM-DD"}}` para cada dia de 24/11 até a véspera da ligação e conferir
   `agendamento_execucao.resultado`. As zeradas não precisam: a primeira execução já pega o que
   acumulou.
7. Manhã de 02/12, no Datadog: mediana do tempo de entrada do produto 80 (esperado abaixo de
   150 ms; antes, 0,9 a 1,0 s), hora em que 95% dos pagamentos entraram e se algum fechamento esperou
   a trava.
8. Produto 581: liga no dia em que a VM o tirar dos jobs dela. Produtos 4, 80, 81 e 1406: ficam
   desligados até migrarem.

## Plano de Rollback

- **Sem deploy, jobs:** desligar a linha do produto (`PATCH /agendamento/<chave>`, `ativo` falso).
  A trava compartilhada só volta com deploy.
- **Com deploy:** antes, desligar os agendamentos ligados; depois, a tag `prod-c6f88ce` em
  `asgard-production` e `viva-production`. A imagem anterior não conhece os jobs novos: uma linha
  esquecida ligada só grava uma execução com falha ("tarefa ... nao e agendavel") e não publica nada
  (`cessao/agendamento/service.py:151`). Com a trava exclusiva de volta, a lentidão do Contexto
  volta.
- **Banco:** a imagem anterior ignora as linhas novas, então a volta não pede downgrade. O
  downgrade, se preciso, é com a DBA e apaga os 11 agendamentos, as execuções e o histórico deles.
- **O que fica:** as baixas de R$ 0 já publicadas. As que ainda não foram para a administradora
  saem por `DELETE /liquidacao/pagamentos` com o `proc_id`; as que já foram seguem o estorno normal.

## Evidências de validação

- **Testes (01/12):** suíte da cessão no Docker com a mesma árvore de arquivos da
  `release/20261201` (`778889beb`): 6.790 passaram e 231 pulados (os testes de integração que pedem
  Postgres real), nenhuma falha. Por tarefa: TS-6011 com 98 testes de integração do lote aberto
  contra Postgres real; TS-5749 com 13 casos e TS-5748 com 8 casos da consulta contra Postgres
  descartável.
- **Medição da TS-6011 (Postgres real, 80 chegadas e um fechamento no meio):** com a trava
  compartilhada, 1,6 a 1,9 s e nenhum pagamento fora do lote; com a exclusiva, 4,0 a 4,3 s e 13 a 14
  pagamentos fora do lote.
- **Sandbox, TS-6011 (`sand-2477f53`, contém `96da3b815`):** 20 pagamentos de teste do produto
  584 (fundo 255) às 20:43 UTC: 20 entradas no lote aberto 50068, nenhum pagamento fora do lote;
  tempo de entrada com mediana de 125 ms, 95% abaixo de 257 ms e máximo de 270 ms; nenhuma nova
  tentativa por trava (`recuos_por_trava` = 0); nenhum erro na cessão.
- **Sandbox, jobs (`sand-c6c1054`, contém `6800f76d7` e `cbe8eca81`), produto 15:** zeradas às
  15:14:07 UTC e cancelamentos do dia 30/11 às 15:14:22 UTC, os dois em `sucesso` na fila
  `liquidacao_lote_celery`, com total 0 (nenhuma parcela a fechar nos produtos liberados da
  sandbox; a publicação da baixa está coberta pelos testes).
- **Produção hoje (`prod-c6f88ce`, Datadog, 6 horas até 20:40 UTC de 01/12):** ~300 mil entradas
  no lote aberto, mediana de 1,02 s e máximo de 4,4 s.
