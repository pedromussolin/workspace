# D43: nova tentativa na entrada, conferência dos avulsos e gatilhos de fechamento

Status: desenho revisto em 08/12/2026, com as respostas do Pietro de 07/12 e 08/12, a revisão de
27/11 (itens D-R, no `consolidado.md` da pasta privada do projeto) e a revisão dos gatilhos de
fechamento de 08/12 (casos G1 a G14, em `agents/review-20261208/gatilhos-de-fechamento.md` da mesma
pasta). Primeira versão: 26/11. Código citado contra a cessão `origin/master` **0dea9145c** (07/12),
salvo indicação. Muda a D42. [C] = conferido no código, na réplica ou no Datadog; [H] = hipótese, com o
caminho para validar. "[minha decisão]" marca o que o Pietro não decidiu e pode trocar na revisão.

**Revisto na noite de 08/12:** o padrão do fechamento passa de 7 dias para o dia, com o lote do dia
(Pietro, 08/12, perguntas 24 (a) e 25 (a)): cada pagamento entra no lote aberto da chave do dia em que
chegou, e cada lote leva os avulsos do seu dia. O desenho do lote do dia está em
[30](30-daily-open-batch-design.md); aqui mudam a 5.2, a 5.3 e a ordem.

**Termos (Pietro, 07/12, perguntas 9 e 10):**
- **avulso:** pagamento sem lote (`liquidacao_lote_id IS NULL`), em qualquer estado;
- **avulso apto:** o avulso que um fechamento leva (regra de `_eligible_payments_query`,
  `cessao/api/liquidacao/refact.py:676-698`: liquidação `cadastrado`, produto da liquidação, cessão do
  contrato `cadastrado` e contrato não apagado);
- **conferência dos avulsos:** o que a versão de 26/11 chamava de "conciliação do lote" (o nome já é
  da checagem de saldo antes do envio à administradora);
- **regularização:** o destino do estoque de avulsos antigos (antes "limpeza");
- **vigente:** a linha de `liquidacao_lote_vigente` que aponta para o lote aberto de cada chave;
- **retardatário:** pagamento de remessa que vira `cadastrado` depois de a remessa fechar;
- **backstop:** a rotina de 30 min que retoma remessa automática parada (`fechar_remessas_presas`,
  `refact.py:3173`).

## 1. Por que

O lote aberto (TS-5567, em produção desde 24/11) põe cada pagamento no lote da chave quando ele
chega. Quem não consegue entrar fica avulso, e hoje todo fechamento procura os avulsos aptos da chave,
de qualquer data, para não perdê-los.

- **[C]** Essa procura levou 255 s e 233 s nas rodadas das 16h e 17h de 25/11 do produto 15, com
  limite de 480 s (`evidence/scheduled-closing-production-2026-11-25.md`), e ~245 s nos produtos 4,
  15, 81 e 1406 na rodada das 20:45 de 02/12, com 0 chaves achadas.
- **[C]** A tela "Fechar lotes" tem a mesma causa: `contar_avulsos_fora_da_janela`
  (`refact.py:1171`) lê todo o conjunto sem lote; `GET /liquidacao/fake-batches` levou de 142 a 338 s
  em 02/12.
- **[C]** A única origem de avulso novo é o recuo por trava: de 27/11 a 07/12, 10.407 eventos
  `"Pagamento de liquidação ficou sem lote aberto"`, todos com `motivo` `OperationalError` (espera da
  trava do vigente), 8.895 deles em 30/11. Desde a TS-6011 (trava compartilhada, release de 01/12),
  zero de 05/12 a 07/12.
- **[C]** Réplica, 07/12: 125 avulsos aptos desde 24/11, todos de produtos manuais `por_chave` à espera
  do operador (7 do 1571, de antes do lote aberto; 59 do 1835; 59 do 1340).
- **[C]** Estoque: 1.031.254 pagamentos sem lote, quase todos aptos (amostra de 1%). 1802 com 524.474
  (24/07 a 11/11/2026), 1670 com 296.936, 30, 31 e 29 com 166 mil (2021 a 2025), 219 com 19.336, 1505
  com 14.051; o resto abaixo de 5 mil. Toda busca de avulsos sem janela percorre esse estoque para
  achar umas centenas.
- **[C]** A revisão de 08/12 achou 14 falhas nos gatilhos de fechamento que a versão de 26/11 não
  cobria. A causa comum: a configuração do fechamento é gravada sem olhar o que está em andamento; o
  vigente guarda a chave de quando nasceu; o lote fechado e ainda não enviado não tem estado próprio; a
  remessa automática depende de uma conta exata.

O Pietro, em 25/11: "não quero que eles fiquem soltos, isso de ficar levando os pagamentos soltos eu
acho péssimo, além de prejudicar performance". Em 07/12: "não podem ficar pagamentos avulsos, os
avulsos deveriam ser meio que descartáveis, algo que ninguém vai querer ver".

## 2. Objetivos

