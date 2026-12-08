# Totais guardados e cache da configuração: desenho da TS-5733

Desenho de 25/11/2026, refeito em 26/11/2026 (totais guardados por gatilho) e de novo em 08/12/2026,
quando o Pietro trocou o gatilho por totais calculados depois do fechamento (decisão 23a):
- o total de cada lote fechado é calculado por uma tarefa logo depois do commit do fechamento e
  gravado numa tabela do schema `totals`;
- o lote aberto, e todo lote ainda sem total gravado, é somado na hora pelo índice do lote, sem ir ao
  cadastro;
- nada roda no banco a cada gravação de pagamento.

Aguardando a aprovação do Pietro antes de qualquer código (mudança de arquitetura).
Linhas de código valem para `platform-cessao` `origin/master` **0dea9145c** (07/12/2026), salvo
quando indicado. [C] = conferido no código, na réplica ou no Datadog; [H] = hipótese, com o caminho
para validar. "Minha escolha" marca o que não foi decidido pelo Pietro e pode ser trocado na
revisão.

## 1. Intenção

- **Listagens lentas.** Medição de 26/11 na réplica, cache frio: lotes reais (L1) 21,6 s; lotes fake
  (L2) mais de 120 s; pagamentos de um lote (L3) 6,8 s de contagem e 8,6 s de métricas num lote de
  13.868 pagamentos; lotes de cessão (L4) de 24 s a mais de 120 s
  ([listagens](../evidence/listings-replica-2026-11-26.md),
  [lotes fake](../evidence/fake-listing-open-batches-replica-2026-11-26.md)). No Datadog, em 7 dias,
  a L2 chegou a 360 s na cessão e ao limite de 120 s no BFF
  ([volume](../evidence/listings-and-volume-2026-11-25.md)).
- **O que pesa [C].** Em todas, uma contagem, uma soma ou um filtro passa por todas as linhas de um
  lote ou de um dia, e cada linha busca pelo número, de uma a três vezes, em parcela, contrato,
  processo do contrato ou cedente (a "cadeia do cadastro"): tabelas de 40 a 123 GB que não cabem na
  memória do Postgres (41,5 GB). Essas buscas saem do disco. O custo cresce com o tamanho do lote, e
  não com a idade dos dados.
- **Sem a cadeia, a soma fica ~100 vezes mais barata [C].** Em 08/12, somar pelo índice do lote,
  sem ir ao cadastro, custou ~6,6 µs por pagamento, contra ~680 µs com a cadeia em 26/11
  ([evidência de 08/12](../evidence/totals-without-trigger-replica-2026-12-08.md)). Ainda cresce com
  o lote.
- **Lotes cada vez maiores.** Desde 24/11 o lote aberto recebe os pagamentos ao longo do dia: 243
  lotes abertos somavam 249.196 pagamentos em 26/11, o maior com 73.559. Nas palavras do Pietro:
  "Quero criar uma solução escalável a ponto de conseguir lidar com milhão de pagamentos".
- **Por que não o gatilho (08/12).** O gatilho rodaria dentro de toda gravação de pagamento e de
  contrato, num banco sem expurgo e sem particionamento, e a revisão de 08/12 achou dois casos que
  bloqueavam (seção 6). O lote fechado só muda por poucos caminhos, todos da aplicação (seção 5):
  basta calcular uma vez depois do fechamento e de novo quando um deles passa (8.4).
- **Configuração relida o tempo todo.** Produto, fundo, regra e afins quase não mudam e são lidos a
  cada requisição: "naturalmente essas tabelas não precisam ficar sendo consultadas o tempo inteiro"
  (Pietro). O cache não teria evitado o travamento da migration de 24/11; o motivo dele é a carga.
- **Uma tarefa vira várias.** "A ideia é que TS-5733 não seja apenas uma tarefa como eu havia
  imaginado, mas sim, múltiplas tarefas" (Pietro). A seção 10 propõe a quebra.

## 2. Objetivos

1. As quatro listagens deixam de dar 504 e ficam abaixo de um teto de p95 que o Pietro define depois
   da medição de antes (seção 11). Esse é o critério de passar ou não de cada card (minha escolha).
2. Abrir uma listagem de lotes fechados custa o mesmo com um lote de 10 ou de 10 milhões de
   pagamentos: a leitura depende do número de lotes da página. O lote aberto fica proporcional ao
   tamanho, ~100 vezes mais barato que hoje (8.8).
3. O total mostrado é exatamente o que o lote leva (regra em 8.2):
   - lote fechado, pela regra completa, calculada depois do fechamento;
   - lote aberto, pela soma das linhas do próprio lote;
   - um caminho que muda lote fechado apaga o total dele na mesma transação, e a tela volta a somar na
     hora até o recálculo (8.4);
   - a conferência noturna completa o que faltar e acusa o que divergir.
4. Nenhuma gravação principal passa a depender do mecanismo: nada roda no banco a cada gravação, e o
   que a aplicação faz nos caminhos raros de 8.4 não derruba a gravação se o schema não existir.
5. É removível: desligar o interruptor e apagar o schema devolvem as telas às consultas de hoje, sem
   migration nas tabelas principais.
6. API e workers leem as 7 tabelas centrais de configuração da memória. Gravação pela tela invalida
   na hora; gravação direto no banco vale pelo botão de recarga ou quando o TTL vence.

## 3. Não objetivos

- Mudar o DMS ou o lake, ou expurgar e particionar as tabelas principais (limite em 8.9).
- Copiar linhas de pagamento, remessa, lote ou cadastro para outro schema (o desenho de 25/11).
- Somar o lote aberto em tempo constante: fica proporcional ao lote. O índice que traria o valor junto
  é pergunta para a DBA (seção 12).
- Mudar as consultas com filtro anterior ao horizonte da carga inicial (6 meses): continuam como hoje.
- O fechamento e o arquivo do lote: continuam lendo cada pagamento (limite em 8.9).
- Outras telas além das quatro: cada uma vira um card próprio depois.
- Cache das tabelas de uso pontual ou sem uso. Entram só se o Datadog mostrar leitura frequente.
- Evitar travamento de migration como o de 24/11: vai pelos cards de prevenção
  (`idle_in_transaction_session_timeout`, `lock_timeout`, roteiro de deploy).

## 4. O que seria fracasso mesmo funcionando

- O total de um lote fechado diferente do que o lote leva (um caminho que muda o lote sem apagar o
  total, ou a regra errada) sem que a conferência noturna avise.
- A gravação da aplicação falhar por causa da invalidação de 8.4.
- A tarefa de cálculo parar sem ninguém saber: a tela continua certa, mas volta a ficar lenta.
- A tela de configuração mostrar o valor antigo depois de salvar.
- A carga inicial ou a conferência travarem a produção durante o dia.
- O schema novo chegar ao lake sem o time de dados saber.

