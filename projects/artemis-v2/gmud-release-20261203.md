# GMUD — release de 03/12/2026 (liquidação: retorno da ADM sem loop e zeradas na janela)

> **Status (03/12/2026):** criada no portal como GDM-385 (Mudança programada), janela de 03/12
> das 17:30 às 18:00.

PRs: #2838 (release/20261203 → `master`) e #2839 (release/20261203-sdbx → `sandbox`).

Tipo: Mudança programada

## Início / Fim

03/12/2026, das 17:30 às 18:00 (horário de Brasília). Executa o deploy: outro dev do time.

## Summary

Liquidação: retorno da administradora sem loop e baixa das parcelas zeradas

## Descrição

**Contexto**
- De 26/11, ~14h, a 03/12, entre 9h e 10h, o mesmo retorno de liquidação da Genius (lote de ~14
  mil pagamentos) foi reprocessado sem parar na fila `liquidacao_retorno_adm`: ~24 execuções por
  hora, ~600 por dia, 95% com erro, mediana de ~290 s cada, ~4 mil no total (Datadog, spans
  `listener_liquidacao_retorno_adm`; antes de 26/11, de 35 a 105 execuções por dia, de 0,3 s). Em
  03/12 houve 11 reinícios de pods do worker por falta de memória (OOMKilled), até a fila ser
  apagada à mão. A rejeição das liquidações recusadas fazia ~40 mil consultas e levava até 355 s,
  mais que o heartbeat do RabbitMQ (o sinal que mantém a conexão viva): a conexão caía antes da
  confirmação e a mensagem voltava para a fila.
- Desde 02/12, o job das parcelas zeradas (baixa de R$ 0 da parcela sem nada a receber) falha em
  todo dia útil nos produtos 15 e 581: a consulta lê todas as parcelas das cessões do produto
  (850.673 cessões no 15) e passa do limite de 2 min (execuções de 02/12 15:30 e 03/12 03:00). As
  parcelas zeradas desses produtos estão sem baixa desde a saída da VM de automações (24/11 no 15,
  30/11 no 581).