1. **Nenhum avulso sem destino.** O recuo por trava é resolvido na chegada, pela nova tentativa.
2. **Fechamento sem procurar avulsos de qualquer data.** Tela, horário e automático: os avulsos do dia
   de cada lote (lote do dia, tarefa 30). Tela com a marcação: até 3 meses (5.2).
3. **Pagamento de remessa só no lote da remessa,** em qualquer gatilho (Pietro, 07/12, pergunta 5:
   "Não pode ficar em outro lote").
4. **Lote fechado sempre vai à esteira** (G2).
5. **A troca de gatilho ou agrupamento não deixa lote sem dono** (5.6).
6. **Nada fecha nem anda sem a operação** (Pietro, 08/12, pergunta 22).
7. **Rede de segurança:** o que escapar por erro gera alerta interno, num monitor do Datadog (Pietro,
   08/12, pergunta 6).

**Fora do escopo:**
- o estoque de avulsos antigos, que fica como está (Pietro, 08/12, pergunta 15 (c)); a regularização
  (D-R9) vem depois, por comando;
- o agrupamento das chaves;
- os totais das listagens (TS-5733, tarefa 04);
- renegociação, recompra e aditamento (pergunta 7, aberta, seção 8);
- o apagamento de contrato, que não muda (Pietro, 08/12, pergunta 20).

**O que seria fracasso mesmo funcionando:** pagamento de remessa em outro lote; liquidação virando
`errado` por causa da entrada; alerta disparando todo dia por caso esperado; lote fechado que ninguém
envia; troca de configuração que deixa lote aberto sem dono.

## 3. Abordagens

| Abordagem | O que troca | Decisão |
| --- | --- | --- |
| **A. Nova tentativa na chegada + conferência dos avulsos antes do envio e depois, janela do dia** | o avulso vira exceção; o fechamento só procura quando a contagem não bate | **escolhida** (D43 1a e 2a, 25/11; refinada em 26/11, 07/12 e 08/12; a janela era de 7 dias até a noite de 08/12) |
| B. Manter a procura no fechamento, com janela de N dias (D43 2b) | simples, mas todo fechamento continua procurando | descartada pelo Pietro em 25/11 |
| C. Espera maior pela trava dentro da gravação do `cadastrado` (D43 1b) | menos recuos, mas prende os workers da liquidação nas rajadas | descartada em 25/11 |
| D. Entrada no momento em que o pagamento fica apto (D9 tardia, recompra) | cobre a cessão que termina depois | descartada em 26/11: os dados mostram zero D9 tardia |

## 4. Como funciona hoje [C]

- **Entrada:** `_chama_estado` (`cessao/framework/liquidacao/estados_liquidacao.py:92-109`) chama
  `_entrar_no_lote_aberto` (`:66-77`; a renegociação não entra, `:73`), que chama
  `entrar_no_lote_aberto_da_liquidacao` (`refact.py:4318`) dentro da gravação do `cadastrado`. A
  entrada trava a linha do vigente em modo compartilhado (`FOR SHARE`, `travar_vigente_aberto`,
  `:1773`, desde a TS-6011) com `lock_timeout` de 2 s (`LOTE_ABERTO_LOCK_TIMEOUT_MS`, `:129`); a trava
  dura até o commit do `cadastrado`. Falha vira recuo: o aviso `"Pagamento de liquidação ficou sem lote
  aberto"` e o pagamento avulso. A liquidação nunca vira `errado` por causa da entrada.
- **D9 em silêncio:** as chaves saem de `chaves_da_liquidacao_para_lote_aberto` (`:1701`), sem a D9; a
  D9 entra só no `UPDATE` (`_vincular_pagamentos_ao_lote_aberto`, `:1857`). Pagamento barrado pela D9
  fica avulso sem aviso.
- **Fechamento por chave** (tela, horário): `_close_fake_batch` (`:4074`) fecha o vigente, junta
  **todos** os avulsos aptos da chave, de qualquer data (`assign_fake_batch_payments`, `:1687`),
  comita (`:4156`), limpa o cache e só então envia à esteira (`:4168`).
- **Rodada por horário:** `chaves_a_fechar_do_produto` (`:2905`) une os vigentes abertos
  (`_chaves_com_lote_aberto_query`, `:2882`, que não olha o estado do lote nem se ele tem pagamento)
  às chaves com avulso apto de qualquer data (`_chaves_com_pagamento_sem_lote_apto_query`, `:2853`): é
  a consulta de 255 s.
- **Remessa automática:** o total esperado é o número de pagamentos lidos no upload, registrado antes
  de publicar as tarefas (`cessao/api/operacao/viewer.py:777`, `:848`), e só para o produto que já é
  automático (`registrar_remessa_automatica`, `refact.py:3026`). O gancho
  `ao_concluir_pagamento_da_liquidacao` (`:3048`) fecha quando os processos terminais chegam ao
  total. `_close_remittance_fake_batch` (`:4172`) leva os avulsos da remessa ao lote do mesmo fundo e
  originador, comita (`:4227`) e envia (`:4236`). O retardatário pede o fechamento de novo e ganha
  **outro lote** (`_refazer_pedido_do_pagamento_retardatario`, `:3250`, evento em DEBUG). O backstop
  pega a remessa `processando` depois de 2 h sem mudança e sem processo em andamento (`:3231-3236`,
  `TOLERANCIA_REMESSA_PROCESSANDO`, `:379`) e a esquece depois de 7 dias (`remessas_presas`, `:1415`).