## 5. Restrições

- **Banco:** Postgres 17, o mesmo da aplicação [C] (tag do DBM). As tabelas ficam no schema
  `master`, que vem do `search_path` do usuário do banco; nenhum modelo usa `schema=` [C]. O schema
  novo é nomeado nos modelos e nas migrations. Memória de páginas (`shared_buffers`): 41,5 GB [C].
- **Saúde do banco (Pietro, 08/12):** sem expurgo e sem particionamento; as tabelas principais
  crescem (780 milhões de pagamentos, ~18 milhões por mês). O desenho não pode pôr trabalho em toda
  gravação nem gerar volume de linhas mortas.
- **Índices:** os de produção não estão todos nos modelos; por exemplo, `liquidacao_pagamento` e
  `contrato` têm índice em `data_criacao` só em produção [C]. Conferir na réplica, não nos modelos.
- **O que põe pagamento em lote [C]:** sempre um UPDATE em lote guardado por
  `liquidacao_lote_id IS NULL`, ou seja, só pega pagamento sem lote:
  - a entrada no lote aberto (`_vincular_pagamentos_ao_lote_aberto`, `refact.py:1857-1880`);
  - o fechamento por chave e por remessa (`assign_fake_batch_payments`, `refact.py:1688-1697`;
    `refact.py:1508-1527`, docstring "Guarded UPDATE");
  - o SQL à mão do modelo (`cessao/database/models.py:6685`).

  Os dois primeiros usam `_eligible_payments_query` (`refact.py:676-697`) com o filtro de
  `_lote_do_pagamento_apto` (`:652-670`), que sem `incluir_lote_aberto` é
  `liquidacao_lote_id IS NULL`; o SQL à mão tem o próprio `liquidacao_lote_id is null`. As chamadas
  com `incluir_lote_aberto=True` (`:1462`, `:2244`, `:2303`, `:2371`) são leituras.
- **O que muda um lote já fechado [C]:** todos passam pelo ORM em `LiquidacaoPagamento`:
  - a rejeição da administradora no retorno apaga o pagamento
    (`cessao/administradores/comunicador_base.py:150-187`, `pagamento.delete` em `:184`);
  - "reenviar pagamentos selecionados" move pagamentos para um lote novo
    (`reenviar_pagamentos_selecionadas`, `cessao/api/liquidacao/service.py:1275-1297` →
    `mover_lote`, `cessao/tasks/liquidacao_lote.py:111-120`);
  - o apagamento legado (`deletar_liquidacao_atualiza_parcela`, `cessao/tasks/liquidacao.py:143-160`)
    apaga o processo, e o ORM apaga os pagamentos em cascata (`ProcessoLiquidacao.pagamentos` com
    `cascade="all, delete-orphan"`, `models.py:5534-5539`; `deletar_pagamento`, `:5676-5700`). Quem o
    chama:
    - a rota de apagamento por lote, permitida com o lote `pendente` ou com o último envio à
      administradora falho (`validate_deletar_liquidacoes_by_lote`, `validator.py:47-71`);
    - o apagamento por `proc_ids` do Atlas (`deletar_liquidacao`, `tasks/liquidacao.py:126-140`), sem
      olhar o estado do lote;
    - `tasks/liquidacao.py:262-277` e `repository.py:294-315`.
- **O que muda o lote aberto [C]:** a entrada, a exclusão da linha na tela "Fechar lotes"
  (`apagar_liquidacao_da_linha` e `_desfazer_liquidacao_sem_commit`, `refact.py:2424-2483`) e os
  caminhos acima. O lote aberto não tem total gravado, então não há o que apagar.
- **Quem grava fora da aplicação:** o script do Mercato Libero, que grava direto no banco com usuário
  próprio, e as correções à mão. **[H]** se ainda gravam em `liquidacao_pagamento` depois da migração
  dos produtos do Mercato Libero para o fluxo novo; a conferência noturna (8.7) é a rede.
- **Trava do vigente:** desde a TS-6011 (no ar em 01/12), a entrada trava a linha do vigente com
  `FOR SHARE`, a trava de leitura que várias transações seguram juntas (`refact.py:1773-1800`); o
  fechamento pede a exclusiva. O desenho não toca nessa trava.
- `valor_pago` não é regravado depois do INSERT.
- **Migrations:** nunca alterar uma existente; toda mudança vai numa nova.
- **Agendamento:** só pelo banco, no scheduler em tabela da cessão (TS-5569), sem horário fixo no
  beat.
- **Variável de ambiente:** só no Parameter Store.
- **Logs:** evento com mensagem fixa e o que varia no `extra`; um INFO por execução, um ERROR por item
  que falhou.
- **Nomes:** PT-BR na cessão, dizendo o processo de negócio.
- **DBA:** revisa o schema novo, os índices e o custo da carga e da conferência.

## 6. Abordagens consideradas

### Como deixar as listagens rápidas

| Abordagem | Como funciona | Por que ficou ou saiu |
|---|---|---|
| **(a) Totais calculados depois do fechamento** | Uma tarefa calcula o total de cada lote fechado logo depois do commit do fechamento, com a regra completa, e grava numa tabela pequena; o lote aberto e o lote sem total são somados na hora pelo índice do lote; os caminhos raros que mudam lote fechado apagam o total | **Escolhida** (Pietro, 08/12, decisão 23a). Nada roda a cada gravação; o trabalho é uma linha por lote fechado; o lote aberto fica ~100 vezes mais barato sem a cadeia; volta atrás apagando o schema |
| (b) Totais por gatilho no banco | Gatilho por comando, com tabelas de transição, grava linhas de diferença na mesma transação de cada gravação; um job junta as linhas | Escolhida em 26/11; **saiu em 08/12**. Custo em toda gravação de pagamento e de contrato, num banco sem expurgo e sem particionamento. A revisão de 08/12 achou 10 casos, dois que bloqueavam: o plano do SQL fixo congelado por conexão (13,3 s contra 69 ms no experimento) e o erro repetido no gatilho, que deixa o pagamento avulso e para o fechamento da chave sem alarme. Pediria ainda linhas de diferença (milhões de linhas mortas por dia), junção periódica, foto do banco na carga e `SECURITY DEFINER` |
| (c) Streaming | A captura de mudanças do banco manda cada gravação para uma fila (Kafka, por exemplo), e um consumidor mantém os totais | Saiu (25/11): o total fica segundos atrás do lote, a "visão irreal" que o Pietro recusou; infraestrutura nova; consumidor parado deixa os totais velhos |
| (d) Cópia das linhas dos últimos 6 meses no `live` | Gatilhos copiam as linhas recentes ou em aberto; as telas leem views da cópia | Saiu (26/11): a medição mostrou que o lento são as buscas no cadastro, que a cópia deixava nas tabelas principais |
| (e) Só índice | Índice nas colunas de filtro | Saiu: os índices de data já existem em produção e as listagens seguem lentas (8.8). Para o lote aberto, o índice que traz o valor junto fica como pergunta para a DBA |
| (f) View materializada | Consulta salva com o resultado gravado, recalculada de tempos em tempos | Saiu: cada recarga recalcula tudo e a tela fica atrasada entre recargas |
| (g) Total mantido pela aplicação em cada gravação | O código soma e subtrai ao gravar | Saiu: a entrada no lote aberto é um UPDATE em lote com várias transações juntas na mesma chave (`FOR SHARE`); um total por lote poria as entradas em fila de novo. A (a) só age nos caminhos raros que mudam lote fechado, e só para apagar |
| (h) Totais no vigente (ideia de 07/12) | O total fica na linha do vigente | Saiu: a linha é da chave e passa a apontar para o lote novo (`refact.py:1883`), e atualizá-la exigiria a trava exclusiva na entrada |
| (i) Replicação lógica | O Postgres publica as mudanças e um assinante aplica | Saiu (25/11): exige um banco separado; se o assinante parar, o WAL retido pode encher o disco de produção |

