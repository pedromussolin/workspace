# Bugs encontrados no mapeamento

Achados durante o mapeamento de 05/10/2026 que ainda não têm tarefa. Cada um
diz como foi confirmado; ao virar tarefa, mover para `tasks/`.

## B1 — Filtro com mais de um status volta vazio

- **Onde:** BFF `src/modules/operations/liquidation_batches/business.py:240`
  manda `status=a,b` numa string só. A cessão declara `status` com
  `action="append"` (`cessao/api/liquidacao/viewer.py:174-180`), espera o
  parâmetro repetido e filtra `estado_atual IN ('a,b')`
  (`repository.py:685`, `966`).
- **Efeito:** escolher dois ou mais status na tela não traz nenhum lote.
- **Confirmado:** leitura do código dos dois lados.
- **Correção:** no BFF, um `("status", valor)` por status.

## B2 — Paginação instável em `pagamentos/query`

- **Onde:** o viewer lê `sort` mas não repassa
  (`cessao/api/liquidacao/viewer.py:1131-1144`); o repositório só ordena se
  houver `sort` (`repository.py:1094-1101`).
- **Efeito:** LIMIT/OFFSET sem ORDER BY; o Postgres não garante ordem, então
  linhas podem repetir ou sumir entre páginas.
- **Confirmado:** leitura do código.
- **Correção:** repassar `sort` e ter uma ordenação padrão com desempate por id.

## B3 — Cancelamento gravado como liquidação

- **Onde:** `atualiza_status_contrato_task`
  (`cessao/tasks/liquidacao_lote.py:151-227`) lê `tipo_liquidacao` com o tipo
  do model (`.columns(..., LiquidacaoPagamento.tipo_liquidacao)`), que devolve
  `EnumTipoRemessa.cancelamento`, e compara com a string `"cancelamento"`.
- **Efeito:** a comparação é sempre falsa; todo contrato vira
  `contrato_transacao` do tipo `liquidacao`, inclusive os cancelados.
- **Confirmado:** teste no SQLAlchemy 1.3.24 (a versão de produção) contra
  Postgres: o valor volta como `<EnumTipoRemessa.cancelamento: '0077'>` e
  `== "cancelamento"` dá `False`.
- **Correção:** comparar com `EnumTipoRemessa.cancelamento`. Avaliar se é
  preciso corrigir dados antigos.

## B4 — Lote fake visível que não fecha

- **Onde:** o fechamento exige o processo do contrato em `cadastrado`
  (`groups_pagamentos_aptos`, `cessao/database/models.py:6097`); a listagem
  fake não exige.
- **Efeito:** a linha aparece, o usuário clica em fechar e recebe 400
  "nenhum pagamento apto para liquidar".
- **Confirmado:** leitura do código. As ~3.300 respostas 400 do
  `POST /liquidacao/` em 30 dias vêm quase todas da varredura (3.274), que não
  passa pela tela; pela tela foram 4 em 7 dias. O bug existe, mas o impacto
  na tela é pequeno.
- **Correção:** alinhar o critério da listagem com o do fechamento, ou mostrar
  na linha por que ela não pode fechar.
- **13/10:** resolvido pela D9 (o fechamento deixa de exigir a cessão
  concluída), quando o P5 da tarefa 03 entrar.
- **Relacionado:** o status da linha fake é `min(estado_atual)` (ordem
  alfabética, `repository.py:933`), o que pode esconder pagamentos em
  processamento.

## B5 — Fechar lote não confere se o produto é do parceiro (segurança)

- **Onde:** BFF `POST /operations/liquidation/fake-batches/consolidate`
  (`src/modules/operations/liquidation_batches/viewer.py:324-359`) só checa o
  papel `liquidation-fake-batches:update`/`admin:update`. As listagens
  restringem aos produtos do parceiro; o fechamento não.
- **Efeito:** um usuário de parceiro com `update` pode fechar lotes de outro
  parceiro chamando a API direto.
- **Confirmado:** leitura do código.
- **Correção:** aplicar a mesma restrição de produtos das listagens.

## B6 — Baixa de um lote roda a cessão do produto inteiro

- **Onde:** `EstadoCallback.liberacao_processos`
  (`cessao/framework/liquidacao/estados_baixa.py:94-106`), na esteira de baixa
  do lote. Busca **todos** os `ProcessoEstado` do produto em `liberando` e roda
  a `ManagerCessao` sobre eles, dentro da task do lote.
- **Efeito:** a baixa de um lote faz trabalho de cessão sem relação com ele. O
  tempo da task cresce com o volume de cessões pendentes do produto, e uma
  falha nessa cessão cai no tratamento de erro da baixa (`:115-116`).
- **Confirmado:** leitura do código (achado da análise de 09/10). Custo em
  produção não medido.
- **Validar:** no Datadog, a duração dos spans de `esteira_baixar` que passam
  por `liberacao_processos` e quantos processos ela pega por execução.
- **Correção:** entender por que a cessão é liberada aqui (histórico ou regra
  de negócio) antes de mexer; se não houver motivo, mover para a esteira de
  cessão.

## B7 — Laço sem pausa na baixa do registro

- **Onde:** `EstadoBaixandoRegistro.aplica_transicao_estado`
  (`cessao/framework/liquidacao/estados_baixa.py:151-166`). Enquanto houver
  requisição de arranjo não registrada (`emissores/registro.py:98-104`), ele
  devolve o próprio estado com `is_estado_async() = False`. O laço da
  `ManagerBase.iniciar` (`cessao/framework/base.py:28-33`) repete na hora, sem
  pausa.
- **Efeito:** um `COUNT` atrás do outro no mesmo worker, dentro da mesma
  transação, até a contagem zerar. Se a requisição nunca for registrada, o
  worker fica preso.
- **Confirmado:** leitura do código. Não se sabe se acontece em produção: o
  emissor de registro não se aplica a produtos de arranjo
  (`registro.py:69-77`), então depende de existir requisição de arranjo
  pendente em lote de produto que usa registro.