- **Configuração do fechamento:** a tela grava direto; o BFF só grava e loga o evento `"Product
  liquidation closing settings changed"`. O único aviso do backend é o de agendamentos desligados ao
  sair do agendado (`cessao/api/produto/sevice.py:38-66`).
- **Índice:** a réplica tem `idx_liquidacao_pag_data_filtrada` (`data_criacao` dos pagamentos sem
  lote), só em produção (D-R8). Uma busca de avulsos de um dia levou 67 ms na réplica em 26/11.

## 5. O desenho

### 5.1 Na chegada: nova tentativa

1. A primeira entrada continua como hoje, na gravação do `cadastrado`.
2. **Recuo agenda uma nova tentativa,** publicada depois do commit do `cadastrado` (antes dele, a
   tarefa não enxergaria o `cadastrado`). Uma tarefa por liquidação, com o `liquidacao_uuid`.
3. **A publicação nunca levanta** (D-R3): com a confirmação do RabbitMQ ligada, uma falha ali viraria
   a liquidação já `cadastrado` em `errado`. Falha de publicação loga um ERROR próprio e o pagamento
   fica para a conferência de hora em hora.
4. **Fila `liquidacao_lote_celery`** (D-R2), não a `liquidacao_celery`, que chegou a 158.882 mensagens
   prontas em 7 dias, com pico das 11:40 às 12:10 UTC; a tentativa atrasaria de 20 a 30 min. Sem fila
   nova, sem mudança no argocd.
5. **A tarefa entra no lote aberto numa transação própria e curta,** só com a entrada; a trava dura o
   `UPDATE`, não a gravação inteira. Mesma regra de entrada: vigente travado, lote `pendente`, D9,
   `UPDATE` guardado por `liquidacao_lote_id IS NULL`.
6. **Espera crescente a partir de 30 s, até ~10 min do recuo,** com sorteio nos intervalos para as
   tentativas de uma rajada não baterem juntas. Os intervalos exatos ficam com quem constrói.
7. **Termina sem erro** quando o pagamento já está num lote, quando a liquidação saiu de `cadastrado`
   ou foi apagada.
8. **Esgotou:** um ERROR por liquidação (`"Pagamento de liquidação não entrou no lote aberto depois
   das novas tentativas"`, `extra` com `liquidacao_uuid`, `produto_id`, `chave`, `tentativas`) e um
   monitor no Datadog por chave.
9. **Eventos próprios** (D-R12, N-R5): a nova tentativa não reaproveita os eventos da primeira
   entrada; os de hoje ganham o campo `tentativa` (só acréscimo), `qtd_chaves_sem_lote` e a duração em
   `duracao_ms`.
10. **D9 na entrada vira aviso [minha decisão]:** chave achada e pagamento barrado pela D9 gera um
    WARNING próprio, depois de reconferir a D9 (D-R13). Hoje isso "deveria ser impossível"; o aviso
    mostra na hora se acontecer.
11. **Pagamento de remessa nunca em outro lote, em qualquer gatilho** (Pietro, 07/12, pergunta 5 (a);
    D-R1). A guarda fica no próprio vigente do par (remessa, fundo, originador), e não no estado de
    `liquidacao_remessa`, que só existe no automático e cujo `fechada` quer dizer "pedidos feitos".
    Cobre os dois pontos que criam o segundo lote: a entrada que reabre o vigente fechado
    (`_apontar_vigente_para_lote_novo`, `:1883`) e o fechamento da remessa que cria lote novo para o
    par sem lote `pendente`.
12. **A nova tentativa refaz a entrada da liquidação inteira,** pela mesma função: ela já escolhe só
    as chaves com pagamento ainda sem lote (`:1701`).
13. **Interruptor e portão valem na hora da tentativa [minha decisão]:** com
    `LIQUIDACAO_LOTE_ABERTO_DESLIGADO` ligado ou o produto fora do lote aberto, a tentativa termina sem
    erro (INFO) e o pagamento fica para a conferência.

### 5.2 Fechamento: a janela e a marcação da tela

1. **Horário e automático:** cada lote do dia leva os avulsos aptos da chave com `data_criacao` (a data
   em que o pagamento chegou ao sistema, não a data do pagamento) no seu dia de Brasília, pelo índice dos
   avulsos (tarefa 30, 4.5). Até a noite de 08/12 eram 7 dias.