### Cache da configuração

| Abordagem | Por que ficou ou saiu |
|---|---|
| **Reaproveitar o cache da TS-5591** (dados na memória do processo, versão no Redis) e ligá-lo na API | **Escolhida**: o mecanismo e a invalidação já estão em produção nos workers |
| Dados no Redis | Cada leitura iria à rede; sem ganho sobre a memória para tabelas pequenas |
| Cache no BFF | Não alivia os workers nem as rotas da cessão chamadas por parceiros |

## 7. Decisões do Pietro

**08/12/2026:**
- Troca do gatilho pela opção (a): "Fiquei bastante preocupado quanto ao uso do trigger, me parece
  algo que vai gerar problemas, principalmente considerando o banco de dados do platform-cessao que tem
  saúde meio comprometida, não fazemos expurgo, não tem particionamento e por aí vai, quero explorar
  outras alternativas". Entre os totais calculados depois do fechamento, o gatilho com as correções da
  revisão e só reescrever as consultas, escolheu os primeiros.
- O apagamento do contrato continua como está (8.2).

**07/12/2026:**
- L3: o parâmetro de ordenação continua aceito; só quando vier, a página é ordenada pelo caminho de
  hoje (8.7).
- L4 em aberto: a TS-5733 devolve os mesmos números de hoje; a correção por fundo vira um card
  próprio (12a).
- L1 com lote de vários fundos ou só com pagamento de contrato apagado: como hoje.
- Schema dos totais: `totals`.
- Permissão da recarga do cache: escopo próprio `product-settings-cache:run`.
- A lista de pagamentos da linha do lote aberto (B-R1) vira card de bug próprio, fora da TS-5733.

**26/11/2026, que continuam valendo:**
- "A listagem deve mostrar exatamente o que o lote vai levar, não pode trazer uma visão irreal para o
  usuário" (regra em 8.2).
- L4 em aberto: corrigir a soma repetida em cada fundo da remessa, como card próprio (07/12).

**25/11/2026, que continuam valendo:**
- Interruptor numa tabela do próprio schema novo, não em variável de ambiente (8.7).
- Decorator nos modelos: "seria elegante e interessante uma solução em que eu incluísse um decorator
  nas models" (adaptado em 8.6).
- "Quero dados de 6 meses para trás", o anterior nas tabelas principais: vira o horizonte da carga
  inicial (8.7).
- DMS: se copiar todo schema, pedir ao time de dados para excluir o novo; se recusarem, deixar ir
  para o lake e avisá-los.
- Primeira entrega: lotes fake, lotes reais, pagamentos de um lote e "a consulta presente na tela de
  lotes de cessão também".
- Cache: reaproveitar a TS-5591, ligar na API, só as 7 tabelas centrais, recarga manual por uma rota
  da cessão e um botão na tela, com permissão; "Não quero mudar o tempo de cache da
  produto_acesso".

**Substituídas:**
- em 26/11, a cópia das linhas recentes ou em aberto, as views por tela, o expurgo diário e a escolha
  da fonte pela regra de cada tabela copiada;
- em 08/12, os gatilhos ("Vamos de B" de 25/11 e a opção a de 26/11), com o "não engolir o erro" e os
  riscos de gatilho levantados por ele em 25/11;
- em 07/12, o nome `live` (agora `totals`) e a retirada das ordenações da L3 (agora aceitas, pelo
  caminho de hoje).

## 8. Totais guardados: como funciona

### 8.1 O que cada listagem precisa [C]

Medição de 26/11 ([listagens](../evidence/listings-replica-2026-11-26.md)); rotas da cessão chamadas
pelo BFF.

| Listagem | Rota | O que pesa hoje | O que passa a ler |
|---|---|---|---|
| L1 lotes reais | GET `/liquidacao/lotes/reais` → `get_lotes` (`repository.py:546-698`) | a página sai da tabela de lotes; para cada lote da página, um LATERAL lê todos os pagamentos e o processo de cada um, para a soma, a contagem e a lista de remessas (`proc_ids`) | o total gravado do lote fechado; sem total, a leitura de hoje |
| L2 lotes fake | GET `/liquidacao/fake-batches` → `listar_lotes_fake` (`refact.py:953`) | a soma dos lotes abertos com a cadeia do contrato apagado (`_lotes_abertos_da_listagem_de_lotes_fake`, `refact.py:822-918`): 50 s só no maior lote em 26/11 | a mesma soma pelo índice do lote, sem a cadeia (8.8); os avulsos ficam com a D43 |
| L3 pagamentos de um lote | lote real: GET `/pagamentos/query` (`service.py:1715-1800`); lote fake: GET `/fake-batches/payments` | a lista de remessas do lote (`remessas_do_lote`, `repository.py:934-955`), a contagem com a cadeia (`get_pagamentos_query_paginated`, `:1102-1217`) e as métricas (`metricas_do_lote`, `:1356-1500`) | lista de remessas, contagem e ativos do lote pelo total gravado; o lado da remessa e os rejeitados como hoje (8.9) |
| L4 lotes de cessão | GET `/cessao/query` (`cessao/api/cessao/viewers/cessao.py:306`) | fechados: o contrato buscado pelo `uuid` para cada um dos ~350 mil processos do dia (95 s a contagem); em aberto: um plano que percorre o índice inteiro de `cedente` (24 s) | o total gravado do lote de cessão fechado; a forma exata é **[H]** (8.3) |

