---
name: card
description: Creates and updates tracker cards the user can write (the user is the card's assignee or reporter) (create, edit, move to a status, comment, log work, link two cards) in the user's card style, with a preview and an approval prompt before any write, through the `ws card` commands. Use when the user asks to create, edit, move, comment on, log work on or link a card, to start a task ("iniciar TS-5431": branches and the move to in progress), to log the hours of a card ("horas", "tempo gasto"), to align the project items with the tracker ("reorganizar", "sincronizar"), to audit how the cards are filled ("auditar"), for the daily's "para aplicar", or when the user types /card, for example "/card cria um card para ...", "/card mover TS-5431 para em validação". The model may start it by itself; every write still waits for the user's approval box.
---

# Card

Writes to the tracker, so the order is fixed: draft, check, preview, approval (the apply). The model
writes the prose and picks values; `ws card` builds the requests, checks the rules and calls the
tracker's API. Nothing is written through a tracker MCP, ever. What is specific to one tracker
(site shape, search syntax, the API key command, screen limits) is in `references/jira.md`. The
model may start this skill by itself, but never answers the approval box for the user: the apply
waits for the user's yes.

## Steps

1. **Understand the request.** Read `references/card-rules.md` (next to this file) to choose the
   type, the epic, the links and the sections. Ask only what is missing. For `create`: the type
   (propose one from the rules' ordered questions, with a one-line reason), the epic (run
   `ws card epics` and offer the list; empty, ask for an epic key; an epic or an initiative takes no
   epic), the priority and the due date: always propose one by the rule in `card-rules.md` section 7
   (the deploy day for code going to production, the day after for a post-deploy action; when the
   deploy day is unknown, ask the user), and leave it out only when the user says so (a create
   has no start date: it is set when the task starts). No sprint unless the user asks for one (`sprint = "active"`).
   The assignee and the reporter are the user (`me`) unless the user names someone else, by dev id
   (`ws people me` prints the user's id; `ws people add EMAIL` prints the config block of a
   colleague; when an id is unknown, `ws card check` says which). Leave `reporter` out when it is
   the user: the tracker makes the creator the reporter, and a `reporter` key is sent only when
   written (the type's create screen must have the field). Write the title and sections as
   the card policy says (below).
2. **Write the draft** with the Write tool in `~/.local/share/workspace/cards/drafts/` (one
   operation per file; `cat > <path> <<'EOF'` with the delimiter quoted, if Write is denied). Run `ws card check <draft>`; fix the
   draft and repeat until `ok` is true. Ask the user only about problems that only they can settle.
   A draft may also be a `card-write` JSON file (`NAME.json`); `ws card check` accepts it, and a `card-plan` one too.
   `ws card show <draft>` prints a draft as its `card-write` JSON document (read only, writes
   nothing).
3. **Preview:** `ws card preview <draft or folder>`. It writes nothing to the tracker. Show the preview
   exactly as printed, warnings included, and the code. Never run `apply` before this was shown.
4. **Apply:** `ws card apply <same path> --approve <CODE>`. This is the only command that writes,
   and the Claude Code prompt on it is the approval: the approval gate (`hooks/approval_gate.py`)
   stops the command and shows the user the preview's summary, and the user's yes in that box
   approves exactly that. The gate reads the command text, so a script file or a
   `setsid`/`nohup` background process is not seen. The user can also run the same command by hand
   in their own terminal: it prints the summary and asks `Gravar no <tracker>? [s/N]` (the name `ws` prints). Never ask the user
   to type the code or to say "ok" in chat instead, and never wrap or disguise the command to avoid
   the prompt, and never run the preview and the apply in one command line: `apply` refuses when it
   shares the shell session with the preview. If it exits 2 with a settings message, tell the user to run `ws setup`. Afterwards
   give the key and the card link. A draft that failed or is uncertain is in
   `~/.local/share/workspace/cards/uncertain/`; say where and ask the user to check the tracker.
   Exit 1 after a line `Card <ref> criado, mas o item <path> não foi atualizado (...); rode ws
   item set-card <path> <ref>`: the card exists and only the item's `card` line is missing. Run
   that printed `ws item set-card` command as printed (it writes only that line and clears the
   record), tell the user, and never draft or apply that create again.
5. **Several changes**: one draft per change in one folder, one preview, one approval.
6. **Sync** (`/card sincronizar`, the daily's "para aplicar /card sincronizar"): moves the cards
   to the status the code proves. Work in `~/.local/share/workspace/board/` (`mkdir -p` first).
   - Run `rm -f ~/.local/share/workspace/board/cards.json ~/.local/share/workspace/board/cards.json.tmp ~/.local/share/workspace/board/board.json ~/.local/share/workspace/board/board.json.tmp`
     first, so a file from an earlier run is never used. Then
     `ws task list > ~/.local/share/workspace/board/cards.json.tmp` and, only on exit 0, `mv` it to
     `cards.json`; then
     `ws board status --cards ~/.local/share/workspace/board/cards.json > ~/.local/share/workspace/board/board.json.tmp`
     and, only on exit 0, `mv` it to `board.json`. When `ws task list` or `ws board status` fails,
     stop and say why, in PT-BR, from its stderr. Exit 2 from `ws board status` with the `[board]`
     message: tell the user to add `[board]` to `config.toml` (README, "Local config").
   - Show the user, in PT-BR and short: each `moves` entry ("TS-1: em andamento → concluído (em
     produção)", with `environment` in plain words, or without it when null); each `held` card
     with its reason, the first case that applies (`<status>` in PT-BR, so no "fica em em"):
     `holding.tag` set, "TS-2 (<status>): o commit <holding.commit> de <holding.repo> ainda não
     está na tag de produção <holding.tag>"; else `holding.reached` set, "TS-2 (<status>): o
     commit <holding.commit> de <holding.repo> só chegou a <holding.reached>"; else "TS-2
     (<status>): o commit <holding.commit> de <holding.repo> está só na branch <holding.branch>"
     (or "está fora dos ambientes" when `holding.branch` is null); each `limited` card ("o git só prova até
     <status>"); and the `warnings`: one starting with `fetch <repo>:` is written "dados de <repo>
     podem estar desatualizados" instead of the raw text (`stale` on a move is only a bool, the
     repo name exists only there); the others as they are. Status names in PT-BR:
     `todo` "a fazer", `in_progress` "em andamento", `review` "em code review", `validation` "em validação", `ready_deploy` "pronto para deploy", `blocked` "bloqueado", `done`
     "concluída", `cancelled` "cancelada".
   - No `moves`: say so and stop.
   - Otherwise run `ws board drafts --board ~/.local/share/workspace/board/board.json`; it prints
     `{"folder", "count"}`. For each move to a done status, follow "Done" (the time report into
     that `folder`) before the preview. Then steps 3 (preview of that `folder`) and 4 (apply it): one preview,
     one approval box for all moves. When the preview exits 1, it lists the failing drafts by file
     name: `mv` exactly those files to `<folder>-refused/` (next to the sync folder, inside
     `~/.local/share/workspace/cards/drafts/`; `mkdir -p` first), tell the user, in PT-BR, which
     cards to move by hand and why (the problem the preview printed), and preview the folder again
     with the rest. If no draft is left, stop.
     When the preview names no failing file (one `ws card preview: ...` line on stderr, a draft
     that did not load), show that message and ask the user; do not guess which drafts to move.

## Reorganize (`/card reorganizar`)

Aligns the project items (`projects/<slug>/tasks/*.md`) with the tracker. The item files are
written by `ws item` commands, never by hand here; the tracker is written only by the apply.

1. Run `ws item check --tracker [projects...]`. It prints `problems`, `drift`, `pending` and
   `orphans`. Exit 1: show each `problems` entry in PT-BR and stop for the user to fix the item.
   Exit 2 is setup, 3 is the tracker refusing or unreachable: show the message.
2. Show each `drift` entry (`path`, `card`, `field`) in PT-BR with both values; for people use
   `names`, not ids. Ask, per field, which side is right.
3. Where the tracker's side is right: `ws item pull <path> --fields f1,f2` (it changes only those
   keys of the item).
4. Show each `orphans` entry (`card`, `title`, `type`, `epic`) in PT-BR: open cards under the
   project's epics that no item holds. Before drafting any create, compare each pending create
   (`"op": "create"`, `card` null) with the orphans: when an orphan is the same task (same `type`,
   same `epic` when the item has one, and a title that means the same as the item's heading), say
   so and offer `ws item set-card <path> <ref>` instead of a create, which would duplicate the
   card. Only on the user's yes run it (it writes only the item's `card` line); when that pending
   entry had `"needs": "epic"`, run `ws item pull <path> --fields epic` right after (an item with
   a card needs its epic). Then go back to step 1: the adopted card shows its drift like any other.
   An orphan the user does not adopt is only reported; nothing is drafted for it.
5. Where the item's side is right, and for the remaining `pending` entries: `ws item drafts [--only REFS]`
   (`REFS`: commas, card refs or item paths as `check` printed them). It prints `{"folder",
   "count", "need_text", "waiting", "by_hand"}`. For each path in `need_text` write the `# <title>`
   and the sections (the real names, in a draft under `~/.local/share/workspace/cards/drafts/`, outside the repo) and run `ws card check` on each.
6. One preview of the `folder` and one approval (steps 3 and 4 of the main Steps, including what
   step 4 says about an exit 1 with `ws item set-card`).
7. Tell the user, in PT-BR, what is in `waiting` (links whose other card is not created yet: run
   `ws item drafts` again after this apply, a second batch) and in `by_hand` (what only the user
   can do in the tracker).
8. After the apply: `ws item sync [projects...]` (refreshes each item's `[tracker]` table) and
   `ws item table <slug>` (the README table).

A write-back failure after a create, or an uncertain create, leaves the item recorded as pending:
name `ws item set-card <item> <ref>` (the card exists) or `ws item set-card <item> --none` (it does
not), then draft again if needed. `ws item drafts` refuses to draft that item until then.
Items without an epic are not drafted: `by_hand` says so; set `epic` in the item first (the
`task-shaping` skill helps).

## Start (`/card iniciar TS-N`)

Prepares the work on a task: a branch `<kind>/TS-N-<slug>` in each repo of the task, and the move of
the card to in progress (with the start date), and opens the time of the card (`ws time start`).
Git changes only the branches; the card changes only through the preview and the apply below.
Never push, never commit and never create a `-sdbx` branch.

1. Run `ws card start TS-N`. Add `--repo NAME` (repeatable), `--kind K`, `--desc SLUG`,
   `--worktree` (the branch goes to its own folder, the current checkout stays as is) or
   `--dry-run` (checks and plan only) only when the user's words ask for them. It prints one JSON
   object.
2. **Exit 1** lists `problems` (texts in English): show each one in PT-BR. Ask only what the user
   can settle: which repos (a numbered list, with the names under `[board.prefix_repos]` in
   `config.toml` as options) or a short slug in English for the branch (`--desc`). Then run the
   command again with `--repo` and `--desc`. With two or more branches of the task, the command
   refuses and asks for `--kind` and `--desc`. When the task already has one branch and `--kind`
   or `--desc` give another name, the command refuses ("already has the branch X"): ask whether to
   reuse X (rerun without the flags) or keep the new name (the user removes X first). A repo in
   the middle of a rebase, merge, cherry-pick, revert or bisect is refused: the user finishes or
   aborts it, or reruns with `--worktree`. A computed branch or a `--desc` ending in `-sdbx` is
   refused: pick another `--desc`. When the repos came from the user's answer, offer to
   write `repos = ["acme-api"]` in the item's front matter, so the next start needs no question.
   Exit 2 is setup (`[board]` or the tracker settings): say so, as in "Exit codes". Exit 3: show the
   tracker's message. Exit 2 or 3 with JSON on stdout means the preview failed after the branches
   were made (its message is on stderr, `ws card preview: ...`): also show `repos` and `undo`.
3. **Exit 0.** Show, in PT-BR and short: each repo in `repos` with its branch and `action`
   (`create` made from the remote base, `track` taken from the remote branch, `reuse` or `current`
   already there, `elsewhere` checked out in another worktree, `worktree` a new branch in its own
   folder), and the repo's `worktree` key (the folder, set with `--worktree`) whenever it is not
   null: always show the folder. Then the `warnings`. When the task already had one branch and
   the command ran without `--kind` and `--desc`, it is reused; the warning says "already has the
   branch X; using it ...": show it. Then show `preview` exactly as printed, with the `code`.
4. When `card_change` is null, there is no preview and nothing to apply. Do not say "already
   started" alone: it has three causes. The tracker cannot set a start date (a warning says so; the
   card is left as is; the start-date setting is missing in `config.toml`), the card
   is already in progress with a start date, or there is nothing to change. Name the cause from the
   `warnings` and the card's status. A warning "removed start-TS-N.md from an earlier run" means
   an old draft that is no longer needed was deleted: say so in one line. The work still begins,
   so run `ws time start TS-N` as in step 5 and say the time it opened. Stop.
   With `--dry-run`, `preview`, `code`, `draft` and `apply` are null: show the plan and
   `card_change`, and say nothing was changed. There is no apply step.
5. Otherwise run the `apply` command exactly as printed, as its own Bash call (`ws card apply
   <draft> --approve <CODE>`). The approval box is the user's yes (step 4 of "Steps"); never
   run it in the same command line as another command, and never ask for a yes in chat instead.
   Afterwards give the link and say what changed: for `card_change` `move`, that the card moved
   to in progress; for `start`, only that the start date was set. Once the apply succeeded, run
   `ws time start TS-N` as its own Bash call and say, in PT-BR, the time it opened ("Horas do
   TS-N: aberto às 14:05"); the time log is local, so there is no box for it.
6. **Exit 1 after branches were made**: `ws card preview` refused the draft. `problems` says the
   branches stay and then lists the preview's reasons. Show `preview` exactly as printed, the
   `repos` and the `undo` lines. When the reason is a start date after the due date, tell the user
   to fix the due date in the tracker or set the start date by hand. Fix the cause before running
   again; never rerun blindly.
7. `undo` (git lines that revert the branches made) is offered only after an exit other than 0, or
   when the user wants to drop the task; never after a successful start. Run it only on the
   user's yes.

## Audit (`/card auditar`)

Finds the cards that miss what the card policy asks (title, sections, estimate, due date,
category labels, start date and time spent of a done card), drafts what the code can compute and
fills the rest with the user's help. Reads only; the tracker is written by the apply.

1. Run `ws card audit --drafts ~/.local/share/workspace/cards/drafts/audit-<YYYY-MM-DD>/`. Add
   `--who me|DEV_ID` (repeatable; `ws people add EMAIL` prints a colleague's id) and `--sprint active|next|NAME` only
   when the user's words ask for other people or another sprint, or `--keys REF,REF` for named
   cards. It prints one JSON object. Exit 1: the folder exists and is not empty (use a new name)
   or an argument is wrong; exit 2 and 3 as in "Exit codes".
2. Show the user, in PT-BR and short: how many cards were audited and how many have gaps; the
   gaps by rule in plain words (`summary.by_rule`); how many drafts were written (`drafts.count`);
   and the cards in `drafts.not_writable` (the user is not their assignee or reporter), which only
   the user can change by hand in the tracker. A gap with `severity` `suggestion` is a hint, not
   a failure.
3. Fill each `drafts.need_input` entry (`ref`, `rule`, `field`, `detail`), one draft per card:
   propose the value from the card's text, the history of the code of the task and the rule's
   `detail`; ask the user only what only they know, such as the hours really spent or the day a
   task really started. Never invent either. The draft of a card with a computed label already
   exists (`<ref>.md`, `op = "edit"`): add the keys to it, or create it with `op = "edit"` and
   `key`. Keys by `field`: `title`, `estimate`, `due`, `start`, `epic`, `add_labels` (a category
   with no computed value), and the body for `sections` (the body replaces the whole description,
   so start from the card's current text and keep what is there). For `time_spent`, run
   `ws time report --card <ref> --drafts <this folder>`: it adds one `worklog` draft per day
   (`<ref>-worklog-<day>.md`) from the real hours, as in "Done"; and `links` (a bug with no cause) in its
   own `link` draft (`<ref>-link.md`, `caused_by`); propose the cause only when the code makes it
   clear, otherwise leave it and say so.
4. Run `ws card check` on every draft of the folder and fix each until `ok` is true.
5. Steps 3 and 4 of "Steps": one preview of the folder, one approval. Handle an exit 1 of the
   preview as in step 6 of "Steps" (Sync). Afterwards, `ws card audit --keys REF,REF` on the
   changed cards confirms the gaps are gone (read only).

## Done (a move to a done status)

A card that goes to a done status carries its real hours (`finish.require`): the time comes from
evidence, never from a plan. The `worklog` drafts are built by `ws time report`, so the hours go
in the same preview and the same approval as the move. Rules of the report:
`docs/specs/2026-11-24-time-tracking-design.md`.

1. Before the preview, for each card that goes to done (also the done moves of a sync): write
   the `move` draft in its folder, then run
   `ws time report --card TS-N --drafts <folder of the move>`. Ask the user once, before running,
   whether the card had a plan made before the work started, unless the card already carries one of
   the policy's unplanned labels (`ws card policy`; the report applies the label by itself). No
   plan (an intruder, a card opened after the work): add `--unplanned`. The report then also drafts
   an `edit` with `estimate` equal to the real time, without padding. With a plan, the original
   estimate stays the plan plus the policy's padding and is not touched here.
2. The report prints JSON and writes one `worklog` draft per day with time to log (`day`, `time`);
   it never writes to the tracker. Show the per-day table first, in PT-BR and short: date, hours
   per card, where they came from (`sources`: marcado, hook, commits, preenchido) and the total to
   log; say so when a day is `below_floor`.
3. Any `no_evidence_minutes` is a question to the user ("No dia 20/11 sobraram 1h20 sem
   evidência: foram em qual card, ou ficam de fora?"). Put in a draft only what the user answers;
   what they leave out is not logged. Never log time without evidence: marks, hook activity,
   commits or the user's word.
4. Run `ws card check` on the folder, then steps 3 and 4 of "Steps": one preview with the move and
   the worklogs (and the unplanned estimate), one approval.

## Time on a card (horas reais)

The real hours of a card are marked while the work happens and logged when the card is done (see
"Done"). In any chat, with or without this skill started:

- When work on a card begins, run `ws time start TS-N` (its own Bash call); when it stops, or the
  chat switches to another card, run `ws time stop TS-N` (always with the card: without it, the stop refuses when clocks of
  other chats are open). Several cards may be open at once;
  `ws time status` shows what is open. A mark of a past moment takes the day:
  `ws time stop TS-N --at "YYYY-MM-DD HH:MM"` (and `start` the same way); a stop of today that
  closes an interval opened on another day prints the commands to fix it.
- The session hook `hooks/time_activity.py` records activity on the card of the current branch at
  each prompt, as a safety net for a start or a stop that was missed. It does not replace the marks.
- Estimates follow rule 2 of the spec: padding only over a plan made before the work; a card with
  no plan gets an estimate equal to the real time.
- Never invent, round or "even out" hours; the user's word counts as evidence only when they say
  the time.

## The draft

A Markdown file with TOML front matter between `+++` lines. Unknown keys are an error. Dates are
`YYYY-MM-DD`.

| `op` | Front matter | Body |
|---|---|---|
| `create` | `item` (the item's repo-relative path; its `card` is written back after the apply); `type`, `priority`; `epic` (card types; refused for `epic`/`initiative`); `parent` (an epic only: its initiative, and only when the epic create screen has it and the tracker ties it by parent, not by a link); `assignee`, `reporter` (`me` or `dev-` + 10 hex, default `me`); `sprint` (absent = none; never on an epic or an initiative; `"active"`: the board's active sprint; `"next"`: its next sprint; or the exact name of an open sprint; `"backlog"` is for an edit only); `due` (optional, required with a sprint); `labels` (list of strings, none with a space); `estimate` (the original estimate: `10h`, `2h 30m`, `45m`); no `start` | `# <title>` then the sections |
| `edit` | `key`; any of `title`, `type` (one of the five card types, on a card), `priority`, `start`, `due`, `epic` (on a card), `parent` (on an epic; never with `epic`), `assignee`, `reporter`, `sprint` (`"active"`: the board's active sprint; `"next"`: its next sprint; the exact name of an open sprint; `"backlog"`: out of its open sprint, the only value for an epic or an initiative), `add_labels`, `remove_labels` (lists; never a replace of the whole list, and a label cannot be in both; one already there or already absent is skipped), `estimate` (`10h`, `2h 30m`, `45m`) | optional new description |
| `link` | `key`; any of `blocks`, `blocked_by`, `relates`, `causes`, `caused_by` (lists of keys; `caused_by`: the card is caused by the listed ones, `causes` is its opposite; both need a `causes` link type in the config) | none |
| `move` | `key`; exactly one of `to` (target status name) or `status` (one of `todo`, `in_progress`, `review`, `validation`, `ready_deploy`, `blocked`, `done`, `cancelled`) | none |
| `comment` | `key` | the comment, Markdown |
| `worklog` | `key`, `time` (`2h`, `30m`, `1h 30m`), optional `day` | optional comment |

```text
+++
op = "create"
type = "task"
epic = "TS-101"
priority = "High"
+++
# [FRONT] Título curto do card

## Contexto
Por que existe e o que muda, em texto simples.

## Pronto quando
- O que precisa estar valendo para fechar o card.
```

A `bug` for another developer (a dev id; `reporter` stays the user), in the active sprint, so with a
`due`:

```text
+++
op = "create"
type = "bug"
epic = "TS-101"
priority = "High"
assignee = "dev-0123456789"
sprint = "active"
due = 2026-11-20
+++
# [FRONT] Tela fecha sem salvar o filtro

## Contexto
O filtro some ao trocar de aba.

## Como reproduzir
1. Aplicar um filtro e trocar de aba.

## Evidência
Trecho do log do erro, sem dado de cliente.

## Pronto quando
- O filtro continua aplicado ao voltar para a aba.
```

A category added, one taken out and the original estimate set, on an existing card:

```text
+++
op = "edit"
key = "TS-5431"
add_labels = ["planejado"]
remove_labels = ["outro"]
estimate = "10h"
+++
```

A card caused by another one, for example a bug that comes from a change:

```text
+++
op = "link"
key = "TS-5431"
caused_by = ["TS-5400"]
+++
```

A card taken out of its sprint, back to the backlog:

```text
+++
op = "edit"
key = "TS-5431"
sprint = "backlog"
+++
```

An epic: the title starts with its prefix and a space, and only `## Contexto` is required. When the
tracker ties the initiative by the parent field and its epic screens have no `parent` (the check
says so), leave it out: after the epic is created, the user links it to its initiative by hand in
the tracker (say so in the answer).
The tracker may tie an epic to its initiative by a link instead of a parent, as the config says
(details in the tracker reference above): then create the epic first and edit it with `parent`,
alone in its own draft (a batch may hold it next to the other changes).
Epics and initiatives stay out of sprints: leave `sprint` out; only their cards go into a sprint.

```text
+++
op = "create"
type = "epic"
priority = "Medium"
+++
# [FRONT] Nome do épico

## Contexto
O sistema ou objetivo que o épico cobre.
```

A link: `TS-102` blocks `TS-103` and relates to `TS-104`. Both cards must exist, so a card created
in the same batch is linked in a later run, and at least one of the two must be writable. A link
already in the tracker is skipped; its opposite, or the same link twice (or both ways) in one batch, is
refused.

```text
+++
op = "link"
key = "TS-102"
blocks = ["TS-103"]
relates = ["TS-104"]
+++
```

```text
+++
op = "move"
key = "TS-5431"
to = "Em validação"
+++
```

Moving to "Em andamento" (any status that counts as in progress) also sets the start date to today
when the card has none: the preview shows "Data de início: hoje, dd/mm" and two requests, both
under the one approval. Do not ask for a start date or write one in a draft; use `edit` with
`start` only when the user asks for a specific date.

```text
+++
op = "edit"
key = "TS-5431"
due = 2026-11-03
+++
```

```text
+++
op = "comment"
key = "TS-5424"
+++
Texto do comentário.
```

```text
+++
op = "worklog"
key = "TS-5429"
time = "2h"
day = 2026-10-28
+++
```

## The card policy (the user's card style by default)

How a card is filled comes from the card policy, not from this file. Run `ws card policy` (add
`--project SLUG` when the card belongs to a workspace project) before writing a `create` draft or
an `edit` of a title or a description, read the JSON it prints and follow it. It holds the merged
rules: the default policy, which is the user's own style described below, then the company profile
the user's config names, then the project's own layer. A later layer changes what it declares, so a
company or a project may differ from what this section says; the command is the truth. `ws card
check` applies the same policy, so a draft that breaks it fails there.

- `title.format`: `epic_prefix` is the user's style, `[ÁREA] ...` (the epic's prefix as `ws card
  epics` prints it, a space, then a short description; an epic with no prefix takes any title);
  `subgroup` is `[group] - text`, where the group is free text of 1 to 60 characters and has no
  brackets. An epic's or an initiative's own title always starts with `[PREFIX] `. One line, up to
  255 characters.
- `sections.<type>.required`: the level-2 headings of the type, exactly as written, not empty; the
  `optional` ones only when there is something to say. The default is `## Contexto` and
  `## Pronto quando` for `task`, `improvement` and `feature`; a `bug` and a `hotfix` also need
  `## Como reproduzir` and `## Evidência`, a `hotfix` also `## Por que não espera a release`, and
  an `epic` or `initiative` only `## Contexto` (`references/card-rules.md`). Optional by default:
  `## Desenho combinado` and `## A fazer antes de implementar`.
- `create.require`: the fields a create must carry besides the draft's own: `epic`, `due`,
  `estimate`, `assignee`, `reporter` and `categories`. With `categories`, a create has exactly one
  value of each category group the policy marks `required`, written in `labels` (a group is
  skipped when the card carries a value its `skip_when` lists). Ask the user for what only they
  know, such as the estimate or the group of a subgroup title.
- `categories.<group>.derive`: a value computed from the estimate (for example a size tag above or
  below a number of hours). Propose the computed value; the check refuses one that contradicts the
  estimate, except the values the policy keeps.
- `estimate.padding_percent`: above zero, the preview warns that the original estimate should
  already include that margin. An estimate the model proposes already includes it (the hours
  of effort plus the margin, rounded up to 30 minutes); an estimate the user gives is used as
  given, and the preview's warning is shown to them.
- `finish.require`: what a move to done needs, a start date and time spent. The same batch may
  supply them (an edit with `start`, a `worklog` draft).
- Plain PT-BR describing the task and only the task: no mention of the user, the AI, the
  conversation or agreements between them. Bad: "Validar a estrutura do documento com <o usuário>."
  Good: "Validar a estrutura do documento." Valid for create, edit (title and description) and
  comment. Citing the user or Claude stays when it is part of the task itself, and other people stay
  when the task depends on them.
- Only headings, paragraphs, lists, fenced code,
  `**bold**`, `` `code` `` and links; no tables, quotes, images or HTML (the converter refuses).

## Exit codes

- **0:** ok, go on.
- **1:** a rule failed; the JSON lists `problems`. Fix the draft, or ask the user when only they
  can decide (which epic, which date).
- **2:** setup needed (a tracker key missing in `config.toml`, or no API key). Say so: the user
  stores the key in their own terminal, outside Claude, or fills `config.toml` (README, "Local
  config"), or the Claude settings lack the `ask` rule or the hook (`ws setup`); the exact command
  and the site shape are in the tracker reference above. Stop.
- **3:** the tracker refused or is unreachable. Show the message as is. Never retry a write: an
  uncertain result ("resultado incerto") means the user checks the tracker; for a `create`, offer
  a search for the title in the tracker's own syntax.

Only cards where the user is the assignee or the reporter, in the configured project, are written
(a link needs one of its two cards to be writable); a refusal for another person's card or another
project is final: tell the user to do it by hand. A type change only goes between the five card
types; changing a card's level (to or from epic or initiative) is done by hand in the tracker. When
a field is not on the type's create screen or the card's edit screen, the check names it: drop it
from the draft, or the user sets it by hand in the tracker.