2. **Tela, sem a marcação:** o mesmo dia de cada lote (Pietro, 08/12: "quero só daquele dia, inclusive
   isso deveria servir para a listagem").
3. **Tela, com a marcação:** um campo de data, no máximo 3 meses para trás; o fechamento leva os
   avulsos aptos da chave desde essa data. A opção "estoque todo" não existe (Pietro, 08/12, pergunta
   16: "O teto poderia ser 3 meses ... Limitarmos inclusive o input de data"). Esses avulsos vão num
   lote por dia de chegada, por padrão, com a opção de juntá-los no lote da linha (Pietro, 08/12,
   pergunta 30 (b); fluxo na tarefa 30, 4.10).
   - **[C]** Pelo estoque por mês de criação (réplica, 07/12), de setembro a dezembro há no máximo
     ~20,3 mil avulsos somando todos os produtos (set 15.914, out 1.987, nov 2.387, dez 59). O maior
     lote possível fica abaixo do maior lote aberto já visto (73.559). O G1 da revisão (o 1802 inteiro,
     524 mil pagamentos, num `UPDATE` só, com o vigente travado e limite de 480 s) deixa de existir: o
     estoque do 1802 é quase todo de agosto e fica fora, como na pergunta 15 (c).
4. **Um predicado só** para a contagem do diálogo, o pré-teste do pedido e o fechamento (D-R6): o que
   a tela mostra é o que o lote leva.
5. **Contagem na hora, só da chave clicada, só quando o operador marca** (Pietro, 08/12, pergunta 4.2:
   "Não poderia ter uma visão desatualizada?"). Nada de contagem guardada ou view. A contagem limitada
   a 3 meses pelo índice dos avulsos é barata [H: medir com `EXPLAIN` na réplica, às 16h].
   `contar_avulsos_fora_da_janela` (`:1171`) sai: com a listagem por dia, o avulso é linha do seu dia
   (tarefa 30, 4.6).
6. **Conferir antes de procurar:** contar os avulsos aptos da janela, sob a trava do vigente (D-R14).
   Zero: fecha só o lote aberto. Diferente de zero: procura esses avulsos (o mesmo predicado), põe no
   lote, na mesma transação do fechamento, e registra o evento `"Conferência dos avulsos achou
   pagamentos"` com as contagens.
7. **Alerta só para o que não devia ser avulso** (D-R4): pagamento que passou pela entrada e está
   avulso há mais que a janela da nova tentativa (~10 min desde o `cadastrado`). Mais novo que isso é
   nova tentativa em andamento. Renegociação, recompra e aditamento, produto sem configuração e entrada
   desligada não alertam.
8. **Rodada por horário** (passo 4a, D-R10): as chaves passam a ser os vigentes abertos **com lote
   `pendente` e com pagamento** (G4, G10) mais as chaves com avulso apto do dia corrente de Brasília
   (tarefa 30, 4.5). Tira a
   consulta de 255 s e faz a rodada ignorar os lotes vazios (os 27.399 vazios do 1109) e os vigentes
   que apontam para lote `concluido` (2.077), sem fechar nenhum deles (Pietro, 08/12, pergunta 22).
   Teto de chaves por rodada, com o excedente no log.

### 5.3 Depois do commit: enviar primeiro, conferir depois

1. **Enviar logo depois do commit** (G2) **[minha decisão, antes de qualquer etapa que ponha
   trabalho depois do commit]:** em `_close_fake_batch` e em `_close_remittance_fake_batch`, o envio
   (`:4168` e `:4236`) passa para logo depois do commit (`:4156` e `:4227`); limpeza do cache,
   contagem e conferência vêm depois do envio. Por quê: se o worker morre entre o commit e o envio,
   nada reenvia o lote, e a contagem e a conferência levariam essa janela de milissegundos para dezenas
   de segundos.
2. **O backstop reenvia lote parado:** lote `pendente` com fechamento registrado há mais de 15 min e
   sem envio volta à esteira, com um ERROR. A esteira parte do estado atual do lote, então o reenvio é
   seguro.
3. **A tentativa 2 com "nada a fechar" reenvia** os lotes que a tentativa 1 registrou para a mesma
   chave (`run_fake_batch_closing`, `:3941`).
4. **Conferência depois do fechamento por chave** (tela e horário): avulso apto da chave nos dias que
   o fechamento levou é sobra de erro. Vai pela entrada da 5.1 ao lote do dia em que chegou, uma
   liquidação por vez, cada uma na sua transação curta, com alerta. Na rodada por horário, roda uma vez
   no fim, por produto.
5. **Conferência de hora em hora** (D-R5): avulso apto com mais que a janela da nova tentativa,
   chegado hoje ou ontem (dias de Brasília, para cobrir a meia-noite), vai pela 5.1 ao lote do dia em que
   chegou, com alerta. Se o lote daquele dia já fechou, a 5.1 abre outro lote do mesmo dia, que sai no
   próximo fechamento da chave. Cobre a nova tentativa que não rodou (69 dos 73 fechamentos de chave da
   revisão de 27/11 foram pela tela).
6. **Conferência diária:** uma vez por dia, pelo agendador do banco, conta por produto os avulsos aptos
   **criados depois de 24/11 21:46 UTC**, quando o lote aberto entrou no ar (Pietro, 08/12, pergunta
   4.4). Leva-os pela 5.1 ao lote do dia em que cada um chegou (um lote novo daquele dia, se o dele já
   fechou), com alerta; na remessa, só alerta. Fora desse corte está o estoque, que fica (15 (c)); sem
   o corte, o alerta dispararia todo dia sobre ele.
   - Aparece na aba Liquidação da configuração do produto, com rótulo, como a retomada das remessas
     (Pietro, 07/12, pergunta 11 (a)).
7. **Retardatário:** na remessa `por_remessa`, só alerta, sem lote novo (Pietro, 07/12, pergunta 6
   (a); D-R7); o evento sobe de DEBUG para INFO. No automático `por_chave`, continua pedindo o
   fechamento da chave, porque lá "só alerta" deixaria o pagamento parado.
8. **Remessa em `fechando` conta como `fechada`** para o pagamento que vira `cadastrado` nesse
   intervalo (G11): o mesmo caminho do retardatário, com o evento em INFO. Hoje o gancho sai sem fazer
   nada (`:3067-3075`).

### 5.4 O estoque antigo

- Fica como está (Pietro, 08/12, pergunta 15 (c)): "o produto 1802 é um dev que cuida deste produto
  ... disse que ele mesmo sobe manualmente esses pagamentos e fecha os lotes ... por enquanto não quero
  mexer nisso". **[C]** Na amostra de 1% dos avulsos do 1802, 5.242 de 5.244 são liquidações comuns de
  arquivo CNAB, não renegociações.
- Deixa de ser pré-requisito da janela (versão de 26/11): a conferência diária cobre os avulsos depois
  de 24/11 21:46 UTC, e o estoque está fora por decisão. Com a marcação da 5.2, o operador ainda leva
  os avulsos de até 3 meses de uma chave.
- **Regularização** (D-R9), depois, por comando: medir idades e duplicidade; duas fases (pôr nos
  lotes, conferir, enviar); em blocos; com o negócio. O comando pode levar o que passa de 3 meses.

### 5.5 Remessa automática: o total esperado e a remessa presa

1. **O duplicado sai do total esperado** (Pietro, 08/12, pergunta 19; G8). O duplicado é recusado e
   não cria processo, como hoje: `LiquidacaoDuplicadaError` (`cessao/receptores/liquidacao.py:127`,
   `:178`). Mas o total esperado é o número de linhas lidas no upload, que o inclui; a remessa nunca
   chega a ele e só fecha pelo backstop, de 2 h a 2h30 depois. O receptor passa a contar o duplicado e
   a falha antes da esteira como recusados da remessa, somados aos terminais. A falha ao publicar um
   bloco (`"Erro ao publicar chunk no celery"`, `api/operacao/viewer.py:793`, `:864`) desconta o bloco
   do total. **[C]** Datadog, 30 dias até 08/12: 10 das 133 remessas automáticas fechadas foram pelo
   backstop.
2. **Remessa presa: alerta, nada fecha sozinho** (Pietro, 08/12, pergunta 18: "deveríamos entender a
   origem disso primeiro"; G6). O backstop loga um WARNING por remessa que aguarda há mais de 24 h, com
   os processos presos no `extra`, e um ERROR uma vez antes de ela sair da janela de 7 dias. A tela
   continua recusando fechar a remessa em andamento (D23). No primeiro caso real, investigar: se for
   worker morto no meio da esteira, a correção é nossa. **[C]** Datadog: 20 rodadas do backstop com
   `aguardando > 0` de 25/11 a 01/12 (no máximo 4, em 30/11), todas resolvidas; nenhuma depois.
3. **O gancho pede também as chaves dos lotes abertos com pagamento da remessa** (G3) **[minha
   decisão]:** além das chaves do agrupamento atual, a chave do vigente de cada lote aberto onde há
   pagamento da remessa (a expressão `_chave_do_vigente_aberto` já existe, `:2882-2893`). Por quê: com
   o agrupamento trocado no meio da remessa, parte dela fica num lote que ninguém pede.
4. **Linha `origem:` não leva pagamento de remessa** (G9) **[minha decisão]:** com o produto em
   `por_remessa`, o fechamento da linha antiga não leva avulso com `proc_id` de remessa. Por quê: é a
   regra do objetivo 3.

### 5.6 Troca de gatilho ou de agrupamento

1. **Uma rota nova da cessão, só de leitura,** devolve por produto: lotes abertos com pagamento por
   chave (e a data do mais antigo); remessas em `processando` e em `fechando`; avulsos aptos; e, na
   escolha do automático, a amostra de envios da 5.6.5.
2. **Recusada durante um fechamento** em andamento no produto (trava da linha no Redis) ou com remessa
   em `fechando`.
3. **Com lote aberto com pagamento: "fechar e trocar"** (Pietro, 08/12, pergunta 17 (a)). O front
   mostra as contagens e oferece fechar e trocar, com a confirmação do operador; sem confirmação, nada
   muda. O fechamento é o da tela, pela mesma fila. Lote vazio não conta: os 27.399 do 1109 não travam
   nada. É a operação que decide (pergunta 22).
4. **Remessa em `processando`, de ou para automático, recusa a troca até terminar** (G7) **[minha
   decisão]:** a remessa em andamento não pode ser fechada pela tela (D23), e registrá-la no automático
   exige o total do upload, que só é gravado para produto que já é automático
   (`registrar_remessa_automatica`, `refact.py:3026`). O front mostra a contagem.
5. **Aviso ao escolher automático** (Pietro, 08/12, pergunta 21 (a)): a rota conta, numa amostra de
   até 1.000 processos do produto nos últimos 7 dias, quantos são envios (`proc_id`) de 1 pagamento, e
   o front avisa "nos últimos 7 dias, este produto recebeu N envios de 1 pagamento; no automático, cada
   envio vira um lote", com confirmação.
   - **[C]** Preço, réplica, 08/12: 0,26 s no 80, 0,40 s no 1472 e no 845, com parte do índice de
     data em memória pela consulta anterior; frio, [H] poucos segundos. A contagem exata de 7 dias de
     todos os produtos levou 50 s e não serve para tela.
   - **[C]** Benefício, 7 dias até 08/12: o 80 teve 2.301.768 envios de 1 pagamento (de 2.301.772); o
     81, 264 mil; o 15, 259 mil; o 4, 153 mil; o 1109, 37 mil; o 713, 30 mil; o 581, 26 mil; o 1406, 23
     mil; o 1373, 15 mil. Se o 80 virasse automático, ~330 mil lotes por dia.
6. **Os avisos do front,** com as contagens da rota:
   1. **Troca de agrupamento com lotes abertos com pagamento:** "Há N lotes abertos com pagamento no
      agrupamento atual (o mais antigo de DD/MM). Para mudar, eles serão fechados agora." Botão
      "Fechar e trocar" (G3).
   2. **Para "por chave sem origem":** "A linha nova vai juntar os lotes abertos deste fundo e
      originador. Acima de 100 lotes, o fechamento pode passar do tempo limite." (o 1043: 177 lotes e 6
      tempos esgotados).
   3. **Para ou de "por remessa", com remessa em andamento:** "Há N remessas em andamento. A troca fica
      disponível quando elas terminarem." (G3, G9).
   4. **Para automático, com remessas em andamento:** o mesmo bloqueio, com a contagem (G7).
   5. **Para automático, sempre:** "Cada envio vira uma remessa e fecha quando todos os pagamentos
      terminam. Com pagamento que falhou antes da esteira, a remessa fecha pela rotina de segurança em
      até 2h30 e pode passar do horário de corte." Mais a amostra da 5.6.5.
   6. **Saindo do automático, com remessas em andamento:** o mesmo bloqueio.
   7. **Para agendado:** "No próximo horário, N lotes abertos com pagamento serão fechados." Lote vazio
      não entra (5.2.8).
   8. **Para manual:** "Nada fecha sozinho. Os lotes abertos e as remessas novas só vão para a
      administradora quando alguém fechar."

### 5.7 Lote que fica vazio

- **Sai junto, na mesma transação** (Pietro, 08/12, pergunta 20: "O lote deveria ser apagado junto se
  ficar vazio"; G5). Na exclusão pela tela (`_excluir_liquidacao`, `:4540`), no apagamento legado
  (`cessao/tasks/liquidacao.py:126-160`; pela rota, só com lote `pendente`,
  `cessao/api/liquidacao/validator.py:47-71`) e no `mover_lote`
  (`cessao/tasks/liquidacao_lote.py:111-120`): se o lote aberto do vigente travado ficou sem pagamento,
  o vigente é fechado e o lote sai, com o mesmo tratamento do SQL de 02/12.
- **Como o lote sai: `descartado`** (Pietro, 08/12, D45 (a)), o estado final da D26 (10/11), e não
  `DELETE`. Por quê: a D26 recusou a exclusão para guardar o rastro e para o retorno tardio da
  administradora achar o lote; o `descartado` some da operação do mesmo jeito.
  - Já está na `master` da cessão (TS-5582; be154bb6a, 08/12) [C]: o estado
    (`LIQUIDACAO_ESTADO_DESCARTADO`, `cessao/constants.py:113`), a regra (`pode_descartar`,
    `cessao/api/liquidacao/lote_vazio.py:228`) e a função que descarta com log no lote e baixa o
    saldo comprometido (`descartar_lote_sem_pagamento`, `:260`, com `commit=False` para a mesma
    transação).
  - A ordem importa: `pode_descartar` recusa o lote que ainda tem vigente aberto
    (`situacao_do_lote`, `:218-225`), então o vigente fecha antes, na mesma transação.
  - Cada caminho ganha uma origem própria em `OrigemDescarteLoteLiquidacao` (`:39-44`): a exclusão pela
    tela, o apagamento legado e o `mover_lote`.
- Vale só daqui para a frente: os vazios que já existem ficam (pergunta 22). A rodada por horário já os
  ignora (5.2.8).
- O apagamento de contrato não muda (pergunta 20).

### 5.8 Travas do fechamento

- **Trava da linha perdida** (G12) **[minha decisão]:** depois de duas renovações falhas seguidas
  (120 s), marcar `lock_lost`; o job desiste antes do commit, como já trata em `:4148-4149`. Por quê:
  hoje a renovação que levanta só loga (`_renew`, `:2940`), e o resultado real do primeiro job é
  descartado.
- **Fechamento sem vez sob entradas contínuas** (G14) e **espera do fechamento atrás da trava
  compartilhada** (DB5 da revisão dos gatilhos do banco: 10,05 s observados com `lock_timeout` de 8 s,
  num Postgres 17 local) **[minha decisão: só medir]:** logar a espera pela trava do vigente no
  fechamento. Se o problema aparecer, a entrada desiste (e vai para a nova tentativa) enquanto um
  fechamento espera.

## 6. Ordem sugerida [minha decisão]

O Pietro quer todos os cards de performance entregues na semana de 08/12 (07/12, pergunta 13). A
TS-5733 deixou de ter gatilho (23a, 08/12), então caem a ordem de migration com os gatilhos, a medição
dos recuos antes e depois deles (T-R12) e a "limpeza com gatilho ligado" (D-R11). Fica só uma regra de
junção: as migrations das duas frentes vão em sequência no Alembic, com uma cabeça só.

0. **B-R1** (lista da linha do lote aberto): card de bug próprio, já (Pietro, 07/12, pergunta 13).
1. **Envio logo depois do commit e reenvio do lote parado** (5.3.1 a 5.3.3). Antes de tudo que põe
   trabalho depois do commit.
2. **Nova tentativa** (5.1), com eventos, aviso da D9 e os monitores de "esgotou" e de "falha ao
   publicar". Só acrescenta.
3. **Passo 4a:** a rodada por horário com a janela do dia corrente e só lotes `pendente` com pagamento
   (5.2.8). Sem migration. Tira a consulta de 255 s.
   - **Lote do dia** ([30](30-daily-open-batch-design.md)): migration do `dia` no vigente, entrada,
     fechamento e listagem por dia. Entre o passo 4a e o 4b, para a tela mudar uma vez só.
4. **Passo 2:** conferência de hora em hora e diária (5.3.5 e 5.3.6), pelo agendador em tabela.
5. **Passo 4b:** fechamento e tela com a janela, a marcação de até 3 meses e o predicado único (5.2),
   e o índice dos avulsos por migration (D-R8: `CREATE INDEX CONCURRENTLY IF NOT EXISTS`, a mesma
   definição de produção, revisada pela DBA).
6. **Passo 4c:** retardatário só com alerta no `por_remessa`, `fechando` como `fechada`, guarda do par
   no vigente, gancho com as chaves dos lotes abertos, linha `origem:` sem pagamento de remessa (5.1.11,
   5.3.7, 5.3.8, 5.5.3, 5.5.4).
7. **Remessa automática:** duplicado fora do total e remessa presa com alerta (5.5.1, 5.5.2).
8. **Troca de configuração** (5.6): rota da cessão, BFF e front, com os avisos.
9. **Lote vazio e travas** (5.7, 5.8).
10. Monitores no Datadog para os eventos novos.

Cada passo vira card pelo `task-shaping`.

**Decisões minhas para o Pietro conferir:** D9 vira aviso (5.1.10); interruptor na hora da tentativa
(5.1.13); envio antes da conferência e reenvio do lote parado (5.3.1 a 5.3.3); gancho com as chaves
dos lotes abertos (5.5.3); linha `origem:` sem pagamento de remessa (5.5.4); remessa em andamento
recusa a troca (5.6.4); lote vazio pelo `descartado` (5.7); trava perdida e medição da espera (5.8); a
ordem acima.

## 7. Decisões que este desenho segue

- **25/11:** D43 1a e 2a (nova tentativa; o fechamento não procura avulso de qualquer data).
- **26/11:** conferência antes do envio e depois; janela de 7 dias; pagamento de remessa nunca em
  outro lote; a D9 tardia sai.
- **07/12:** 4 (janela também na tela, refinada na 16); 5 (a); 6 (a); 9 (a); 10 (a); 11 (a); 13 (todos
  os cards de performance nesta semana; B-R1 já); 14 (avulso não deve existir).
- **08/12:** 4.2 (contagem na hora, sem visão guardada); 4.4 (conferência diária desde 24/11 21:46
  UTC); 6 (alertas internos); 15 (c); 16 (teto de 3 meses); 17 (a); 18; 19; 20; 21 (a); 22.
- **08/12, noite:** padrão do dia no lugar de 7 dias; lote do dia; 24 (a); 25 (a); tudo nesta sprint.
- **08/12, fim da noite:** D45 (a), `descartado`; 30 (b), a marcação gera um lote por dia; 31, cada
  dia no seu fechamento.

## 8. Abertos

- **Pergunta 7, renegociação, recompra e aditamento** (relatório de negócio de 08/12, pasta privada,
  `agents/review-20261208/negocio-renegociacao-recompra-aditamento.md`). "Fora do lote aberto" não
  quer dizer "fora de lote": o avulso é levado pelo próximo fechamento da chave, porque a regra de apto
  não exclui nenhum dos três fluxos [C]. Recomendação do agente:
  - renegociação interna antiga, parada desde 07/11/2022: fora, como está;
  - renegociação por arquivo (CNAB 500 da Genius, 48.136 vínculos em 2026): já entra no lote aberto,
    uma chave por arquivo; manter, com três travas: chave por `proc_id` também no
    `por_chave_sem_origem`; não fechar antes de o arquivo terminar; registrar a remessa no 1505 e no
    1637;
  - recompra e aditamento pela regra `AditamentoRecompra` (parados, zero eventos em 30 dias): fora
    agora, com uma trava na regra de apto; nunca no lote comum;
  - recompra como tipo de pagamento: manter.
  - Perguntas de negócio do relatório: onde a administradora recebe a baixa de recompra e aditamento;
    se o `/aditamento` ainda é oferecido; se o arquivo de renegociação fecha sozinho no 1505 e no 1637;
    as 27.399 chaves de recompra do 1109; o que o dev do 1802 viu; se a renegociação interna antiga
    está encerrada.
  - **Resposta do outro dev (09/12), renegociação por arquivo:** a renegociação gera um `proc_id`
    compartilhado entre cessão e liquidação e um lote para cada uma; o de cessão é o que vai à
    administradora; o de liquidação é ilustrativo, não é enviado, e o retorno não é consumido;
    "comportamento deve permanecer igual". Fica como está, sem as três travas, e a chave do arquivo
    segue sem dia ([30](30-daily-open-batch-design.md), 4.2). **[H]** a conferir: o envio do lote não
    tem filtro de renegociação (`refact.py`, `service.py` e `tasks/liquidacao_lote.py`, be154bb6a); o
    "não é enviado" deve vir de outra parte. Não muda a decisão.
  - Recompra e aditamento pela regra e renegociação interna antiga: o outro dev não conhece os fluxos,
    indicou um colega que olhava a renegociação e perguntou o produto. Os produtos [C]: aditamento
    pela regra só nos 45 a 51, nenhum produto em modo recompra; renegociação interna nos 4, 10, 13,
    19 e 29, de 2020 a 07/11/2022.
- **Retardatário de remessa:** o alerta avisa; o que fazer com ele é do negócio, já que não pode ir
  para outro lote.
- **Validação da D43 com o negócio,** que muda a D42.

## 9. O que fica com quem constrói

- Os intervalos da nova tentativa, dentro de ~10 min.
- Como publicar depois do commit do `cadastrado` (há o padrão "registrado antes da publicação" em
  `cessao/tasks/liquidacao.py:196`).
- Os nomes dos eventos e dos campos, seguindo a regra de log (mensagem fixa, o que varia no `extra`).
- `EXPLAIN` na réplica, às 16h, das contagens com janela da 5.2 (o dia e 3 meses).
- O efeito na tela "Fechar lotes": a contagem de avulsos fora do período e o aviso do diálogo mudam
  com a janela e a marcação.
- O `statement_timeout` padrão da sessão da aplicação (`SHOW statement_timeout`), para a etapa depois
  do commit (G2).
- O que a esteira faz com lote sem pagamento, na sandbox (G4).
- A rota de leitura da 5.6: consultas por produto, pelo vigente e pelo índice dos avulsos; a amostra
  pelo índice de `data_criacao` de `liquidacao_processo`.

## Consultas desta análise

- Entradas barradas pela D9 em silêncio (Datadog, de 25/11 00:46 UTC):
  `"Entrada no lote aberto da liquidação concluída" @chaves:>0 @pagamentos_no_lote:0
  @chaves_com_recuo:0`, contagem: 0. Conferência do filtro: com `@chaves_com_recuo:>0`, 247.
- Recuos de 27/11 a 07/12: evento `"Pagamento de liquidação ficou sem lote aberto"`, agrupado por dia,
  produto e `motivo`.
- Réplica, na pasta privada do projeto (`scripts/sql/`): avulsos desde 24/11
  (`20261207_avulsos_desde_24_11*.sql`); estoque por mês, por produto e aptidão
  (`20261207_estoque_sem_lote_*.sql`); gatilho e agrupamento por produto
  (`20261208_gatilho_e_agrupamento_por_produto.sql`); envios por produto em 7 dias e a amostra por
  produto (`20261208_envios_por_produto_7d.sql`, `20261208_envios_amostra_produto.sql`).
- Datadog, 30 dias até 08/12: `"Remessa de liquidação fechada automaticamente"` por
  `@origem_do_pedido` (123 pela esteira, 10 pelo backstop); `"Backstop de remessas automáticas
  concluído"` com `@aguardando:>0` (20 rodadas, de 25/11 a 01/12).