Na L1, a escolha dos lotes do fundo já usa só o primeiro pagamento do lote, com dois acessos por
índice, e checa todo pagamento só nos produtos que fecham por remessa
(`_real_batch_belongs_to_fund`, `repository.py:700-755`) [C]. Fica como está.

### 8.2 A regra: o que o lote leva

- **O lote leva os pagamentos com o `liquidacao_lote_id` dele, menos os de contrato apagado**
  (`contrato_processo.data_delete` preenchido), no momento em que o arquivo é montado [C]. Os
  geradores do arquivo leem os pagamentos pelo filtro global de soft delete
  (`ContratoSoftDeleteListener`, `cessao/database/listeners.py:540`). **[H]** o `func.sum` de
  `valor_pago` do lote (`models.py:5924-5930`) passando pelo filtro; confirmar num teste.
- **Quando um contrato é apagado [C].** Só em `descartar_versao_anterior`
  (`cessao/receptores/base.py:120-150`), quando a mesma operação chega de novo e a versão anterior
  está `rejeitado` ou `errado` (`ESTADOS_SUBSTITUIVEIS`, `models.py:4511`). O pagamento só entra em
  lote com a cessão `cadastrado` e o contrato não apagado (`_eligible_payments_query`,
  `refact.py:676-697`; `FAKE_BATCH_REQUIRED_ASSIGNMENT_STATE`, `:215`).
- **Na prática, nenhum [C].** Dos 98.608 processos de contrato apagados de 24/11 a 08/12, nenhum tem
  pagamento ([evidência de 08/12](../evidence/totals-without-trigger-replica-2026-12-08.md)).
  **[H]** se um processo `cadastrado` pode passar depois a `rejeitado` ou `errado`; para validar,
  contar essas passagens no log de estados do processo do contrato.
- **Consequência para a soma:**
  - **lote fechado:** a tarefa de 8.4 calcula com a regra completa, com a cadeia, fora da tela;
  - **lote aberto e lote sem total:** a soma das linhas do próprio lote, sem a cadeia. Ela só
    divergiria se um contrato `cadastrado` com pagamento em lote fosse apagado, o que a medição não
    achou.
  - A tarefa compara as duas somas a cada lote que fecha e loga um ERROR quando divergem: é o alarme
    de que a hipótese caiu.
- **O apagamento do contrato não muda** (Pietro, 08/12).
- **L4:** o mesmo filtro sobre o processo do contrato, que o listener já acrescenta [C].

### 8.3 A tabela de totais

No schema `totals` (Pietro, 07/12).

- **Uma linha por lote fechado (minha escolha):**
  - chave: o id do lote;
  - medidas: a quantidade e o valor pago dos pagamentos que cumprem a regra de 8.2, a lista de
    remessas do lote (`proc_ids`, a mesma que a L1 devolve e que a L3 usa para o lado da remessa) e a
    quantidade de remessas;
  - controle: o número de geração (8.4) e a hora do cálculo.
- **Por que não por (lote, remessa, fundo), como no desenho de 26/11:**
  - nos produtos de uma remessa por pagamento, seria uma linha por pagamento. Só o 80 teve 2,3
    milhões de envios de um pagamento em 7 dias (T-R10;
    [evidência de 08/12](../evidence/totals-without-trigger-replica-2026-12-08.md));
  - a L1 mostra a soma do lote inteiro, e a escolha dos lotes do fundo já é barata (8.1; L1 como hoje,
    Pietro 07/12);
  - sem o fundo na chave, some o caso da chave com nulo da revisão de 08/12 (DB4).
- **Tamanho:** a lista de remessas tem ~16 bytes por remessa. Nos produtos de uma remessa por pagamento
  são ~37 MB por semana, perto de 2 GB por ano **[H]**, contra a leitura de cada pagamento a cada
  abertura da tela, que é o que a L1 faz hoje.
- **Só medidas, sem atributo do lote (T-R8):** estado, produto e data continuam lidos da tabela de
  lotes, que é a fonte; filtro, ordem e página ficam onde estão.
- **Tipos:** valor com folga acima do `numeric(11,2)` da origem, que estoura em R$ 1 bilhão num lote
  grande (DB9).
- **Chave primária em toda tabela do schema:** com uma publicação lógica que publique UPDATE e
  DELETE, tabela sem chave primária falha nesses comandos (DB7). A tabela de totais recebe UPDATE a
  cada invalidação e recálculo.
- **Tabela de interruptores:** uma linha por listagem com total gravado (L1, L3 e L4), com o
  interruptor e o início do horizonte. Tudo do mecanismo mora no `totals`: apagar o schema leva tudo
  junto.
- **Lotes de cessão (L4):** a mesma ideia, uma linha por lote de cessão fechado, com as medidas que a
  L4 mostra. **[H]** a chave e as medidas exatas, para devolver os mesmos números de hoje (Pietro,
  07/12): a resposta agrupa por remessa, fundo, cedente e dia
  (`cessao/api/cessao/repository/cessao.py:144-226`; T-R9). Medir na réplica antes do card 4.

### 8.4 Quando o total é calculado e quando deixa de valer

**Cálculo depois do fechamento [C, pontos de disparo]:**
- O fechamento comita e só então manda cada lote à esteira, pelos identificadores, fora da transação:
  `_send_real_batches_to_pipeline` (`refact.py:4285-4300`), chamada no fechamento por chave
  (commit em `:4156`, envio em `:4168`) e no por remessa (commit em `:4227`, envio em `:4236`). Uma
  falha no envio só é logada.
- A tarefa de cálculo é pedida ali, ao lado do envio, com o mesmo tratamento: se o pedido falhar, só
  loga. O lote fica sem total, a tela soma na hora, e a conferência noturna calcula.
- **A tarefa:** em transação própria, com `statement_timeout`, sem trava de linha do lote nem do
  vigente:
  1. cria a linha do lote, sem medidas, se ainda não existe, e lê o número de geração;
  2. calcula a soma com a regra completa (cadeia do cadastro) e a soma pelo índice do lote;
  3. loga um ERROR se as duas divergem (8.2);
  4. grava as medidas da regra completa só se o número de geração ainda é o lido. Se mudou, outra
     tarefa já foi pedida, e esta sai sem gravar.

  "Lote com total" é lote com medidas gravadas; a linha sem medidas vale como sem total.
- **Custo:** ~680 µs por pagamento com o disco frio, pela medição de 26/11. Um lote de 73 mil leva
  ~50 s, e um de 1 milhão, ~11 min **[H]**. É uma tarefa, não uma tela, e o lote fica com a soma na
  hora enquanto isso.
- **Fila:** a tarefa mora em `cessao/tasks/totais.py`, e o roteamento entra no mesmo card (N-R3). A
  fila é uma com pouca espera, nunca a `liquidacao_celery`, que chegou a 158 mil mensagens prontas em
  7 dias (D-R2).