- **Validar:** no Datadog, tasks `esteira_baixar` longas com muitas execuções
  da consulta de contagem.
- **Correção:** tratar o estado como assíncrono (pausa e retoma por
  callback ou reagendamento), ou limitar as tentativas.

## B8 — Status de contrato pode não ser gravado (corrida)

- **Onde:** `EstadoLiberar.aplica_transicao_estado`
  (`cessao/framework/liquidacao/estados_baixa.py:78-88`) enfileira
  `atualiza_status_contrato_task` (`:86`) **antes** de gravar o lote como
  `concluido` (`:87`). A task só grava `contrato_transacao` se todos os lotes
  do contrato estiverem `concluido` (`tasks/liquidacao_lote.py:209-214`).
- **Efeito:** se o worker pegar a task antes do commit, o lote ainda aparece
  como `liberado`, o contrato é descartado e nada tenta de novo. O contrato
  quitado fica sem o marco de liquidação, que é usado para permitir nova
  cessão do título, nas regras de duplicidade e na baixa do registro.
- **Confirmado:** a ordem está no código. Se acontece em produção, não foi
  medido.
- **Validar:** contar lotes `concluido` com contratos de parcelas todas
  fechadas e sem `contrato_transacao` de liquidação ou cancelamento.
- **Correção:** enfileirar depois do commit. Relacionado ao B3 (mesma task) e
  ao opcional O3 da [tarefa 03](tasks/03-closing-analysis.md).

## B9 — Parceiro sem `internal_id` enxerga todos os produtos (segurança)

- **Onde:** BFF `src/shared/repository/users.py:33-50` e
  `src/shared/business/users.py:128-131`. Para quem não é PLDR,
  `get_partner_internal_id_list` devolve `[]` quando falta `client_id`, ele não
  é inteiro ou nenhum produto tem `internal_id`. A busca de fundos vai sem
  `identificador_parceiro`, e a cessão só filtra com a lista preenchida
  (`cessao/api/fundo/repository.py:27`).
- **Efeito:** um parceiro com cadastro incompleto lista, fecha e consulta
  status de lotes de qualquer produto. Enfraquece o B5.
- **Confirmado:** leitura do código no code review da TS-5377 (14/10). Não se
  sabe se há usuários nessa situação.
- **Correção:** em `get_allowed_product_ids`, lista vazia para não PLDR vira
  `[]` (nenhum produto) ou 403, nunca busca sem filtro.

## B10 — Rotas de lote sem checagem de produto (segurança)

- **Onde:** BFF `liquidation_batches/viewer.py`: `delete_batch`,
  `get_payments_by_proc_id` (com `key`/`proc_id`) e
  `export_rejected_payments`.
- **Efeito:** parceiro com o papel certo exclui lote ou lê pagamentos de outro
  produto passando a chave ou o proc_id.
- **Confirmado:** leitura do código no code review da TS-5377 (14/10).
- **Correção:** a mesma restrição de produtos da listagem e do fechamento.

## B11 — Parceiro sem fundos recebe 500

- **Onde:** BFF `src/shared/business/users.py:136` lança
  `Exception("User has no associated products.")`.
- **Efeito:** vira 500 genérico. Depois da TS-5377 também atinge o consolidate
  legado e a rota de status, que a tela consulta em loop.
- **Confirmado:** leitura do código no code review da TS-5377 (14/10).
- **Correção:** responder 403.

## B12 — Acúmulo de liquidações ignora o estado da cessão (importante)

- **Onde:** `EstadoCadastrado.acumula_liquidacao`
  (`cessao/framework/liquidacao/estados_liquidacao.py:350`) chama
  `RepositoryLiquidacao.insert_pagamento_into_lote`
  (`cessao/api/liquidacao/repository.py:459-472`) em produto com
  `acumula_liquidacoes`.
- **Efeito:** o pagamento entra no lote vigente (lote real) assim que a
  liquidação vira `cadastrado`, sem checar a cessão. Ao fechar o vigente, o
  lote segue para a `esteira_baixar` e o arquivo pode ir para a administradora
  antes de a cessão terminar. Contraria a D9 revista (14/10): a listagem e o
  fechamento da TS-5377 exigem a cessão `cadastrado`, o acúmulo não.
- **Confirmado:** leitura do código. **Não confirmado:** quantos casos
  acontecem na prática (falta medir na réplica).
