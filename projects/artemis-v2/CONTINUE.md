Status: em andamento
Data: 03/12/2026
Tags: artemis, v2, liquidacao, continuar

# Continuar em outro chat

Leia antes: o `CLAUDE.md` da raiz, o `CLAUDE.md` desta pasta, a tabela de Tarefas do `README.md` e o `decisions.md`. Os valores reais (hosts, usuários de banco, nomes por trás dos análogos) estão no arquivo local `~/.config/workspace/private/artemis-v2.md`.

Este arquivo foi montado em 26/10/2026 a partir do status do `README.md` e do histórico de commits da pasta. O que aqui não está escrito, o README e o histórico não dizem: confira antes de afirmar.

## Onde parei

### 11/12/2026

**Passagem de chat (11/12, noite, P7 e tela única):** retomar pela passagem privada
`~/.local/share/workspace/projects/artemis-v2/HANDOFF-20261211-p7-tela-unica-e-release-sandbox.md`,
que substitui a de 11/12 (fim do dia).
- **Commitadas, fora da release:** P11 (TS-6132), BFF da P9 e da P17, front da P6 e da P17, cada uma
  com a suíte do agente passando e as telas revisadas por agente novo.
- **P7 (TS-6128) fica na sprint** (Pietro): marcar dias anteriores gera um lote por dia por padrão.
- **Tela única de lotes de liquidação por etapa:** desenho em andamento; o lote aberto de fundo com
  conciliação vai em dois passos, "Enviar para conciliação" e "Aprovar".
- **Cards da VM e do ML** (TS-5738, TS-5750 a 5755): concluídos com as estimativas como horas.

**Passagem de chat (11/12, fim do dia, release na sandbox):** retomar pela passagem privada
`~/.local/share/workspace/projects/artemis-v2/HANDOFF-20261211-release-sandbox-p10-e-raia-das-telas.md`,
que substitui a de 10/12.
- **Release 20261214, só as cópias da sandbox publicadas:** cessão com P1-P6, P8-P10, P12-P17;
  BFF e front com a recarga do cache e a troca do fechamento (TS-6140 e TS-6133). Suítes sem falha.
- **Busca no diálogo de CNAB:** no lote de uma remessa por pagamento, só o `proc_id` inteiro (Pietro).
- **Falta:** P11, P7 e a raia das telas (BFF e front de P6, P9, P17 e o front da P8).

### 10/12/2026

**Passagem de chat (10/12, fim da tarde, fila da sprint):** retomar pela passagem privada
`~/.local/share/workspace/projects/artemis-v2/HANDOFF-20261210-fila-da-sprint-sete-entregas.md`,
que substitui a de 10/12 à tarde.
- **Ondas 2 a 4 juntas (Pietro):** entregues e commitadas (local, sem push) P14b (TS-6135), P15
  (TS-5733), P4 (TS-6125), P5 (TS-6126), P12 na cessão e no BFF (TS-6133) e P13 (TS-6134), cada uma
  com a suíte inteira passando; o controlador commita sem a revisão do Pietro até 15/12.
- **Réplica:** os avulsos do dia da rodada por horário caíram de 255 s para 0,7 s no produto 80.
- **Release da sandbox:** P4, P5, P14b e TS-6133 entram na release dos PRs ainda abertos.

**Passagem de chat (10/12, tarde, performance):** retomar pela passagem privada
`~/.local/share/workspace/projects/artemis-v2/HANDOFF-20261210-release-sandbox-cerca-pela-geracao.md`,
que substitui a de 09/12.
- **Release 20261214 na sandbox [C]:** uma release só, sem PR para a master até a validação, com
  P1, P2, P3, P14, P18, P19 e P20 (TS-6122, 6123, 6124, 6135, 6138, 6139 e 6140). PRs de cessão,
  BFF e front abertos, à espera do merge.
- **Cerca pela geração [C]:** a réplica de produção é Aurora PostgreSQL 17.9 e recusa as funções de
  posição do WAL (consultas de 10/12); a cerca de LSN do desenho 04 derrubaria todo cálculo. A
  TS-6135 e a TS-6138 passaram a ler a geração do total no mesmo comando de cada bloco.
- **Revisão DBA da TS-6135:** dois revisores, duas rodadas, veredito "produção com mudanças"; o
  parecer consolidado vai para a DBA (usuário da réplica, dono do schema `totals`).
- Faltam 13 cards do plano 32 (P4 a P13, P15 a P17).

### 09/12/2026

**Passagem de chat (09/12, tarde, performance):** retomar pela passagem privada
`~/.local/share/workspace/projects/artemis-v2/HANDOFF-20261209-d46-decidida-plano-da-sprint.md`,
que substitui a de 08/12 (noite) e traz o que sobrou da de 02/12.
- **D46 (d):** a L3 lê o lote e a recusa da administradora do raw do lote; nada novo no total nem na
  tarefa; teto de 25 s; o 1901 ganha a consulta reescrita nesta sprint (card 4b). Medições em
  `evidence/l3-datadog-2026-12-09.md` e `evidence/l3-replica-2026-12-09.md`.
- **D44:** renegociação, recompra e aditamento ficam como estão; só a liquidação comum muda.
- Respostas de 08/12 aplicadas nos desenhos 04, 13 e 30. Nenhum card nem código ainda.

### 08/12/2026

**Passagem de chat (08/12, 21h, TS-6098 em produção):** retomar pela passagem privada
`~/.local/share/workspace/projects/artemis-v2/HANDOFF-20261208-ts6098-producao-rodada-0300.md`,
que substitui a das 13h (frente das zeradas).
- **Hotfix em produção [C]:** `prod-be154bb` desde 20:36 (GDM-388), com o limite, o timeout da
  consulta, o bloco e a fatia vindos de quatro variáveis lidas pelo `CessaoConfig` (só no
  Parameter Store). A sandbox foi validada antes.
- **Rodada manual de 07/12 em produção [C]:** sucesso em cerca de 10 min; 5.866 zeradas publicadas,
  23.710 pagas conferidas, 560 s de leitura.
- **Risco das 03:00 de 09/12 [H]:** a janela agendada começa um dia antes da última rodada com
  sucesso, então relê 07/12 inteiro e soma 08/12; pode passar do limite de 1.080 s. O usuário
  decidiu não mexer agora e ver o resultado de manhã; se falhar, sobe o limite para 1.500 s pela
  variável e reinicia os workers.
- **Card proposto:** a rodada agendada não reler o dia que a anterior já cobriu (próxima sprint).

**Passagem de chat (08/12, noite, performance):** retomar pela passagem privada
`~/.local/share/workspace/projects/artemis-v2/HANDOFF-20261208-totais-sem-gatilho-e-lote-do-dia.md`,
que substitui a de 02/12.
- **TS-5733:** sem gatilho no banco (23a). Totais do lote fechado calculados depois do fechamento e
  lote aberto somado na hora (`tasks/04-hot-data-and-config-cache-design.md`); revisão pesada
  aplicada. As respostas 26 a 29 ainda não estão no texto.
- **D43:** revista com as respostas de 07 e 08/12 e os casos dos gatilhos de fechamento; padrão do
  fechamento passa a ser "o dia" (`tasks/13-d43-retry-and-reconciliation-design.md`).
- **Lote do dia:** desenho novo, `tasks/30-daily-open-batch-design.md`. Faltam as respostas 30 e 31.
- **D44** (renegociação, recompra e aditamento): ficam como estão (09/12); **D45**:
  `descartado`.
- Tudo entra nesta sprint; nenhum card nem código ainda.

**Passagem de chat (08/12, 13h, zeradas do 80):** retomar pela passagem privada
`~/.local/share/workspace/projects/artemis-v2/HANDOFF-20261208-zeradas-80-limite-ts6098.md`.
Ela substitui a de 03/12, que foi encerrada.
- **Zeradas do 80 falhando [C]:**
  - a rodada das 03:00 de 08/12 caiu em 275 s, com o statement timeout de uma consulta;
  - a rodada manual de um dia (07/12) caiu em 581 s, com o `SoftTimeLimitExceeded` do limite de
    540 s;
  - as zeradas do 80 estão sem baixa desde 07/12 às 03:00;
  - o limite está fixo no código e a janela manual só aceita dias inteiros, então a recuperação
    depende de um hotfix.
- **TS-6098** (criado em 07/12 como melhoria fora da sprint) vira bug de produção nesta sprint.
  Um agente vai desenhar a solução a partir do brief privado `agents/brief-solucao-zeradas-80.md`.
- **Fechado da passagem de 03/12:**
  - **limpeza das branches e worktrees** da TS-6051, da TS-6054 e da release de 03/12;
  - **cards da revisão da TS-6051:**
    - TS-6106: nova tentativa pela contagem de falhas, com alerta na `.dlq`;
    - TS-6107: rejeição com contrato e parcela repetidos;
  - **15 e 581:** acumulado resolvido em 04/12;
  - **EC2 de automações:** conferida, com P3 a P8 desligados;
  - **GMUD:** GDM-385 em ordem.
- **Chat de 07/12:**
  - **lotes:** os 4 lotes fechados sem envio foram reenviados (TS-6089);
  - **cards concluídos:** TS-6088, TS-6089 e TS-6091;
  - **TS-5150:** recebeu a descrição.

### 03/12/2026

