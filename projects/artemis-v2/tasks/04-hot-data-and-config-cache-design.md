# Totais guardados e cache da configuração: desenho da TS-5733

Desenho de 25/11/2026, refeito em 26/11/2026 (totais guardados por gatilho) e de novo em 08/12/2026,
quando o Pietro trocou o gatilho por totais calculados depois do fechamento (decisão 23a):
- o total de cada lote fechado é calculado por uma tarefa logo depois do commit do fechamento e
  gravado numa tabela do schema `totals`;
- o lote aberto, e todo lote ainda sem total gravado, é somado na hora pelo índice do lote, sem ir ao
  cadastro;
- nada roda no banco a cada gravação de pagamento.

Revisto em 08/12/2026 depois da revisão adversarial da 23a
(`agents/review-20261208/totais-sem-gatilho-23a.md` da pasta privada do projeto; casos TA1 a TA16):
três casos bloqueavam (TA1 a TA3), e as correções estão em 8.1, 8.3, 8.4 e 8.7. Das quatro perguntas
que ficaram com o Pietro (12a, 2 a 5), três foram respondidas na mesma noite e aplicadas em 09/12: a L1
devolve até 20 remessas e o resto vem por rota paginada (2 (b)); o reenvio fecha o vigente antes (3
(b)); as somas rodam na réplica (5 (b)), com a cerca pela geração desde 10/12, porque a de LSN não
roda no Aurora (8.4). A 4 foi medida em 09/12 e, depois de um brainstorm, respondida com a (d): a L3
lê os números do lote e a recusa da administradora do que já está gravado, sem nada novo no total nem
na tarefa (D46, 8.9).

Aprovado pelo Pietro em 09/12/2026; quebra em cards no [plano da sprint](32-sprint-performance-plan.md).
Linhas de código valem para `platform-cessao` `origin/master` **0dea9145c** (07/12/2026), salvo
quando indicado; o que foi conferido em 09/12 vale para **be154bb6a** e diz isso. [C] = conferido
no código, na réplica ou no Datadog; [H] = hipótese, com o caminho para validar. "Minha escolha"
marca o que não foi decidido pelo Pietro e pode ser trocado na revisão.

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
2. A soma e a contagem de um lote fechado custam o mesmo com um lote de 10 ou de 10 milhões de
   pagamentos: a leitura depende do número de lotes da página. A L1 devolve a quantidade de remessas e
   no máximo 20 delas, e a lista inteira sai por uma rota paginada (Pietro, 08/12, 12a pergunta 2 (b);
   TA3). O lote aberto fica proporcional ao tamanho, ~100 vezes mais barato que hoje (8.8).
3. O total mostrado é exatamente o que o lote leva (regra em 8.2):
   - lote fechado, pela regra completa, calculada depois do fechamento;
   - lote aberto, pela soma das linhas do próprio lote;
   - todo fechamento de vigente e todo caminho que muda lote fechado marcam o total do lote como velho
     na mesma transação, e a tela volta a somar na hora até o recálculo (8.4);
   - a conferência noturna completa o que faltar e acusa o que divergir.
4. Nenhuma gravação principal passa a depender do mecanismo: nada roda no banco a cada gravação, e o
   que a aplicação faz nos caminhos raros de 8.4 não derruba a gravação se o schema não existir ou se
   faltar permissão nele (TA6), nem espera a tarefa de cálculo (TA2).
5. É removível: desligar a leitura, fazer o deploy sem o listener e a tarefa e só então apagar o
   schema, com `lock_timeout` curto (TA7, 8.7), devolve as telas às consultas de hoje, sem migration
   nas tabelas principais.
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

- O total de um lote fechado diferente do que o lote leva (um caminho que muda o lote sem marcar o
  total, um total do lote aberto que sobrevive ao fechamento, ou a regra errada) sem que a conferência
  noturna avise.
- A gravação da aplicação falhar por causa da invalidação de 8.4, ou esperar a tarefa de cálculo.
- Uma rajada de exclusões virar horas de cálculo jogado fora (TA1).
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

  Os três commitam uma liquidação por vez (TA1): o Atlas enfileira uma tarefa por liquidação, o
  "reenviar" um `mover_lote` por liquidação, e a exclusão da linha também commita uma a uma
  (`refact.py:4540-4583`). Na réplica, um lote perdeu 7.762 pagamentos em 55 s (30/11) e outro 6.644 em
  28 s (02/12) [C].