- **Lote fechado por outro caminho**, como o fechamento legado do Atlas, não pede a tarefa. A
  conferência noturna calcula os lotes fechados sem total dentro do horizonte. O lote novo do
  "reenviar" recebe os pagamentos pelo `mover_lote`, e o listener abaixo pede a tarefa.

**Invalidação nos caminhos que mudam lote fechado (5, "O que muda um lote já fechado"):**
- Todos passam pelo ORM em `LiquidacaoPagamento`. Um listener da sessão, no padrão do cache da
  TS-5591 (`cessao/database/cache_configuracao.py:242-277`), junta no flush os lotes:
  - dos pagamentos apagados que tinham lote;
  - dos pagamentos cujo `liquidacao_lote_id` mudou pelo ORM, no lote de antes e no de depois.
- Na mesma transação, ele faz um upsert na linha do total de cada lote: some com as medidas e soma 1 ao
  número de geração. Depois do commit, pede a tarefa de cálculo.
  - Upsert é "insere ou, se a chave existir, atualiza", para que uma tarefa em andamento não grave um
    total antigo.
  - Na mesma transação, a tela nunca mostra o total velho depois da mudança (minha escolha). A
    alternativa, fazer fora da transação, deixaria o total velho por segundos.
- **Não derruba a gravação principal:** antes do upsert, o listener confere se a tabela existe
  (`to_regclass`, uma consulta ao catálogo, só nesses caminhos). Sem a tabela, não faz nada. Ele não
  abre subtransação (DB10).
- **Ignora os UPDATEs em lote:** todos são guardados por `liquidacao_lote_id IS NULL` (seção 5) e só
  põem pagamento em lote aberto ou no lote que está fechando, que ainda não têm total. Assim a entrada,
  o caminho mais quente, não ganha nenhuma consulta ao banco.
- **Quantas vezes:** a rejeição da administradora e o "reenviar" mexem em muitos pagamentos do mesmo
  lote. O listener junta os lotes por flush, e a tarefa pedida várias vezes para o mesmo lote é
  idempotente. Evitar pedidos repetidos fica com quem constrói (seção 13).
- **Gravação fora da aplicação** (SQL à mão, script) não passa pelo listener. A conferência noturna
  reconta os lotes fechados nos últimos 7 dias (8.7), e uma correção à mão em lote antigo pede o
  recálculo pelo comando do interruptor (8.7).
- **L4:** o mesmo listener em `Contrato`. O lote de cessão fechado muda quando o retorno da
  administradora tira o contrato do lote (`contrato.lote_id = None` nos comunicadores de três
  administradoras, em `cessao/administradores/`) [C]. **[H]** os outros caminhos
  (apagamento de contrato e de processo do contrato, `cessao/api/cessao/repository/cessao.py:85-110`,
  `:450`, `:708`; o `ondelete="SET NULL"` do banco quando um lote de cessão é apagado,
  `models.py:2755-2759`); levantar no card 4.

### 8.5 Riscos e como o desenho trata

| Risco | Tratamento |
|---|---|
| Um caminho que muda lote fechado sem apagar o total | Levantamento da seção 5 [C]; o listener age no ORM, então pega qualquer caminho novo que apague ou mova pagamento pelo ORM; teste de integração de cada caminho (rejeição da administradora, "reenviar", apagamento legado por lote e por `proc_ids`); conferência noturna com ERROR por lote divergente |
| A invalidação derruba a gravação principal | Só nos caminhos raros; um upsert por lote numa tabela pequena, pela chave; confere a tabela antes; sem subtransação. Teste: o caminho de rejeição com o schema apagado continua gravando |
| Tarefa e invalidação ao mesmo tempo gravam total velho | Número de geração (8.4). Teste com as duas em paralelo |
| A tarefa para, ou a fila fica cheia | A tela continua certa (soma na hora). Monitor de lotes fechados sem total há mais de 1 hora; a conferência noturna completa |
| A soma sem a cadeia do lote aberto diverge da regra | A tarefa compara as duas a cada fechamento e loga ERROR (8.2) |
| Carga e conferência pesam no banco | De madrugada, em blocos, um lote por transação (sem savepoint por lote, DB10), com `statement_timeout`; a carga recua do mais novo para o mais velho (T-R13) |
| "Mágica" escondida | Não há nada no banco além de tabelas. O decorator no modelo (8.6) diz que ele alimenta os totais, e o listener e a tarefa são código Python, com teste e documentação na cessão e no repositório `docs` |

### 8.6 O decorator nos modelos (ideia do Pietro, adaptada)

- `@alimenta_totais` (nome a definir) no modelo declara que mudar ou apagar uma linha dele muda o total
  de um lote e qual coluna aponta o lote. Fica em `LiquidacaoPagamento` (`liquidacao_lote_id`) e em
  `Contrato` (`lote_id`, para a L4).
- É ele que registra o listener de 8.4 para o modelo: o decorator ganha um papel real, sem soma nenhuma.
- Registra também o modelo para o teste e para a documentação. O teste confere que todo modelo com o
  decorator tem o listener, e que cada caminho de 5 apaga o total.

### 8.7 Carga inicial, conferência, leitura, interruptor e ordenação

- **Carga inicial:** a mesma tarefa de 8.4, por comando da cessão, nunca por migration. Calcula os
  lotes fechados dos últimos 6 meses, do mais novo para o mais velho (T-R13), em blocos, de madrugada,
  um lote por transação.
  - Idempotente: recalcular um lote só regrava a linha dele, e o número de geração protege da corrida
    com a invalidação. Não precisa de foto do banco.
  - Pode começar com a leitura ligada: lote sem total soma na hora.
  - **Custo [H]:** ~108 milhões de pagamentos em 6 meses, a ~680 µs cada com a cadeia, ~20 h,
    espalhadas por algumas madrugadas.
- **Conferência noturna:** job no scheduler em tabela, no módulo `totais`, fora da tela de
  configuração (N-R2). Faz duas coisas:
  1. calcula os lotes fechados no horizonte que estão sem total (tarefa perdida, fechamento legado,
     invalidação sem recálculo);
  2. reconta pelo índice os lotes fechados nos últimos 7 dias, quando o retorno da administradora
     ainda mexe neles **[H]**, e compara com o gravado. Diferença: um ERROR por lote, com o lote e as
     duas somas no `extra`, e o recálculo.

  Um INFO por execução com as contagens. **[H]** custo da parte 2: ~4 milhões de pagamentos por semana
  a ~6,6 µs, perto de 30 s.