**Passagem de chat (03/12, 19h20, validação de 04/12):** retomar pela passagem privada
`~/.local/share/workspace/projects/artemis-v2/HANDOFF-20261203-validacao-deploy-0412.md`.
- **Release de 03/12 em produção desde 17:55:** TS-6051 (loop da fila de retorno da
  administradora) e TS-6054 (zeradas pela janela), com a imagem `prod-e83e088` em asgard e vivo.
  Rollback: `prod-89afecb`. A GMUD é a GDM-385.
- **Conferido no Datadog:**
  - todos os pods na versão nova, com consumers da fila e da `.dlq`;
  - fechamento das 18:00 na versão nova;
  - retorno real às 18:45: dois lotes, cada um processado uma vez, em até 0,8 s (antes, ~290 s);
  - nenhum erro novo.
- **Cards:** os dois em Concluído, com as horas lançadas.
- **Falta:** a rodada do acumulado das zeradas (passo 4 da GMUD) e a rodada agendada com `sucesso`.

**Produto 80, o último do Mercato Libero, virou para o fluxo novo em 03/12** (feito em outro chat;
as validações estão na mesma passagem, frente 3):
- **Cessão [C]:** gravada às 18:38 pelo script privado de migração (agora com o produto obrigatório) e conferida na réplica:
  - gatilho `agendado`;
  - fechamento do 80 ativo às 16:00, 17:00, 18:00 e 20:45 dos dias úteis;
  - cancelamentos incompletos ativos às 15:30;
  - zeradas inativas na virada; foram ligadas depois, às 19:33 (abaixo).
- **VM [C]:** commit `7c8751d` do repo de automações, com o 80 em `PRODUTOS_MIGRADOS`.
  - A VM recusa o upload de produto migrado.
  - As linhas de fechamento, zeradas e afins foram desligadas no front de operações; falta conferir as linhas abaixo da 16ª.
- **Parser [H]:** a chave do 80 foi ligada, segundo o outro dev. Só se prova quando chegar arquivo.
- **Validar em 04/12:**
  - o fechamento das 20:45 de 03/12;
  - a entrada pelo parser (~05:00), sem o log de produto inativo;
  - o lote aberto, os cancelamentos das 15:30 e o fechamento das 16:00 (o 80 é o de maior volume);
  - a diferença publicado × entrou no lote (D9).

**Zeradas do 4, do 81 e do 80 ligadas em 03/12 [C]** (outro chat; substitui a ponta solta das zeradas sem dono):
- **Ligação:** com a TS-6054 em produção, as três foram ligadas às 03:00 dos dias úteis.
  - Conferido na réplica: as dos cinco produtos (4, 15, 80, 81 e 581) estão ativas.
  - A próxima rodada é em 04/12 às 03:00.
- **Acumulado antes de ligar**, com o script privado novo de rodada manual (a rodada manual funciona com o agendamento inativo):
  - 4, desde 01/12: `sucesso` em 117,6 s, 1.972 publicadas, todas no lote aberto;
  - 81, desde 01/12: `sucesso` em 82,9 s, 333 publicadas, todas no lote aberto;
  - 80: rodadas de 02/12 e de 03/12 disparadas às 19:33, ainda em "executando" às 19:35.
- **Tempo medido** (simultâneas, cache frio): 1,3 ms por parcela no 4 e 0,6 ms no 81.
- **Risco do 80 [H]:**
  - O volume é de 308 mil a 833 mil parcelas por dia.
  - A janela de 04/12 03:00 cobre 02/12 e 03/12 (~725 mil parcelas) e pode passar dos 540 s.
  - Se falhar, não baixa nada e a janela cresce até o teto de 7 dias. Nesse caso, card para a próxima sprint: subir o limite ou dividir a rodada.
- **15 e 581:** ainda sem nenhuma rodada com sucesso. Sem o acumulado deles (passo 4 da GMUD, pelo mesmo script), a rodada das 03:00 desses dois recusa e não baixa nada.

**Passagem de chat (03/12, 14h26, TS-6054, GMUD e deploy das 18:00):** retomar pela passagem privada
`~/.local/share/workspace/projects/artemis-v2/HANDOFF-20261203-ts6054-revisao-gmud-deploy.md`.
Ela substitui a de 02/12 de validação e vazios do 1043.
- **TS-6054 (item 28):** a correção das zeradas pela janela foi implementada e testada por um
  agente. Está sem commit e ainda falta a revisão.
- **Deploy:** um só, às 18:00 de 03/12, com a TS-6051. O rascunho da GMUD está na pasta privada.
- **Item 29** (contagem com `OFFSET 0`) foi criado para a próxima sprint. As decisões estão no
  `decisions.md`.

**Produtos 4, 81 e 1406 validados no fluxo novo:** **[C]** no Datadog (logs da cessão, horário
de Brasília) e pela tesouraria, segundo o Pietro.
- **Parser:** 4 às 05:03–05:48 e 81 às 05:23–07:04. O 1406 ficou de fora de manhã: a chave do
  produto no parser estava desligada e os 6 arquivos NPL de 02/12 foram ignorados. O outro dev
  ligou e reprocessou às 11:05–11:10 (4.513 linhas: 387 parciais e 4.126 totais; os totais
  esperam 35 min na fila de atraso do parser, por desenho).
- **Lote aberto** ("Entrada no lote aberto da liquidação concluída"): 1406 com 4.451 às
  11:05–11:46, nenhum sem lote. O 4 teve 63 sem lote às 05:43 por trava (`lock_timeout`).
- **EC2 de automações:** não mandou 4, 81 nem 1406 às 08:00–10:00 nem às 16:00; o 80, de
  controle, chegou normal (2.908 entradas às 16h).
- **Cancelamentos das 15:30** ("Baixa de cancelamentos incompletos publicada"): 81 com 22
  parcelas de 2 contratos; 4 e 1406 com 0.
- **Fechamento das 16:00** ("Fechamento de lotes por horário concluído"): o 4 fechou 21 lotes e
  levou os 63 sem lote; 81 e 1406, 6 cada; 0 falhas; 5 a 6 min (já houve 8 min em 01/12).
- **[H] Diferença publicado × entrou no lote:** 4 ~1.800 (8,5%), 81 ~1.200 (3,2%), 1406 62
  (1,4%). Hipótese: regra D9 (cessão do contrato não `cadastrado`). Validar com uma consulta na
  réplica, se a conferência da tesouraria não cobriu os valores.
- As rodadas das 17:00, 18:00 e 20:45 de 03/12 não foram conferidas.

### 02/12/2026

**Passagem de chat (02/12, 21h20, validação da release e vazios do 1043):** retomar pela passagem
privada `~/.local/share/workspace/projects/artemis-v2/HANDOFF-20261202-validacao-release-vazios-1043-zeradas.md`.
- **[C] Release:** TS-6011 validada e TS-5748 com `sucesso`. As zeradas do 15 e do 581 falharam às
  15:30 por tempo limite (`agendamento_execucao` na réplica) e vão falhar às 03:00 pelo mesmo
  motivo. Evidências em `evidence/release-2026-12-01-validation.md`.
- **[C] Linha `origem:*:1043:457:209`:** os 176 lotes `pendente` vazios com vigente aberto foram
  descartados às 21:12 por SQL avulso. Falta pedir o fechamento na tela.
- **3 perguntas sem resposta:**
  - desligar as zeradas do 15 e do 581;
  - criar os cards: zeradas pela janela, contagem com `OFFSET 0` e origem dos vazios;
  - encerrar a passagem de 01/12.

**Passagem de chat (02/12, 21h20, performance: perguntas da revisão e capacidade da esteira):**
retomar pela passagem privada
`~/.local/share/workspace/projects/artemis-v2/HANDOFF-20261202-perguntas-revisao-e-capacidade-esteira.md`.
Ela substitui a de 01/12 da revisão como ponto de partida.
- **Decisão do Pietro:** nada sobe em 03/12 (`decisions.md`).
- **[C] Perdas:** nenhum pagamento perdido dentro da cessão.
  - Desde 01/12, só 41 ficaram sem lote: os do 4 e do 1406, às 08:14 de 02/12.
  - Nenhum de 01/12 ficou sem lote.
- **[C] Capacidade:**
  - o banco principal da cessão chegou a 83% de CPU (média de 30 min) no pico de 02/12;
  - o próximo limite é o banco, não os workers.
- Números em `evidence/release-2026-12-01-validation.md`.

**Produtos 4, 81 e 1406 no fluxo novo:**
- **[C]** Cessão gravada às 18:58 pela API, com o script privado
  `scripts/migrar_produtos_fluxo_novo.sh`: gatilho agendado; 16:00, 17:00, 18:00 e 20:45; sem
  avisos (log "Horários de fechamento do produto gravados"). Cancelamentos incompletos ligados nos
  três; zeradas do 4 e do 81 seguem desligadas.
- **[C]** EC2 de automações: commit `6a32300` às 19:22, com `PRODUTOS_MIGRADOS = {4, 15, 81, 581,
  1406}`. A autocorreção tira o fundo inteiro quando todos os produtos dele migraram (NP e NPL) e,
  no fundo do 80 e do 81, só o 81. Conferida no código e testada no Python 3.11. Na EC2 só resta
  o 80.
- Parser: com o outro dev (chave de cada produto e reinício do pod). **[H]** virou hoje; validar
  em 03/12 por volta de 05:26.
- **[C]** Não é preciso fechar o lote aberto antigo antes de virar: o fechamento por horário pega
  todo vigente aberto do produto (`cessao/api/liquidacao/refact.py:2896`, `origin/master`
  `89afecbd3`); só vigente sem fundo fica de fora. `acumula_liquidacoes` e a modalidade
  `acumulado` não mudam mais o comportamento.