- **Correção:** só acumular quando a cessão estiver `cadastrado`; o resto fica
  sem lote, aparece na listagem fake e cai no fechamento novo. Muda o
  comportamento de todos os produtos que acumulam, então precisa de aval do
  negócio. Fica fora da TS-5377 (legado intocado). Ver
  [after-v2.md](after-v2.md#acúmulo-de-liquidações-e-a-cessão-b12).

## B13 — Repasse para a Genius usa só o primeiro arquivo do parceiro

- **Onde:** no modo repasse, o CNAB enviado à Genius vem de um único arquivo
  do parceiro. Na cessão, do anexo do **primeiro contrato** do lote, filtrado
  pelos contratos do lote (`geradores/remessa_genius.py:51-80`, `:95-135`). Na
  liquidação, do proc_id do **primeiro pagamento**, sem filtro
  (`geradores/cnab_500_liquidacao_genius.py:63-77`, `:132-175`).
- **Efeito (hipótese):** num lote com contratos ou pagamentos de mais de um
  arquivo do parceiro, a cessão deixa de fora os contratos que não estão no
  primeiro arquivo, e a liquidação manda o arquivo inteiro do primeiro proc_id,
  inclusive pagamentos que não são do lote, e não manda os outros.
- **Confirmado:** leitura do código (14/10/2026) e Datadog (15/10/2026): em
  30 dias, 3 nomes de arquivo foram enviados por 2 a 5 lotes de liquidação
  do mesmo fundo em segundos, todos com data anterior ao envio (arquivo do
  parceiro). Esses lotes concentram avisos de recusa sem pagamento
  correspondente. Ver
  [evidência](evidence/genius-resend-datadog-2026-10-15.md#2-mesmo-nome-de-arquivo-em-lotes-diferentes).
- **Validar:** contar lotes de fundos da Genius em modo repasse com mais de um
  proc_id (liquidação) ou com contratos de mais de um arquivo (cessão).
- **Relacionado:** [tarefa 02](tasks/02-close-batch-by-proc-id.md) (fechar
  por proc_id daria um arquivo por lote) e D3 (decidida em 13/10: um lote por
  proc_id e fundo).
- **Correção:** depende da validação; se existir, montar o arquivo a partir de
  todos os arquivos do lote ou fechar esses produtos por proc_id.

## B14 — Pagamento em trânsito muda de lote (corrida, importante)

- **Onde:** a liquidação commita `cadastrado` em `EstadoSalvo`
  (`cessao/framework/liquidacao/estados_liquidacao.py:319-329`) e só depois
  `acumula_liquidacao` põe o pagamento no vigente com
  `pagamento.liquidacao_lote = lote` (`cessao/api/liquidacao/repository.py:459-473`),
  um UPDATE por id sem `liquidacao_lote_id IS NULL`.
- **Efeito:** se um fechamento (novo ou legado) pegar o pagamento nesse
  intervalo, a atribuição seguinte o tira do lote fechado e o põe no vigente.
  O lote fechado fica vazio ou parcial, e pode já estar na esteira. Se o
  arquivo desse lote já tiver saído, o pagamento vai em dois arquivos
  (hipótese).
- **Confirmado:** leitura do código (20/10/2026, `f19ef2cef`). Só em produto
  com `acumula_liquidacoes`, durante remessa em processamento.
- **Validar:** consulta 3 de
  [attachments/sql/new_closing_pending_groups.sql](attachments/sql/new_closing_pending_groups.sql);
  lotes com `data_atualizacao` de pagamento posterior ao fechamento.
- **Correção:** atribuir ao vigente com UPDATE guardado (`IS NULL`) e conferir
  o rowcount, ou na mesma transação que grava `cadastrado`. Ver
  [03-post-production-cases.md](tasks/03-post-production-cases.md#3-corridas-com-outros-caminhos-que-fecham-lote).

## B15 — Lote vigente fechado e alimentado sem trava (corrida)

- **Onde:** a entrada no vigente lê sem `FOR UPDATE`
  (`repository.py:443-451`; `lock=False` em `:370-381`); o fechamento também
  (`service.py:1165-1184`: SELECT `fechado == False` e `save()`). Fecham
  vigente o fluxo novo, o `POST /liquidacao/` e o beat das 19h UTC
  (`tasks/liquidacao_lote.py:239-317`). A `esteira_baixar` não tem trava por
  lote (`tasks/liquidacao_lote.py:81-104`; idempotência só por
  `ja_enviado_ok`).
- **Efeito:** um pagamento entra num vigente já fechado e despachado e pode
  ficar fora do arquivo da ADM. Dois fechamentos simultâneos despacham o mesmo
  vigente, e dois workers podem gerar o arquivo (hipótese).
- **Confirmado:** leitura do código (20/10/2026). Herdado do legado.
- **Correção:** `UPDATE liquidacao_lote_vigente SET fechado = true WHERE ...
  AND fechado = false RETURNING`, `FOR UPDATE` na entrada e trava por lote no
  início da `esteira_baixar`.

## B16 — Exclusão de liquidação concorrente com fechamento

- **Onde:** a task de exclusão carrega os pagamentos, apaga e commita sem
  revalidar o lote (`tasks/liquidacao.py:137-155`). A validação roda antes,
  na rota (`validator.py:87-126`).
- **Efeito:** um pagamento recém-fechado é apagado do lote; o log da exclusão
  grava `liquidacao_lote_id` `None` (valor lido antes).
- **Confirmado:** leitura do código (20/10/2026). Rara.
- **Correção:** na task, `FOR UPDATE` nos pagamentos e abortar se o lote já
  não for nulo.

## B17 — Legado: limpeza do cache depois do commit derruba a esteira

- **Onde:** `create_by_originador` chama `fechar_liquidacao_lote_fake_cache`
  sem try/except depois do commit (`models.py:6115-6119`); um `KeyError` no
  `del` também é possível (`listeners.py:223-224`).
- **Efeito:** erro do Redis sobe antes de `_enviar_para_esteira`
  (`viewer.py:404`) e os lotes commitados ficam sem esteira.
- **Confirmado:** leitura do código (20/10/2026). O fluxo novo já isola isso
  (`refact.py:470-483`).
- **Correção:** o mesmo try/except do fluxo novo.

## B18 — "Erro na esteira 'NoneType' object is not iterable"

- **Onde:** `_existe_callback` itera `objeto_esteira.callbacks`
  (`framework/cessao/estados_cessao.py:80-89`), que é `None` por padrão em
  `TituloContrato` (`dataclass.py:96-108`). Dois caminhos montam o título sem
  callbacks: `liberacao_processos` (`framework/liquidacao/estados_baixa.py:96-104`), chamado no fim
  da baixa de qualquer lote, e `esteira_aditamento` (`tasks/cessao.py:49-54`).
  O `_trata_excecao` chama `_finaliza_esteira` de novo e levanta outra vez.
- **Efeito:** a liberação dos contratos `liberando` do produto é abortada e o
  contrato continua `liberando`. O lote em si segue.
- **Confirmado:** código (20/10/2026); Datadog: 19 ocorrências de 06/10 a
  19/10 no `platform-cessao-worker`. Não vem da TS-5377.
- **Validar:** stack trace (passa por `liberacao_processos` ou por
  `esteira_aditamento`?) e contagem de contratos `liberando` por produto.
- **Correção:** `callbacks` com lista vazia por padrão.
- **Revisão de 03/11/2026 (TS-5537):**
  - **[C, Datadog, 29 e 30/10]** O caminho é a `liberacao_processos`. O contrato fica em
    `liberando` enquanto o cadastro do cedente (`cedente_processo`) não chega a `concluido`
    (`EstadoLastreado.ja_liberado`). Quando chega, a liberação manda o contrato para
    `cadastrado`, o `_existe_callback` percorre `callbacks = None` e quebra; o tratamento de erro
    quebra de novo, o `ManagerCessao.iniciar` faz rollback e o laço para nos contratos seguintes.
  - **Origem [C, git]:** o `_finaliza_esteira` com o `_existe_callback` entrou na TS-187 (commit
    `2c8d2a1d7`, Lukas Freyta, PR #1798, 17/06/2025). A liberação é de 2020/2022 e nunca mandou
    `callbacks`. A escrituração e a liquidação já tratam `None` (`or []`); só a cessão não.
  - **[C, réplica, 03/11]** Contratos em `liberando` criados depois da TS-187: 10 do produto 15
    (Mercato Libero), de um cedente `concluido` desde 21/04/2025, presos por este bug; 89 do 15
    (7 cedentes) e 26 do 1670 (26 cedentes) esperam o cedente, parado em `conciliado`, e não são
    deste bug. 41 erros nos 30 dias que o Datadog guarda.
  - **Correção:** `or []` no `_existe_callback` da cessão. Antes da implantação, o time confirma
    que os 10 contratos podem ir para `cadastrado` na próxima baixa do 15.

## B19 — Remessa por proc_id não fecha quando o último a terminar é rejeitado

- **Onde:** só o estado `cadastrado` tenta fechar o lote
  (`framework/liquidacao/estados_liquidacao.py:342-358`); rejeitado e errado
  não chamam `lote_automatico`. O portão conta os processos terminais já
  commitados e só fecha se a conta bater o total do Redis
  (`database/models.py:5549-5583`). A rede de segurança (beat das 19h UTC,
  `backstop_por_proc_id`) só roda para produto com `baixa_por_agendamento`
  ligado (`tasks/liquidacao_lote.py:240-245`). Linhas da `master` `b15aa94`.
- **Efeito:** **[C]** se o último processo da remessa termina rejeitado,
  ninguém vê a conta completa e o lote fica fake até alguém fechar pela tela.
  **[H]** o mesmo vale quando os últimos cadastrados commitam juntos e cada um
  não vê os outros; validar comparando a ordem de término das remessas que
  não fecharam sozinhas. Não há log quando o portão não abre.
- **Confirmado:** réplica e Datadog (26/10/2026), produto da Dots: remessa
  de 6.972 com 6.808 cadastrados e 164 rejeitados, nenhum em processamento e
  nenhum lote. O último a terminar foi um rejeitado, 152 ms depois do último
  cadastrado. O produto está com `baixa_por_agendamento` nulo. No Datadog, só
  os três logs de entrada da remessa, sem erro de task.
- **Correção:** tentar o portão também ao terminar em rejeitado ou errado (o
  claim no Redis já evita fechamento duplo) e contar os terminais num contador
  do Redis incrementado depois do commit, em vez de contar no banco. Avaliar o
  backstop para todo produto com `fechar_lote_por_proc_id`.
- **Status (27/10):** fica para a migração do automático (fluxo novo só na tela); a remessa presa fecha pela linha `proc:` na tela.
- **Onde entra:** item 4 da [tarefa 02](tasks/02-close-batch-by-proc-id.md)
  (automático por proc_id), não no fechamento novo da TS-5377: este só aceita
  chave `origem:` (`api/liquidacao/refact.py:203-207`); a linha `proc` segue no
  legado (decisão de 13/10). O gatilho pode ir antes, sozinho.
- **Paliativo sem deploy:** ligar `baixa_por_agendamento` no produto (só o
  beat lê esse campo). Fecha às 19h UTC, depois do corte padrão da
  conciliação (14h BRT): o lote cairia na conciliação manual.

## B20 — Rotas do BFF sem o escopo do parceiro (já controlado no BFF)

- **Onde:** o BFF já lista essas rotas como pendentes no teste de arquitetura
  `tests/test_arch_partner_scope.py` (`PENDING_ROUTES`, teto que só desce; 87 em `bb877db`), com
  a nota de cada uma (pagamentos, exportações, saldo, extrato, CNAB, conciliação). Não é achado
  novo: em 27/10 eu o registrei sem ver essa lista.
- **Fase 2 (A2 do [plano](tasks/02-03-implementation-plan.md)):** o `DELETE /batches` passou a
  conferir o `product_id` e saiu da lista (teto 86). O `proc_id` da exclusão continua sem
  conferência própria. **[H]** A cessão filtra os pagamentos pelo produto e pelo proc_id, então
  o proc_id de outro parceiro não acharia nada; validar na rota de exclusão da cessão.
- **Resto:** segue a lista do BFF, fora desta tarefa.

## B21 — Lotes reais sem pagamento no produto 1505

- **Onde:** réplica, 27/10/2026, consulta 4 de
  [proc_id_batches_profile.sql](attachments/sql/proc_id_batches_profile.sql):
  2 dos 30 lotes do 1505 criados de 21 a 27/10 não têm nenhum pagamento.
- **Efeito:** **[C]** lote vazio na tela de lotes reais. **[H]** causas
  possíveis: exclusão de pagamento depois do fechamento (B16) ou lote criado
  sem a guarda do rowcount. Validar pela data dos lotes contra os logs de
  exclusão e de criação.
- **Correção:** depende da causa; a B16 (C3 do plano) cobre a primeira.

- **Revisão de 03/11/2026:** **[C, réplica]** de 21/10 a 03/11, 5 dos 93 lotes reais do 1505 e
  do 1637 não têm pagamento (1505: 23/10, 26/10 e 30/10; 1637: 28/10 e 29/10), e nenhum aparece em
  `liquidacao_processo_delete_log`. Não vem da exclusão (B16 nem B23): os lotes nascem vazios no
  fechamento automático por remessa, que é do legado. Fica para a migração do automático.

## B22 — Linha `proc:` que a tela não fecha (TS-5435)

- **Onde:** a regra de "fecha por remessa" é diferente nos dois lados (cessão `8873832dd`).
  - A listagem gera a chave `proc:` só pela flag `fechar_lote_por_proc_id`
    (`cessao/api/liquidacao/repository.py:588-617`).
  - O fluxo novo só aceita `proc:` com a modalidade `automatico_por_remessa`
    (`refact.py:785-790`). Essa modalidade exige também o `lote_liquidacao`
    (`cessao/database/enum.py:830`, mesma precedência da migration).
  - O front perdeu o caminho do consolidate e manda toda linha para a rota nova (front
    `bf378f60`).
- **Efeito:** **[C, código]** num produto com `fechar_lote_por_proc_id` ligado e
  `lote_liquidacao` desligado, a linha aparece com o botão Fechar. O clique dá 400 "A chave não
  corresponde à forma como este produto fecha lote.". Antes da TS-5435 essa linha fechava pelo
  consolidate.
- **Hoje:** **[C, réplica, 27/10 e 28/10]** os dois produtos com a flag (1505 e 1637) têm o
  `lote_liquidacao` ligado, e nenhum dos 156 produtos tem combinação solta das flags. Ninguém é
  afetado em produção. Na sandbox não sabemos (S14 de
  [testes na sandbox](tasks/02-03-sandbox-tests.md)).
- **Correção:** há três opções.
  - (a) A listagem lê a modalidade. Isso mexe no legado, que pelo reescopo de 27/10 fica como na
    `master`.
  - (b) A tela desabilita o Fechar quando a chave não bate com a modalidade.
  - (c) Só registrar, porque a combinação não existe e a D24 a resolve quando o legado migrar.

- **Revisão de 03/11/2026:** a correção vai pela listagem nova no `refact.py` (TS-5536), que
  calcula a chave pela modalidade, a mesma regra do fechamento. A listagem antiga não muda.

## B23 — Excluir uma linha pela tela apaga as remessas inteiras

- **Onde:** **[C, código, `feature/TS-5435-fechamento-por-proc-id`]** a tela manda os `proc_ids`
  da linha; o BFF chama `DELETE /liquidacao/pagamentos/async` uma vez por `proc_id`. A cessão
  busca os pagamentos só por `proc_id` e produto (`api/liquidacao/repository.py:194-252`), sem
  `liquidacao_lote_id IS NULL`, e o agrupamento por lote põe tudo no grupo 0
  (`tasks/liquidacao.py`, `agrupa_processos_por_lote`), que apaga sem validar.
- **Efeito:** excluir uma linha `origem:` apaga todos os pagamentos das remessas dela, de
  qualquer origem, fundo ou originador, inclusive os que já estão em lote real e foram à ADM.
  A liquidação é apagada de vez (cascata) e as parcelas são reabertas. Não há como desfazer.
- **Uso [C, réplica, 60 dias até 03/11]:** a tela apagou 5 pagamentos (19/10), nenhum em lote.
  Fora da tela (Atlas, recusa da conciliação, rota síncrona), 229.954 pagamentos em 10.334 lotes
  foram apagados com lote, o que pode ser o comportamento esperado desses fluxos (não avaliado).
- **Correção:** exclusão nova no `refact.py` (TS-5536): recebe a chave da linha, apaga só os
  pagamentos sem lote da linha (do dia mostrado, na linha `origem:`), pula liquidação em
  processamento ou com pagamento em lote e não roda junto com o fechamento da mesma linha.

## B24 — Redis de produção cheio descarta chaves (fase 0)

- **Onde:** Redis gerenciado da AWS `asgard-redis-production-01` (nós 001 e 002). **[H]** É o Redis da
  platform-cessao em produção (ambiente asgard); confirmar a variável no Parameter Store.
- **Efeito:** **[C, Datadog, `aws.elasticache.database_memory_usage_percentage` e
  `aws.elasticache.evictions`, 04/10 a 03/11/2026]** a memória chegou a 92–95% em 06 a 08/10 e
  em 14/10, e o Redis descartou ~19,7 milhões de chaves nesses dias (16,1 mi no 001 e 3,7 mi no
  002). Não houve descarte de 16/10 a 03/11, mas a memória chegou a 89% em 30/10. Chave com prazo
  de validade (trava, status e resultado do fechamento e da exclusão, caches do lote fake) pode
  sumir antes da hora.
- **Hoje:** os 284 fechamentos de 20/10 a 03/11 terminaram na primeira tentativa, sem trava
  perdida.
- **Mitigação no código (TS-5536):** a exclusão nova não depende do Redis para terminar (segue
  pelas guardas do banco e regrava o status); a tela trata o status que some. O fechamento ainda
  para ao perder a trava (fase 1).
- **Falta (infra):** ver a `maxmemory-policy` do grupo de parâmetros e o que enche o Redis nos
  picos (chaves por prefixo, tamanho), e decidir entre limpar, aumentar ou separar um Redis para
  travas.

## B25 — Pagamento entra em lote já enviado quando o vigente não é fechado (importante)

- **Onde:** `get_create_or_update_liquidacao_lote_vigente` reaproveita o vigente enquanto
  `fechado = false`, sem olhar o estado do lote (`api/liquidacao/repository.py:429-457`, em
  579ad13e3); o `POST /liquidacao/liquidar` envia o lote sem fechar o vigente
  (`api/liquidacao/validator.py:39-45` só confere se o lote existe).
- **Efeito [C, réplica, 06/11]:** 14 lotes dos produtos 1109 e 1373 receberam 10.562 pagamentos
  (R$ 10,9 mi) depois de concluídos, sem nenhuma atividade no log do lote depois da conclusão:
  4 lotes concluídos em 09/07 receberam 6.559 em 07/08; 8 lotes concluídos em 30/10 receberam
  3.944 em 05/11; 2 lotes receberam 59 pagamentos 6 s depois do envio (corrida, ver B15).
- **Quem envia [C, Datadog]:** os lotes de 30/10 saíram por `POST /liquidacao/liquidar` às
  20h32 UTC, chamado por pods com python-requests 2.28.2 (**[H]** Atlas/fetch-api).
- **Não é bug [C]:** nos outros ~2.000 lotes concluídos com vigente aberto dos oito acumulados
  fora do Mercato Libero, nada entrou depois da conclusão; a data de envio deles é uma data de
  referência (dia anterior, 12h), anterior à criação do lote. A primeira leitura de 06/11
  (pagamentos "depois do envio", centenas de milhões) comparava com essa data e estava errada.
- **Resposta do negócio (E2, 10/11):** o omnis (1109) **não envia lote à administradora**. O
  "Liquidar" só fecha o lote de baixa na própria cessão, para controle da carteira (o estoque é
  replicado de uma securitizadora parceira). A operação recebe os arquivos dela, sobe o lote pelo
  Atlas, fecha e corrige à mão a data do lote para o dia anterior (é a "data de referência, dia
  anterior" vista acima). No 1109, o B25 afeta só o controle interno: não há pagamento que deixou
  de chegar à administradora. **Resposta final (10/11):** o lemans_2 (1373) segue a mesma lógica,
  sem envio; os pagamentos que entraram em lote já liquidado têm volume muito pequeno e não têm
  impacto. As datas: a operação recebe todo dia os arquivos de liquidação do dia anterior, processa e
  volta a data para a data do arquivo (sempre o dia anterior).
- **Conclusão:** o B25 não tem impacto nos dois produtos; nada a corrigir nos dados. A guarda da D34
  evita que se repita. Com o Atlas descontinuado (D35), a troca de data precisa de outro caminho:
  o ideal é o lote já nascer com a data do arquivo.
- **Correção:** com a D34, a guarda da chegada (só entra em lote `pendente`) e o "Liquidar" que
  fecha o lote aberto antes de enviar (decisão 5 da proposta). Os afetados ficam como estão
  (resposta do negócio). Card TS-5573, que perde o objeto principal.

## B26 — Lotes vazios em todos os estados (sobras de correções direto no banco)

- **Efeito [C, réplica, 06/11, lotes criados nos últimos 60 dias]:** lotes sem nenhum pagamento:
  `errado` 10.293 (1145, 1472, 1505, 1571, 1637, 1703, 1901), `conciliacao_manual` 3.222 (713,
  1043, 449, 1505, 1637), `pendente` 1.319 (inclui 4, 80, 81, 1109, 1373), `liquidando` 433,
  `concluido` 96. Na fila manual, só 7 lotes do 1637 têm pagamento (226, R$ 47,3 mil); o resto
  está vazio.
- **Amostra [C, log do lote]:** lotes do 713 criados pelo SISTEMA em 22/09 às 00h17 de Brasília,
  já vazios; foram para `aguarda_conciliacao` e, às 14h01, a rotina de conciliação os mandou para a
  fila manual.
- **Causa [C, réplica, 07/11]:** não é o fechamento atual. Todos os pontos do código que criam
  lote descartam lote sem pagamento (`create_by_originador`, `refact.py` por chave e por remessa).
  Os vazios são sobras de três episódios corrigidos direto no banco, mais o vigente do acúmulo:
  - **1901, 12/09 23h03 a 13/09 8h34:** 10.247 lotes, um por pagamento; o envio à administradora
    falhou ("nome do arquivo de liquidação não está no padrão") e os pagamentos foram apagados: não
    existe mais pagamento criado nesse intervalo.
  - **713, 1043 e 449 (Voltis), madrugadas de 22 e 23/09:** 3.640 lotes, um por pagamento, criados
    ~3 s depois de cada pagamento virar `cadastrado` (fechamento na chegada). No mesmo dia os
    pagamentos foram movidos para os lotes por chave: os 3.189 pagamentos do 713 criados na rajada
    estão no lote concluído de 13h de 22/09 (1043: 13; 449: 8, iguais aos vazios da fila manual).
  - **Produtos com acúmulo (1109, 1373, 81...):** lote vigente `pendente` que nasce vazio ao
    reabrir; some com a TS-5567.
  - **Por que "direto no banco":** o log do lote não registra a saída dos pagamentos (só criação e
    roteamento), o código não tem caminho que desvincule pagamento, e a configuração desses
    produtos hoje é `manual` com `produto_config.data_atualizacao` de jul/2026 (713) ou anterior.
  - **Prova do lote com pagamento:** o roteamento da conciliação gravou `fundo_id` 120 ms depois
    da criação, e `LiquidacaoLoteProcesso.fundo` (`models.py:5975`) vem do primeiro pagamento.
- **Por que o 1901 fechou um lote por pagamento [C, código; H para a data da troca]:** o modelo nasce
  com `lote_liquidacao = True` (`models.py:1327`, fecha na chegada) e `baixa_por_agendamento = True`
  (`:1493`). Antes de 27/10 (`apply_closing_modality`), produto novo herdava esses valores; o 1901 foi
  criado em 10/09 e a rajada começou em 12/09. A flag foi desligada depois direto no banco
  (`data_atualizacao` igual à de criação). Proposta: produto novo nasce manual + por_chave, flags
  desligadas (D7 do plano da TS-5583).
- **Por que ficam presos na fila manual [C, código]:** `LiquidacaoLoteProcesso.fundo`
  (`models.py:5975`) faz `.first()` do primeiro pagamento e quebra no lote vazio. A rotina de
  conciliação captura o erro em `_agrupar_por_conta` (`cessao/tasks/conciliacao_liquidacao.py:70-97`)
  e manda o lote para a fila manual com `conta_vinculada_nao_resolvida` (o motivo dos vazios do 713).
  O "aprovar" (`cessao/api/liquidacao/service.py:501`) e a esteira (`cessao/tasks/liquidacao_lote.py:101`)
  montam o lote do mesmo jeito: a operação não consegue tirá-los da fila pela tela.
- **Prevenção (proposta):** limpeza com registro, guarda para lote sem pagamento não seguir na
  esteira, área administrativa no lugar de SQL para trocar configuração, e o resumo diário
  mostrando lotes vazios como alerta.
- **Por que importa:** o resumo da fila manual e o Excel listariam milhares de lotes vazios; o
  fechamento agendado pode criar mais. Limpar os pendentes antes de ligar o resumo.

## B27 — Esteira de baixa gira sem pausa enquanto o registro não termina

- **Onde [C, código, master `997817017`]:** `EstadoBaixandoRegistro` (`cessao/framework/liquidacao/estados_baixa.py`)
  devolve a si mesmo enquanto a baixa de registro não termina, e `is_estado_async` é `False`. O laço do
  `ManagerBaixa` segue girando, com um `COUNT` por volta (`cessao/emissores/registro.py`,
  `ja_feito_esteira_baixa`), até o registro terminar.
- **Efeito:** um worker fica ocupado e o banco recebe consultas repetidas durante toda a baixa de registro. Na
  esteira refact da TS-5737, com `acks_late`, a mensagem fica sem confirmação esse tempo todo; se passar do
  `consumer_timeout` do RabbitMQ, ela volta e a trava por lote segura a segunda execução.
- **Alcance:** só produtos com baixa de registro; nos 6 produtos do Mercato Libero o registro é `nao_aplica`.
- **Como confirmar:** um lote de produto com registro na sandbox, com a chave refact ligada; contar no log do
  Postgres os `COUNT` de `ja_feito_esteira_baixa` durante a baixa.
- **Correção proposta:** o estado pausa (`is_estado_async`) e o retorno do registro reenfileira a esteira, como o
  `liquidando` faz com a administradora. Achado pelo agente da TS-5737 em 17/11; vai para card da próxima sprint.

## B28 — Executar o resumo diário de novo no mesmo dia não reenvia e registra sucesso

- **Onde [C, código, cessão `release/20261124-sdbx` `5cc0da14b`]:** a chave de idempotência do e-mail é o dia
  mais o contador `reenvio` (`cessao/api/liquidacao/resumo_diario.py:64`). A execução manual
  (`POST /agendamento/<chave>/executar`, `cessao/api/agendamento/viewer.py:250`) usa o payload do agendamento,
  com `reenvio` 0. O shared descarta o pedido repetido pela chave, e mesmo assim a execução fica `sucesso` com
  `enviado: true`.
- **Efeito:** quem usa "executar agora" num dia em que o resumo já saiu vê sucesso e não recebe e-mail.
- **Como foi confirmado [C, sandbox, 23/11]:** duas execuções do dia com a mesma `dispatch_key` e um e-mail só;
  uma terceira com `payload {"reenvio": 1}` gerou chave nova e o shared registrou `sent=1`.
- **Correção proposta:** a execução manual soma 1 ao `reenvio` (ou usa a chave da execução), ou o resultado diz
  que o envio foi descartado como repetido. Card da próxima sprint.

## B29 — Lote aberto que perde todos os pagamentos continua aberto e some da tela

- **Onde [C, código, cessão `5cc0da14b`]:** o `DELETE /liquidacao/pagamentos` apaga os pagamentos e mantém o
  lote vigente aberto. A tela de fechamento monta as linhas a partir dos pagamentos, então o lote vazio não
  aparece. O descarte de lote sem pagamento só acontece na esteira de baixa
  (`cessao/tasks/liquidacao_lote.py:154`), na conciliação manual (`cessao/api/liquidacao/service.py:538`) e no
  script de limpeza. Ver B26.
- **Efeito:** um lote `pendente` sem pagamento fica esquecido. Pagamento novo da mesma chave entra nele, o que
  está certo; sem pagamento novo, só o script de limpeza o tira.
- **Como foi confirmado [C, sandbox, 23/11]:** lote 50048 (produto 35): 1 pagamento enviado e apagado
  (`liquidacoes_apagadas_quantidade: 1`); o vigente 1456 seguiu aberto e a tela não listou o lote.
- **Correção proposta:** o `DELETE` descarta o lote vigente que ficou vazio (`descartar_lote_sem_pagamento`,
  com origem própria), ou o script de limpeza passa a cobrir o vigente vazio. Card da próxima sprint.

## B30 — Lote de fundo que não está no produto fica fora da tela de fechamento

- **Onde [C, código, cessão `5cc0da14b`]:** o lote é criado com o fundo do contrato, mas a tela escolhe o fundo
  pela lista de `/fundo/produtos`, que só traz os fundos de `produto_fundo` (`cessao/api/fundo/repository.py:11-30`).
  Contrato de um fundo que não está em `produto_fundo` do produto gera um lote que ninguém consegue fechar
  pela tela.
- **Como foi confirmado [C, sandbox, 23/11]:** lote 50030 (produto 17), 3 pagamentos de contratos do fundo 16,
  que não está em `produto_fundo` do 17; o fundo não aparece na tela e o lote segue aberto.
- **Alcance [H]:** medir na réplica os lotes em aberto cujo par (produto, fundo) não está em `produto_fundo`.
- **Correção proposta:** decidir com o negócio entre a tela listar também os fundos dos lotes abertos ou a
  entrada no lote recusar contrato de fundo fora do produto. Card da próxima sprint.

## B32 — Fila padrão do Celery acumula mensagens que nenhum worker consome

- **Onde [C, código, cessão `c6f88ce39`]:** os workers sobem com `-Q` numa lista fixa de filas
  (`entrypoint.sh:51`) e nenhum consome a fila padrão `celery`. Task sem rota em `task_routes`
  (`cessao/app_factory.py:66`) vai para ela e nunca roda. Além disso, o beat acrescenta sozinho a
  `celery.backend_cleanup` (todo dia às 04:00), porque a cessão não tem result backend, e ela também cai na
  fila padrão.
- **Como foi confirmado [C, sandbox, 01/12]:** as tasks da TS-5749 e da TS-5748 nasceram sem rota; a execução
  manual ficou `pendente` até a rota entrar (`6800f76d7` e `cbe8eca81`). A varredura de presas marca a execução
  como `falha` depois de 2 h e não publica de novo.
- **Alcance [C, painel do broker, 01/12]:** mensagens paradas na fila `celery`: produção 1.862, staging 667,
  sandbox 577; o segundo ambiente de produção tem 1, que expira. O ritmo bate com uma por dia da
  `backend_cleanup`. **[H]** pode haver task de negócio antiga no meio: revisar o conteúdo em produção antes de
  purgar.
- **Correção proposta:** rotear ou desligar a `backend_cleanup`; estender o teste
  `test_toda_tarefa_agendavel_tem_fila_propria` a toda task registrada; purgar a fila por ambiente depois da
  revisão. Card da próxima sprint.

## B33 — Compromisso de saldo não registrado em lotes de 14 fundos

- **Onde [C, código, cessão `89afecbd3`]:** `registrar_compromisso_tolerante`
  (`cessao/shared/saldo_liquidacao/compromisso.py:59`) engole o erro e loga o aviso "Nao foi possivel registrar o
  compromisso de saldo do lote". O erro vem de `conta_conciliacao` (`compromisso.py:11-23`), que exige
  exatamente 1 conta vinculada no fundo.
- **Efeito:** segundo o comentário do código, o lote não é descontado do disponível da conta e "vira saldo
  fantasma para o próximo da conta".
- **Como foi confirmado [C, Datadog, 25/11 a 02/12]:** 416 avisos em 399 lotes, todos `ValueError` e
  `origem: sem_conciliacao`, em 14 fundos e 18 produtos. Os fundos com mais avisos: 3 (151), 36 (83), 506 (36),
  605 (30) e 704 (30). Na sessão de 01/12 o aviso tinha sido visto só no fundo 36.
- **[H]:** os fundos não têm conta vinculada cadastrada (zero, não duas). Validar na réplica: contas do tipo
  `vinculada` por fundo nesses 14 fundos. Com zero contas, o aviso é ruído; com duas ou mais, há risco de
  comprometer a conta errada.
- **Correção proposta:** depende da validação: cadastrar a conta, rebaixar o aviso quando o fundo não usa conta
  vinculada, ou tratar a duplicidade. Insumo da solução definitiva da esteira.

## B34 — Consultas do monitor e da Autocorreção passam de 3 minutos na réplica

- **Onde [C, repo de automações `87c3eb9`]:** a tela Tesouraria → Monitor de liquidações diárias
  (`Projetos/0. Front/main.py:2761`, `/liquidacoes`) e a Autocorreção, ambas com junção em `liquidacao_raw`.
- **Como foi confirmado [C, sessão de 01/12]:** em dia forte (01/12, ~776 mil pagamentos do produto 80), as duas
  consultas passaram de 3 minutos na réplica.
- **Correção proposta:** medir com `EXPLAIN` na réplica e recortar por `data_criacao` ou `proc_id`, que têm
  índice. Insumo da solução definitiva da esteira.

## B35 — Autocorreção roda sem log e a das 10h não reenvia o que chega depois

- **Onde [C, repo de automações `87c3eb9`]:** o botão do portal (`Projetos/0. Front/main.py:2926`,
  `/autocorrecao_mp`) dispara a Autocorreção como processo solto, sem log em lugar nenhum.
- **Efeito [C, sessão de 01/12]:** um fundo ficou em 94,3% (847.114 de 898.020 linhas); ~50,9 mil linhas do arquivo
  não chegaram à cessão, sem erro nas rotas de liquidação no Datadog. A Autocorreção rodada à mão à tarde
  reenviou ~52,4 mil linhas, e a fila da cessão zerou às 15:51.
- **[H]:** a rodada das 10h encerrou a conferência com a cessão ainda atrasada. Sem log, não há como provar.
- **Correção proposta:** log de cada rodada (início, fim, linhas reenviadas) no Datadog; reconferir depois da
  fila da cessão zerar. Insumo da solução definitiva da esteira (perdas da VM para a cessão).

## B36 — O Datadog não monitora a réplica

- **Onde [C, sessão de 01/12]:** o monitoramento de banco do Datadog cobre o primário da cessão, não a réplica.
- **Efeito:** a lentidão das consultas da VM e do monitor (B34) não aparece no Datadog.
- **Correção proposta:** ligar o monitoramento de banco na réplica. Insumo da solução definitiva da esteira.

## B37 — E-mail de processamento não soma o PPV do produto 15

- **Onde [C, repo de automações `87c3eb9`]:** `Mercato_Libero/Emails/Mail_Valores_Processados.py` não trata o
  PPV. O `Mail_Valores_Diários.py` ("Valor Conciliado", 11:20) extrai o PPV (`extrair_ppv`, linha 56), e a tela do
  monitor também o soma ao esperado.
- **Efeito:** a porcentagem do e-mail "Resultado do Processamento Diário" (9h a 11h) diverge da tela e do Valor
  Conciliado.
- **Correção proposta:** somar o PPV no e-mail de processamento, com a mesma consulta do Valor Conciliado.

## Menores

- `export_batches` no BFF está sem `self` (`business.py:326-328`); a rota
  `GET .../fake-batches/export` daria 500. O front não chama.
- `GET .../real-batches//statement` no BFF tem barra dupla no caminho; o
  front não chama.
- O BFF cria um `httpx.AsyncClient` novo a cada chamada à cessão, sem reuso de
  conexão (`src/services/platform_cessao/__init__.py:29-90`).