**O que muda**
- **platform-cessao** (release/20261203, PR #2838 para a `master`):
  - retorno de liquidação da administradora (TS-6051): a rejeição das recusadas lê o
    lote em blocos, sem uma consulta por pagamento (Genius e BGT); o retorno é gravado num commit
    só, e a baixa do lote e o aviso de falha saem depois dele; a reentrega de um retorno que já
    fechou o lote só confirma; erro no processamento volta uma vez e, se falhar de novo, o consumer
    publica a mensagem na fila nova `liquidacao_retorno_adm.dlq` (fila de mensagens com erro, sem
    consumidor). A `liquidacao_retorno_adm` continua igual, sem argumentos novos;
  - job das parcelas zeradas (TS-6054): olha só o que mudou desde a última execução com
    sucesso (pagamentos em lotes enviados e cessões criadas no período), com teto de 7 dias, em
    consultas pequenas; aceita uma rodada manual por período, usada para baixar o acumulado desde a
    saída da VM.
- **platform-cessao-argocd:** tag nova em `asgard-production` e `viva-production` (hoje as duas em
  `prod-89afecb`), num commit só.

**O que não muda**
- O critério das zeradas (o do valor nominal atual do lake), o horário (03:00 dos dias úteis) e os
  agendamentos ligados (15 e 581).
- A fila `liquidacao_retorno_adm` e a Lambda da Genius que publica nela; as tabelas, os estados e
  os lotes da liquidação.
- Sem migration, variável de ambiente ou dependência nova.

**Há mudança no banco:** não.

## Prioridade

High

## Link Tarefa

- TS-6051 (link no Jira da empresa)
- TS-6054 (link no Jira da empresa)

## Há mudança no banco?

Não

## Risco

**Médio.**
- **Deploy no meio de uma tarefa ou de um retorno** → o pod que sai tem 30 s e depois é morto; a
  mensagem volta à fila (`acks_late`) e o pod novo refaz; o retorno que já fechou o lote só
  confirma, e pagamento repetido tem o mesmo hash → segura: troca às 17:30, longe do pico dos
  retornos (14h), com a subida terminando antes do fechamento de lotes das 18:00, que já roda na
  versão nova (na sandbox, a troca de todos os pods levou ~5 min); as zeradas só rodam às 03:00.
- **Zeradas: a janela não vê a parcela cujo saldo zera depois do envio do lote nem a que tem o
  nominal alterado depois do cadastro** → ela fica aberta → segura: comparação única, depois do
  deploy, com a varredura completa na réplica; rodada completa semanal só se aparecerem casos.
- **Zeradas: recusa** (sem execução com sucesso, ou janela maior que 7 dias) → a execução termina
  em falha, sem baixa → segura: a rodada manual do acumulado no mesmo dia (passo 4) deixa a última
  execução com sucesso para a rodada das 03:00.
- **Zeradas: rodada de segunda do produto 15** (dois lotes, até ~168 mil pagamentos) → estimada em
  150 a 250 s a frio, contra o limite de 540 s da task; uma falha aumenta a janela seguinte → segura:
  acompanhar a duração nas primeiras segundas (resultado da execução no agendador).

## Impacto

- **Operação:** os retornos da administradora são processados uma vez; as parcelas zeradas do 15 e
  do 581 voltam a ser fechadas às 03:00, e o acumulado é baixado no dia do deploy.
- **Banco da cessão:** sem mudança de esquema; as baixas entram como pagamentos de liquidação dos
  produtos 15 e 581.
- **Infra:** RabbitMQ (vhost `/cessao`): fila nova `liquidacao_retorno_adm.dlq`, declarada pelo
  consumer, sem consumidor; leitura da réplica pelas zeradas em consultas de até 120 s (medidas na
  réplica: 4,4 s por bloco de 5.000 parcelas a frio, 2,3 s para o nominal zero de 1 dia).
- **Deploy:** reinício dos pods da cessão, sem indisponibilidade prevista; sem migration nem
  variável nova.

## Plano de implantação

**Antes da janela**
- Feito em 03/12, ~17:00: merge da PR #2839 (release/20261203-sdbx) na `sandbox` e tag
  `sand-8d44573` no `asgard-sandbox`; validação nas evidências.
- Merge da PR #2838 (release/20261203) na `master`; a tag a subir contém os commits das
  duas tarefas (`git merge-base --is-ancestor`).

**Na janela** (executa: outro dev do time)
1. 17:30: trocar a tag pela `prod-<sha>` do merge da #2838 em `asgard-production` e
   `viva-production` no `platform-cessao-argocd` (um commit) e sincronizar.
2. Conferir: pods `worker` e `liquidacao` novos em Running, sem reinício; consumers na
   `liquidacao_retorno_adm`; a `liquidacao_retorno_adm.dlq` criada, com 0 mensagens; a versão nova
   (`prod-<sha>`) no Datadog.
3. 18:00: "Fechamento de lotes por horário concluído" no Datadog, já na versão nova.
4. Rodada do acumulado das zeradas, uma execução por vez e em ordem de data, conferindo cada uma com `sucesso` e o
   evento "Baixa de parcelas zeradas publicada" com o total: `POST /agendamento/<chave>/executar`
   com `{"solicitado_por": "...", "payload": {"enviados_desde": "AAAA-MM-DD", "enviados_ate":
   "AAAA-MM-DD"}}` (sem `produto_id`, que vem do agendamento). Produto 15: 24–26/11, 27–29/11, 30/11
   e de 01/12 até agora (sem `enviados_ate`). Produto 581: de 30/11 até agora.

**Depois**
5. 04/12, 03:00: rodada agendada das zeradas do 15 e do 581 com `sucesso`.
6. Próximo retorno da Genius (chegam entre 10h e 18h, a maioria às 14h): span
   `listener_liquidacao_retorno_adm` (antes, ~290 s) e a `.dlq` sem mensagem.

## Plano de Rollback

1. Voltar a tag anterior (`prod-89afecb`) em `asgard-production` e `viva-production` e
   sincronizar.
2. A `liquidacao_retorno_adm.dlq` pode ficar (o código antigo não a usa); se tiver mensagens,
   guardar para análise.
3. Zeradas: sem dado a desfazer no banco; uma baixa indevida sai com `DELETE
   /liquidacao/pagamentos` pelo `proc_id`, enquanto o lote não vai para a administradora.

## Evidências de validação

- release/20261203, com as duas tarefas (`287148d49`): suíte inteira, 6.844 passam e 240 pulados,
  com uma falha fora do escopo (`test_criar_success[fydd]`, o teste baixa o WSDL do FYDD pela rede e
  recebe erro HTTP). Cópia da sandbox (`release/20261203-sdbx`): 7.509 passam e 241 pulados.
- TS-6051 (`9c68fd0a5`, depois da mudança da DLQ): suíte inteira, 6.814 passam e 231 pulados, com a
  mesma falha do FYDD; testes da contagem de consultas da rejeição (mesmo número com 10 e com 40
  pagamentos; antes, 31 e 121 na Genius), da ordem das gravações num commit só, da falha antes do
  commit, da falha ao disparar a baixa, da reentrega de recusa total e da publicação na `.dlq`.
- TS-6054 (`25251ec4c`; o último commit só troca o import do fuso nos testes): arquivos das
  zeradas, 58 passam (36 unitários e 22 de integração com Postgres); agendador, 103 passam; suíte
  inteira em `17adeb637`, 6.819 passam e 240 pulados, com a mesma falha do FYDD. Na réplica, a frio: bloco de 5.000
  parcelas em 4,4 s, nominal zero de 1 dia em 2,3 s, parcelas pagas de um lote em 93 ms, histórico
  do agendador em 0,2 s; antes, a consulta atual passava de 120 s.
- Sandbox, imagem `sand-8d44573` (03/12): todos os pods na versão nova; consumers da
  `liquidacao_retorno_adm` e da `.dlq` declarados sem erro. Mensagem de teste com lote inexistente:
  a primeira falha voltou para a fila (`destino=nova_tentativa`), a reentrega foi publicada na `.dlq`
  e confirmada (`destino=dlq`). Rodada manual das zeradas do produto 55 (lotes de 16/08 a 19/08):
  `sucesso` em 38 s, 48 parcelas baixadas, todas fechadas depois, nenhuma zerada aberta na janela.