**Zeradas às 03:00:** decisão do Pietro (`decisions.md`), com o script privado
`scripts/mudar_horario_zeradas.sh`. **[H]** Gravação a confirmar pela próxima execução das linhas
do 15 e do 581.

**Rodada das zeradas de 02/12, 15:30:** **[C]** no Datadog não há o log "Baixa de parcelas zeradas
publicada" nem erro, estouro de tempo ou execução presa. O resultado está em
`GET /agendamento/execucoes?modulo=liquidacao`. A consulta tem limite de 120 s
(`cessao/api/liquidacao/parcelas_zeradas.py`).

### 01/12/2026

**Passagem de chat (01/12, 19h45, revisão dos desenhos TS-5733 e D43):** retomar pela passagem
privada `~/.local/share/workspace/projects/artemis-v2/HANDOFF-20261201-revisao-ts5733-d43-e-logs.md`.
- **A revisão:** 26 e 27/11, por 4 agentes (nomes, implementação de cada desenho e negócio pelos
  logs), com réplica e Datadog.
- **4 bloqueios:**
  - a exclusão em cascata não desconta da L4;
  - o interruptor não desliga o gatilho;
  - o CI não tem Postgres;
  - a guarda da remessa fechada não guarda.
- **13 perguntas ao usuário,** sem resposta.
- **[C] Lista quebrada:** a lista de pagamentos da linha do lote aberto, em "Fechar lotes", deu 500 em
  20 de 21 chamadas de 24/11 21:00 a 27/11 ~15:20 UTC, com mediana de ~15,7 min.
- **O que não mudou:** os desenhos e o `decisions.md`. Parte da D43 depende da solução definitiva da
  esteira.

**Passagem de chat (01/12, 19h40, depois do deploy):** retomar pela passagem privada
`~/.local/share/workspace/projects/artemis-v2/HANDOFF-20261201-ts6011-em-producao-e-solucao-definitiva.md`.
Release de 01/12 (TS-6011, TS-5749, TS-5748) em produção desde ~19h10, nos dois ambientes da
cessão; GMUD GDM-378 (não programada). Jobs de baixa R$ 0 ligados no 15 e no 581, dias de
cancelamento rodados (todos com zero); zeradas rodam pela primeira vez em 02/12 às 15:30. Cards
das três em Concluído, com as horas. Decisão nova: os agendamentos por produto vão para a aba
Liquidação da tela de configuração do produto.

**Passagem de chat (01/12, 16h, hotfix TS-6011):** retomar pela passagem privada
`~/.local/share/workspace/projects/artemis-v2/HANDOFF-20261201-hotfix-ts6011-e-solucao-definitiva.md`.
**[C]** Desde 25/11 a entrada no lote aberto trava o vigente com `FOR UPDATE` até o commit da
esteira, e o produto 80 ficou em ~70 entradas por segundo; em 01/12 o processamento do Mercato
Libero terminou às 12:20, depois do envio das 11:20. A TS-6011 (trava compartilhada só na entrada)
está commitada em `hotfix/TS-6011-trava-compartilhada-entrada-lote-aberto`, sem push, e sobe hoje.
A solução definitiva da esteira sobe em 03/12, sem mudar entrada nem saída e sem índice novo sem
necessidade (`decisions.md`).

**Passagem de chat (01/12, 13h30, release de produção):** retomar pela passagem privada
`~/.local/share/workspace/projects/artemis-v2/HANDOFF-20261201-release-zeradas-incompletos-producao.md`.
**[C]** TS-5749 e TS-5748 homologadas na sandbox (produto 15, tag `sand-c6c1054`): as duas
execuções em `sucesso`, sem parcela a baixar. Cards em Ready Deploy. A release de produção de
01/12 ainda não foi montada.

**Correção da fila:** **[C]** as duas tasks novas não tinham rota no Celery e caíam na fila
padrão, que nenhum worker consome; a rota para `liquidacao_lote_celery` e um teste que exige rota
para toda tarefa agendável entraram nas branches originais (`6800f76d7`, `cbe8eca81`). O acúmulo
da fila padrão virou o B32.

**Achados para a próxima sprint:** tela no front para ligar e desligar os jobs por produto e rodar
um dia que faltou (decidido em 01/12: entra nas tarefas, na aba Liquidação da configuração do
produto, com o BFF; ver `decisions.md`); B32; medir na réplica a consulta das zeradas do produto 4 (~1m52s na sandbox)
antes de ligar a linha dele.

### 30/11/2026