- **Leitura:**
  - cada função de repositório lê o total gravado quando o interruptor da listagem está ligado e o
    lote tem total;
  - sem total, a soma na hora pelo índice do lote; fora do horizonte, a consulta de hoje;
  - a rota devolve a mesma resposta, e BFF e front não mudam.
- **Interruptor:** um por listagem com total gravado, na tabela do `totals` (Pietro, 25/11).
  - O motivo de não usar variável de ambiente mudou: antes era o gatilho, que não enxerga a
    aplicação; agora é ligar e desligar sem deploy nem reinício.
  - Se a tabela não existir, a aplicação trata como desligado.
  - Liga e desliga por um comando da cessão rodado pelo time no pod, com log, e não por SQL à mão nem
    por rota HTTP (a cessão não checa permissão nas rotas).
  - O mesmo comando pede o recálculo de um lote ou de um intervalo, para depois de uma correção à mão.
  - A escrita (tarefa e listener) não depende do interruptor: com a leitura desligada, os totais
    continuam em dia e religar não pede carga nova.
  - A L2 não tem interruptor: a mudança dela é só a consulta (8.8), e volta atrás por deploy (minha
    escolha).
- **Ordenação (Pietro, 07/12):** a L3 continua aceitando `valor_pago`, `tipo_baixa` e `sacado_nome`
  (`repository.py:1201-1206`). Só quando o parâmetro vier, a página é ordenada pelo caminho de hoje,
  lento. Pelo Datadog, nenhuma das 806 chamadas de 30 dias manda ordenação, e o front não a envia
  (`payments.service.ts:75`, front `origin/master` fc3ad6d0) [C].
- **Página da L3:** vai sem `ORDER BY` com `OFFSET` (`repository.py:1214`), o que deixa a ordem
  instável entre páginas. Paginar pela chave (`id` maior que o último da página) num lote de milhões
  pede o índice `(liquidacao_lote_id, id)`, com a DBA (seção 12).

### 8.8 Lote aberto pelo índice do lote; só um índice resolveria? [C]

- **Lote aberto:** a L2 passa a somar pelo índice do lote, sem a cadeia, mantendo a forma por lote
  (`LATERAL`) de hoje (`refact.py:822-918`, tirando as junções com parcela, contrato e processo do
  contrato e a opção de incluir apagados).
  - O fundo vem da chave do vigente, que a linha já usa.
  - A lista de pagamentos da linha usa o mesmo critério, para o total bater com a lista; a contagem
    dela é a B-R1 (card de bug próprio).
- **Custo medido em 08/12:**
  - ~6,6 µs por pagamento;
  - os lotes abertos como a tela os lista levaram 1,6 s, num horário de lotes quase vazios. O tempo foi
    quase todo na busca de cada um dos 27 mil lotes vazios do 1109, que ficam (Pietro, 08/12);
  - num dia como 26/11 (249 mil pagamentos em lotes abertos), ~1,6 s com o disco frio **[H]**; um lote
    de 1 milhão, ~7 s **[H]**.
- **Não reescrever como join simples:** escrita assim, a soma faz o planejador varrer a tabela de
  pagamentos inteira (passou de 60 s). A estatística da coluna do lote estima ~102 mil pagamentos por
  lote, contra a média medida de 119. Pergunta para a DBA (seção 12).
- **Índices de data:** já existem em produção: `liquidacao_pagamento (data_criacao)`, o parcial
  `(data_criacao) WHERE liquidacao_lote_id IS NULL` e `contrato (data_criacao)`. Mesmo com eles, as
  listagens são lentas, porque o lento são as buscas pelo número no cadastro
  ([evidência de 26/11](../evidence/fake-listing-open-batches-replica-2026-11-26.md)).
- **Índice que traz o valor junto:** `(liquidacao_lote_id) INCLUDE (valor_pago)` deixaria a soma do
  lote aberto só no índice, em milissegundos, se o mapa de visibilidade estiver em dia. O custo:
  criá-lo numa tabela de 780 milhões de linhas leva horas, mesmo com `CREATE INDEX CONCURRENTLY`, e
  toda gravação de pagamento passa a mantê-lo (ou ele substitui o índice do lote de hoje). Decisão da
  DBA (seção 12), só se a soma pelo índice de hoje não bastar.

### 8.9 O que os totais não resolvem

1. **Espera do fechamento atrás das entradas.** Desde a TS-6011, as entradas da mesma chave seguram
   juntas a trava de leitura do vigente, e o fechamento, que pede a exclusiva, espera todas. Na revisão
   de 08/12 esperou 10,05 s com `lock_timeout` de 8 s (DB5). Não é do desenho; fica registrado para a
   DBA e a D43.
2. **O lote aberto cresce com o tamanho** (8.8).
3. **O fechamento e o arquivo do lote** leem cada pagamento com a cadeia do cadastro: crescem com o
   lote (minutos com 1 milhão de pagamentos). A tarefa de 8.4 soma a mesma leitura uma vez. Por ser
   job, e não tela, minutos costumam ser aceitáveis; o arquivo pode ser gerado em streaming, como na
   TS-5625.
4. **L3, lado da remessa e rejeitados:** a métrica da remessa (`metricas_do_lote`,
   `repository.py:1356-1500`) soma os pagamentos de todas as remessas do lote, em qualquer lote, e os
   rejeitados vêm da `liquidacao_raw` pelas remessas. Os rejeitados mudam depois do fechamento, com o
   retorno da administradora. Ficam na hora, como hoje, sem a cadeia no lado dos ativos. O custo cresce
   com o tamanho das remessas **[H]**: medir na réplica com um lote do 1901 (remessas de centenas de
   milhares) e um do 80 (uma remessa por pagamento) antes do card 3.
5. **Filtro de texto na L3:** a contagem com filtro varre o lote.
6. **As tabelas principais crescem** (780 milhões de pagamentos, ~18 milhões por mês): índices maiores,
   manutenção e backup mais lentos. Particionar ou expurgar depende do DMS.

## 9. Cache da configuração: como funciona

Levantamento de 25/11 contra `origin/master` da cessão (d28b83a7a), do BFF e do front.

### 9.1 O que já existe (TS-5591) [C]

- `cessao/database/cache_configuracao.py` guarda, por processo, os valores de coluna de produto,
  produto_config, produto_fundo, fundo, regra, produto_callback e produto_acesso (modelo `Acesso`).
  Só vale dentro de `ativo()`, que as tasks de persistir e de esteira abrem
  (`cessao/tasks/cessao.py:125`, `:212`; `cessao/tasks/liquidacao.py:53`, `:173`).
- Invalidação: listeners da sessão (`cache_configuracao.py:242`, `:258`, `:264`, registrados em
  `:274-277`) marcam a alteração no flush e nos bulk update/delete e, no commit, incrementam a versão
  no Redis. Cada task compara a versão ao entrar no `ativo()`. As rotas de escrita da configuração
  (`api/produto/viewer.py:102`, `:129-195`, `:207-269`, `:322`) gravam pelo ORM e incrementam.
