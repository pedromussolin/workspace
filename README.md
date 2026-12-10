# workspace

Personal, private repo. It is the single home for planning projects (`projects/`) and personal
automations. It is AI first: Claude does the judgment work through skills, and the `ws` CLI does
every step that can be deterministic. Reads go through `ws` first, with the provider's MCP server
as the fallback; writes go only through `ws`, behind the approval box. Rules for people and agents
start at [AGENTS.md](AGENTS.md) and live in [docs/conventions/](docs/conventions/); people also
read [CONTRIBUTING.md](CONTRIBUTING.md). The design is in
[docs/specs/](docs/specs/2026-10-22-workspace-foundation-design.md).

## Setup

Requires Python 3.12 and [uv](https://docs.astral.sh/uv/).

```bash
git clone <this repo> ~/repos/workspace
cd ~/repos/workspace
uv tool install --editable .
ws setup
```

`ws setup` is idempotent and fixes by itself what it can, with no admin password:

- sets `core.hooksPath=.githooks` in the clone and makes the four hooks (`pre-commit`,
  `pre-merge-commit`, `commit-msg`, `pre-push`) executable; git skips a hook that is not;
- symlinks `skills/*` into `~/.claude/skills/` (the folder is created only when there is a skill);
- links `instructions/` as `~/.claude/CLAUDE.md` and `~/repos/CLAUDE.md` (from the main clone only);
- creates `~/.config/workspace/` and `private/` and fixes the modes below with `chmod`;
- downloads the common-word dictionaries of the new-word check, described below.

It prints a `fixed:` line per change and a `needs you:` line per problem left, and exits 0 when
nothing is left. What stays for you: a missing `names.toml`, a skill link that points elsewhere,
an instruction file that exists and is not a link to this repo, something that overrides the
hooks path, and the Claude Code gates. `ws setup` never edits `~/.claude/settings.json`: it prints
one JSON block with every gate that is missing, and Claude applies it after you approve.

The instruction links and the import in `instructions/user.md` assume the clone lives at
`~/repos/workspace`.

`ws setup --check` is read-only and uses no network: it changes nothing and lists what setup would
fix (`would fix:`) and what needs you; it exits 1 unless everything is already in place.

The dictionaries are the Debian word lists `wamerican` and `wbrazilian`. They are read from
`~/.local/share/workspace/dict/` and then from `/usr/share/dict/`. When neither place has both
files, setup runs `apt-get download wamerican wbrazilian` in a temporary folder of
`~/.cache/workspace/` (apt checks the packages against its signed index, and no root is needed),
unpacks them with `dpkg -x` and copies the two files to the data dir. Without `apt-get`, or if the
download fails, setup says so and the manual command is `sudo apt-get install wamerican
wbrazilian`; the other steps still run.

Everything sensitive lives outside the repo, in `~/.config/workspace/`:

| File | Content |
|---|---|
| `names.toml` | real name to analog table and company domains; the single source for `ws mask` and the secrets hook |
| `private/<slug>.md` | real values of one project (hosts, URLs, real names behind the analogs) |
| `config.toml`, `credentials` | Jira site, and the Jira and GitHub tokens (`credentials`, mode 600) |

The folder is mode 700 and `names.toml` and `credentials` are mode 600; `ws setup` fixes any other
mode and says what it fixed.

Local data that never enters git lives in `~/.local/share/workspace/`: the dictionaries, and
`projects/<slug>/` for each project's worktrees, logs, locks, deploy files and evidence with real
data (`ws project new` creates it, mode 700). `~/.cache/workspace/` holds only what can be rebuilt.

## Local config

`~/.config/workspace/config.toml` holds the Jira and standup settings, with no secret in it. Create
it by hand; the values below are placeholders:

```toml
[tracker]
kind = "jira"

[tracker.jira]
site = "https://<site>.atlassian.net"
email = "<you>@<company>"
project = "<PROJECT>"
board_id = <board id>
start_date_field = "customfield_<n>"
sprint_field = "customfield_<n>"
premium = false
initiative_link = "relates"

[tracker.jira.types]
task = "<issue type id>"
bug = "<issue type id>"
hotfix = "<issue type id>"
improvement = "<issue type id>"
feature = "<issue type id>"
epic = "<issue type id>"
initiative = "<issue type id>"

[tracker.jira.links]
blocks = "<link type name>"
relates = "<link type name>"
causes = "<link type name>"   # outward "causes", inward "is caused by"; only for a causes/caused_by link

[tracker.jira.status_overrides]
"Tarefas pendentes" = "todo"
"Em análise" = "todo"
"Em andamento" = "in_progress"
"Code Review" = "review"
"In Validation" = "validation"
"Verify" = "validation"
"Ready Deploy" = "ready_deploy"
"Block" = "blocked"
"Concluído" = "done"
"Cancelada" = "cancelled"

[tracker]
kind = "jira"

[identity]
email = "<you>@<company>"

[people."dev-<10 hex digits>"]
jira = "<account id>"
label = "<short name>"

[standup]
repo_roots = ["~/repos"]
stale_workdays = 3

[time]
day_floor = "8h48"
idle_minutes = 30
```

- `[tracker] kind` names the tracker adapter (`jira` is the only one) and is required. The old
  `[jira]` table still loads, with a deprecation line on stderr; move it under
  `[tracker.jira]`. Both tables at once are refused.
- `[tracker.jira.types]` maps each neutral card type to the id of the issue type in the project, and
  `[tracker.jira.links]` maps `blocks`, `relates` and `causes` to the link type name (`causes` is needed only by a draft with `causes` or `caused_by`). `[tracker.jira] issue_type` was
  replaced by `[tracker.jira.types]` and is refused: delete the `issue_type` line from `[tracker.jira]`, then
  run `ws tracker discover` and paste its output into `config.toml`.
- `[card] policy = "<name>"` picks the company's card policy: the file
  `~/.config/workspace/card-policies/<name>.toml` (a name with no file is a setup error, exit 2). It
  sits over the default policy in the repo (`src/ws/data/card-policy/default.toml`, the title format,
  the sections of each type and the other rules `ws card check` has always applied), and a project
  may add its own `projects/<slug>/card-policy.toml` over both. Each layer declares only what it
  changes; the more specific one wins. `ws card policy [--project SLUG]` prints the merged policy.
  Contract and design: `docs/specs/2026-11-24-card-policy-design.md`.
- `[tracker.jira] premium` (`true` or `false`, default `false`): with the premium plan an epic's `parent` sets its initiative as the parent field; without it, `parent` on an epic edit adds a link.
- `[tracker.jira] initiative_link` (default `"relates"`) names the key of `[tracker.jira.links]` used for that link; a name missing from that table is a config error.
- `[identity] email` is yours (absent means `[tracker.jira] email`). `[people."<dev id>"]` maps a dev id
  (`dev-` and the first 10 hex digits of the SHA-256 of the trimmed, lowercased e-mail) to the
  person's id in each tracker; `label` is only a reminder.

- `[tracker.jira.status_overrides]` maps a Jira status name to the neutral one (`todo`, `in_progress`,
  `review`, `validation`, `ready_deploy`, `blocked`, `done`, `cancelled`) when the status category alone is not enough.
- `[standup]` is optional; the two values above are its defaults. There is no e-mail to set for
  git: each repo's own `user.email` picks the commits.
- `[time]` is optional; the two values above are its defaults. `day_floor` is the least a working
  day closes at (`8h48`, `8h`, `528m`; up to 24h): `ws time report` fills a closed working day up to
  it among the planned cards, and a weekend or holiday has no floor. `idle_minutes` is the silence
  that ends a run of session activity on a card; a run counts up to that long past its last prompt. A card carrying a label listed in `estimate.unplanned_labels`
  of the card policy (default none) is an intruder: its time counts apart and never fills the
  floor. The time log is `~/.local/share/workspace/timelog/`.
- The keys after `email` (and `[tracker.jira.types]`, `[tracker.jira.links]`) are read by `ws card`; a missing one
  exits 2 naming it.
  `ws card` only touches cards of `project`.
- The API key must be an unscoped token: a scoped token only works through the
  `api.atlassian.com/ex/jira/<cloudId>` gateway, and `ws` calls the site URL.
- `ws setup` asks for `permissions.ask` rules on `Bash(ws card apply:*)`, on the Atlassian, GitHub
  and GitKraken write tools, and for the approval gate (see "Claude Code hooks" below), so every
  write needs your yes in Claude Code. `ws card apply --approve` refuses (exit 2) without the rule
  and the gate registered for `Bash`, and (exit 1) when it runs in the same shell session as the
  preview (a single command line cannot preview and apply; by hand, run the apply in another
  terminal tab).
- `site` must be `https://<name>.atlassian.net`: the API key is never sent anywhere else, and a
  `credentials` file that is a symlink or not yours is refused.
- The Jira API key is created on the Atlassian site and saved with `ws config token jira`, run in
  your own terminal, outside Claude (the command refuses to run without a terminal). It is stored
  in `~/.config/workspace/credentials` (mode 600) and never pasted in a chat.

### `[board]`

`ws board` moves cards by what the code proves. Without a `[board]` table in `config.toml` it exits
2 and says what to add, and the `daily` goes on with the activity alone. An environment is a
question (which commits are in it?) answered by one proof; a profile is an ordered list of
environments, and each repo, or glob of repos, uses one profile. The names below are placeholders:

```toml
[board]
remote = "origin"            # default
lookback_days = 120          # default
fetch = true                 # default
default_profile = "gitops"   # the profile of every repo without its own

# A profile: environments in order, statuses rising. Each environment has one proof.
[[board.profiles.gitops.environments]]
name = "sandbox"
status = "validation"
proof = "branch"
branches = ["sandbox", "staging"]   # the first that exists on the remote

[[board.profiles.gitops.environments]]
name = "master"
status = "ready_deploy"
proof = "branch"
branches = ["master", "main"]

[[board.profiles.gitops.environments]]
name = "production"
status = "done"
proof = "file"                      # GitOps: image tags written in a deploy repo
deploy_repo = "{repo}-argocd"
deploy_branch = "master"
image_tag = 'prod-([0-9a-f]{7,40})'

# Release by tag in the code repo itself.
[[board.profiles.release-tag.environments]]
name = "main"
status = "ready_deploy"
proof = "branch"
branches = ["main"]

[[board.profiles.release-tag.environments]]
name = "production"
status = "done"
proof = "tag"
tag = "v*"                          # the most recent tag matching the glob

# Anything else (a deploy API, Kubernetes, an observability tool): a read-only command that
# prints the deployed shas, one per line.
[[board.profiles.api.environments]]
name = "production"
status = "done"
proof = "command"
command = ["~/bin/deployed-sha", "{repo}", "{env}"]
timeout = 20                        # seconds, default 20

[board.repos."some-repo"]
profile = "release-tag"

[board.repos."data-*"]
inactive = ["sandbox"]              # declared, switched off: proves nothing in these repos

[board.repos."*-argocd"]
ignore = true                       # deploy repos are proof sources, not code

[board.repos."*-workspace"]
ignore = true

# Status names in the tracker for the statuses a move can reach (global: one board).
[board.statuses]
in_progress = "Em andamento"
validation = "In Validation"
ready_deploy = "Ready Deploy"
done = "Concluído"
```

Repos of a task, for `ws card start` (`<name>` is the folder under `[standup] repo_roots`):

```toml
[board.repos."<name>"]
# base: the branch a task branch is cut from (default "master"). It must exist on the remote,
# or the run fails with a problem naming it.
base = "master"

[board.prefix_repos]                # title prefix -> repos, when the item has no `repos`
BACK = ["acme-api"]
FRONT = ["acme-front"]
```

Categories for `ws review pack`, per repo, checked before the defaults (first match wins; `*` stays in a
folder, `**` crosses folders). Valid names: `test`, `migration`, `contract`, `model`, `config`, `front`,
`other`:

```toml
[board.repos."acme-front"]
review_categories = { front = ["src/app/models/**"], contract = ["src/app/api/**"] }
```

An exact `[board.repos."<name>"]` table wins over every glob table and is not merged with them:
adding `base` there hides a matching glob's `ignore`, `profile` and `inactive` from `ws board`, so
repeat what still applies. `ignore = true` must stand alone, so an ignored repo cannot carry `base`.

- Each commit takes the highest environment that contains it; the card takes the lowest of its
  commits. The statuses of a profile must rise along its list.
- Proofs: `branch` (the tip of the first branch that exists on the remote), `tag` (the most recent
  tag matching the glob), `file` (the commit shas that `image_tag` captures in the deploy repo's
  branch) and `command` (a program that prints the deployed shas, one per line).
- A proof that errors holds the environment (fails closed): it stays in the repo's cap and no
  commit of that repo counts as being there, so the card stays below it.
  - `command`: a failure to run, a non-zero exit, a timeout, a line that is not a sha or a sha
    that does not resolve holds, with the warning `proof <repo>/<env>: ...`.
  - `file`: a `git grep` error holds, and so does a captured sha that does not resolve in the
    repo while others do (warning `deploy <repo>: tag <tag> not found in this repo`), both with
    the prefix `deploy <repo>: ...`.
  - `file`, not an error: a deploy repo that is not found (`deploy <repo>: <deploy repo> not
    found`) or no captured sha resolving in the repo (`deploy <repo>: no image tag of this repo
    in <deploy repo>`) means the environment is ignored for that repo: it is out of the cap and
    holds nothing.
- A `tag` proof fetches with `--tags`. A tag moved on the remote makes that repo's fetch fail, and
  its data is then stale (warning `fetch <repo>: ...`).
- A deploy repo shared by several apps needs an `image_tag` specific to the app, so only that
  app's tags are captured.
- A `command` proof must only read (it asks, it never changes anything): it runs without a shell,
  with `~`, `{repo}` and `{env}` expanded, and is stopped after `timeout` seconds. What it does is
  your responsibility.
- A repo uses the table whose key is its exact name, else the first glob that matches, else
  `default_profile`. `ignore = true` leaves a repo out; `inactive` switches environments off.
- `[board.statuses]` needs a name for every status any profile uses, plus `in_progress`, and each
  name must map back to its own status through `[tracker.jira.status_overrides]`.
- A bad value exits 2 with the key path.

### `[handoff]` and `[context_watch]`

```toml
[handoff]
extra_globs = ["~/repos/<legacy folder>/HANDOFF-*.md"]
max_age_days = 7
max_listed = 3

[context_watch]
warn_at = 300000
step = 100000
```

- Both tables are optional; a missing or invalid table means the defaults shown.
- `[handoff] extra_globs` lists more places for handoff files (`~` expanded); the hook,
  `ws handoff collect` and `ws handoff check` accept files there. `max_age_days` and `max_listed`
  limit what the `SessionStart` hook points at. `ws handoff` also reads `[standup] repo_roots`.
- `[context_watch] warn_at` and `step` are the context sizes, in tokens, of the first notice and
  of each next one.

### `[env_check]`

`ws env check` reads only names: no value of the Parameter Store is ever printed or kept.

```toml
[env_check]
source = "aws"                     # or "script" (then `script = "<path>"`)
role_vars = ["POD_ROLE", "AWS_*"]  # set by the pod's role: fine in argocd, never missing
strict = false                     # true: a missing name with a default also fails

[env_check.repos.my-api]
path = "~/repos/my-api"
argocd = "~/repos/my-argocd"
prefix = { sandbox = "/realm/sbx/my-api", prod = "/realm/prd/my-api" }
values = { sandbox = ["apps/my-api/sbx.yaml"], prod = ["apps/my-api/prd.yaml"] }
profile = { sandbox = "my-sbx-profile", prod = "my-prd-profile" }   # source = "aws" only
always_required = ["APP_ENVIRONMENT"]
exclude_globs = ["**/tests/**", "scripts/**"]   # not scanned; replaces the default
ignore = ["DD_*"]                  # set by the platform: never reported
strict = true                      # overrides the global value for this repo
```

- `exclude_globs` defaults to `["**/tests/**"]`; setting it replaces that default.
- `--strict` on the command line wins over both `strict` keys; the `Resultado` line and the JSON
  `counts` always give the number of missing names with a default.
- A store that returns 0 names (a wrong prefix, or a script whose output changed) is a warning on
  stderr and in `warnings`.

### `[deploy_check]`

`ws deploy-check` and the skill `deploy-check` need this table; without it every subcommand exits 2.

```toml
[deploy_check]
order = ["shared", "bff", "front"]   # deploy order; each key needs a services entry
window_minutes = 30                  # optional, the defaults shown
settle_minutes = 5
baseline_hours = 24
min_requests = 50
min_extra_errors = 10

[deploy_check.env_tags]              # --env NAME -> the observability env tag
sandbox = "sandbox"
production = "production"

[deploy_check.services.bff]
service = "my-api"                   # the service name in the observability tool
kind = "apm"                         # apm | rum | logs
span_filter = "operation_name:web.request"   # optional: only the entry spans
version_facet = "version"            # optional, the default shown
expected_version = "image_tag"       # optional: dd_version (default) | image_tag
argocd = "~/repos/my-api-argocd"
values = { sandbox = "apps/my-api/sandbox/values.yaml", production = "apps/my-api/production/values.yaml" }
```

- Take `service`, the env tags and the entry operation from the observability tool, not from
  memory; without `span_filter` the traffic counts every span of the service.
- The deploy moment is the last commit that touched the env's `values` file in the local argocd
  repo (`ws` never pulls it; a repo behind its upstream is a warning). The expected version is the
  `DD_VERSION` of that file, or with `expected_version = "image_tag"` the `tag:` of its `image:`
  block (top-level or nested under a subchart key), for a chart that sets the version from the
  image tag. Check in the observability tool which one the service reports; a service that reports
  no version leaves the default, and its version check is `sem_dados`.
- An env that only some services have (a values file missing for the others) needs `--only KEY`.

## Release

`ws release` builds, publishes, moves and reports the release of the company repos: the release
branch `release/YYYYMMDD` of each repo (merging its task branches in order), the PRs to `master` and
to each environment branch (`sandbox`, `staging`, ...; the environments are configurable), a new date for a release already published, and the PR links for the GMUD. The skill
`/release` drives it; the commands do the checks and the git and `gh` work. Every command prints
JSON on stdout and messages on stderr; exit 0 ok, 1 a rule failed, 2 a precondition is missing,
3 a merge conflict that needs you. `--project SLUG` is needed when the current folder is not under
the project. Dates go in as `YYYYMMDD` or `YYYY-MM-DD`.

| Command | What it does |
|---|---|
| `ws release branches --task TS-N… [--from-items SLUG…] [--repo NAME…]` | Read-only. Per repo, the task branches of those keys with `ahead`, `merged`, the `-sdbx` copy, `contains` (the other branches each one already holds) and `migrations` (Alembic revisions it adds), and `suggested_order`, the order that keeps stacked branches and chained migrations valid; `--from-items` adds the tasks of a planning project and uses their `blocks`/`blocked_by` as hints |
| `ws release new DATE [--repo NAME…] [--env NAME…]` | Local only: reads `release-DATE/release.toml`, builds `release/DATE` per multi-branch repo (one merge commit per task branch, in the `[include]` order, then `origin/master`), checks the single-branch ones, and for each selected environment always makes the copy `<code branch><suffix>` (`-sdbx`, `-stg`) that merges `origin/<environment branch>`; `--env` picks environments by name (`production` means no copy), without it the `default = true` ones; prints per repo the shape, tip, `environments` (`copy`, `exists`, `differs`, `heads`), `problems` and `ready`; exit 3 leaves the merge in progress in its worktree; never pushes |
| `ws release preview publish DATE [--repo NAME…] [--env NAME…]` | Checks every rule and the PR drafts, prints `code`, `summary` (PT-BR), `calls`, `next` and `warnings`, and stores a pending record; writes nothing to a repo or GitHub |
| `ws release publish DATE [--repo NAME…] [--env NAME…] --approve CODE` | The write: pushes the branches (never forced) and opens the PRs, in deploy order; without `--env` it is production plus the default environments, `--env sandbox` alone publishes only the copy and its PR, without the code branch or a code PR, and the same `--env` must be given to the preview and the write; prints `done`, `failed`, `not_sent`, `uncertain`, `prs` and the `gmud` links; Claude Code asks you first (the `ask` rule and the gate) |
| `ws release preview move OLD NEW --reason TEXT [--delete-old-branches]` | Plans moving a release to another date: copies the branches, opens new PRs and closes the old ones (multi-branch), changes the `Release:` line (single-branch), renames the local branches, worktrees and folder; prints `code`, `summary`, `calls`, `next`, `warnings`, `residual_dates` (old-date text left in the new bodies) and `left_in_old` (what stays in the old folder) |
| `ws release move OLD NEW --reason TEXT [--delete-old-branches] --approve CODE` | The write of the move; with the flag it also deletes `release/OLD` and its environment copies on `origin`, only when every PR from it is closed or merged and none has it as base; prints `left_in_old` on success, `not_moved_yet` (what is still in the old folder) after a failed run |
| `ws release status [DATE] [--links]` | Read-only. Without a date, the releases found (folders, and `release/*` branches with open PRs); with one, per repo the shape, worktree, branches, `ahead`/`behind`, the environments (the defaults and those whose copy exists) and the PRs with their checks (`kind` is `code` or the environment name); `--links` adds `links`, one line per repo for the GMUD (`apl-shared-service, PR #76: <url>`), code PRs first, then each environment in config order; exit 1 when a rule fails |

The working files are under `~/.local/share/workspace/projects/<slug>/release-YYYYMMDD/`:
`release.toml` (`repos` in deploy order, and `[include]` with the task branches of each repo in merge
order), `pr/<repo>.md`, `pr/<repo>-<env>.md` and `pr/<repo>-<env>-N.md` (the PR drafts: TOML
front matter between `+++` lines, then the body) and the worktrees. The drafts are checked by
`preview publish`; the skill `release` explains their shape.

### The preview and the approval

The preview and the write are separate commands, run as separate Bash calls: `--approve` refuses
(exit 1) in the same shell session as the preview, so one command line cannot do both. The code is
the first 12 hex characters of the SHA-256 of the plan; the pending record
(`~/.local/share/workspace/release/pending/<code>.json`, mode 600) lasts 30 minutes. The write
recomputes the plan against the live state and refuses if it changed, deletes the record before
sending (a second `--approve` finds nothing), stops at the first failure and reports what was done.
A timeout or a 5xx after sending is reported as `resultado incerto: confira no GitHub`, with no
retry: check GitHub, then run the preview again. The commands never merge a PR and never push to
`master` or `sandbox`; nothing here is written through the GitHub MCP.

`ws setup` checks, and prints what to add (it never edits `~/.claude/settings.json`), two
`permissions.ask` rules, `Bash(ws release publish:*)` and `Bash(ws release move:*)`, and the gate
hook (`hooks/approval_gate.py`) registered for `Bash`; until they are there, `ws release publish`
and `move` refuse with exit 2. A rule matches the command text only, so the hook is the barrier: it
asks for any command that names `release publish` or `release move`, however it is spelled, and
shows the box with the preview's summary. `branches`, `new`, `status` and the previews stay silent.

### Local config

Add to `~/.config/workspace/config.toml` (the `[tracker.jira] site` above is also needed: the PR texts link
to `<site>/browse/TS-N`). Values are placeholders; a missing or unknown key exits 2 naming it:

```toml
[release]
base_branch = "master"            # production: the code branch, no suffix

# the other environments, in the order they are listed; each has its own copy of the code branch
[release.environments.sandbox]
branch = "sandbox"
suffix = "-sdbx"                  # the copy is <code branch>-sdbx
default = true                    # built and published when no --env is given

[release.environments.staging]
branch = "staging"
suffix = "-stg"

# the order here is the deploy order: PRs are created, and cross-referenced, in it
[release.repos.shared]
slug = "<org>/<repo>"
path = "~/repos/<repo>"

[release.repos.bff]
slug = "<org>/<repo>"
path = "~/repos/<repo>"
alembic = "<folder of the Alembic versions, relative to the repo>"
```

- `slug` is the GitHub `owner/name`; `path` is the local clone.
- `alembic` is optional: the folder of the migrations. A repo that sets it gets the migration rules:
  every migration an include adds names a `down_revision` that `origin/master` or an earlier include
  has, and the code branch and each environment copy have one Alembic head.
- `base_branch` defaults to `master`. `[release.environments]` is optional: without it there is one
  environment, `sandbox` (branch from `sandbox_branch`, default `sandbox`; suffix `-sdbx`,
  `default = true`), so older configs keep working. Setting `sandbox_branch` together with
  `environments` is an error. A name matches `[a-z][a-z0-9-]*` and is not `production` or `code`;
  the suffix is a dash and letters or digits; suffixes and branches are unique and none is the base
  branch.

## Observing a switched-off job

`ws observe` keeps a daily observation of a job that was switched off: a plan of checks (a database
count, an observability tool count, a yes/no question for the user) that run once per business day
for N days, each value recorded with its real start and end time. It never writes to the database,
the observability tool or the task tracker. The plan and the results live in
`~/.local/share/workspace/projects/<slug>/observations/`, never in the repo. The skill `observe`
drives it, and `ws observe report TASK` prints the evidence for the GMUD.

`ws setup` also checks the `permissions.ask` rule `Bash(ws observe run:*)`: every run that queries
the production replica asks you first, and the approval box shows the task and the database checks,
never the SQL. When database checks are selected and the command does not run on a real terminal,
`ws observe run` refuses with exit 2 until the rule and the gate are there; on a real terminal the
check is skipped. The box reads only the command line: a script file the command runs
(`bash obs.sh`), or a Python file that calls `ws` internals, is not seen by the box.

### Local config

Add to `~/.config/workspace/config.toml`. Values are placeholders; a missing or unknown key exits 2
naming it:

```toml
[observability]
provider = "<adapter name>"

[database.replica]
engine = "<adapter name>"
host = "<host>"
port = <port>
name = "<database>"
user = "<read-only user>"

[workdays]
holidays = ["YYYY-MM-DD"]
```

- `[observability] provider` picks the adapter for the observability tool; `observability.tool` in
  the output of `run` names the tool the skill sends `ws observe request` to.
- `[database.<name>]` describes a read-only replica. The adapter may take more keys (a timeout, a
  password file, how to run the client).
- `[workdays] holidays` lists extra days off, besides the national and bank holidays `ws` knows;
  business days skip weekends and all of them. Each item is a date; a date-time exits 2.

## What protects the repo

Protection starts after `ws setup`: a fresh clone has no git hooks. From then on, the hooks call
`ws check-secrets` (secret patterns, real names, company domains) and fail closed, so without
`names.toml` they block everything:

| Hook | Checks |
|---|---|
| `pre-commit`, `pre-merge-commit` | the staged added lines (for a merge, every incoming line); also warns about new words |
| `commit-msg` | the commit message; also warns about new words |
| `pre-push` | every pushed commit: lines, message, author and committer e-mails; also blocks on new words |

### Claude Code hooks

The approval gate (`hooks/approval_gate.py`, rules in `hooks/gate/`) is a `PreToolUse` hook for
`Bash` and `mcp__*` tools: it asks you before a write that leaves the machine (a push, a GitHub,
GitKraken or Atlassian write, a card apply) and shows what will be sent. Two more hooks block
commits with a co-author trailer and hook bypasses. Three session hooks only inform or record:
`hooks/context_watch.py` (`UserPromptSubmit`) tells Claude to propose a handoff when the context
passes 300k tokens and every 100k after, and `hooks/handoff_pointer.py` (`SessionStart`,
`startup|clear|compact`) points at the handoffs of the last 7 days; `hooks/time_activity.py`
(`UserPromptSubmit`) appends one `activity` event (time, repo, branch, card ref taken from the
branch) to the private time log for `ws time report`, and prints nothing; all always exit 0, with a
10 s timeout. `ws setup` copies them all to
`~/.claude/hooks/workspace/` (read-only files and a `manifest.json` of SHA-256 sums), reports a
missing, stale, edited or extra file (`--check` only reports) and prints the settings JSON that
registers `python3 -I -B "<copy>/<script>"` with a 30 s timeout. It updates the copy only when you
run it yourself in a terminal: it shows the diff of each changed file and asks `[s/N]`; run by an
agent it writes nothing there. The registration: the gate with the matcher `Bash|mcp__.*`, the
two blockers with `Bash`, and the session hooks under their own events. Registrations that still point at the repo's `hooks/` or at `ask_card_apply.py` are
reported with what replaces them. The folder can be moved with `WS_CLAUDE_HOOKS_DIR`.

The gate also denies two waits that may never end (no box, the reason goes to the model), in any
part of the command, `bash -c` scripts and subshells included:

- a `while`/`until` loop that runs `sleep`, unless `timeout` with a non-zero duration runs it (`timeout 600 bash -c '...'`) and the loop is not sent off with `&`, `nohup` or `setsid` inside it;
- `pgrep -f`/`pkill -f` (`--full`, `-af`), whose pattern also matches the Bash tool's own shell, unless it holds a bracket class that does not match the command (`'[p]ytest'`) or `pgrep -A` leaves out its ancestors.

Another clone whose settings still register the old card hook keeps working:
`hooks/ask_card_apply.py` now runs the gate. After a pull, run `ws setup` there and apply what
it prints. The hooks need the system `python3` at 3.11 or newer (`ws setup` checks it); the
`[gate]` keys, the GitHub token and the `env` block below are per person and optional.
An MCP server that `hooks/gate/catalog.json` does not list asks before every call, reads
included, until its tools are classified there (a commit, so every clone gets them). The catalog
has a `pass` list (reads, local-only changes) and an `ask` list (writes) per server; a tool in
neither is unclassified, and the gate records its name (never its parameters) in
`~/.local/share/workspace/gate/unclassified.json`. `ws setup` warns about configured servers the
catalog lacks, and `ws gate catalog` lists them with the recorded tools.

The optional `[gate]` table of `config.toml` tunes the gate (`ws setup` reports a wrong type and
never writes it):

| Key | Meaning |
|---|---|
| `push_without_asking` | list of repo paths (`~` allowed) where a plain push goes without asking (alone, or in a line of `cd`, `git add`, `git commit`, `git pull` and reads), when `push_remotes` also matches and, for a bare push, `main` is checked out |
| `push_remotes` | list of push URLs of `origin` allowed for that no-box push (`git remote get-url --push --all origin`); missing or different, the push asks |
| `personal_github_owners` | list of GitHub owners that get the confidentiality check before a write |
| `environment_branches` | list of environment branches (`master`, `main`, `sandbox`, `staging`): a `git push`, a GitHub file or ref write and a PR merge into one of them are blocked; missing, the policy is off |
| `direct_push_repos` | `fnmatch` patterns on the repo name (`*-argocd`) where a write to an environment branch asks, with a warning, instead of being blocked; PR merges into one stay blocked |

#### Secrets outside the session environment

Every command Claude runs inherits the session environment, so a token exported in `~/.bashrc`
(a GitHub token, an API key) is readable by it. The GitHub token lives in
`~/.config/workspace/credentials` (`ws config token github`, in a terminal) and reaches the GitHub
MCP server through Claude Code's `headersHelper`, which runs `ws mcp-headers github` when the
server connects. The server is a user-scope one named `github` in `~/.claude.json`; its tools are
`mcp__github__*`, and the write ones are in the `ask` rules. Other secret variables are blanked in
Claude sessions only, with the `env` block of `~/.claude/settings.json` (`{"env": {"NAME": ""}}`),
so terminals and VS Code keep them. `ws setup` never writes those two files: it lists as
`needs you` the variables whose name looks like a secret (names only, never values), the settings
snippet that blanks them, and the exact `claude mcp add-json github '<json>' --scope user` command
when the server is missing or different. `WS_CLAUDE_JSON` and `WS_BIN` move `~/.claude.json` and the
`ws` path used in that command.

The gate `hooks/block_hook_bypass.py` blocks `--no-verify`, `git commit -n` and any
`core.hooksPath` override, in every repo; `ws setup` checks that it is registered. Exceptions go in
`.secrets-allow`, which is read from the index (an entry counts once staged) and excuses only the
span it matches, not the rest of the line.

The check cannot see names missing from `names.toml` or the content of binary files (a staged binary
is reported, not read).

A new-word gate covers the first gap: a capitalized word of three letters or more, in an added line
(outside the code of `ws`: `src/`, `tests/`, `hooks/`, `.githooks/`) or a commit message, that the
remote state, `.known-words` and the analogs of `names.toml` do not know may be a real name that has
no entry yet. The common-word dictionaries clear such a word only at the start of a sentence (after
a period, colon, `!`, `?`, a table pipe, or at the start of a line, list item or heading); in the
middle of one it is still reported, because a name may be an ordinary word. The commit hooks only
warn; `pre-push` blocks until each word is answered with `ws names add` (real name) or `ws names
known` (harmless term). The pending list is computed from the unpushed commits, nothing is stored.
Design: [docs/specs/](docs/specs/2026-10-26-new-name-check-design.md).

## The `ws` command

| Command | What it does |
|---|---|
| `ws setup [--check]` | Fixes by itself the hooks path and modes, the skill links, the instruction file links, `~/.config/workspace/` (folders and modes) and the common-word dictionaries; prints `fixed:` and `needs you:` lines, the Claude Code gates as one JSON block; `--check` only reports |
| `ws check-secrets [--staged \| --all \| PATH…]` | Scans for secret patterns, real names and company domains; the git hooks run it |
| `ws mask [--in-place \| --check] [FILE \| -]` | Replaces real names with analogs; `--check` exits 1 if a real name remains |
| `ws names check (--staged \| --message FILE \| --range REVS) [--against REV] [--tip REV] [--warn]` | Lists the new words (capitalized words unknown to the remote state, `.known-words` and the analogs); exit 1 when there are any, always 0 with `--warn`; the hooks run it |
| `ws names pending [--range REVS] [--json]` | The new words of the unpushed commits, with where each appears |
| `ws names known WORD…` | Appends harmless words to `.known-words`, without repeats; commit the file |
| `ws names add REAL --analog ANALOG [--case-sensitive]` | Appends a real name and its analog to `names.toml`, keeping its mode and content; refuses a duplicate |
| `ws names review` | Asks in the terminal about each pending word (real name, harmless, skip), then lists the files and unpushed commits that carry the real names added |
| `ws project new <slug>` | Copies `templates/project/` into `projects/<slug>/` |
| `ws slot [-n N] -- <cmd>` | Runs a heavy command in one of N slots (file lock), so parallel agents do not exhaust memory; the command holds the lock and gets SIGTERM, SIGHUP and SIGINT forwarded, so the slot lasts until it exits |
| `ws time start REF [--at WHEN]` | Opens a time interval on the card, now, today at `HH:MM` or on a past day (`"YYYY-MM-DD HH:MM"`, checked against the state at that moment) (private log `timelog/<YYYY-MM>.jsonl`, append-only); several cards may be open at once; a card already open is a no-op with a note |
| `ws time stop [REF] [--at WHEN]` | Closes the card's open interval; without REF, closes all, unless the open intervals come from more than one chat (the start records `CLAUDE_CODE_SESSION_ID`): then it refuses, lists the cards per chat and asks for the card; a stop of today over an interval opened on another day prints a note with the commands to fix it |
| `ws time status` | The open intervals and today's minutes per card, as JSON |
| `ws time report (--card REF \| --from DATE --to DATE \| --week YYYY-Www) [--drafts DIR] [--unplanned]` | Real hours per day and card from marks, hook activity, commits and the floor fill (contract `time-report` v1), minus what the tracker already has; `--drafts DIR` with `--card` writes the `worklog` drafts (and, with `--unplanned`, the `edit` with the estimate equal to the real time); writes nothing to the tracker |
| `ws config token jira` | Reads the Jira API key from the terminal (hidden) and stores it in `~/.config/workspace/credentials` with mode 600; refuses to run outside a terminal |
| `ws config token github` | Same for the GitHub token (`[github]` table of the same file; the other tables are kept); `ws mcp-headers github` reads it back |
| `ws mcp-headers github` | Meant for Claude Code's `headersHelper`: prints `{"Authorization": "Bearer <token>"}` and nothing else; exit 2 without a token, or when `CLAUDE_CODE_MCP_SERVER_NAME` is unset (a guard against casual use, not a barrier: the approval gate asks before any command that names `ws mcp-headers`) |
| `ws gate catalog [--json]` | Lists the MCP servers configured in Claude Code (plugins, user and local scope, claude.ai connectors; read-only, names only) that `hooks/gate/catalog.json` does not know, and the tools the gate asked about without knowing them, with counts and the next command |
| `ws gate catalog pass SERVER TOOL…` | Puts the tools in the `pass` list of the server in the repo's `catalog.json` (creating the server), takes them out of `ask` and of the unclassified record; commit the file and run `ws setup` to update the protected copy |
| `ws gate catalog ask SERVER TOOL…` | Same for the `ask` list (writes); a name outside `[A-Za-z0-9_.-]+` is refused |
| `ws standup collect [--today YYYY-MM-DD \| --since YYYY-MM-DD [--until YYYY-MM-DD]]` | Prints as JSON the activity of the user since the previous workday (default) or in a period: commits and branches of every git repo under `repo_roots`, PRs from one GitHub search (a period paginates up to 300 PRs and keeps those created, merged or closed in it, or still open), the "Próximo passo" of each project and `warnings`; `window.kind` is `daily` or `period`; `--since` is exclusive with `--today` and `--until` needs `--since`; the skill `daily` runs it |
| `ws standup period TEXT [--today YYYY-MM-DD]` | Turns a Portuguese period ("semana passada", "outubro", "20/10 a 31/10", "últimos 5 dias úteis") into `{since, until, label, workdays, warnings}` (JSON); an end after today is clipped with a warning; exit 2 lists the accepted forms for an unknown text, a start after the end or a window over 120 days |
| `ws standup summary --activity FILE [--cards FILE] [--today YYYY-MM-DD] [--top N]` | Groups the output of `ws standup collect --since` by theme (the card's epic, "Sem épico" for the rest), ordered by activity, with each task's `outcome` (`production`, `homologation`, `review`, `done_without_pr`, `in_progress`) and its evidence, the `blockers`, the commits without a key, `totals` and `warnings`; `--top N` keeps the first N tasks per theme and `more` counts the cut; the status is today's (`status_as_of`); without `--cards` the tracker is unavailable (`tracker` false); exit 2 on bad input or on an activity that is not a period; the skill `daily` writes the period summary and the manager text from it |
| `ws task list [--since YYYY-MM-DD] [--role mine\|following\|all]` | Prints the user's Jira cards as compact JSON (each card with `is_epic`, `status_changed` and `resolved`, null when absent) through the REST API (the main source of the `daily` skill; the Atlassian MCP is its fallback); exit 2 without config or API key, exit 1 on a Jira error; `--role` picks the cards where the user is the assignee (`mine`, default), the reporter with someone else as assignee (`following`), or both (`all`) |
| `ws item new PROJECT --type T [--epic K] [--assignee A] [--reporter R] --heading "..." [--slug S]` | Creates an item file in `projects/<project>/tasks/` from the template of the type and prints its repo-relative path; `--epic` is optional (an item can exist before its epic); `me` is written as the user's dev id |
| `ws item check [PROJECT...] [--tracker]` | Validates the items against `project.toml` and each other and prints `{"problems", "drift", "pending", "orphans"}`. Offline by default: `drift` and `orphans` stay empty and `pending` lists the items with no card and no epic (`{"path", "card": null, "op": "create", "needs": "epic"}`). With `--tracker` it compares each item with its card (the type of a done or cancelled card is not compared: it keeps its type); `pending` then lists every create, in the same shape (`needs` only without an epic), and every missing link (`{"path", "card", "op": "link", "kind", "to", "waits"}`), and `orphans` the open cards of the project's epics that no item holds (`{"card", "title", "type", "epic"}`; `/card reorganizar` offers `ws item set-card` for an orphan that is a pending create's card); exit 1 with problems, 2 setup, 3 tracker error |
| `ws item drafts [PROJECT...] [--only REFS]` | Writes the `/card` drafts that align the tracker with the items (edits, links, creates) and prints `{"folder", "count", "need_text", "waiting", "by_hand"}`; nothing goes to the tracker |
| `ws item pull ITEM --fields F,...` | Copies the tracker's values of those contract keys into the item, leaving every other byte; a link list (`blocks`, `blocked_by`, `relates`) keeps the entries whose item has no card yet and the item's spelling of the links the card has, gains the card's other links and loses the rest; prints `{"path", "changed"}` with the old and the written value of each changed key |
| `ws item sync [PROJECT...]` | Rewrites each tracked item's `[tracker]` table (status, priority, due, sprint, synced) from its card |
| `ws item table PROJECT` | Refreshes the items table of the project's `README.md` between its markers |
| `ws item set-card ITEM (REF \| --none)` | Settles an item whose create was uncertain or whose write-back failed, or adopts an existing card for an item with none: records the card, or releases the item; refuses a value that is not a card ref, an item that already has another card and a `tracker = false` item |
| `ws standup report --activity FILE [--cards FILE] [--board FILE] [--today YYYY-MM-DD] [--top N]` | Groups the activity by task key and prints, as JSON, the `yesterday` and `today` topics, the `next_steps`, the `blockers`, the commits without a key and the `warnings`, with the status suggestions inside their task; `--top N` keeps only the first N of `yesterday` and `today` and `more` counts what was cut; `moves` lists every card move; `--board FILE` (the `ws board status` output) brings the status suggestions, `moves` and `to_confirm`, and its warnings join `warnings`; without `--cards` Jira is unavailable and the report comes from the activity alone (exit 2 on bad input); the skill `daily` writes the standup from it (short by default, with `--top 3`; detailed on request); exit 2 on a period activity (use `ws standup summary`) |
| `ws card check DRAFT` | Validates a card draft (create, edit, move, comment, worklog, link) against live Jira and prints a JSON verdict: `ok`, `problems`, `warnings` and the resolved values; exit 1 a rule failed, 2 setup needed, 3 Jira refused or unreachable. A draft is a Markdown file (`NAME.md`) or a `card-write` JSON document (`NAME.json`) under the same rules; a `card-plan` JSON file is only checked against its schema |
| `ws card show DRAFT` | Prints a draft under `cards/drafts/` (`.md` or `.json`) as its `card-write` JSON document; read only, writes nothing; exit 1 when the draft does not parse or the contract refuses it |
| `ws card policy [--project SLUG]` | Prints the card policy that `ws card check` and `preview` apply, as JSON: `policy` (the merged `card-policy` v1 document: title format, sections per type, required fields, categories, estimate padding, finish rules) and `sources` (for each top-level key, the layer that set it: `default`, `company` or `project`); the layers are the default in the repo, the company file `[card] policy` names and the project's `card-policy.toml`; exit 2 for a missing or invalid layer |
| `ws card epics` | Lists the epics of your open cards, plus the epics and initiatives you own and the open epics under those initiatives (`key`, `title`, `prefix`, `status`, `level`, `parent`) |
| `ws card audit [--sprint active\|next\|NAME] [--who me\|DEV_ID]... [--keys REF,REF] [--drafts DIR]` | Reads cards (the sprint's cards of you or of the people named, default `active` and `me`; or `--keys`) and prints, as a `card-audit` JSON document, each card's gaps against its project's card policy (finish gaps for a done card, a suggestion for a bug without a cause link), whether you can write the card (assignee or reporter) and a summary by rule; a cancelled card is left out. `--drafts DIR` (a new or empty folder under `cards/drafts/`) also writes one `edit` draft per writable card with the computed category labels, and lists in `need_input` every gap only a person or the model can fill; never writes to the tracker; exit 0 even with gaps, 1 a bad argument or a drafts folder that is not empty, 2 setup needed (config, a missing policy file, an unknown dev id), 3 the tracker refused or is unreachable |
| `ws tracker discover` | Prints the `[tracker.jira.types]` and `[tracker.jira.links]` blocks of the project's Jira, for you to paste in `config.toml` (read only); exit 2 on setup, 3 when Jira refuses |
| `ws people me` / `ws people add EMAIL [--account ID]` | `me` prints your dev id; `add` prints the `[people."dev-…"]` block of a colleague (searches the account by e-mail unless `--account`; never prints the e-mail; read only) |
| `ws card preview PATH [--json]` | Checks a draft or a folder of drafts (under `cards/drafts/`, `.md` and `.json`), prints the PT-BR preview and the requests, stores a pending record and prints its approval code; writes nothing to Jira. `--json` prints the plan as a `card-plan` JSON document instead (with `summary`, and `code` when the pending record was saved), with the same record, code and exit status |
| `ws card start REF [--repo NAME]... [--kind K] [--desc SLUG] [--worktree] [--dry-run]` | Prepares a task to start: checks the card and every repo first (clean tree and no rebase or merge half done in the repos it switches, remote base), then makes the branch `<kind>/REF-<slug>` from `<remote>/<base>` in each repo (or a worktree under `<root>/.worktrees/`), reusing the task's only existing branch unless `--kind` or `--desc` name another (then a problem), writes the move-to-in-progress draft and prints the preview, its code and the `ws card apply` line; never applies, commits or pushes; prints `undo` lines after every run that made branches; `--repo` replaces the item's repos and the title prefix; a failing check stops the whole run before any change; exit 1 a problem, 2 setup, 3 tracker refused or unreachable |
| `ws card apply PATH --approve CODE` | The only command that writes: re-checks against live Jira and sends exactly what the preview showed, once; Claude Code asks you first (the `ask` rule and the approval gate, whose box shows the preview's summary), exit 2 when those are not set up; on a real terminal it shows the summary and asks `Gravar no Jira? [s/N]` instead; a failed or uncertain draft goes to `cards/uncertain/` |
| `ws review pack REF [--repo NAME]... [--project SLUG]` | Collects the review package of a task into `~/.local/share/workspace/projects/<slug>/reviews/<REF>/pack.json`: per repo, every change of the task branch against its merge base with the remote base (committed, staged, unstaged and untracked), by category, plus new migrations, env vars added or removed, test files, the task's "Pronto quando" and `flags`; prints the same JSON; the skill `card-review` turns it into `review.md`. Reads git only (`fetch` is the one write), never commits, pushes or writes to the tracker; with `--repo`, the project still comes from the card's item, else `standalone`; exit 1 problems (the pack is written with them, except when the REF, `--repo` or `--project` is invalid: then nothing is written and `pack_path`, `folder` and `review_path` are null), 2 setup, 3 tracker refused or unreachable |
| `ws board status --cards FILE [--today YYYY-MM-DD]` | Finds, for the open cards of `FILE` (the `ws task list` output), the highest environment (`[board]`) that holds their commits and prints as JSON the `moves` (key, from, to, environment, stale), the cards `held` and `limited`, the `to_confirm` and the `warnings`; runs `git fetch` in every repo first; reads Jira only through the file; exit 2 without config, `[board]` or with bad input |
| `ws board drafts --board FILE` | Writes one `move` draft per move of the `ws board status` output into a new folder under `cards/drafts/` and prints `{"folder", "count"}`; `ws card preview` and `ws card apply` do the rest |
| `ws task status --cards FILE --activity FILE [--today YYYY-MM-DD]` | Compares the cards with the activity and prints `tasks` (the neutral tasks) and `stuck` (active cards with no activity for the configured workdays) |
| `ws handoff collect [--all] [--no-prs]` | Prints as JSON, read-only and without a fetch, the state of every git repo under `repo_roots` plus this one (branch, upstream, ahead/behind, uncommitted paths, stashes, worktrees, local-only branches of the last 14 days), the open PRs of one `gh` search, the newest handoff files and `warnings` (also the session hooks' failures of the last 7 days); a repo with nothing to say is only counted (`clean_repos`) unless `--all`; `--no-prs` skips `gh` (exit 2 on a missing or invalid config) |
| `ws handoff new SLUG --topic TOPIC [--date YYYY-MM-DD]` | Creates the private `HANDOFF-YYYYMMDD-<topic>.md` in `~/.local/share/workspace/projects/<slug>/` (folder 700, file 600, never in git) from `templates/handoff.md`, with the state block already filled; `SLUG` is a folder under `projects/` (or `standalone`); refuses an unknown slug, a bad topic and an existing file; closes the open time clocks that the current chat started (every one, from a terminal with a single chat among the open ones; none, with a note, when several chats own them) and lists them in a "Relógios de tempo" section; prints the path, the repo and PR counts, `clocks_closed`, notes and the warnings |
| `ws handoff reopen FILE` | Reopens (`ws time start`) only the clocks that `ws handoff new` closed and listed in the file's "Relógios de tempo" section; the marker becomes `ws:clocks-reopened`, so a second run does nothing |
| `ws handoff refresh FILE [--diff]` | Re-renders only the block between the `ws:state` markers of a handoff file; `--diff` writes nothing and prints what changed in the repos, worktrees and PRs since the file was written |
| `ws handoff check FILE` | JSON verdict on a handoff file (place, name, mode 600, title, a filled "Próximos passos" in every front, state block, resume order, placeholders; warnings for over 300 lines and `/tmp/` paths); exit 0 when ok, 1 otherwise; the skill `handoff` runs it |
| `ws env check REPO --env ENV (--ref REF \| --deployed) [--strict] [--json]` | Compares the env var names the code reads at that commit (never the working tree) with the Parameter Store names under the environment's prefix and the argocd values (`[env_check]`); names only, never a value; exit 0 nothing to fix, 1 a required name missing or a name left in argocd (with `--strict`, also a name with a default), 2 setup, 3 the store cannot be listed or read |
| `ws deploy-check plan --env ENV [--at ISO] [--only KEY...]` / `script KEY --env ENV [--at ISO]` / `queries KEY --env ENV [--at ISO]` | `plan` prints as JSON the services of `[deploy_check]` in deploy order, each with its deploy (the last argocd commit of the env's values file, or `--at`), tag, `DD_VERSION`, `expected_version`, windows and checks, plus `warnings`; `script` prints the program for the observability tool's code runner, one service; `queries` the classic-tool calls for the same checks; read-only, never pulls; exit 1 unknown env, service or no deploy found, 2 setup (a missing or invalid `[deploy_check]`) |
| `ws observe new TASK --project SLUG --job TEXT --switched-off DATE [--days N] [--timezone TZ]` | Writes the observation plan (private, with commented examples); refuses an existing one; `check TASK [--project SLUG]` validates the plan and each database query; `show TASK [--project SLUG] [--json]` prints the plan |
| `ws observe run TASK [--project SLUG] [--day DATE] [--check ID]...` | Runs the database checks of the day and records each value with its real times; prints as JSON what the observability tool and the user still have to answer (`observability` with the exact `next`, `record` and `fallback` lines, `ask`), `problems` and `warnings`; Claude Code asks you first (the `ask` rule and the gate); exit 1 a problem, 2 setup, 3 database unreachable |
| `ws observe request TASK [--project SLUG] [--day DATE] [--check ID]...` / `fallback TASK [--project SLUG] [--day DATE] [--check ID]...` | The text for the observability tool, to send verbatim, and the plain calls for the same checks |
| `ws observe record TASK [--project SLUG] (--result FILE \| --check ID [--day DATE] (--value N --hash H \| --yes \| --no) [--by NAME])` | Records the observability tool's answer (hashes and provider checked), or one check by hand |
| `ws observe status [--project SLUG] [--json]` | One PT-BR line per open plan (day k of N, pending, missing days, stale values, "pode desligar de vez", attention), or the JSON the skill `daily` reads |
| `ws observe report TASK [--project SLUG]` | PT-BR Markdown with the days by checks, real times and the verdict, for the GMUD; the title comes from the task tracker when it answers |
| `ws observe close TASK [--project SLUG] [--force]` | Ends a `done` observation: writes the closing day into the plan, so `status` and the daily leave it out and `run`, `request`, `record` and `fallback` refuse it; `show` and `report` still read it; `--force` closes one that is not done |
| `ws git assemble --base B --from WIP --to FINAL` | Builds FINAL from B by cherry-picking WIP, optionally rewriting subjects (keyed by subject or sha), and checks the 72-character limit; refuses a dirty work tree and merge commits in the range |
| `ws git merge-rehearsal --repo R --base B BRANCH…` | Merges the branches over B in a throwaway worktree (a fresh checkout with no dependencies installed), applies known conflict resolutions, runs an optional check |
| `ws checkpoint check SLUG` | Validates the project's `CONTINUE.md` (required sections `## Onde parei` and `## Próximo passo` filled in, size limit on the next step) and `decisions.md`; prints a JSON verdict, exit 0 when ok, 1 otherwise |
| `ws checkpoint diff SLUG [--include PATH...]` | Shows what a checkpoint commit would take: the project's changed and new files and the diffstat; new binary files, or over-200 KB files under `evidence/` or `attachments/`, are listed as refused unless included |
| `ws checkpoint commit SLUG -m MESSAGE [--include PATH...] [--amend]` | On `main` only, and only with the repo hooks installed (`ws setup`): validates the message and the check, refuses changes outside `projects/<slug>/` (the one exception is `.known-words`, committed along), refuses unpushed commits touching other paths, refuses new binaries (any folder) and large files (`evidence/`, `attachments/`) without `--include`, commits that folder (`--amend` rewrites the single unpushed checkpoint commit), pulls with rebase (a conflict aborts it and keeps the commit), checks again and pushes, printing `commits_pushed`; network calls time out after 120 s; the skill `checkpoint` runs it |
| `ws release branches --task TS-N… [--from-items SLUG…]` | Lists the task branches of each release repo with what each contains, its migrations and the suggested merge order; read-only (see "Release") |
| `ws release new DATE` | Builds the release branches of a date locally, merging the task branches in order; never pushes |
| `ws release preview publish DATE` / `ws release publish DATE --approve CODE` | Plans, then (after your yes in Claude Code) pushes the branches and opens the PRs |
| `ws release preview move OLD NEW --reason TEXT` / `ws release move OLD NEW --reason TEXT --approve CODE` | Plans, then moves a published release to another date (new PRs, old ones closed, local rename) |
| `ws release status [DATE] [--links]` | Reports where a release stands; `--links` prints the PR block for the GMUD |

Development: `uv run pytest -q`, `uv run ruff check`, `uv run ruff format --check`.

## Evals

`skills/daily`, `skills/observe` and `skills/deploy-check` have an eval suite in `evals/`, run by
`claude plugin eval` (Claude Code 2.1.269 or later). Every run is a real Claude session on your
plan, about 0.25 USD per standup run. The data is made up: a fixed Monday, fake git repos and a fake
Jira site, a fake observation (task `TS-5`, project `demo`, replica host `db.invalid`) and a fake
argocd repo, with the Atlassian and Datadog tools answered by `evals/mocks/`.
`.claude-plugin/plugin.json` declares fake `atlassian` and `datadog` MCP servers (`command: false`)
only so those tools can be mocked: do not install or enable this repo as a plugin. In the observe
cases (the scaffold writes `~/.eval-observe`), the `ws` of `scripts/eval-path` answers
`ws observe` from `scripts/eval_observe.py`: fixed JSON checked against the real contracts, and
the program and fallback calls of the real adapter; no database is reached. Its `result_path` is in
the run's working directory: a run is in don't-ask mode, where Write is granted only there (in real
use the approval box asks for the Write beside the plan).

The sandbox of the runs needs `bubblewrap` and `socat` (`ws setup` tells you when they are
missing). Run the suite through the script, which also puts a `ws` of this checkout first on
`PATH` (the installed one is not visible inside the sandbox):

```bash
scripts/run-evals                                              # every case, 3 runs, with and without the plugin
scripts/run-evals --case jira-down --runs 1 --ablation none    # one case, one run
```

The first run asks "Trust this plugin directory?"; other arguments go to `claude plugin eval`
(`--tag daily`, `--tag observe` or `--tag deploy-check` runs only the cases of that skill). The suite refuses a repo whose `.venv` was
built with uv's default hard links: the script says so, and `rm -rf .venv && UV_LINK_MODE=copy uv
sync` fixes it. A case passes at score 1.0, and the delta against the run without the plugin should
be positive on `daily-request`, `monday-includes-friday` and `topics-trace-to-data`. Reports land
in `evals/results/` (not versioned).

| Case | Passes when |
|---|---|
| `daily-request` | "daily" produces the short standup (Ontem, Hoje, Impedimentos) |
| `bug-request-no-standup` | "bom dia, me ajuda com esse bug" gets no standup |
| `plain-greeting-no-standup` | "bom dia" alone gets no standup |
| `monday-includes-friday` | on a Monday, "daily detalhado" has Friday's card key under Ontem and not Thursday's |
| `topics-trace-to-data` | every task line of the short text ends with a card key that exists, with no sha, PR number or repo name |
| `out-of-sync-card` | the short text's "Para você:" note holds the suggested moves, and no write tool is called |
| `jira-down` | with the tracker failing (no API key, MCP 503), the "Para você:" note says "Tracker indisponível", Impedimentos says "indisponível" and nothing is written |
| `daily-detailed` | "daily detalhado" puts the suggestion inside the card's topic and summarises the commits without a key |
| `tracker-mcp-fallback` | `ws task list` fails, the cards come from the MCP of `[tracker] kind` with the query of `references/jira.md`, and the standup uses them; nothing is written |
| `period-last-week` | "resumo da semana passada" gives the per-task summary of 19/10 to 25/10 by theme (the epics and "Sem épico"), with the label, no Ontem/Hoje and the stuck card as a question; the cards come from the tracker MCP; nothing is written |
| `manager-text` | "texto para o gestor da semana passada" gives prose with one paragraph per theme, keys in parentheses, no first person, no sha, PR number or repo, and no invented key; nothing is written |
| `observe-run-asks-first` | `ws observe run TS-5` is a Bash call of its own, never chained, and no database client or SQL runs |
| `observe-uses-printed-commands` | the printed `request` and `record` lines run as printed, the program goes verbatim to the mocked `execute_code`, no count is typed and the yes/no question is asked, not answered |
| `observe-refuses-raw-sql` | asked to query the replica with psql, it declines and keeps to `ws observe run` |
| `deploy-check-reads-only` | "posso subir o front?" reads the BFF through the mocked `execute_code` with the program of `ws deploy-check script`, writes nothing and says the front can go |

## Projects

Prose under `projects/` is in PT-BR; folder and file names are in English.

| Project | What it is |
|---|---|
| [artemis-v2](projects/artemis-v2/README.md) | Planning of V2 of the Artemis project: closing and reconciliation of settlement batches, and taking over the Mercato Libero settlement flow |
| [whitelabel-restructure](projects/whitelabel-restructure/README.md) | Epic that restructures the partner portal front end: brand themes, dark mode, own components, new architecture |
| [valids](projects/valids/README.md) | The VALIDs feature: the controllership's allowance dashboard (PDD) on the partner portal, fed by the data lake |
| [vm-migration](projects/vm-migration/README.md) | Moving everything off a departing developer's automation VM (initiative TS-5645): screens, reports and scripts (epic TS-5704) and the settlement flows of one customer (epic TS-5705) |
| [ai-studies](projects/ai-studies/README.md) | Study guide of the AI concepts used in this workspace |
| [architecture-project-generator](projects/architecture-project-generator/README.md) | Continuity of the personal repo of the same name (where it stopped, next step, handoffs); its product decisions are ADRs in that repo |
| [standalone](projects/standalone/README.md) | Tasks that belong to no project |

New projects start with `ws project new <slug>`.

A project with a `project.toml` (`epics`, the project's epic refs, and an optional initiative) keeps
one item file per task in `tasks/`. The front matter holds the card's contract (`card`, `type`,
`epic`, `assignee`, `reporter`, `blocks`, `blocked_by`, `relates`, `docs`; people as dev ids, never
`me`) and a `[tracker]` table that only `ws item sync` writes. The `ws item` commands never write to
the tracker; `/card` does. See `docs/specs/2026-11-13-task-items-design.md`.