**Passagem de chat (30/11, 21h30, TS-5749 e TS-5748 na sandbox):** retomar pela passagem privada
`~/.local/share/workspace/projects/artemis-v2/HANDOFF-20261130-zeradas-incompletos-sandbox-e-prod.md`.
**[C]** As duas tarefas estão na cessão, commitadas, com PR para a sandbox (#2816, depois #2817) e
os cards em validação; produção em 01/12. A cessão lê o próprio banco na réplica com o critério da
EC2 (o valor nominal atual do lake sai das tabelas da cessão) e publica a baixa de R$ 0 pela mesma
porta do arquivo de liquidação. Cada produto tem uma linha de agendamento, criada desligada, que
liga e desliga a tarefa. O 15 ficou sem essas baixas desde 24/11: a zerada pega o acumulado na
primeira rodada, e os cancelamentos rodam dia a dia (`dia`) a partir de 24/11.

**581 em 30/11:** **[C]** a rodada das 20:45 rodou sem nada a fechar; a EC2 fechou o 581 pela
última vez às 18:02, antes da configuração.

**Passagem de chat (30/11, 20h, zeradas, incompletos e 581):** retomar pela passagem privada
`~/.local/share/workspace/projects/artemis-v2/HANDOFF-20261130-zeradas-incompletos-e-581.md`. O
próximo chat desenvolve na cessão a TS-5749 (baixa das parcelas de valor zero) e a TS-5748 (fechar
as parcelas restantes de contrato cancelado), as duas reabertas e em andamento desde 30/11.

**Produto 581 no fluxo novo:** **[C]** configurado na tela em 30/11 às 19:46 (gatilho agendado;
16:00, 17:00, 18:00 e 20:45; sem avisos). Faltam a EC2 de automações (lista de produtos migrados e
os dois filtros só do 15 na autocorreção, feitos pelo usuário direto na máquina) e o parser (chave
do produto e reinício do pod, pelo outro dev). Os dois precisam virar na mesma noite.

**Achado:** **[C]** desde 24/11 as baixas das parcelas zeradas e dos cancelamentos incompletos do
15 não são enviadas: o envio da EC2 bloqueia produto migrado, e nada no fluxo novo as substituiu.
É o que a TS-5749 e a TS-5748 vão cobrir.

**Alerta da tesouraria (28 e 29/11, produto 80):** **[C]** esperado: o 80 segue na EC2, que não
fecha lotes no fim de semana.

### 26/11/2026

**Passagem de chat (26/11, 16h, D43, beat e entrega conjunta):** retomar pela passagem privada
`~/.local/share/workspace/projects/artemis-v2/HANDOFF-20261126-d43-beat-e-entrega-conjunta.md`, que
substitui a das 13h da D43. O usuário quer subir a D43 e a TS-5733 juntas, planejadas num chat só.

**Conferência das 14h40 (beat e 713):** **[C]** O beat trava no envio das entradas fixas do Celery,
não no despacho do banco: o envio da `contrato_registro_baixa` às 12:00 UTC leva 961 a 974 s todo
dia desde 12/11, e o da `calcular_taxa_operacao` às 20:00 UTC também travou de 12/11 a 24/11. A
correção de 23/11 (conexão nova a cada disparo) só cobre o despacho. Não é a esteira de baixa
(TS-5737). Risco: a rodada das 17h do 15 (20:00 UTC) vira perdida se o envio das 20:00 travar. 713
ainda sem fechamento manual às 17:20 UTC. Detalhe na
[evidência](evidence/scheduled-closing-production-2026-11-25.md). Desenho da D43 com o usuário
para leitura.

**Passagem de chat (26/11, 13h, D43 e fechamento):** retomar pela passagem privada
`~/.local/share/workspace/projects/artemis-v2/HANDOFF-20261126-d43-desenho-e-fechamento.md`, que
substitui a de 25/11 do fechamento (desenho da D43 para aprovação; rodadas das 16h e 17h do 15; os 9
recuos do 713 depois do fechamento manual; card do beat).

**Conferência das 11h (fechamento por horário e recuos):** em
[evidence/scheduled-closing-production-2026-11-25.md](evidence/scheduled-closing-production-2026-11-25.md).
**[C]** Rodada das 20:45 de 25/11 do 15 sem nada a fechar, em 1,9 s (consulta das chaves em 1,8 s).
**[C]** Cessão em `prod-c6f88ce` desde 25/11 21:57 UTC (release de 25/11 de outro dev), sem mudança
no fechamento. **[C]** Achado: o beat para ~16 min às 12:00 UTC (09:00 de Brasília) depois de enviar
a `contrato_registro_baixa_task`, em 25 e 26/11; a ocorrência das 12:00 do backstop vira perdida.
Proposta de card. **[C]** 128 recuos de 25/11 21:10 a 26/11 14:00 UTC, todos por trava: 78 numa
rajada de uma remessa do 1637, 46 no 80 e 4 no 15; nenhum no 713.

**D43 (13h):** desenho escrito para aprovação,
[13-d43-retry-and-reconciliation-design](tasks/13-d43-retry-and-reconciliation-design.md): nova
tentativa na chegada, conciliação antes do envio e depois do processamento (7 dias), remessa nunca
em outro lote. **[C]** A D9 tardia não acontece (0 em ~530 mil entradas); os 78 recuos do 1637 estão
nos lotes da remessa; nenhum vigente aberto com mais de um dia no Mercato Libero e no 713.

**Passagem de chat (26/11, TS-5733):** retomar pela passagem privada
`~/.local/share/workspace/projects/artemis-v2/HANDOFF-20261126-totais-guardados-ts5733.md`. Nesta
iteração, as quatro listagens foram medidas na réplica
([listings-replica-2026-11-26](evidence/listings-replica-2026-11-26.md),
[fake-listing-open-batches-replica-2026-11-26](evidence/fake-listing-open-batches-replica-2026-11-26.md)):
o lento são as buscas pelo número no cadastro, linha a linha, e o custo cresce com o tamanho do lote.
O desenho da TS-5733 foi refeito com totais guardados por lote, atualizados por gatilho na mesma
transação, no lugar da cópia dos dados recentes
([04-hot-data-and-config-cache-design.md](tasks/04-hot-data-and-config-cache-design.md)); decisões em
`decisions.md` (26/11). Falta a aprovação do texto final.

### 25/11/2026

**Passagem de chat (25/11, 19h, fechamento):** retomar pela passagem privada
`~/.local/share/workspace/projects/artemis-v2/HANDOFF-20261125-fechamento-horario-e-recuos.md`
(acompanhamento do fechamento por horário e recuos do lote aberto). Nesta iteração: rodadas de 25/11
e linha de base da VM em
[evidence/scheduled-closing-production-2026-11-25.md](evidence/scheduled-closing-production-2026-11-25.md);
119 recuos do lote aberto, todos por trava (110 já em lotes concluídos; 9 do 713 esperam o fechamento
de 26/11); D43 escolhida (nova tentativa na entrada e fechamento só do lote aberto), a validar com o
negócio.

**Passagem de chat (25/11, fim do dia):** retomar pela passagem privada
`~/.local/share/workspace/projects/artemis-v2/HANDOFF-20261125-desenho-live-e-cache.md`. Nesta
iteração, o desenho da TS-5733 ficou pronto para aprovação:
[04-hot-data-and-config-cache-design.md](tasks/04-hot-data-and-config-cache-design.md) (schema `live`
com os dados recentes ou ainda em aberto das quatro listagens, alimentado por gatilhos, e o cache da
configuração ligado na API com recarga por botão). Números de produção em
[listings-and-volume-2026-11-25](evidence/listings-and-volume-2026-11-25.md); decisões em
`decisions.md` (25/11).

**Passagem de chat anterior (25/11):** retomar pela passagem privada
`~/.local/share/workspace/projects/artemis-v2/HANDOFF-20261125-dados-quentes-e-cache.md`
(desenho do schema de dados quentes e do cache da configuração, em andamento). Nesta iteração:

- TS-5773 em produção e funcionando, pela palavra do usuário. **[C]** A cessão em produção é a
  `prod-d28b83a` (release de 24/11 mais a TS-5773) desde 24/11 21:46. O produto 15 saiu do
  fechamento da VM em 24/11; **[C]** a execução das 17h de 25/11 veio sem o 15 (4, 80, 81, 581 e
  1406).
- **[C]** Fechamento por horário em produção: na rodada das 16:00 de 25/11 o 15 fechou 1 lote, o
  1604 não tinha nada e o agendador não falhou; às 17:00 e às 18:00 o 15 não tinha nada a fechar.
  Ponto de atenção: a consulta das chaves do 15 levou 255 s às 16h e 233 s às 17h (5 s às 18h), com
  limite de 480 s. O worker de fechamento não reinicia desde 24/11 21:48. Linha de
  base da VM (11 a 24/11): o 15 levava 4,3 a 9,8 min por rodada (p50 5,9 min); pelo horário,
  4,7 min. Rodadas, linha de base por produto e pendentes em
  [evidence/scheduled-closing-production-2026-11-25.md](evidence/scheduled-closing-production-2026-11-25.md),
  atualizado a cada rodada.
- **[C]** O travamento da migration de 24/11 não veio da API. Veio de uma sessão manual de um
  usuário pessoal do banco, parada em `idle in transaction` desde 15:06 com uma leitura da
  `produto_config` (amostras de sessão do Datadog). Os encerramentos forçados atingiram a API e a
  própria migration; a trava só saiu quando essa sessão fechou, às 19:35:08.
- Schema quente: decididos um schema próprio no mesmo banco (as tabelas da aplicação estão no
  schema `master`), os últimos 6 meses e a alimentação por gatilhos no Postgres (opção B). A
  TS-5733 vira várias tarefas. Falta confirmar o cache e escrever o desenho.

### 24/11/2026

**Passagem de chat (24/11, 21:45):** retomar pela passagem privada
`~/.local/share/workspace/projects/artemis-v2/HANDOFF-20261124-pos-deploy-24-11-workers-e-ts5773.md`
(pós-deploy de 24/11, workers da cessão e o TS-5773 do produto 15). Nesta iteração: deploy da
release de 24/11 feito (shared, cessão, BFF e portal, de 18:47 a 19:50); a migration da cessão
ficou presa numa trava da `produto_config` até ~19:35; agendador validado em produção (20:00,
20:30 e 20:45); 1604 e 15 com fechamento por horário; os workers de fechamento, trocados a cada
5 minutos desde ~13/11 por uma variável duplicada, foram corrigidos no argocd; 16 cards em
Concluído.

**Passagem de chat (24/11, 16:30):** retomar pela passagem privada
`~/.local/share/workspace/projects/artemis-v2/HANDOFF-20261124-janela-24-11-com-ts5925.md`
(janela de produção das 17:30 com a TS-5925 incluída). Nesta iteração: GMUD criada no portal
(GDM-374); conferência das 16h da TS-5612 na sandbox passou; TS-5925 (cadastro e troca da conta
vinculada do fundo pela aba Liquidação, nos três repos) feita, homologada na sandbox e juntada
na release de hoje; argocd de produção preparado sem commit; regra nova na skill `release`.

- 4 PRs de produção abertas (shared, cessão, BFF, portal); GMUD com TS-5612 e TS-5537, viva-production
  fora do deploy, head da shared corrigido (`5e7b2d94a1c8`) e o passo do SQL da TS-5537.
- A4 validado na sandbox (15:00 e 15:30 UTC em sucesso sem `CELERY_CONFIRM_PUBLISH` no beat).
- TS-5612 na sandbox (`sand-4b222d4`); falta conferir às 19:00 UTC que a rotina antiga não disparou.
- Parameter Store de produção da cessão feito (as três variáveis).
- TS-5537 na release (`dd004bf5e`), suíte 6691 passed; SQL para a DBA levar os 19 contratos a `errado`.

**Passagem de chat (24/11, tarde):** retomar pela passagem privada
`~/.local/share/workspace/projects/artemis-v2/HANDOFF-20261124-ts5612-sandbox-e-deploy-24-11.md`
(TS-5612 na sandbox e deploy da release de 24/11).

- TS-5612 na release: sai a rotina fixa do beat que fechava às 16h todo produto `agendado`; commits
  `7bef8f777` e `8cccc51e8` na `release/20261124` da cessão (só local); PR #2795 da sandbox
  esperando o merge. Suíte: 6689 passed, 207 skipped, 0 falhas.
- Agendador: `CELERY_CONFIRM_PUBLISH` saiu do beat da sandbox (argocd `a1b8c3b`); a prova do A4
  sem ela está pendente (`scripts/a4_despacho.py`, pasta privada).
- PRs de produção: branches prontas na máquina e os 4 rascunhos revisados; falta pôr a TS-5612 no
  rascunho da cessão e na GMUD.
- Produtos: o 15 é o primeiro do Mercato Libero no horário, à mão, depois do deploy; o 1604 liga no
  agendamento novo logo depois do deploy. Tabela de mudanças na pasta privada
  (`migracao-produtos-fluxo-novo.md`).

**Passagem de chat (24/11, manhã):** retomar pela passagem privada
`~/.local/share/workspace/projects/artemis-v2/HANDOFF-20261124-release-24-11-sandbox-validada.md`
(release de 24/11 com a sandbox validada).

- Sandbox homologada: todos os testes do guia têm evidência na GMUD. A6 no produto 55 (lote 50049
  aprovado antes do corte às 09:14:45, compromisso `manual` registrado, lote em `liquidando`
  esperando o retorno da administradora). A5 no produto 35 por horário às 10:17 (lote vazio 50048
  descartado pela esteira); o log do descarte é DEBUG, então em produção a conferência é pela
  réplica. Produtos de teste de volta a Manual.
- Front da release: o aviso de lote fechado lista só os lotes (TS-5567) e o exemplo da observação
  no aprovar não cita mais uma pessoa real (TS-5571); na sandbox em `sand-4917fe3`.
- TS-5921 concluída: regra no `.ai` do front e do BFF contra nome real de pessoa em texto de tela,
  mock e teste (LGPD), já na master e na sandbox.

### 23/11/2026

**Passagem de chat (23/11, fim do dia):** retomar pela passagem privada
`~/.local/share/workspace/projects/artemis-v2/HANDOFF-20261123-deploy-24-11-e-teste-a6.md`
(deploy de 24/11 e teste A6).

- TS-5624 validada na sandbox: a cessão, o BFF e o front estão com a versão nova e o Alembic com a
  CHECK nova. Os horários dos produtos 55 e 24 foram apagados pela tela, e os agendamentos ficaram
  inativos e sem horário. Em Agendado, o último horário não sai.
- GMUD de 24/11 atualizada: correção da TS-5624, Alembic esperado `a4f7c2d9e1b6`, rollback da
  cessão na imagem atual de produção (a TS-5616 subiu em 23/11) e evidências da sandbox. Só falta
  o A6.

**Passagem de chat anterior (23/11, depois das 20h):**
`~/.local/share/workspace/projects/artemis-v2/HANDOFF-20261123-horarios-vazios-e-testes-sandbox.md`
(horários vazios da TS-5624 e fim dos testes da sandbox).

- Tarefa 24 validada na sandbox: automático por remessa (54) e por chave (187) abrem o lote vigente
  na chegada e o fecham no fim da remessa, com `recusadas=0` e `ocupadas=0`.
- Também passaram C1 (aviso depois do corte, produto 55), C2 de novo (15 lotes, com `reenvio`), B2
  (esteira de baixa nova no produto 28) e A3 (backstop). A5 não dá pela tela (lote vazio não
  aparece); A6 fica para um dia útil antes das 14h.
- TS-5624: apagar o último horário de fechamento fora do gatilho agendado, na tela, no BFF e na
  cessão, com uma migration nova que aceita agendamento cron inativo sem expressão. Na sandbox por
  PR mergeada; vai na release de 24/11.
- Achados B28, B29 e B30 em `bugs-found.md`.

**Passagem de chat anterior (23/11, depois das 19h):**
`~/.local/share/workspace/projects/artemis-v2/HANDOFF-20261123-testes-sandbox-tarefa24-e-avulsos.md`
(testes na sandbox, Tarefa 24 e pagamentos avulsos).

- Testes do guia 13 na sandbox: resumo diário (C2), fechamento manual e por chave (produto 187),
  automático por chave e por remessa (53 e 54, A2) e por horário (24, B1, às 19:00) passaram, com
  envio simulado pela administradora própria.
- Tarefa 24 da TS-5567 antecipada para a release de 24/11: o automático entra no lote aberto (D36).
  Commit na `release/20261124` da cessão e na `-sdbx`; PR da sandbox mergeada; tag do argocd da
  sandbox commitada local, esperando o build.
- D42 pendente: o horário do 24 levou avulsos de 2021 e 2022; regra a validar com o negócio.

**Passagem de chat (23/11, depois das 18h):** retomar pela passagem privada
`~/.local/share/workspace/projects/artemis-v2/HANDOFF-20261123-testes-features-e-email-novo.md`
(testes das features na sandbox e e-mail novo).

- Terceira leva da release de 24/11 na sandbox, no ar: e-mail do resumo diário com tabela por
  fundo e produto e link para a tela de lotes (TS-5585, shared e cessão), coluna do fundo
  alinhada na tela de configuração (TS-5624). Variável opcional do endereço do portal criada no
  Parameter Store da sandbox.
- A release da cessão recebeu a master nova e ganhou uma migration de junção (duas pontas no
  Alembic); sem ela o deploy de produção falharia.
- Testes: A1, A4 (dois disparos seguidos na hora), C2 e a tela da configuração feitos. Os testes
  de fechamento (manual, automático, por chave, por horário e remessa) seguem com produtos de
  administradora própria, que só simula o envio.

**Passagem de chat (23/11, fim da noite):** retomar pela passagem privada
`~/.local/share/workspace/projects/artemis-v2/HANDOFF-20261123-testes-sandbox-e-cards-parados.md`
(testes na sandbox e cards parados do sprint).

- Segunda leva da release de 24/11 na sandbox: correção do despacho do agendador (TS-5569),
  leitura da chave da baixa (TS-5737) e tela das esteiras (TS-5624, BFF e portal) commitadas,
  mergeadas na release e na `-sdbx`, PRs da sandbox mergeadas e tags novas no argocd da sandbox.
- A1 feito: 5 pagamentos no lote aberto do produto de teste; a linha do lote aberto aparece em
  todas as datas no fechamento, como no desenho do lote aberto.
- Texto do risco do beat corrigido na GMUD.
- Sprint 16.6.41 (16/11 a 30/11): 16 cards em "Tarefas pendentes" sem trabalho desde a planning;
  os 9 da Artemis V2 têm prazo 24/11 e precisam da data da próxima release do sprint.

**Passagem de chat (23/11, noite):** retomar pela passagem privada
`~/.local/share/workspace/projects/artemis-v2/HANDOFF-20261123-testes-sandbox-e-correcao-beat.md`
(correção do beat, tela das esteiras e testes na sandbox).

- Beat: a execução perdida tem causa comprovada: o despacho reaproveita a conexão com o RabbitMQ,
  derrubada em silêncio depois de ~30 min parada; com a confirmação de publicação o beat trava
  ~16 min. Correção (conexão nova a cada disparo) pronta na TS-5569, sem commit; a confirmação no
  beat de produção saiu da GMUD e do guia.
- Tela das esteiras (TS-5624, leitura na TS-5737): chave da baixa nova e agendamentos da
  liquidação, na release de 24/11; cessão, BFF e portal prontos, sem commit; portal em ajustes da
  revisão visual.
- Massa de liquidação para a sandbox: script privado pronto, nada enviado; a administradora da
  sandbox é real, então os testes que fecham e enviam lote não vão até o fim.

**Passagem de chat (23/11, fim da tarde):** retomar pela passagem privada
`~/.local/share/workspace/projects/artemis-v2/HANDOFF-20261123-testes-sandbox-e-tela-config.md`
(testes na sandbox, tela das configurações na TS-5624 e deploy de 24/11).

- GMUD da release de 24/11 em rascunho: [gmud-release-20261124.md](gmud-release-20261124.md)
  (prioridade High, três marcas do portal na mesma versão, cuidado com o `viva-production`).
- Guia de testes e de ligar por produto:
  [tasks/13-post-deploy-switch-on-guide.md](tasks/13-post-deploy-switch-on-guide.md).
- Sandbox: uma execução do backstop (17:00 UTC) publicada e nunca consumida; hipótese de publicação
  sem confirmação numa conexão ociosa. `CELERY_CONFIRM_PUBLISH=1` no beat da sandbox (argocd
  `0e7f6e2`); teste nos disparos das 18:30 e 19:00 UTC. Entra no beat de produção no deploy.
- Pietro quer tela para todas as configurações das esteiras da cessão, dentro da TS-5624 (escopo
  e entrada na release a decidir).

**Passagem de chat (23/11, tarde):** retomar pela passagem privada
`~/.local/share/workspace/projects/artemis-v2/HANDOFF-20261123-homologacao-sandbox-release-24-11.md`
(homologação na sandbox e deploy de produção de 24/11); as anteriores ficam só como histórico.

- Ajustes da revisão da #2782 commitados (referências do planejamento, URL do shared, constantes
  sem import no `constants.py`, `cessao/utils`, rename da modalidade); 18 comentários respondidos.