- Não incrementam: migrations Alembic que mexem nessas tabelas, SQL manual e um `incr` que falhou no
  Redis (só loga erro). Nesses casos vale o TTL.
- TTL de 900 s, só nos deployments `worker` e `liquidacao` de produção, no argocd
  (`apps/platform-cessao/asgard-production/values.yaml:188-189`, `:244-245`).

### 9.2 Na API

- **Como a API roda [C]:** uwsgi com 4 processos de 1 thread por pod (`cessao/app.ini:10-12`), 18 pods
  em produção: 72 processos. As estruturas do cache são por processo e seguras com uma thread.
- **Só ganha quem lê pelas funções do cache [C].** Hoje, na API, poucas rotas fazem isso
  (`produto()`, `callbacks_ativos()`, `acesso()` pelos receptores, `regras_ativas()`). O resto lê os
  modelos direto: ~45 referências a `Produto`, ~45 a `Acesso` (as rotas de parceiro usam `Acesso.get`
  ou `get_produto_by_authorization`, `api/cadastro/repository.py:30-50`), ~25 a `Fundo`, ~13 a
  `ProdutoFundo`. Ligar o cache sem migrar essas leituras não reduz consulta.
- **Proposta (minha escolha):**
  1. Um decorator por rota que abre o `ativo()`, aplicado só nas rotas migradas. Não existe gancho por
     requisição na API hoje (`cessao/app_factory.py:40-50`, sem `before_request`) [C], e um gancho
     global mudaria o comportamento de todo código que pergunta `em_uso()`
     (`cessao/database/models.py:1222`, `cessao/conciliacao/conciliador.py:232`).
  2. Migrar primeiro as leituras das rotas mais chamadas para as funções do cache, escolhidas pelo
     Datadog. O card começa medindo no DBM as consultas às 7 tabelas por rota; a lista fechada de
     rotas a migrar sai dessa medição e é aprovada pelo Pietro antes do código (minha escolha).
     **[H]** a autenticação das rotas de parceiro (`Acesso.get`, `get_produto_by_authorization`) é a
     leitura mais frequente; validar pela contagem de consultas ao `produto_acesso` e ao `produto` no
     DBM.
  3. As rotas de escrita da configuração ficam fora do `ativo()`: o cache anexa objetos à sessão com
     `set_committed_value`, e uma escrita feita em cima deles gravaria sobre valores de até 900 s
     atrás.
  4. TTL no Parameter Store, pela regra de variável de ambiente, e as duas linhas saem do argocd no
     mesmo deploy. O Parameter Store é comum a todos os pods da cessão (`entrypoint.sh:15-18`), mas o
     cache só age onde o `ativo()` abre, então beat e os outros workers não mudam.
- **Efeito conhecido:** a API não usa `keep_loaded_on_commit`; depois de um commit na requisição, os
  objetos do cache expiram e voltam a ler do banco. Consulta a mais, não dado errado.

### 9.3 Recarga manual

- **Cessão:** `POST /produto/config/recarregar-cache`, ao lado de `GET /produto/config/opcoes`
  (`api/produto/viewer.py:121`). Chama uma função nova `invalidar()` do `cache_configuracao`, que
  incrementa a versão (e passa a ser usada também pelo listener do commit). Responde com corpo JSON,
  porque o cliente do BFF lê `resp.json()` em todo POST
  (`src/services/platform_cessao/__init__.py:71-96` no BFF). Loga um INFO com quem pediu no `extra`.
  A cessão não checa permissão em nenhuma rota; a permissão vive no BFF [C].
- **BFF (mudança de arquitetura: permissão nova):** escopo `product-settings-cache` com a ação `run`,
  na página `CONFIGURACAO-DO-PRODUTO` (Pietro, 07/12). Toca `src/shared/utils/permissions.py`
  (catálogo), `src/modules/access_control/business/pages.py`, `src/shared/utils/constants.py`, a rota
  em `src/modules/product_settings/viewer.py` com `require("product-settings-cache", Policies.RUN)`,
  business, repository, o cliente da cessão e o snapshot `tests/snapshots/route_permissions.json`.
- **Fora do código:** criar e atribuir o app role `product-settings-cache:run` no Azure, em sandbox e
  produção, antes do deploy, e citá-lo na GMUD.
- **Front:** botão no cabeçalho da tela de configuração do produto, porque a recarga vale para todos
  os produtos (minha escolha) (`src/app/features/product-settings/product-settings.page.ts`),
  visível com a permissão nova, no padrão de `saveClosing()` (`liquidation-settings.ts:257-279`):
  estado de carregando e toast de sucesso ou erro. Chamada em
  `data-access/product-settings.service.ts`, com mock e spec.
- **Quando vale:** cada processo vê a versão nova na próxima task ou requisição que abrir o
  `ativo()`.
- **Roteiro de deploy:** depois de uma migration que mexe nas 7 tabelas, apertar o botão (a
  migration não incrementa a versão).
- **Chave de acesso de parceiro:** a `produto_acesso` guarda as chaves que os parceiros mandam em cada
  chamada (`cessao/api/cadastro/repository.py:31`). Ela segue com o mesmo TTL das outras tabelas
  (decisão do Pietro, 25/11): uma chave desativada direto no banco continua aceita até o TTL vencer
  ou até alguém apertar o botão. Desativar pela aplicação invalida na hora.

## 10. Entregas propostas (cards)

Quebra da TS-5733, para o `task-shaping` e a gravação pelo `/card` com aprovação:

1. **Lote aberto sem a cadeia (L2):** a soma dos lotes abertos pelo índice do lote, sem parcela,
   contrato e processo do contrato (8.8), com teste de integração. Sem migration nem tabela nova.
   Cessão.
2. **Base dos totais:** schema `totals`, tabela de interruptores, comando do interruptor e do
   recálculo, `cessao/migrations/env.py` do Alembic olhando o `totals` (hoje usa `include_object`, sem
   `include_schemas`), decorator e listener de invalidação, tarefa de cálculo com a rota da fila,
   conferência noturna, documentação, revisão da DBA. Cessão.
3. **Totais dos lotes de liquidação:**
   - a tabela de totais;
   - o pedido da tarefa no fechamento;
   - a invalidação nos caminhos da seção 5, com teste de integração de cada um;
   - a carga inicial;
   - a leitura na L1 (soma, contagem e remessas do lote) e na L3 (remessas do lote, contagem e ativos
     do lote);
   - a medição do lado da remessa da L3 (8.9).

   Cessão.