- **Lote concluído que volta a receber pagamento [C] (TA5):** o "reenviar lote"
  (`reenviar_lote_liquidacao_task`, `tasks/liquidacao_lote.py:87-108`) faz `to_pendente` e commita
  antes de `esteira_baixar` fechar o vigente (`:132`). Nessa janela, um lote `concluido` com vigente
  aberto (2.077 hoje, 920 nos últimos 6 meses) volta a ser o lote aberto da chave, e a entrada põe
  pagamentos nele por UPDATE em lote. O `liquidar_task` faz na ordem certa: fecha o vigente (`:71`) e
  só então `to_pendente` (`:75`). **O reenvio passa a fechar o vigente antes**, como o `liquidar_task`
  (Pietro, 08/12, 12a pergunta 3 (b): "Reprocessar/reenviar um lote não deveria ter impacto em
  outros"): o lote reenviado leva o que tinha, e os pagamentos novos vão para um lote novo da chave. Só
  o "reenviar pagamentos selecionados" mexe em dois lotes, por definição. A marca de 8.4 em todo
  fechamento de vigente cobre o total.
- **O que muda o lote aberto [C]:** a entrada, a exclusão da linha na tela "Fechar lotes"
  (`apagar_liquidacao_da_linha` e `_desfazer_liquidacao_sem_commit`, `refact.py:2424-2483`) e os
  caminhos acima. A tarefa não grava medidas de lote aberto (8.4), então não há o que apagar nele.
- **Quem grava fora da aplicação:** o script do Mercato Libero, que grava direto no banco com usuário
  próprio, as correções à mão e as migrations de dados. **[H]** se ainda gravam em
  `liquidacao_pagamento` depois da migração dos produtos do Mercato Libero para o fluxo novo; a
  conferência noturna (8.7) é a rede, e uma correção em lote antigo pede o recálculo (8.4).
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
| **(a) Totais calculados depois do fechamento** | Uma tarefa calcula o total de cada lote fechado logo depois do commit do fechamento, com a regra completa, e grava numa tabela pequena; o lote aberto e o lote sem total são somados na hora pelo índice do lote; o fechamento e os caminhos raros que mudam lote fechado marcam o total como velho | **Escolhida** (Pietro, 08/12, decisão 23a). Nada roda a cada gravação; o trabalho é uma linha por lote fechado; o lote aberto fica ~100 vezes mais barato sem a cadeia; volta atrás desligando a leitura e, depois do deploy sem o listener, apagando o schema (8.7) |
| (b) Totais por gatilho no banco | Gatilho por comando, com tabelas de transição, grava linhas de diferença na mesma transação de cada gravação; um job junta as linhas | Escolhida em 26/11; **saiu em 08/12**. Custo em toda gravação de pagamento e de contrato, num banco sem expurgo e sem particionamento. A revisão de 08/12 achou 10 casos, dois que bloqueavam: o plano do SQL fixo congelado por conexão (13,3 s contra 69 ms no experimento) e o erro repetido no gatilho, que deixa o pagamento avulso e para o fechamento da chave sem alarme. Pediria ainda linhas de diferença (milhões de linhas mortas por dia), junção periódica, foto do banco na carga e `SECURITY DEFINER` |
| (c) Streaming | A captura de mudanças do banco manda cada gravação para uma fila (Kafka, por exemplo), e um consumidor mantém os totais | Saiu (25/11): o total fica segundos atrás do lote, a "visão irreal" que o Pietro recusou; infraestrutura nova; consumidor parado deixa os totais velhos |
| (d) Cópia das linhas dos últimos 6 meses no `live` | Gatilhos copiam as linhas recentes ou em aberto; as telas leem views da cópia | Saiu (26/11): a medição mostrou que o lento são as buscas no cadastro, que a cópia deixava nas tabelas principais |
| (e) Só índice | Índice nas colunas de filtro | Saiu: os índices de data já existem em produção e as listagens seguem lentas (8.8). Para o lote aberto, o índice que traz o valor junto fica como pergunta para a DBA |
| (f) View materializada | Consulta salva com o resultado gravado, recalculada de tempos em tempos | Saiu: cada recarga recalcula tudo e a tela fica atrasada entre recargas |
| (g) Total mantido pela aplicação em cada gravação | O código soma e subtrai ao gravar | Saiu: a entrada no lote aberto é um UPDATE em lote com várias transações juntas na mesma chave (`FOR SHARE`); um total por lote poria as entradas em fila de novo. A (a) só age no fechamento do vigente e nos caminhos raros que mudam lote fechado, e só para marcar o total como velho |
| (h) Totais no vigente (ideia de 07/12) | O total fica na linha do vigente | Saiu: a linha é da chave e passa a apontar para o lote novo (`refact.py:1883`), e atualizá-la exigiria a trava exclusiva na entrada |
| (i) Replicação lógica | O Postgres publica as mudanças e um assinante aplica | Saiu (25/11): exige um banco separado; se o assinante parar, o WAL retido pode encher o disco de produção |

### Cache da configuração

| Abordagem | Por que ficou ou saiu |
|---|---|
| **Reaproveitar o cache da TS-5591** (dados na memória do processo, versão no Redis) e ligá-lo na API | **Escolhida**: o mecanismo e a invalidação já estão em produção nos workers |
| Dados no Redis | Cada leitura iria à rede; sem ganho sobre a memória para tabelas pequenas |
| Cache no BFF | Não alivia os workers nem as rotas da cessão chamadas por parceiros |

## 7. Decisões do Pietro

**08/12/2026, fim da noite (12a, perguntas 2 a 5):**
- 2 (b): a L1 devolve a quantidade de remessas e no máximo 20; o diálogo de CNAB lê por uma rota
  paginada (8.1, 8.3; card 5).
- 3 (b): o reenvio fecha o vigente antes. "Reprocessar/reenviar um lote não deveria ter impacto em
  outros" (seção 5).
- 4: "meça primeiro e decida com o numero, mas inclinado a b" (8.9; D46). Medido em 09/12; (b), revista no mesmo dia para a (d) (8.9).
- 5 (b): as somas na réplica, "usando aquele decorator" (8.4).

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
| L1 lotes reais | GET `/liquidacao/lotes/reais` → `get_lotes` (`repository.py:546-698`) | a página sai da tabela de lotes; para cada lote da página, um LATERAL lê todos os pagamentos e o processo de cada um, para a soma, a contagem e a lista de remessas (`proc_ids`); depois, uma busca por remessa para `lotes_da_remessa` (`_lotes_por_remessa`, `service.py:1513-1528`; `repository.py:797-885`) | soma e contagem do total gravado do lote fechado; sem total, soma e contagem na hora pelo índice do lote, como a L2 (8.8). Das remessas, a quantidade e no máximo 20 delas, com o `lotes_da_remessa` só dessas 20; o diálogo de CNAB lê a lista por uma rota paginada (Pietro, 08/12, 12a pergunta 2 (b); TA3; card 5) |
| L2 lotes fake | GET `/liquidacao/fake-batches` → `listar_lotes_fake` (`refact.py:953`) | a soma dos lotes abertos com a cadeia do contrato apagado (`_lotes_abertos_da_listagem_de_lotes_fake`, `refact.py:822-918`): 50 s só no maior lote em 26/11 | a mesma soma pelo índice do lote, sem a cadeia (8.8); os avulsos ficam com a D43 |
| L3 pagamentos de um lote | lote real: GET `/pagamentos/query` (`service.py:1715-1800`); lote fake: GET `/fake-batches/payments` | a lista de remessas do lote (`remessas_do_lote`, `repository.py:934-955`), passada à página e à contagem como `proc_id IN (…)` (`service.py:1728`, `:1744`; `repository.py:1160-1162`, `:1199`), a contagem com a cadeia (`get_pagamentos_query_paginated`, `:1102-1217`) e as métricas (`metricas_do_lote`, `:1356-1500`) | a contagem pelo total gravado. Com `lote_id`, a página e a contagem deixam de receber a lista de remessas: o filtro é redundante e, num lote do 80, é um IN de 580 mil valores (TA9; minha escolha). O lado da remessa, os ativos e os rejeitados, pela D46 (d) (8.9 item 4): com 0 ou mais de 20 remessas, os números do lote (do total ou pelo índice do lote) e a recusa da administradora pelo raw do lote; com até 20, o lado da remessa na hora, com a lista do total e sem a junção com parcela e contrato, dentro de um orçamento de buscas. Teto de 25 s por consulta |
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
  pagamento, em lote aberto, em lote fechado ou sem lote
  ([evidência de 08/12](../evidence/totals-without-trigger-replica-2026-12-08.md)). A primeira
  consulta juntava só os lotes de vigente aberto; a revisão de 08/12 refez sem esse recorte e deu 0
  desde 24/11 (43,3 s) e desde 01/12 (2,7 s).
  **[H]** se um processo `cadastrado` pode passar depois a `rejeitado` ou `errado`; para validar,
  contar essas passagens no log de estados do processo do contrato.
- **Consequência para a soma:**
  - **lote fechado:** a tarefa de 8.4 calcula com a regra completa, com a cadeia, fora da tela;
  - **lote aberto e lote sem total:** a soma das linhas do próprio lote, sem a cadeia. Ela só
    divergiria se um contrato `cadastrado` com pagamento em lote fosse apagado, o que a medição não
    achou.
  - A tarefa compara as duas somas a cada lote que fecha e loga um ERROR quando divergem: é o alarme
    de que a hipótese caiu.
- **A regra gravada e a página da L3 (TA16):** a página junta também `Produto` e `Sacado`, com junção
  interna (`repository.py:1151-1156`); um pagamento sem uma dessas linhas entraria na contagem gravada
  e não na lista. A tarefa não soma essas duas tabelas, que custariam mais uma busca por pagamento: um
  teste de integração garante que a contagem gravada bate com as linhas da página sem limite (minha
  escolha; `null_frac` 0 em `contrato.sacado_id` e `liquidacao_pagamento.parcela_id` [C]).
- **O apagamento do contrato não muda** (Pietro, 08/12).
- **L4:** o mesmo filtro sobre o processo do contrato, que o listener já acrescenta [C].

### 8.3 A tabela de totais

No schema `totals` (Pietro, 07/12).

- **Uma linha por lote fechado (minha escolha):**
  - chave: o id do lote;
  - medidas: a quantidade e o valor pago dos pagamentos que cumprem a regra de 8.2, a quantidade de
    remessas do lote e as 20 primeiras delas (`proc_ids`, na ordem que a L1 usa hoje), que são as que
    a L1 devolve (12a, pergunta 2 (b));
  - a quantidade e o valor pelo índice do lote, calculados junto, para a conferência comparar índice
    com índice (TA11, 8.7);
  - controle: o número de geração (8.4) e a hora do cálculo.
- **Por que não por (lote, remessa, fundo), como no desenho de 26/11:**
  - nos produtos de uma remessa por pagamento, seria uma linha por pagamento. Só o 80 teve 2,3
    milhões de envios de um pagamento em 7 dias (T-R10;
    [evidência de 08/12](../evidence/totals-without-trigger-replica-2026-12-08.md));
  - a L1 mostra a soma do lote inteiro, e a escolha dos lotes do fundo já é barata (8.1; L1 como hoje,
    Pietro 07/12);
  - sem o fundo na chave, some o caso da chave com nulo da revisão de 08/12 (DB4).
- **Tamanho (TA3):** a lista inteira teria ~16 bytes por remessa; um lote do 80 chega a 580.873
  remessas (1852820, réplica, 08/12 [C]), de ~9,3 MB (`uuid[]`) a ~23 MB (texto) numa linha, regravados
  no TOAST a cada cálculo, com o mesmo volume no WAL, na réplica e no DMS. Com a 12a pergunta 2 (b), a
  linha guarda só a quantidade e as 20 primeiras: ~320 bytes de remessas, sem TOAST. A lista inteira sai
  da rota paginada (8.1), lida na hora.
- **A rota paginada das remessas do lote (card 5):** lê, com `@consulta_replica`, as remessas
  distintas dos pagamentos do lote pelo índice do lote, sem a cadeia do cadastro, uma página por vez,
  com o `lotes_da_remessa` só das remessas da página e a busca por remessa que o diálogo de CNAB já
  tem. **[H]** custo: o `DISTINCT` passa pelo lote inteiro a cada página, ~580 mil entradas no 1852820,
  com os pagamentos do lote fisicamente juntos (correlação 0,985, 8.8); medir no card, com o mesmo
  lote.
- **Ordem da lista:** a mesma de hoje; `array_agg(DISTINCT …)` devolve em ordem crescente.
- **Sem chave estrangeira do `totals` para o `master` (TA15; minha escolha):** criar a chave pede
  `SHARE ROW EXCLUSIVE` na tabela de lotes (trava contra gravação), o banco passaria a checá-la a cada
  remoção de lote, e o `DROP` do schema também travaria a tabela de lotes. A conferência limpa as
  linhas de lote apagado. O teste do decorator (8.6) confere a ausência.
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
  (`cessao/api/cessao/repository/cessao.py:144-226`; T-R9). Medir na réplica antes do card 6.

### 8.4 Quando o total é calculado e quando deixa de valer

**Lote aberto e lote fechado (TA5):** valem para a tarefa, a carga e a conferência as definições da
L1 (`_lote_e_o_aberto_de_um_vigente`, `repository.py:757-773`) [C]:
- aberto é o lote `pendente` apontado por um vigente aberto;
- fechado é todo o resto, inclusive o `concluido` com vigente antigo aberto (2.077 hoje).

"Lote com total" é lote com medidas gravadas; a linha sem medidas vale como sem total.

**A marca em todo fechamento de vigente (TA4, TA5, TA11) [C, pontos]:** todo ponto que fecha um
vigente faz, na mesma transação, um upsert na linha do lote, sem medidas e com a geração + 1. Nenhum
total calculado antes do fechamento sobrevive a ele, e todo lote que fecha, por qualquer caminho, pede
a tarefa. Os pontos:
- os dois fechamentos do refact, antes do commit: por chave (`refact.py:4156`) e por remessa
  (`:4227`);
- `fechar_vigentes_dos_lotes` (`refact.py:2005`), chamada antes do envio por `liquidar_task` e por
  `esteira_baixar` (`_fechar_vigentes_antes_do_envio`, `tasks/liquidacao_lote.py:45-54`, `:71`,
  `:132`);
- `fechar_vigente_aberto_do_lote` (`refact.py:2075`), chamada pelo fechamento legado
  (`fecha_lote_vigente`, `service.py:1320-1345`).

Depois do commit, cada um pede a tarefa de cálculo com a geração que o upsert devolveu. No
fechamento do refact, o pedido sai depois do envio à esteira (`_send_real_batches_to_pipeline`,
`refact.py:4285-4300`, envio em `:4168` e `:4236`): o envio vem primeiro (G2 da D43). A marca roda
com o `lock_timeout` de 30 s do fechamento; só é segura porque a tarefa nunca segura a linha durante a
soma (TA2, abaixo).

**O pedido e a deduplicação (TA1):**
- O upsert devolve a geração nova (`RETURNING geracao`), e o pedido a leva.
- O pedido sai com `countdown` de ~60 s: numa rajada de exclusões, só o último pedido encontra a
  geração dele e calcula.
- A tarefa sai no passo 1, sem somar, se a linha já tem geração maior que a do pedido.
- Uma tarefa por lote de cada vez, com `pg_try_advisory_lock` pelo id do lote, no nível da sessão, no
  **primário**, numa conexão própria da tarefa (`db.engine.connect()`), aberta no começo e fechada no
  fim; os passos 1 e 3 e a conferência da geração entre os blocos usam essa mesma conexão (minha
  escolha: o Postgres solta a trava sozinho se a conexão cair, sem prazo a ajustar, ao contrário de
  uma marca no Redis; e a sessão do ORM devolve a conexão ao pool a cada commit, então não segura a
  trava de sessão). Quem não pega a trava sai; a tarefa que sair por geração mudada (passo 2 ou 3) pede
  de novo, com o mesmo atraso, para o pedido descartado não se perder.
- Uma falha ao pedir, depois do commit, fica em `try/except` com um ERROR, como no cache
  (`cessao/database/cache_configuracao.py:264-271`): a exceção do broker não pode chegar a quem chamou
  o commit (TA6). O lote fica sem total, a tela soma na hora, e a conferência noturna calcula.

**A tarefa, em três transações curtas (TA2):**
1. **No primário:** lê a geração da linha, com commit. A linha já existe, criada pela marca do
   fechamento; na carga e na conferência, a tarefa a cria com `INSERT … ON CONFLICT DO NOTHING` e
   commita antes de ler. Nunca `DO UPDATE` aqui: ele seguraria a linha.
2. **Na réplica:** soma, só leitura, em blocos de ~50 mil pagamentos pelo `id` dentro do lote (TA8),
   com a regra completa (cadeia do cadastro) e pelo índice do lote. Cada bloco lê também a geração do
   total no mesmo comando (a cerca pela geração, abaixo) e sai cedo se ela mudou. Cada bloco com `statement_timeout` de
   480 s, a convenção da cessão (`refact.py:120`, `:632-634`), e o limite da tarefa pelo tamanho do
   lote. Loga um ERROR se a soma completa e a pelo índice divergirem (8.2).
3. **No primário:** `UPDATE … WHERE geracao = :lida`, com commit, e só se o lote está fechado pela
   definição acima: a tarefa não grava medidas de lote aberto (TA4). Zero linhas quer dizer que a
   geração mudou: sai.

Experimentos num Postgres 17.12 local, com dados sintéticos, da revisão de 08/12
(`~/.cache/revisao23a-exp/`, fora do repo) [C]:
- **E1:** com a tarefa segurando a linha numa transação aberta, a gravação que apaga um pagamento do
  mesmo lote foi cancelada em 2.008 ms pelo `lock_timeout` de 2 s, e o pagamento continuou lá.
- **E1b:** sem `lock_timeout`, a mesma gravação esperou 5.009 ms, o resto da "soma".
- **E2:** com o passo 1 comitado, o upsert da gravação levou 0,5 ms, e o UPDATE da tarefa gravou 0
  linhas porque a geração tinha mudado.

**Onde a soma roda (TA10): na réplica** (Pietro, 08/12, 12a pergunta 5 (b): "usando aquele
decorator"). Vale para a tarefa do fechamento, a carga e a conferência (8.7).
- **As telas já leem a réplica [C, be154bb6a]:** as rotas L1 a L3 têm `@consulta_replica`
  (`cessao/api/liquidacao/viewer.py:1100` L2, `:1154` e `:1340` L3, `:1222` L1). A leitura do total
  gravado vai junto: o total e os pagamentos saem da mesma réplica, com o mesmo atraso de hoje.
- **A tarefa usa `leitura_na_replica()`** (`cessao/decorators.py:72`) só no passo 2. O bloco manda a
  sessão inteira para a réplica (`SessaoComReplica.get_bind`, `cessao/extensions.py:59-61`), e o
  próprio decorator avisa: nada de gravação nem de advisory lock dentro dele. Por isso a trava, a
  geração e o UPDATE ficam na conexão própria do primário (acima), fora do bloco. Ao fim de cada bloco,
  `db.session.rollback()` encerra a transação da réplica, como já faz a baixa das parcelas zeradas
  (`cessao/api/liquidacao/parcelas_zeradas.py:393-402`).
- **A cerca pela geração** (10/12; substitui a cerca de LSN): cada bloco lê, no mesmo comando da soma,
  a geração do total na tabela do `totals`, logo no mesmo snapshot. A marca muda a geração na mesma
  transação que muda o pagamento: quem vê a geração G vê os pagamentos de G. Sem cerca, uma exclusão já
  contada na geração lida, mas ainda não aplicada na réplica, entraria na soma, e o passo 3 gravaria um
  total errado com a geração certa.
  - A cerca de LSN do desenho original não funciona em produção: a réplica é Aurora PostgreSQL 17.9, e
    `pg_last_wal_replay_lsn()`, `pg_last_wal_receive_lsn()` e `pg_last_xact_replay_timestamp()` dão
    erro "not supported for Aurora" (medido em 10/12). A troca foi a recomendação das duas revisões de
    DBA da TS-6135.
  - Geração do bloco igual à do passo 1: o bloco vale. Maior: a tarefa sai e pede de novo com a
    geração nova. Menor ou linha ausente (réplica atrasada): soma o mesmo bloco de novo a cada 0,5 s,
    por até 30 s; passado o prazo, sai e pede de novo, com o mesmo atraso e o mesmo teto de 10
    tentativas; a tela continua somando na hora [minha decisão].
  - Erro de banco que repetir não resolve (permissão negada no `totals` para o usuário da réplica,
    por exemplo) termina o cálculo com um ERROR por lote, sem pedir de novo e sem derrubar a tarefa.
    Por isso o usuário da réplica precisa de `USAGE` no schema e `SELECT` nas tabelas do `totals`
    (seção 12).
  - Sem réplica configurada (sandbox ou local, `_replica_liberada`, `cessao/extensions.py:44-49`), o
    bloco lê do primário e a geração bate na primeira leitura.
  - Medido em 10/12 na réplica, para os lotes de cessão (TS-6138), o bloco do maior lote de 7 dias
    (31.961 contratos) com a geração no mesmo comando: o plano esperado, 31,8 s com o disco frio
    (~1,0 ms por contrato), dentro dos 480 s do bloco.
- **Consulta cancelada pela réplica:** a recuperação da réplica pode cancelar uma consulta longa que
  conflita com ela (`max_standby_streaming_delay`). Os blocos de ~50 mil ficam curtos também por isso;
  um bloco cancelado faz a tarefa sair e pedir de novo. **[H]** com que frequência: perguntar à DBA
  (seção 12) e medir na sandbox, se ela tiver réplica.

**Custo [H] (TA8):** a soma completa faz quatro buscas por índice por pagamento (parcela, contrato,
processo do contrato e o processo da liquidação, para a lista de remessas; plano do lote 1852820 da
revisão de 08/12 [C]), ~0,7 a ~0,9 ms com o disco frio. Um lote de 73 mil leva ~1 min; o de 580 mil,
7 a 9 min; um de 1 milhão, 11 a 15 min. Por isso os blocos. O índice `(liquidacao_lote_id, id)`
(seção 12) deixa cada bloco barato. É uma tarefa, não uma tela, e o lote fica com a soma na hora
enquanto isso.

**Fila (TA13):** a tarefa mora em `cessao/tasks/totais.py`, com a rota em `task_routes`
(`cessao/app_factory.py:66-90`; N-R3). A fila é própria e entra no `CELERY_WORKER_QUEUES` de um
deployment no argocd, no mesmo card (minha escolha: cálculos de minutos não podem ficar à frente dos
fechamentos na `liquidacao_lote_celery`, que o deployment `worker` consome junto com outras 12 filas;
e nunca a `liquidacao_celery`, D-R2). Sem a fila no argocd, as tarefas se acumulam caladas no
RabbitMQ.

**Invalidação nos caminhos que mudam lote fechado (5, "O que muda um lote já fechado"):**
- Todos passam pelo ORM em `LiquidacaoPagamento`. A cascata `ProcessoLiquidacao.pagamentos` é do ORM,
  sem `passive_deletes` (`models.py:5534-5539`), então o listener vê cada pagamento apagado [C]. Um
  listener da sessão, no padrão do cache da TS-5591 (`cessao/database/cache_configuracao.py:242-277`),
  junta no flush os lotes:
  - dos pagamentos apagados que tinham lote;
  - dos pagamentos cujo `liquidacao_lote_id` mudou pelo ORM, no lote de antes e no de depois.
- Na mesma transação, ele faz o upsert na linha do total de cada lote, como a marca acima: some com
  as medidas e soma 1 à geração. Depois do commit, pede a tarefa com a geração.
  - Os upserts saem em ordem crescente de lote, para duas transações com os mesmos lotes não se
    travarem mutuamente (TA14).
  - A lista de lotes é limpa em `after_rollback`: um flush desfeito não pede tarefa (TA14).
  - Na mesma transação, a tela nunca mostra o total velho depois da mudança (minha escolha). A
    alternativa, fazer fora da transação, deixaria o total velho por segundos.
- **Não derruba a gravação principal (TA6):** antes do upsert, o listener confere, numa consulta ao
  catálogo só nesses caminhos, se o schema e a tabela existem e se o usuário tem permissão neles:

  ```sql
  select case
           when to_regnamespace('totals') is null then false
           when not has_schema_privilege('totals', 'USAGE') then false
           when to_regclass('totals.total_lote') is null then false
           else has_table_privilege('totals.total_lote', 'INSERT, UPDATE')
         end
  ```

  Sem isso, `to_regclass` sozinho levanta "permission denied for schema totals" quando falta o
  `USAGE`, e a gravação cai (experimento E3 da revisão [C]). Falso: não faz nada. O GRANT ao usuário
  da aplicação vai na mesma migration que cria o schema. Sem subtransação (DB10). A espera de trava,
  a outra forma de falhar, sai pela tarefa em três transações (TA2).
- **Ignora os UPDATEs em lote:** todos são guardados por `liquidacao_lote_id IS NULL` (seção 5) e só
  põem pagamento em lote aberto ou no lote que está fechando, que não têm total gravado. Assim a
  entrada, o caminho mais quente, não ganha nenhuma consulta ao banco.
- **Gravação fora da aplicação** (SQL à mão, script, migration de dados) não passa pelo listener. A
  conferência noturna reconta índice com índice os lotes fechados nos últimos 30 dias (8.7). No
  roteiro de PR: migration ou correção à mão em pagamento de lote fechado roda o comando de recálculo
  (8.7) (TA15).
- **L4 (TA12):** o mesmo listener em `Contrato`. O lote de cessão fechado muda quando o retorno da
  administradora tira o contrato do lote (`contrato.lote_id = None` nos comunicadores de três
  administradoras, em `cessao/administradores/`) [C]. Há caminhos que o listener não vê [C]:
  - apagamento em massa de contratos (`cessao/api/cessao/repository/cessao.py:708-712`,
    `synchronize_session=False`);
  - apagamento em massa de processos do contrato (`cessao.py:85-107`, `:450-453`);
  - SQL à mão `update contrato set lote_id = …` sem a guarda `lote_id IS NULL`
    (`cessao.py:975-980`);
  - a chave estrangeira `contrato.lote_id` com `ondelete="SET NULL"` (`models.py:2757`), aplicada pelo
    banco quando um lote de cessão é apagado.

  **[H]** se cada um toca lote de cessão fechado. O card 6 começa por esse levantamento, como estudo
  com decisão de seguir; cada caminho que puder tocar lote fechado chama a invalidação explicitamente,
  e a conferência cobre os lotes de cessão índice com índice.

### 8.5 Riscos e como o desenho trata

| Risco | Tratamento |
|---|---|
| Um caminho que muda lote fechado sem apagar o total | Levantamento da seção 5 [C]; o listener age no ORM, então pega qualquer caminho novo que apague ou mova pagamento pelo ORM; teste de integração de cada caminho (rejeição da administradora, "reenviar", apagamento legado por lote e por `proc_ids`); conferência noturna com ERROR por lote divergente |
| A invalidação derruba a gravação principal | Só nos caminhos raros; um upsert por lote numa tabela pequena, pela chave; a guarda confere schema, tabela e permissão (TA6); sem subtransação; upserts em ordem crescente de lote (TA14). Teste: o caminho de rejeição com o schema apagado, e com o schema sem GRANT, continua gravando |
| A gravação principal espera a tarefa (TA2) | A tarefa em três transações curtas: nunca segura a linha do total durante a soma (8.4; E1, E1b e E2). Teste: a soma parada num evento enquanto uma exclusão do mesmo lote commita com `lock_timeout` de 2 s |
| Rajada de exclusões vira horas de cálculo jogado fora (TA1) | Pedido com a geração, atraso de ~60 s, saída no passo 1 com geração velha, uma tarefa por lote de cada vez (8.4). Teste: 1.000 exclusões em sequência pelo caminho do Atlas chamam a soma completa no máximo 2 vezes |
| Tarefa e invalidação ao mesmo tempo gravam total velho | Número de geração (8.4), conferido entre os blocos e no UPDATE final. Teste com as duas em paralelo |
| Deploy, volta do código e remoção (TA7) | Leitura desligada em todo deploy que mexe no mecanismo, religada depois da troca completa e do recálculo dos lotes mexidos desde o início; depois de uma volta do código, esvaziar os totais antes de religar; remoção na ordem de 8.7 |
| A tarefa para, ou a fila fica cheia | A tela continua certa (soma na hora). Monitor de lotes fechados sem total há mais de 1 hora; a conferência noturna completa |
| A soma sem a cadeia do lote aberto diverge da regra | A tarefa compara as duas a cada fechamento e loga ERROR (8.2) |
| Carga e conferência pesam no banco | De madrugada, em blocos com pausa, um lote por transação (sem savepoint por lote, DB10), com `statement_timeout`; a carga recua do mais novo para o mais velho (T-R13); a parte 1 da conferência tem teto por noite (TA11) |
| "Mágica" escondida | Não há nada no banco além de tabelas. O decorator no modelo (8.6) diz que ele alimenta os totais, e o listener e a tarefa são código Python, com teste e documentação na cessão e no repositório `docs` |

### 8.6 O decorator nos modelos (ideia do Pietro, adaptada)

- `@alimenta_totais` (nome a definir) no modelo declara que mudar ou apagar uma linha dele muda o total
  de um lote e qual coluna aponta o lote. Fica em `LiquidacaoPagamento` (`liquidacao_lote_id`) e em
  `Contrato` (`lote_id`, para a L4).
- É ele que registra o listener de 8.4 para o modelo: o decorator ganha um papel real, sem soma nenhuma.
- Registra também o modelo para o teste e para a documentação. O teste confere que todo modelo com o
  decorator tem o listener, que cada caminho de 5 apaga o total e que nenhuma tabela do `totals` tem
  chave estrangeira para fora do schema (TA15).

### 8.7 Carga inicial, conferência, leitura, interruptor e ordenação

- **Carga inicial:** a mesma tarefa de 8.4, por comando da cessão, nunca por migration. Calcula os
  lotes fechados (definição de 8.4) dos últimos 6 meses, do mais novo para o mais velho (T-R13), em
  blocos com pausa, de madrugada, um lote por transação. A soma roda na réplica, com a cerca pela geração, e
  a gravação no primário, como na tarefa (8.4). De madrugada mesmo assim: a réplica serve as telas.
  - Idempotente: recalcular um lote só regrava a linha dele, e o número de geração protege da corrida
    com a invalidação. Não precisa de foto do banco.
  - Pode começar com a leitura ligada: lote sem total soma na hora.
  - **Custo [H]:** ~108 milhões de pagamentos em 6 meses, a 0,68 a 0,9 ms cada com a cadeia e a busca
    da remessa, de 20 a 27 h de leitura aleatória, espalhadas por algumas madrugadas (pergunta à DBA,
    seção 12).
- **Conferência noturna:** job no scheduler em tabela, no módulo `totais`, fora da tela de
  configuração (N-R2). Faz duas coisas (TA11):
  1. calcula os lotes fechados no horizonte que estão sem total (tarefa perdida, pedido falho,
     invalidação sem recálculo), **com teto por noite** (N lotes ou T minutos, do mais novo para o mais
     velho). Sem teto, a primeira noite depois do deploy, ou depois de uma parada da tarefa, seria a
     carga inteira numa noite e entraria no dia.
  2. reconta pelo índice, lote a lote (`LATERAL`, como a L2; o join simples varre a tabela, 8.8), os
     lotes fechados nos últimos 30 dias, e compara com a soma pelo índice gravada no cálculo (8.3):
     índice com índice. Assim pega qualquer mudança de pagamento fora do listener (SQL à mão, script,
     migration, pod velho no deploy) e não acusa toda noite se a hipótese de 8.2 cair, porque não
     compara regras diferentes. Diferença: um ERROR por lote, com o lote e as duas somas no `extra`, e
     o pedido de recálculo. **[H]** custo: ~18 milhões de pagamentos em 30 dias a ~6,6 µs, perto de 2
     min.
     - Roda na réplica, e cada consulta lê a linha gravada e a recontagem juntas, na mesma foto do
       banco: assim dispensa uma cerca à parte (uma exclusão pelo ORM e a marca do total chegam juntas,
       na mesma transação) e não acusa diferença só por atraso da réplica [minha decisão].

  Um INFO por execução com as contagens. A divergência entre a regra completa e o índice continua
  sendo o ERROR da tarefa a cada cálculo (8.2), uma vez por lote.
- **Monitor de lotes fechados sem total há mais de 1 hora:** só confiável porque todo fechamento de
  vigente pede a tarefa (a marca de 8.4). Sem a marca, o `liquidar_task`, o `esteira_baixar` e o
  fechamento legado fechariam lotes sem pedir, e o monitor tocaria sempre (TA11).
- **Leitura:**
  - cada função de repositório lê o total gravado quando o interruptor da listagem está ligado e o
    lote tem total;
  - sem total, a soma e a contagem na hora pelo índice do lote (as remessas, como em 8.1); fora do
    horizonte, a consulta de hoje;
  - a guarda de 8.4 (schema, tabela e permissão) vale também aqui: sem permissão, a leitura trata
    como desligado, em vez de derrubar a listagem na réplica (TA6);
  - a rota devolve a mesma resposta, e BFF e front não mudam, salvo as remessas da L1: a quantidade e
    no máximo 20, com a rota paginada para o diálogo de CNAB (12a, pergunta 2 (b); card 5).
- **Interruptor:** um por listagem com total gravado, na tabela do `totals` (Pietro, 25/11).
  - O motivo de não usar variável de ambiente mudou: antes era o gatilho, que não enxerga a
    aplicação; agora é ligar e desligar sem deploy nem reinício.
  - Se a tabela não existir ou faltar permissão, a aplicação trata como desligado.
  - Liga e desliga por um comando da cessão rodado pelo time no pod, com log, e não por SQL à mão nem
    por rota HTTP (a cessão não checa permissão nas rotas).
  - O mesmo comando pede o recálculo de um lote ou de um intervalo, para depois de uma correção à mão.
  - A escrita (tarefa e listener) não depende do interruptor: com a leitura desligada, os totais
    continuam em dia. Religar sem carga nova só vale se o listener nunca parou (TA7).
  - A L2 não tem interruptor: a mudança dela é só a consulta (8.8), e volta atrás por deploy (minha
    escolha).
- **Deploy, volta do código e remoção (TA7):**
  - Num rolling deploy, por alguns minutos um pod velho apaga pagamento de lote fechado sem invalidar
    (18 pods de API e 22 de worker hoje, `values.yaml` do argocd [C]). Todo deploy que mexe no
    mecanismo desliga a leitura antes e só a religa depois da troca completa e do recálculo dos lotes
    mexidos desde o início do deploy, ou depois de uma conferência.
  - Depois de uma volta do código para antes do listener, esvaziar os totais (`TRUNCATE`) antes de
    religar a leitura.
  - Remoção nesta ordem: leitura desligada → deploy sem listener nem tarefa → `DROP SCHEMA totals`
    com `lock_timeout` curto, repetido até passar. Com o listener ainda no ar, o `DROP` esperaria as
    gravações que escrevem no schema, e todo upsert novo entraria na fila atrás dele, parando as
    gravações principais como em 24/11.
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
- **Lote por dia (perguntas 24 e 25 do usuário, 08/12; desenho próprio):** com um lote por dia de
  chegada, no horário de Brasília, em todo gatilho menos `por_remessa`, a soma do lote aberto fica
  limitada aos pagamentos de um dia, e a L2 passa a ler por dia.
- **Custo medido em 08/12:**
  - ~6,6 µs por pagamento;
  - os lotes abertos como a tela os lista levaram 1,6 s, num horário de lotes quase vazios. O tempo foi
    quase todo na busca de cada um dos 27 mil lotes vazios do 1109, que ficam (Pietro, 08/12);
  - num dia como 26/11 (249 mil pagamentos em lotes abertos), ~1,6 s com o disco frio **[H]**; um lote
    de 1 milhão, ~7 s **[H]**.
- **Não reescrever como join simples:** escrita assim, a soma faz o planejador varrer a tabela de
  pagamentos inteira (passou de 60 s). A estatística da coluna do lote estima ~102 mil pagamentos por
  lote, contra a média medida de 119: o `pg_stats` de 08/12 tem `n_distinct` 7.637, `null_frac` 0,0017
  e correlação 0,985 [C]. Pergunta para a DBA (seção 12). Vale também para a conferência (8.7).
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
   com o tamanho das remessas e, no 80, com o do lote (TA9): o lote 1852820 tem 580.873 remessas, e o
   lado da remessa lê todas elas. Decisão com o número (Pietro, 08/12, 12a pergunta 4; D46): "meça
   primeiro e decida com o numero, mas inclinado a b", ler o lado da remessa do total quando cada
   remessa alimentou só aquele lote.
   - **Medido em 09/12 [C]** (réplica, ~14:30 UTC; pasta privada, `scripts/sql/20261209_d46_*.sql`,
     pelo `consulta_replica.py`, `statement_timeout` de 60 s): no lote 1852820 do 80, só o primeiro
     passo da L3, a lista de remessas (`remessas_do_lote`, `repository.py:934`, be154bb6a), passou de
     60 s e foi cancelado. O plano é o bom: o índice do lote e uma busca por índice em
     `liquidacao_processo` por pagamento. Uma amostra fria de 50 mil pagamentos do fim do lote levou
     45,2 s (~0,9 ms por pagamento) e deu 50 mil remessas distintas: uma remessa por pagamento.
   - **Estimativa [H]:** ~8 a 9 min só para a lista de remessas do lote inteiro, com o disco frio. Depois
     dela, a L3 ainda faz os processos das remessas, os ativos com parcela e contrato e os rejeitados,
     cada um com ~580 mil buscas: dezenas de minutos, contra os 120 s do BFF. Hoje a L3 de um lote
     grande do 80 não termina.
   - **[H] achado:** a rejeição da administradora apaga o pagamento (`comunicador_base.py:184`), e a
     lista de remessas sai dos pagamentos que sobraram no lote. Numa remessa de um pagamento só, como no
     80, a remessa rejeitada sai da lista, e a L3 não a conta nos rejeitados. Para validar: num lote do
     80 com retorno de rejeição, comparar os processos `rejeitado` das remessas do retorno com o que a
     L3 mostra. **Medido em 09/12** ([réplica](../evidence/l3-replica-2026-12-09.md)): no 80 nenhum
     lote tem retorno com recusa no raw, então o achado não acontece ali; nos produtos de arquivo, a
     remessa só some da L3 quando sai inteira, como no lote recusado inteiro, que a D46 (d) corrige.
   - O lote do 1901 (remessas de centenas de milhares) não foi medido: com uma remessa por pagamento
     no 80, a decisão já sai do número acima.
   - **A (b), escolhida de manhã e trocada à tarde (09/12):** a tarefa de 8.4 também passaria pelas
     remessas e gravaria a marca "remessas só neste lote" e os rejeitados. Custava ~50% a mais de
     tarefa em todo fechamento e a cada recálculo, mesmo em lote que ninguém abre (~10 min por dia de
     réplica só no 80 [H]); a invalidação cruzada entre dois lotes podia virar pingue-pongue; e no 80
     não ganhava nada, porque a remessa de um pagamento nunca está em outro lote.
   - **Solução (Pietro, 09/12, D46 (d)),** do brainstorm de 09/12 (três lentes, debate e síntese;
     pasta privada, `agents/brainstorm-d46-20261209/3-sintese.md`): a L3 lê cada número de quem já o
     guarda e só calcula na hora o que cabe num orçamento. Nada novo no total, na tarefa nem no
     retorno.
     1. **Lote com 0 ou mais de 20 remessas (o 80 e os produtos de envio avulso):** escopo do lote.
        Os números vêm do total; sem total, da soma pelo índice do lote (~4 s em 580 mil [H]). O
        "mais de 20" sai do total ou, sem total, de uma amostra dos 100 primeiros pagamentos pelo
        índice do lote (~0,2 s [H]). No 80, 2.301.768 de 2.301.772 envios em 7 dias tiveram um
        processo só ([evidência de 08/12](../evidence/totals-without-trigger-replica-2026-12-08.md)).
     2. **Recusa da administradora:** da lista que o retorno já grava no raw do lote
       (`processos_rejeitados`, `cessao/administradores/comunicador_base.py:186`; leitura em
       `models.py:6008-6014`, que já tira a repetição), a mesma que a listagem de baixas e o aviso ao
       parceiro leem [C]. Conta o que o retorno gravou, sem olhar o estado atual do processo
       (Pietro, 09/12, pergunta 2 (a)). Corrige o lote recusado inteiro, que hoje mostra zeros e a
       aba Rejeitados dá erro 400 (`service.py:1730-1734`) [C]: 143 lotes em 30 dias, 140 do 1472
       ([réplica, 09/12](../evidence/l3-replica-2026-12-09.md)). No 80 nenhum lote tem retorno da
       administradora no raw: a recusa vem como 0, que é o que o sistema sabe.
     3. **Lote com até 20 remessas (lote de arquivo):** como hoje, com a lista do total, os ativos
        sem a junção com parcela e contrato e as recusas do raw unidas por processo. Acima de um
        orçamento de buscas por pedido, decidido antes de calcular (~20 s, a medir), a tela mostra os
        números do lote e "números do arquivo indisponíveis" (Pietro, 09/12, pergunta 3 (a)). É o
        1901 grande, até a consulta reescrita (card 4b, nesta sprint: Pietro, 09/12).
     4. **Teto de 25 s por consulta** nas rotas da L3 (120 s na planilha), por
        `limitar_tempo_das_consultas` (`repository.py:62-67`), que a L3 hoje não chama [C].
   - **O que se perde:** nos lotes de mais de 20 remessas, o "Rejeitado" da nossa esteira e o painel
     de remessa dividida. No 80 os dois já são vazios hoje: só processo `cadastrado` entra em lote
     (`refact.py:691`), e a remessa de um pagamento não sobra no lote nem se divide [C]. A exceção são
     ~4 envios de vários pagamentos por semana, que seguem na L1 filtrada pelo `proc_id`. No 1901
     acima do orçamento, os números do arquivo ficam indisponíveis até a reescrita.
   - **Entrega:** card 4 (cessão) e card 5 (BFF e front) no mesmo deploy. O "indisponível" só sai
     quando o front novo pede, por um parâmetro: o BFF de hoje recusa `null` num `float`
     (`schemas.py:283`, pydantic) [C, síntese 3.1].
   - **Uso, Datadog, 30 dias até 09/12** ([evidência](../evidence/l3-datadog-2026-12-09.md)): na L3 de
     lote real, só 2 pedidos passaram de 1 min (70 e 65 min, 25 e 26/11); a do lote fake (B-R1) roda
     até 2,6 h. Limite do BFF: 120 s (Parameter Store).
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
   Cessão. Se sustenta sozinho: o pagamento de contrato apagado em lote é zero desde 24/11, em lote
   aberto ou fechado (8.2).
2. ~~**Estudo antes do card 4 (TA13)**~~: feito em 09/12 sem card (medição na réplica e D46 (b), 8.9
   item 4). A numeração dos cards fica como está, porque as outras seções a citam.
3. **Base dos totais e marca no fechamento:**
   - schema `totals` com o GRANT ao usuário da aplicação na mesma migration (TA6), tabela de
     interruptores e a tabela de totais dos lotes de liquidação;
   - `cessao/migrations/env.py` do Alembic olhando o `totals` (hoje usa `include_object`, sem
     `include_schemas`);
   - comando do interruptor e do recálculo;
   - decorator e listener de invalidação, com a guarda de permissão, a ordem dos upserts e o
     `after_rollback` (8.4);
   - a marca em todo fechamento de vigente e o pedido com a geração (8.4);
   - o "reenviar lote" fechando o vigente antes do `to_pendente` (`reenviar_lote_liquidacao_task`,
     `tasks/liquidacao_lote.py:87-108`; 12a pergunta 3 (b)), porque toca o mesmo fechamento antes do
     envio (minha escolha);
   - tarefa de cálculo em três transações e blocos, com a soma na réplica e a cerca pela geração (8.4), a
     rota na cessão e a fila no `CELERY_WORKER_QUEUES` de um deployment (8.4);
   - conferência noturna com teto e o monitor (8.7), documentação, revisão da DBA.

   Cessão e argocd. A tabela e a marca entram aqui, e não no card seguinte, para o listener e a
   tarefa terem onde gravar e o card se validar sozinho (minha escolha, TA13).
4. **Totais dos lotes de liquidação:**
   - a invalidação nos caminhos da seção 5, com teste de integração de cada um e o teste da rajada
     (8.5);
   - a carga inicial;
   - a leitura na L1 (soma, contagem e as remessas do card 5) e na L3 (contagem, sem a lista de
     remessas na página; pela D46 (d), 8.9 item 4: a decisão pelo número de remessas, do total ou
     pela amostra; o escopo do lote; o leitor do raw para a soma, a página e a planilha; o lado da
     remessa com a lista do total, sem a junção com parcela e contrato e com a união do raw; o
     orçamento; o teto de 25 s; o campo do escopo no schema da rota; testes de integração).

   Cessão.
4b. **L3 do 1901: a consulta reescrita** (Pietro, 09/12: nesta sprint). O lado da remessa dos lotes de
   arquivo grandes, que o card 4 mostra como "indisponível" acima do orçamento (8.9 item 4), por uma
   consulta que lê em ordem os pagamentos do lote e os processos da remessa, cruza as duas listas na
   memória e busca um a um só os que não casam (anti-junção). **Medido em 09/12**
   ([réplica](../evidence/l3-replica-2026-12-09.md)): os processos da remessa estão juntos no disco
   (5 mil em 0,18 s com o disco frio), mas a remessa se divide entre lotes (146 mil processos, 85 mil
   pagamentos no maior lote), e o pagamento de cada processo fora do lote custa ~1,6 ms com o disco
   frio (~95 s para 59 mil). A reescrita precisa ler em ordem também os pagamentos dos outros lotes
   do produto na janela da remessa, pelo índice do lote, e cruzar na memória [H, medir no card]; e
   forçar a busca pelo índice de `proc_id` por remessa, porque com `LIMIT` e junção por hash o
   planejador leu a tabela de processos inteira. Se não couber no orçamento, fica o "indisponível" e
   o card vira um botão por remessa no diálogo de CNAB. Depois do card 4. Cessão.
5. **Remessas do lote paginadas** (12a, pergunta 2 (b)): a L1 com a quantidade e até 20 remessas, a
   rota paginada (8.3) e o diálogo de CNAB lendo dela; na L3 (D46 (d)), o parâmetro que liga o
   escopo "indisponível", o campo do escopo e os números opcionais no BFF, e os rótulos no front. A
   rota paginada das remessas não faz uma busca por pagamento do lote a cada página: com mais de 20
   remessas, pagina pelo índice do lote e busca o processo só dos da página. Cessão, BFF e front.
6. **Totais dos lotes de cessão (L4):** começa pelo levantamento dos caminhos que o listener em
   `Contrato` não vê (8.4, TA12), como estudo com decisão de seguir; depois a tabela, a invalidação em
   `Contrato`, a carga e a leitura na L4, com os mesmos números de hoje. Cessão.
7. **Cache da configuração na API:** decorator, migração das leituras das rotas mais chamadas, TTL no
   Parameter Store e saída do argocd. Cessão e argocd.
8. **Recarga manual do cache:** rota na cessão, rota e permissão no BFF, botão no front, papel no
   Azure. Cessão, BFF e front.

Ordem: 1 primeiro, porque a L2 é a pior e não depende de nada; 3 antes de 4 e 6; 5 junto com o 4;
4b depois do 4, porque usa o escopo e o orçamento dele; 4 antes de 6; 7 e 8 não dependem do resto. O
estudo (2) já foi feito.

**Fora da TS-5733:**
- A lista de pagamentos da linha do lote aberto (B-R1): card de bug próprio (Pietro, 07/12). Leva
  também o teto de 25 s na rota (`/fake-batches/payments`), que em 30 dias rodou até 2,6 h depois de o
  BFF desistir ([evidência](../evidence/l3-datadog-2026-12-09.md)) [minha recomendação, 09/12].
- A correção da L4 em aberto por fundo (12a): card próprio (Pietro, 07/12).

**Propostas para a próxima sprint** (achados de 26/11, pelo `task-shaping`):
- O plano da L4 em aberto, que percorre o índice inteiro de `cedente`: correção da consulta, se o
  card 6 demorar.
- `tem_pagamento` (`cessao/api/liquidacao/lote_vazio.py:56-61`) usa `exists()` e pode não passar pelo
  filtro de soft delete, contando como não vazio um lote só com esses pagamentos [H].
- O índice `(liquidacao_lote_id, id)` para paginar por chave (8.7) e para os blocos da tarefa (8.4).
- Do brainstorm da D46 (09/12): as métricas da L3 pedidas uma vez por abertura no front, e não a cada
  página e aba (`payments-table.ts:141`, `:146`); bug: no retorno pelo callback HTTP, a recusa e o raw
  saem em dois commits (`comunicador_base.py:92`, `:188-189`), e uma queda entre eles perde a lista
  de recusados. Gravar o valor da recusa no retorno ficou dispensado: no máximo 117 recusados por
  lote em 30 dias ([réplica, 09/12](../evidence/l3-replica-2026-12-09.md)).

Saíram desta lista:
- o pagamento de contrato apagado no lote: a medição de 08/12 não achou nenhum, em lote aberto ou
  fechado, desde 24/11, e o apagamento fica como está (Pietro, 08/12);
- os 27.455 lotes abertos e vazios de junho: ficam até a operação decidir (Pietro, 08/12).

## 11. Medição

- **Antes:** feita na réplica em 26/11, cache frio, com o SQL de cada listagem nos anexos
  ([listagens](../evidence/listings-replica-2026-11-26.md)); a soma sem a cadeia em 08/12
  ([evidência](../evidence/totals-without-trigger-replica-2026-12-08.md)). No Datadog: p95 e erros por
  rota da cessão (8.1) em 7 dias, e os 504 das mesmas telas no BFF, refeitos antes de cada card.
- **Na sandbox, antes de produção:**
  - o tempo da tarefa de cálculo num lote grande, por bloco e no total, a espera da cerca pela geração e os
    blocos cancelados pela recuperação da réplica (8.4), se a sandbox tiver réplica;
  - o tempo dos caminhos de 5 com o listener, contra sem ele: a rejeição da administradora, o
    "reenviar" e o apagamento legado;
  - quantas somas completas uma rajada de exclusões no mesmo lote dispara (TA1);
  - o fechamento por chave e por remessa com a marca e o pedido da tarefa.
- **Depois:** as mesmas consultas lendo os totais, e as mesmas métricas do Datadog 7 dias depois de
  cada card no ar.
- **Conferência:** lotes divergentes por noite (deve ser zero) e lotes fechados sem total há mais de
  1 hora.
- **Cache:** consultas às 7 tabelas no DBM, antes e depois do card 7.

## 12. A conferir com a DBA

- A revisão das tabelas do `totals` e dos índices delas. A de totais é pequena e muito atualizada:
  `fillfactor` para atualização HOT (na mesma página, sem mexer nos índices) e autovacuum próprio. Sem
  TOAST: a linha guarda só as 20 primeiras remessas (12a, pergunta 2 (b); 8.3).
- A regra de seleção do DMS: se pega qualquer schema, pedir ao time de dados para excluir o `totals`;
  se recusarem, deixar ir para o lake e avisá-los (decisão do Pietro, 25/11). Existe uma publicação
  `FOR ALL TABLES` ou um conjunto do pglogical, e o mapeamento do DMS é por curinga de schema? (DB7)
  Uma coluna grande no modo de LOB limitado do DMS é truncada ou falha: mais um motivo para excluir o
  `totals`.
- Qual usuário roda as migrations, e se ele cria o schema e dá, na mesma migration, o GRANT de
  `USAGE` no `totals` e das tabelas ao usuário da aplicação (TA6, 8.4).
- **Estatística de `liquidacao_pagamento.liquidacao_lote_id`:** o planejador estima ~102 mil
  pagamentos por lote, contra a média medida de 119, e por isso troca a busca pelo índice por uma
  varredura da tabela inteira. O `pg_stats` de 08/12 tem `n_distinct` 7.637, `null_frac` 0,0017 e
  correlação 0,985 (pagamentos do mesmo lote fisicamente juntos). Fixar o `n_distinct` da coluna à mão
  ou subir o alvo de estatística? Pode ser a causa de planos ruins de hoje, como a troca de plano no
  fechamento sem origem do 1043 a partir de 100 lotes.
- **A soma na réplica (12a, pergunta 5 (b); 8.4):** a réplica aguenta 20 a 27 h de leitura aleatória
  na carga, em madrugadas, e minutos por fechamento do 80, junto com as telas que já lê? Que jobs
  noturnos competem, e qual a janela? O `hot_standby_feedback` está ligado (consultas longas na réplica
  seguram a limpeza no primário)? Qual o `max_standby_streaming_delay` e o atraso típico da réplica,
  para o prazo da cerca pela geração?
- Limite da tarefa: blocos de ~50 mil com `statement_timeout` de 480 s na réplica bastam, ou blocos
  menores (8.4)?
- **Teto da L3 (D46 (d)):** 25 s por consulta na réplica, nas rotas da L3 e na do lote fake. Hoje
  nenhuma delas tem teto, e a do lote fake rodou até 2,6 h (8.9 item 4). Medido em 09/12: nenhum
  teto no papel da aplicação nem no banco; `hot_standby_feedback` ligado, então essas consultas
  seguram a limpeza no primário; `max_standby_streaming_delay` de 14 s
  ([réplica](../evidence/l3-replica-2026-12-09.md)).
- Remoção: `DROP SCHEMA totals` com `lock_timeout` curto e repetição, depois do deploy sem o listener
  (8.7, TA7).
- O índice `(liquidacao_lote_id) INCLUDE (valor_pago)`, no lugar do índice do lote de hoje ou ao lado
  dele, só se a soma do lote aberto pelo índice não bastar (8.8): tempo de criação, tamanho e custo em
  toda gravação.
- O índice `(liquidacao_lote_id, id)` em `liquidacao_pagamento` (780 milhões de linhas: horas, mesmo
  com `CREATE INDEX CONCURRENTLY`), que serve à paginação e aos blocos da tarefa (8.4).
- O índice parcial do pagamento sem lote leu 270 mil páginas para achar 9 linhas **[H]** (entradas de
  pagamentos que já ganharam lote, ainda não limpas).
- Quais tabelas o script do Mercato Libero e as correções à mão gravam, e com que usuário (5).
- A carga inicial (20 a 27 h com a cadeia, em blocos de madrugada) e a conferência noturna (teto por
  noite e ~2 min na parte 2, 8.7): janela, tamanho dos blocos e `statement_timeout`.
- **Fora do desenho, para a D43:** a espera do fechamento atrás das entradas com a trava compartilhada
  (DB5, 8.9).
- Quem recebe o papel `product-settings-cache:run` no Azure (definir antes do deploy do card 8).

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

Da revisão de 08/12 (TA3, TA5, TA9 e TA10). Respostas do Pietro na noite de 08/12: 2 (b), 3 (b) e 5
(b), aplicadas em 09/12; a 4 foi medida e respondida em 09/12, (b), e revista no mesmo dia para a
(d) (D46).

2. ~~**L1 e as remessas dos lotes grandes (TA3).**~~ Hoje a L1 devolve todas as remessas de cada lote,
   e o diálogo de CNAB as lista e busca. No 80, são centenas de milhares por lote (580.873 no 1852820).
   - (a) Manter a lista inteira: a L1 continua crescendo com o lote, e o objetivo 2 sai.
   - (b) A L1 devolve a quantidade de remessas e no máximo 20 delas, e o diálogo lê as remessas por uma
     rota paginada. Muda cessão, BFF e front (card 5 da seção 10).
   - (c) Guardar a lista no total e continuar devolvendo tudo: tira a busca no banco, mas não o tamanho
     da resposta (até 23 MB por lote).
   - **Recomendo (b):** é a única que deixa a L1 independente do tamanho, e o front já pagina essa
     lista na tela.
   - **Resposta (Pietro, 08/12): (b).** Card 5 da seção 10.
3. ~~**Reenviar um lote concluído deixa entrar pagamento novo nele até o envio? (TA5)**~~ Hoje deixa,
   pela janela entre o `to_pendente` e o fechamento do vigente (seção 5).
   - (a) Sim, como hoje.
   - (b) Não: o reenvio fecha o vigente antes, como o `liquidar_task` já faz.
   - **Recomendo (b):** o lote reenviado leva o que tinha, e os pagamentos novos vão para um lote novo
     da chave. Nos dois casos, a marca de 8.4 mantém o total certo.
   - **Resposta (Pietro, 08/12): (b).** "Reprocessar/reenviar um lote não deveria ter impacto em
     outros." Vai no card 3 da seção 10.
4. ~~**L3 dos lotes do 80 (TA9).**~~ Respondida em 09/12 (D46 (b)); revista em 09/12 para a (d),
   depois do brainstorm (8.9 item 4).
   - (a) Aceitar que as métricas da remessa e dos rejeitados crescem com o lote.
   - (b) Quando cada remessa alimentou só aquele lote, o lado da remessa é o do lote, lido do total, e
     a lista de remessas sai paginada.
   - **Recomendo medir antes (card 2 da seção 10) e decidir com o número**, com inclinação para (b).
   - **Resposta (Pietro, 08/12):** "meça primeiro e decida com o numero, mas inclinado a b".
5. ~~**Onde a soma da tarefa roda (TA10), arquitetura.**~~
   - (a) No primário: simples e consistente; custa minutos por fechamento do 80 e a carga de
     madrugada.
   - (b) Na réplica, com cerca de LSN (8.4): tira a carga do primário; mais código, e consultas longas
     podem ser canceladas pela recuperação da réplica.
   - **Recomendo (a)** para a tarefa do fechamento, com a carga em blocos com pausa, e revisitar com a
     DBA depois da medição na sandbox.
   - **Resposta (Pietro, 08/12): (b),** "usando aquele decorator": `leitura_na_replica()` só na soma,
     com a cerca de LSN; a trava e a gravação no primário (8.4).

## 13. O que fica com quem constrói

- Nomes das tabelas do `totals`, do listener, da tarefa, do comando e do decorator (PT-BR, dizendo o
  processo).
- O formato exato do total da L4 (8.3).
- Como a aplicação lê o interruptor sem pesar na requisição (uma leitura pela chave por listagem é o
  teto).
- Tamanho dos blocos da tarefa, da carga inicial e da conferência, o teto por noite da conferência e
  o horário no scheduler.
- O desenho dos testes: cada caminho de 5 com o listener; a corrida entre a tarefa e a invalidação;
  a rajada de exclusões; a gravação principal com a soma parada no meio; duas gravações com os mesmos
  lotes em ordem inversa; o schema apagado e o schema sem GRANT; o lote aberto com a soma sem a cadeia
  igual à da regra completa; a contagem gravada igual às linhas da página da L3 (8.5, 8.2).