- D41 feita no shared (`email_dispatch.template_recipients`, migration `9300117a09ae`) e na cessão
  (sem `targets`, sem a `email_destinatario`; 4xx do shared registrado como erro, sem retry).
- As quatro PRs da sandbox mergeadas; tags da sandbox trocadas no argocd, com o worker da fila
  isolada da TS-5737; 14 cards em validação. Resumo de objetos de banco pronto para a DBA.

- Correções 8, 6 e 5 da revisão da #2782 commitadas na `release/20261124` e enviadas na `-sdbx`,
  com a suíte verde nos dois modos e a integração com Postgres e Redis descartáveis.
- D3 decidida (os 6 produtos passam a enviar sozinhos; a volta é o gatilho `manual`) e o legado
  sai depois que o fluxo novo estiver estável. Achado 7 virou a tarefa 26 (TS-5873, backlog).
- BFF: TS-5871 (virtualenv sem a CVE) deixou o Semgrep da #280 verde; as quatro PRs da sandbox
  estão verdes, salvo o Semgrep aceito da cessão e do shared.
- `APL_SHARED_SERVICE_URL` criada na sandbox; em produção não existe e entra na GMUD.
- Revisão do Pietro na #2782 (18 comentários): constantes no `constants.py`, utilitários em
  `utils/`, nomes em PT-BR, referências do workspace fora do código e URL no `config.ini` estão
  prontos sem commit, em patches. Destinatários de e-mail no shared viraram a D41, aprovada e
  por fazer.

### 19/11/2026