4. **Totais dos lotes de cessão (L4):** levantamento dos caminhos que mudam o lote de cessão fechado,
   a tabela, a invalidação em `Contrato`, a carga e a leitura na L4, com os mesmos números de hoje.
   Cessão.
5. **Cache da configuração na API:** decorator, migração das leituras das rotas mais chamadas, TTL no
   Parameter Store e saída do argocd. Cessão e argocd.
6. **Recarga manual do cache:** rota na cessão, rota e permissão no BFF, botão no front, papel no
   Azure. Cessão, BFF e front.

Ordem: 1 primeiro, porque a L2 é a pior e não depende de nada; 2 antes de 3 e 4; 3 antes de 4; 5 e 6
não dependem do resto.

**Fora da TS-5733:**
- A lista de pagamentos da linha do lote aberto (B-R1): card de bug próprio (Pietro, 07/12).
- A correção da L4 em aberto por fundo (12a): card próprio (Pietro, 07/12).

**Propostas para a próxima sprint** (achados de 26/11, pelo `task-shaping`):
- O plano da L4 em aberto, que percorre o índice inteiro de `cedente`: correção da consulta, se o
  card 4 demorar.
- `tem_pagamento` (`cessao/api/liquidacao/lote_vazio.py:56-61`) usa `exists()` e pode não passar pelo
  filtro de soft delete, contando como não vazio um lote só com esses pagamentos [H].
- O índice `(liquidacao_lote_id, id)` para paginar por chave (8.7).

Saíram desta lista:
- o pagamento de contrato apagado no lote: a medição de 08/12 não achou nenhum, e o apagamento fica
  como está (Pietro, 08/12);
- os 27.455 lotes abertos e vazios de junho: ficam até a operação decidir (Pietro, 08/12).

## 11. Medição

- **Antes:** feita na réplica em 26/11, cache frio, com o SQL de cada listagem nos anexos
  ([listagens](../evidence/listings-replica-2026-11-26.md)); a soma sem a cadeia em 08/12
  ([evidência](../evidence/totals-without-trigger-replica-2026-12-08.md)). No Datadog: p95 e erros por
  rota da cessão (8.1) em 7 dias, e os 504 das mesmas telas no BFF, refeitos antes de cada card.
- **Na sandbox, antes de produção:**
  - o tempo da tarefa de cálculo num lote grande;
  - o tempo dos caminhos de 5 com o listener, contra sem ele: a rejeição da administradora, o
    "reenviar" e o apagamento legado;
  - o fechamento por chave e por remessa com o pedido da tarefa.
- **Depois:** as mesmas consultas lendo os totais, e as mesmas métricas do Datadog 7 dias depois de
  cada card no ar.
- **Conferência:** lotes divergentes por noite (deve ser zero) e lotes fechados sem total há mais de
  1 hora.
- **Cache:** consultas às 7 tabelas no DBM, antes e depois do card 5.

## 12. A conferir com a DBA

- A revisão das tabelas do `totals` e dos índices delas.
- A regra de seleção do DMS: se pega qualquer schema, pedir ao time de dados para excluir o `totals`;
  se recusarem, deixar ir para o lake e avisá-los (decisão do Pietro, 25/11). Existe uma publicação
  `FOR ALL TABLES` ou um conjunto do pglogical, e o mapeamento do DMS é por curinga de schema? (DB7)
- A permissão para criar schema com o usuário das migrations.
- **Estatística de `liquidacao_pagamento.liquidacao_lote_id`:** o planejador estima ~102 mil
  pagamentos por lote, contra a média medida de 119, e por isso troca a busca pelo índice por uma
  varredura da tabela inteira. Ajustar o `n_distinct` da coluna ou o alvo de estatística? Pode ser a
  causa de planos ruins de hoje, como a troca de plano no fechamento sem origem do 1043 a partir de 100
  lotes.
- O índice `(liquidacao_lote_id) INCLUDE (valor_pago)`, no lugar do índice do lote de hoje ou ao lado
  dele, só se a soma do lote aberto pelo índice não bastar (8.8): tempo de criação, tamanho e custo em
  toda gravação.
- O índice `(liquidacao_lote_id, id)` em `liquidacao_pagamento` (780 milhões de linhas: horas, mesmo
  com `CREATE INDEX CONCURRENTLY`).
- O índice parcial do pagamento sem lote leu 270 mil páginas para achar 9 linhas **[H]** (entradas de
  pagamentos que já ganharam lote, ainda não limpas).
- Quais tabelas o script do Mercato Libero e as correções à mão gravam, e com que usuário (5).
- A carga inicial (~20 h com a cadeia, em blocos de madrugada) e a conferência noturna: janela,
  tamanho dos blocos e `statement_timeout`.
- **Fora do desenho, para a D43:** a espera do fechamento atrás das entradas com a trava compartilhada
  (DB5, 8.9).
- Quem recebe o papel `product-settings-cache:run` no Azure (definir antes do deploy do card 6).

## 12a. Em aberto com o Pietro

1. ~~L4 em aberto: manter os números de hoje ou corrigir?~~
   - Respondida em 26/11: corrigir. Em 07/12: a TS-5733 devolve os mesmos números de hoje, e a correção
     vira card próprio.
   - Hoje a consulta soma os contratos sem lote por (remessa, cedente), junta essa soma a todos os
     processos de contrato da remessa pelo `proc_id` (`cessao/api/cessao/repository/cessao.py:274`) e
     agrupa pelo fundo de cada processo (`:287`). A mesma soma de (remessa, cedente) se repete uma vez
     por fundo encontrado na remessa, inclusive fundos só de outros cedentes [C].
   - Exemplo: remessa R com R$ 100 no fundo A e R$ 50 no fundo B. Hoje a tela mostra duas linhas de
     R$ 150, uma por fundo, e o filtro pelo fundo B mostra R$ 150. Com a correção, cada linha mostra a
     soma dos contratos daquele fundo (A = R$ 100, B = R$ 50).
   - Os lotes fechados (`get_lotes_paginated`, `:144`) já somam por fundo e não mudam.

## 13. O que fica com quem constrói

- Nomes das tabelas do `totals`, do listener, da tarefa, do comando e do decorator (PT-BR, dizendo o
  processo).
- O formato exato do total da L4 (8.3).
- Como a aplicação lê o interruptor sem pesar na requisição (uma leitura pela chave por listagem é o
  teto).
- Como evitar pedidos repetidos da tarefa para o mesmo lote (marca no Redis com prazo curto, por
  exemplo).
- Tamanho dos blocos da carga inicial e da conferência, e o horário no scheduler.
- O desenho dos testes: cada caminho de 5 com o listener; a corrida entre a tarefa e a invalidação;
  o schema apagado; o lote aberto com a soma sem a cadeia igual à da regra completa.