**Passagem de chat (19/11):** retomar pela passagem privada
`~/.local/share/workspace/projects/artemis-v2/HANDOFF-20261119-release-24-11-revisao-correcoes.md`
(CI da release, revisão da #2782, correções e GMUD); a de 18/11 fica só como histórico.

**Revisão da #2782 (cessão), feita junto com a revisão manual do Pietro.** Confirmados os achados
2 (D3), 5, 6, 7 e 8; os outros são intencionais ou só da sandbox. As correções 5, 6 e 8 estão
prontas em worktrees, sem commit, com a suíte verde nos dois modos, e esperam a revisão do Pietro.
A D3 (seis produtos com fechamento automático e `liquidacao_automatico` desligada passariam a
enviar sozinhos) espera a decisão; a recomendação é manter o comportamento de hoje. O achado 7
vira tarefa só no workspace, depois do sim. A D4 deu 0 linhas: o backfill é seguro.

**Release de 24/11 na sandbox: CI corrigida do nosso lado; falta a sandbox.** A montagem e as PRs
da sandbox são de 18/11 (shared #87, cessão #2782, BFF #280, front #317), mas a CI estava vermelha
nas quatro e ninguém tinha olhado. O Pietro: "Não posso subir nenhum deles com testes falhando".
- **Cessão, 41 testes de log:** fora do `ENV=docker` (como na CI), o `logger.config` põe o logger
  `cessao` com `propagate=0` e o caplog não vê nada; a imagem local tem `ENV=docker`, por isso
  passava. Correção: fixture autouse `log_visivel` (padrão de
  `test/database/test_cache_configuracao.py:125`) nos 11 arquivos, um commit por card na
  `release/20261124`. Scripts que imitam a CI: `run-cessao-tests-{release,sdbx}-ci.sh`
  (`env -u ENV`).
- **Cessão, downgrade da TS-5737:** o SQLite da imagem da CI não tem `DROP COLUMN`; o teste
  passou a conferir o `op` simulado, como as outras migrations.
- **Cessão `-sdbx`:** o `amend` do merge de 18/11 tinha desfeito 5 ajustes de teste com a sandbox;
  voltaram na resolução do merge da sandbox nova, sem commit próprio. Suíte da `-sdbx` nos dois
  modos: 7071 passed e 1 failed (o bloqueio abaixo).
- **Front:** `batches.service.ts` fora do Prettier (TS-5582); formatado.
- **BFF:** o lint vermelho é da TS-5848 (Pré-Trade); a correção foi à sandbox pela #281.
- **Semgrep fica como está** (decisão do Pietro): já falhava em toda PR. A release acrescenta um
  falso positivo no `INSERT` da `liquidacao_remessa` (`refact.py`, TS-5572); o CVE novo do
  `urllib3` vale para qualquer PR.
- **Teste da administradora externa** (`test_criar_success`, depende da homologação dela): "Se só
  esse falhar, não tem problema".
- **TS-5283 (outro dev):** a #2784 deixou a sandbox vermelha (`normalizar_cnpj("")` devolve 14
  zeros); o dono corrigiu na #2785 e a `-sdbx` juntou a sandbox nova: 7072 passed no modo da CI.
- **Achados em código de outros devs, sem efeito em 24/11** (nada disso está na master): a
  validação da Dayvale lê a lista inteira na sandbox (partes da TS-5207 e da TS-5498 que só estão
  lá), então o ganho de memória da TS-5737 não aparece na homologação para a Dayvale; o estoque
  (TS-4989, PR ainda aberta) pode, com lote aberto, passar o pagamento pelo lote aberto antes do
  lote do estoque. Vale quando essas branches forem para a master depois de 24/11. Detalhe em
  `~/repos/.artemis_v2/agentes/release-20261124/investigacao-sdbx-5.md`.

### 18/11/2026

**Passagem de chat (18/11):** retomar pela passagem privada
`~/.local/share/workspace/projects/artemis-v2/HANDOFF-20261118-release-24-11-sandbox.md` (release
de 24/11 na sandbox); a de 17/11 fica só como histórico.

**TS-5624 do front concluída e enviada** (`feature/TS-5624-product-settings-page`, `2c08d916`). A
revisão visual por um agente novo achou 4 desvios (grades da aba Cessão, erro de horário escrito à
mão, tabela da conciliação à esquerda, 12 px a mais no celular); um agente corrigiu e outro revisou
de novo sem desvio. A correção do celular mexeu na barra de filtros de `shared/ui`, com a aprovação
do Pietro. Fica de fora o balão de "Adicionar horário", que repete o texto do botão.

**Ambiente local derrubado.** O ensaio do front está 13 commits atrás da TS-5624.

### 17/11/2026

**Passagem de chat (fim de 17/11):** retomar pela passagem privada
`~/.local/share/workspace/projects/artemis-v2/HANDOFF-20261117-release-24-11-guardas-front.md`
(release de 24/11, guardas de tela do front, TS-5624 refeita e aprovada no navegador, ambiente
local no ar).

**Tudo sobe de uma vez em 24/11.** A TS-5737 entra na release dos 12 cards; a release 2a deixou de
existir (`decisions.md`; `estimate.md` e o checklist de `tasks/13-plan.md` atualizados).

**TS-5737 redesenhada e aprovada** (revisão de 17/11 no topo de `tasks/14-phase0-design.md`):
esteira de baixa nova (refact) ao lado da atual, ligada por produto na coluna
`produto_config.liquidacao_baixa_refact` (desligada por padrão, `PATCH /produto/<id>/`); código em
`cessao/framework/liquidacao/refact_baixa.py`, no padrão do `refact.py`; rodadas por fila de espera
com TTL e dead-letter, sem depender do `consumer_timeout`. D39 decidida; D40: nenhuma administradora
reenvia sozinha; o padrão do nome do arquivo não muda (as administradoras validam).

**TS-5737 commitada e enviada** (`fix/TS-5737-reentrega-segura-baixa`, 17 commits, worktree
`ts5737-cessao`; o Pietro revisa na montagem da release). Inclui a marca de envio na baixa de
registro e de cobrança (5891 passed; integração 44 passed) e testes que valem com a release junta. Suíte inteira: 5850
passed, 0 failed (`run-cessao-tests-master-1112.sh`, que instala a violeta 0.11.18 que a master de
12/11 pede); integração da esteira refact com Postgres 16 e Redis 7 reais: 30 passed; fila de espera
com TTL testada num RabbitMQ 3.13 local. Peças: chave e desvio; `refact_baixa.py` (teto, rodadas com
log no lote, trava por advisory lock em conexão própria, guarda na reentrega, marca de envio, callback
com `event_id` fixo e timeout); caminho em blocos (`is_valid_refact`, `gerar_saida_refact`,
`gerar_file_name_refact`) em dayvale, fydd, genius, CNAB 444, bgt e adm. Q; adm. V fora (sem uso).
Entregas e roteiro do `kill -9` em `~/repos/.artemis_v2/agentes/ts5737/`. B27 registrado.

**TS-5584:** snapshot OpenAPI da shared no BFF commitado e enviado
(`chore/TS-5584-snapshot-openapi-shared`, `x-source` no commit da branch da shared; regenerar sem
`--ref` depois do merge da shared na master). Erros de contrato do OCR e dos lastros não são dela.

**TS-5585:** job do resumo às 20:00 em dias úteis, commitado e enviado (`5c0eb77c4`).

**RabbitMQ de produção:** versão e `consumer_timeout` não conferidos; a conta de desenvolvedor não
lê o Amazon MQ e o endereço do broker só existe como segredo. O desenho deixou de depender disso.

**Ensaio da montagem (fim do dia):** feito nos quatro repos, em HEAD destacada, sem branch nem
push; resoluções gravadas pelo `git rerere`; instruções no checklist de `tasks/13-plan.md`. As duas
quebras que só apareciam com tudo junto foram corrigidas nos cards (TS-5737 `d59b94d86`, TS-5596
`600f379cc`, ambas enviadas). Worktrees `ensaio-release-*` ficaram para consulta.

**Jira:** 12 cards movidos para Em andamento, com a data de início real (plano ou primeiro commit);
TS-5537 segue em validação (não foi para produção). TS-5612 ganhou a promoção do refact da baixa e
os achados (B27, consulta à dayvale, confirmação das administradoras) e saiu da sprint para o
backlog; o prazo (23/12) o Pietro apaga à mão, porque o `ws` não apaga prazo.

### 16/11/2026

**Board pronto.** Sprint 16.6.41 (16 a 29/11) com os cards da release 1, a TS-5737 e os da TS-5705,
todos com prazo. A TS-5565 (passagem da VM) foi para Concluído: passagem feita com o Rafael Frankl,
acesso à VM garantido; a VM segue rodando.

**Release 1 conferida, sem montar** (`ws release branches`, só leitura). A data ainda não está
fechada, possivelmente 24/11. Os 12 cards têm branch no remoto nos 4 repos, nenhuma mergeada nem
atrás da cópia local; todas de 10 a 25 commits atrás da master. Ordem de merge sugerida:
- cessão: 5582 → 5583 → 5569 → 5570 → 5585 → 5567 → 5624 → 5571 → 5572 → 5596;
- shared: 5584 → 5585; BFF: 5582 → 5567 → 5568 → 5624; front: 5582 → 5567 → 5624 → 5571.

**Duas cabeças do Alembic a acertar na montagem [C].** A release 20261112 (mergeada na master em
12/11 à noite, depois das branches) trouxe migrations a partir do mesmo ponto que as nossas:
- cessão: a master tem `c3f8a1d6e2b4` sobre `410aaaf27d06`; a nossa `5d2e8f1a9c47` (TS-5583)
  também parte de `410aaaf27d06`;
- shared: a master tem `b7e1d24c9f30` → `e6a4c82447c4` → `c3f81d5a92e7`; a nossa `c4d8a1f65b27`
  (TS-5585) parte de `b7e1d24c9f30`.

Correção: apontar o `down_revision` das nossas para a cabeça da master no dia da montagem (a
master ainda pode andar até lá). Nenhuma das duas está na sandbox, então nunca rodaram em ambiente.
Os planos já mandavam "conferir a cabeça no dia" (`tasks/13-plan-ts-5583.md`,
`tasks/13-plan-ts-5569.md`), mas o choque com a master não estava registrado.

`[release]` acrescentado ao `config.toml` local (shared → cessão → BFF → front).

### 11 a 13/11/2026

**Pausa para reorganizar o board (13/11).** A gestão pediu sprints definidas, com escopo fechado. O
Pietro vai reorganizar o board do Jira a partir da tabela abaixo; até lá, nada novo começa.

**Estado por card da tarefa 13 (13/11).** Detalhe e prazos em `tasks/13-plan.md`. Release única,
montada só com todos prontos, na ordem das migrations: 5583 → 5569 → 5570 → 5585 → 5567 → 5572.

| Card | Pronto | Falta |
|---|---|---|
| TS-5582 lotes vazios | cessão, BFF e front; branches enviadas | PRs na release |
| TS-5596 limpeza dos vazios antigos | script, simulação, blocos e runbook | revisão da DBA; execução em produção |
| TS-5583 duas colunas | branch enviada (8 commits) | PR na release |
| TS-5567 acúmulo natural | Fase 1, Fase 2 sem migration e remessa (cessão, BFF, front) | Tarefa 24 (automático) foi para a TS-5612 |
| TS-5569 agendamentos em tabela | branch enviada (9 commits, sobre a 5583) | PR depois da 5583 |
| TS-5584 Excel na shared | branch enviada (8 commits) | snapshot OpenAPI no BFF depois da PR |
| TS-5570 horário por produto | completa | PR na release |
| TS-5585 resumo diário e aviso | shared e cessão | horário do job (nasce desligado) |
| TS-5571 aprovação antes do corte | cessão e front | PR na release |
| TS-5624 tela de configuração do produto | cessão, BFF e front | validar a tela no navegador |
| TS-5568 `POST /liquidacao/` no fluxo novo | BFF sem o consolidate | PR; a rota legada sai na TS-5612 |
| TS-5572 automático no fluxo novo | completa | PR na release |
| TS-5620 omnis e lemans_2 sem o Atlas | pipeline do CSV no parser-script (enviado); liquidar no portal (cessão, BFF, front, **sem commit**) | ver abaixo |
| TS-5612 limpeza pós-deploy | lista em `tasks/13-plan.md` | sem sprint até o fluxo novo estabilizar |

**TS-5620 em detalhe.**
- **Liquidar no portal:** a cessão confere produto e estado em rota nova do `refact.py`; BFF e front
  usam. Worktrees `ts5620-cessao`, `ts5620-bff` e `ts5620-front`, **sem commit, esperando a revisão
  do Pietro**. Aberta: trava no Redis contra o duplo clique.
- **Upload de 1109 e 1373:** o arquivo vai do portal ao S3 de dois clientes novos do parser-script,
  que publica uma mensagem por linha no RabbitMQ da cessão com o contrato do datawall (a cessão não
  muda). Parser-script pronto: `feature/TS-5620-liquidacao-csv-padrao`, 4 commits, enviada em 12/11,
  82 testes. A ordem dos campos do JSON foi provada rodando as mesmas versões do datawall (1.10.1
  da linguagem e cheshire 5.8.1), para a deduplicação da cessão casar com a do datawall.
- **Quem grava no S3:** o apl-shared-service (decisão de 12/11). Proposta de 12/11, **a aprovar**:
  (a) origem nova "arquivo enviado" nos fluxos do `report_transfer` do shared, rota
  `POST /flows/upload`, BFF repassa pelo `_post_file` do cliente do shared, botão "Subir arquivo" na
  tela **[recomendo: produto novo vira configuração e o histórico de execuções vem pronto]**; ou
  (b) módulo novo e simples, destinos fixos em variável de ambiente. **[H]** o histórico de execuções
  se prende ao id da tarefa agendada; conferir se o upload cabe sem migration. As linhas recusadas
  pelo parser-script só aparecem no log, não na tela.
- **No deploy:** dois clientes no argocd do parser-script (bucket, SQS e app); variáveis da conexão
  S3 do shared no Parameter Store; `CELERY_BROKER_URL` do parser-script apontando para o RabbitMQ da
  cessão; teste na sandbox com arquivo real de 1109 ou 1373.
- **Data do lote** no portal: em aberto.

**Tarefa 14 (esteira de baixa que não aguenta lote gigante), sem card.** Desenho da Fase 0 em
`tasks/14-phase0-design.md` (12/11; só leitura, nada implementado).
- Decidido: Fase 0 = reentrega segura + arquivo em blocos; teto com 3 rodadas automáticas (15 min,
  1 h, 4 h; da 2ª em diante numa fila isolada) antes de `errado` (seção 3.1).
- Abertas: código fora do `refact.py` (decisão 1 do desenho); envio interrompido, com a proposta de
  consultar a administradora antes de reenviar (decisão 4); ordem do arquivo por `id` (decisão 8).
- **Achado de 12/11:** a rodada de 4 h usa `countdown`, e o Celery segura a mensagem sem confirmação
  até a hora. Se o `consumer_timeout` do RabbitMQ de produção estiver ligado (30 min por padrão a
  partir da 3.8.15), o broker fecha o canal e devolve também as baixas em andamento. Conferir versão e
  limite antes de implementar; recomendo pedir à operação para aumentar o limite.


**TS-5582 em execução (Em andamento no Jira desde 10/11).** D26 = `descartado`; a limpeza dos vazios
antigos saiu para a **TS-5596** (prazo 18/11); BFF e front entraram no card (aviso de descartado na
tela, filtro e cor). Decisões em `decisions.md`; escopo no topo de `tasks/13-plan-ts-5582.md`.
- Worktrees em `~/repos/.artemis_v2/worktrees/` (`ts5582-cessao`, `ts5582-bff`, `ts5582-front`),
  branch `feature/TS-5582-lotes-vazios-liquidacao` a partir da master de 10/11. Tudo implementado e
  testado **sem commit**, esperando a revisão do Pietro (cessão 5.705 testes ok; BFF 4.492 ok; front
  253 da área ok, 2 falhas de layout que já existem na master).
- Instruções e logs dos agentes em `~/repos/.artemis_v2/agentes/ts5582/`.
- Mensagens E1 (ETL, com aviso do estado `descartado`) e E2 (negócio, reescrita sem jargão) prontas
  em `~/repos/.artemis_v2/agentes/ts13-mapeamento/` (fora do repo: nomes reais). Falta enviar.

### 09/11/2026

**Tarefa 13, planos de implementação.** Desenho em `tasks/13-closing-design.md`; índice dos
planos em `tasks/13-plan.md`, um plano por card (`tasks/13-plan-*.md`).
- Revisados linha a linha contra o código: TS-5582, TS-5583, TS-5567 e TS-5569.
- Escritos, com a revisão pausada para poupar tokens: TS-5584, TS-5570, TS-5585, TS-5571,
  TS-5568, TS-5572 e a tela de configuração do produto. A TS-5570 ainda precisa trocar os jobs de
  horário único pela lista `horarios` da TS-5569 (11 jobs mais o do produto 1604).
- Cards criados no Jira: TS-5582, TS-5583, TS-5584 e TS-5585. O da tela de configuração ainda não.
- Decisões de 07/11 e 08/11 em `decisions.md`; pendentes D26 a D30. B26 (lotes vazios) explicado
  em `bugs-found.md`.
- O PC foi formatado em 09/11 e os agentes de revisão pausados se perderam. Retomar com agentes
  novos pelo brief de revisão, na cópia local `~/repos/.artemis_v2/agentes/ts13-plans/`
  (`REVIEW-BRIEF.md`, `BRIEF.md`, `INDEX.md`), restaurada do backup.

### 04/11/2026

**Produção feita (~19h10 às ~19h25, adiantada da janela das 20h, depois do whitelabel).** Detalhe
na `gmud-ts-5536.md` (portal: GDM-352), em "Evidências", item "Produção, execução".
- **Cessão** `prod-579ad13` (`release/20261104`, PR #2743, sem a TS-5537) em `asgard-production` e
  `viva-production`. A migration `c3f81d7a5e24` rodou às 19:20 e foi validada: 156 produtos, 0
  divergentes.
- **Argocd** (merge da `chore/TS-5536-worker-fechamento`): `fake-batch-closing` com 2 réplicas,
  sondas e 4 tarefas por pod, pela `CONCORRENCIA_POR_FILA` do Parameter Store.
- **BFF** `prod-f0511cb` e **Portal** `prod-2ff9802` (`release/20261104-artemis`, PRs #264 e #287),
  nas três marcas.
- **Sandbox antes:** S1, exclusão, S2, S8 e S9 ok. Achado e corrigido: diálogo de confirmação
  largo demais; o `DialogService` ganhou teto de 560 px (PR #287; sandbox pela #288).
- **Do dia:** concorrência por fila no lugar da `CELERY_WORKER_CONCURRENCY` do values (o
  Parameter Store vencia); TS-5537 fora, a pedido do time; scripts da modalidade em
  `attachments/sql/closing-modality-{preview,validate,apply}.sql`; pendências do `viva-production`,
  renomear a coluna da modalidade e variáveis repetidas nos workers em `after-v2.md`.
- **Para o negócio:** resumo em linguagem simples mandado no grupo; a operação acompanha o primeiro
  uso em 05/11.

**Nova frente (noite):** o Rafael Frankl sai da empresa e a liquidação do Mercato Libero que ele
rodava na EC2 de automações vem para a V2. Criada a [tarefa 13](../vm-migration/tasks/13-mercato-libero-settlement.md),
só com o contexto, e a [evidência de 04/11](evidence/mercato-libero-ec2-calls-2026-11-04.md): a
máquina segue chamando a cessão todo dia, com pico às 16h–17h de Brasília. As telas de operações
dele foram para o projeto novo `projects/vm-migration/`, que guarda o inventário
da máquina (tarefa 01 de lá). Recorte da 13, a pedido do Pietro: a V2 cuida do sistema em diante,
com o fechamento automático por horário de corte da tarefa 11 no lugar da varredura, tudo na rota
nova (`refact.py`), inclusive o `POST /liquidacao/` que a varredura chama (migra antes ou junto).
A chegada dos dados fica com o time. Contingência pelo agendamento antigo pendente na D25.

### 03/11/2026

**Decisões do dia** (detalhe em `decisions.md`):
- Todo análogo no `refact.py` substitui o código antigo: (1) roda só na tela; (2) os outros
  escopos (`POST /liquidacao/`, automático, agendado, máquina de estados) passam a usá-lo;
  (3) o legado é apagado. Guarda e correção só no `refact.py`. A migração começa depois da
  semana de testes de tela.
- Código da cessão em PT-BR, inclusive o inglês que já existe no `refact.py` (tradução marcada
  para 04/11; escopo a decidir: só nomes internos ou também rotas, fila, task, chaves do Redis,
  JSON de status e chaves de log).
- Chart do argocd não muda (desligamento fica em 30 s).

**Cards novos:** TS-5536 (listagem, exclusão, busca de pagamentos e worker no fluxo novo) e
TS-5537 (B18), no épico TS-5278.

**Desenvolvido e revisado pelo Pietro (todos os testes passando):**
- **Cessão, `feature/TS-5536-listagem-fluxo-novo`:** listagem nova no `refact.py` (chave pela
  modalidade, `qtd_aptos` pela D9, `GET /liquidacao/fake-batches`); exclusão nova
  (`DELETE /liquidacao/fake-batches`: só pagamentos sem lote da linha, do dia na linha `origem:`;
  `FOR UPDATE` e reconferência; uma transação por liquidação; continua sozinha em tarefas de
  ~400 s; não depende do Redis para terminar; trava da linha compartilhada com o fechamento);
  status do fechamento devolve também a exclusão (`operation`); busca de pagamentos da linha
  (`GET /liquidacao/fake-batches/payments`). Prova de concorrência em Postgres e Redis reais.
- **BFF e front, mesma branch:** usam as três rotas; o Fechar só habilita com apto ("N de M
  registros aptos"); a exclusão manda a chave e o dia; a tela acompanha a exclusão pelo status.
- **Cessão, `chore/TS-5536-worker-fechamento`:** probes por arquivo e `exec` só no worker sem
  consumer; **argocd**, mesma branch: duas réplicas e probes (sobe junto com a imagem da cessão
  ou depois, nunca antes).
- **Cessão, `fix/TS-5537-callbacks-nulos-na-liberacao`:** `callbacks or []` na esteira da cessão.

**Achados:** B23 (excluir pela tela apaga remessas inteiras), B24 (Redis de produção cheio
descartou ~19,7 mi chaves em outubro), origem do B18 (TS-187, de 06/2025; 10 contratos do produto
15 presos) e causa do B21 (lotes nascem vazios no automático). Medição da listagem em
`evidence/fake-listing-replica-2026-11-03.md`: custo igual à antiga.

### Até 26/10/2026

O desenvolvimento da V2 começou em 05/10/2026. O escopo inicial é a tela de lotes de liquidação da platform-cessao, ou seja, o fechamento e a conciliação dos lotes, com a **performance** como ponto principal. A DBA revisa as queries; a parte de aplicação fica com a gente.

Situação das tarefas, pela tabela do `README.md` (última edição em 20/10):

| Tarefa | Situação |
|---|---|
| 01, réplica de leitura | concluída (PR #2628, 07/10; variável no Parameter Store), TS-5279 |
| 03, fechamento mais rápido e assíncrono | em produção (cessão 19/10, BFF e front 20/10), TS-5377; casos e plano de 20/10 em `tasks/03-post-production-cases.md` |
| 12, lotes reais: buscar os lotes antes dos valores | **prioridade máxima** (14/10); mapeada; depende da D21 |
| 02, dois modos de fechamento (chave ou proc_id) | desenho alinhado |
| 04, 05, 06, 07 | mapeadas (a 04 espera a revisão da DBA; a 06 espera a decisão D4) |
| 08, Genius: reenvio e logs de erro | mapeada (revisada em 13/10); depende das D12 a D16 |
| 09, lote automático da Voltis | aguardando dados (configs do produto) |
| 10, fluxo da Genius para a Dayvale | aguardando descoberta (APIs da Dayvale e TS-5207) |
| 11, fechamento por horário de corte | ideia; depende da 02 e da D8 |

O que o histórico de commits registra depois disso (20 a 22/10):

- **20/10, TS-5383:**
  - a premissa da D21 e o SQL foram validados na réplica;
  - publicada só com código, e depois registrada em produção com as primeiras horas;
  - hotfix do detalhe do lote real pelo `lote_id`.
- **20/10, fase 1 da TS-5377 (robustez do fechamento):** a GMUD seguiu pelas releases de 20/10. Com a fase 1 em produção, a GMUD passou a ser retroativa.
- **21/10:** métricas de produção do fechamento e dos lotes reais.
- **22/10:** a GMUD da TS-5377 de 19/10 virou retroativa; a GMUD da fase 1 recebeu o uso em produção e o rollback; a GMUD da TS-5383 recebeu o hotfix do detalhe pelo `lote_id`; as prioridades das GMUDs e o ambiente da Viva na TS-5383 foram registrados; os testes de 22/10 das GMUDs da TS-5377 e da TS-5383 foram registrados.
- **Último commit da pasta (22/10):** status das GMUDs da TS-5377 sem pendência de teste.

As GMUDs estão em `gmud-ts-5377.md`, `gmud-ts-5377-phase1.md`, `gmud-ts-5383.md` e `gmud-ts-5279.md`.

## Branches e worktrees

Worktrees em `~/repos/.artemis_v2/worktrees/`. Cópia do trabalho de 03/11 antes dos commits
(patch e árvore final de cada worktree) em `~/repos/.artemis_v2/agentes/backup-20261103/`
(`arvores.txt` tem a árvore aprovada de cada uma).

**Situação em 13/11** (conferida com `git status` em cada worktree):
- **Enviadas, sem nada local:** `ts5567-{cessao,bff,front}`, `ts5568-bff`, `ts5569-cessao`,
  `ts5570-cessao`, `ts5571-{cessao,front}`, `ts5572-cessao`, `ts5582-{cessao,bff,front}`,
  `ts5583-cessao`, `ts5584-shared`, `ts5585-{cessao,shared}`, `ts5596-cessao`,
  `ts5624-{cessao,bff,front}`, `ts5620-parser` (apl-cessao-parser-script). Estado das PRs não
  conferido.
- **Sem commit:** `ts5620-cessao` (`feature/TS-5620-liquidar-lote-real`), `ts5620-bff` e
  `ts5620-front` (`feature/TS-5620-liquidate-batch`), esperando a revisão do Pietro.
- `preview-front` (`preview/artemis-v2-front`) tem 1 arquivo alterado, fora dos cards.
- Rascunhos dos agentes da tarefa 14 em `~/repos/.artemis_v2/agentes/ts14/`; mapeamento da TS-5620
  em `~/repos/.artemis_v2/agentes/ts13-exec/atlas-omnis/` (fora do repo).

| Repo | Branch | Worktree | Situação em 03/11 (em produção desde 04/11) |
|---|---|---|---|
| cessão | `fix/TS-5537-callbacks-nulos-na-liberacao` | `ts5537` | 1 commit, no remoto |
| cessão | `chore/TS-5536-worker-fechamento` | `ts5536-worker` | 2 commits, no remoto |
| argocd | `chore/TS-5536-worker-fechamento` | `argocd-ts5536` | 1 commit, no remoto |
| cessão | `feature/TS-5536-listagem-fluxo-novo` | `ts5536-listagem` | 8 commits, no remoto (base `8873832dd`) |
| BFF | `feature/TS-5536-listagem-fluxo-novo` | `bff-ts5536` | 7 commits, no remoto (base `3bf3e82`) |
| front | `feature/TS-5536-listagem-fluxo-novo` | `front-ts5536` | 4 commits, no remoto (base `bf378f60`) |

As três `feature/TS-5536-…` partem da `feature/TS-5435-fechamento-por-proc-id` (que contém a fase 2).

O README e o histórico não registram branches nem worktrees. O código da V2 vive nos repositórios da empresa; confira lá a situação de cada branch antes de continuar uma tarefa. Todas as referências `arquivo:linha` do README valem para os commits de `origin/master` de 05/10/2026 listados nele.

## Próximo passo

1. **TS-6098, zeradas do 80:** em Concluído desde 09/12 (passagem de produção encerrada); a rodada
   agendada que não relê o dia anterior virou a TS-6115 (Tarefas pendentes).
2. **Linha do 1043:** conferir o fechamento pela operação e atualizar as evidências.
3. **4, 81 e 1406:** validados em 03/12. Falta medir a diferença publicado × entrou no lote (D9)
   nos quatro.
4. **Performance** (passagem `HANDOFF-20261211-p7-tela-unica-e-release-sandbox.md`): fechar o
   desenho da tela única de lotes (apresentar as abordagens); P7 na cessão e no BFF; montar a release
   da sandbox com as entregas commitadas; depois dos merges, tags e argocd; até 15/12.
5. **Card do beat:** continua parado.
6. **Depois:** cards da migration (`idle_in_transaction_session_timeout`, `lock_timeout`,
   `pg_blocking_pids`); janela de 24/11 (GDM-374, TS-5925, Parte A, C2); D42, D43, B31, DBA,
   TS-5620, S1 a S14.
