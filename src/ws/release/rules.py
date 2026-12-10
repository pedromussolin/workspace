"""State of a repo in a release and the rules R2 to R6, R10 and R11 checked against it.

Read-only: every git call here reads. Problem texts start with `{repo}: `; the callers decide what
to do with them (`new` stops, `publish` refuses, `status` prints).
"""

import re
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from ws.release import folder as release_folder
from ws.release import gitops, migrations, text
from ws.release.folder import PrDraft
from ws.release.settings import Environment, ReleaseConfig, RepoEntry

TEMPLATE_PATH = ".github/pull_request_template.md"
DEFAULT_HEADINGS = ["## O que traz", "## Antes de subir", "## Ordem e efeitos", "## Como validei"]
MAX_COPY_TITLE = 100
SINGLE_TITLE = re.compile(r"^(feat|chore|refact|fix|test)\(TS-\d+\): .+")


@dataclass
class EnvState:
    """The side of one environment: its copy of the code branch (`<code><suffix>`)."""

    name: str
    branch: str
    copy: str
    exists: bool = False
    merged: bool = False
    differs: tuple[str, ...] = ()
    heads: list[str] = field(default_factory=list)

    def as_json(self) -> dict:
        return {
            "branch": self.branch,
            "copy": self.copy,
            "exists": self.exists,
            "merged": self.merged,
            "differs": list(self.differs),
            "heads": self.heads,
        }


@dataclass
class RepoState:
    repo: str
    shape: str
    includes: tuple[str, ...]
    code_branch: str
    tip: str | None
    worktree: str | None
    environments: dict[str, EnvState]
    ahead: int
    behind: int
    remote: bool
    heads: dict[str, list[str]]
    problems: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    headings: list[str] = field(default_factory=lambda: list(DEFAULT_HEADINGS))

    @property
    def ready(self) -> bool:
        return self.tip is not None and not self.problems

    def as_json(self) -> dict:
        return {
            "repo": self.repo,
            "shape": self.shape,
            "includes": list(self.includes),
            "code_branch": self.code_branch,
            "tip": self.tip,
            "worktree": self.worktree,
            "environments": {name: env.as_json() for name, env in self.environments.items()},
            "ahead": self.ahead,
            "behind": self.behind,
            "remote": self.remote,
            "heads": self.heads,
            "problems": self.problems,
            "warnings": self.warnings,
            "ready": self.ready,
        }


def _local(branch: str) -> str:
    return f"refs/heads/{branch}"


def _remote(branch: str) -> str:
    return f"refs/remotes/{gitops.REMOTE}/{branch}"


def _ref(repo: Path, branch: str) -> str | None:
    """The local branch when there is one (it may be ahead of origin), else the origin copy."""
    for ref in (_local(branch), _remote(branch)):
        if gitops.rev(repo, ref):
            return ref
    return None


def heads_problem(repo: str, where: str, heads: list[str]) -> str | None:
    if len(heads) < 2:
        return None
    return f"{repo}: {len(heads)} alembic heads at {where}: {', '.join(heads)}"


def against_origin(repo: Path, name: str, branch: str) -> tuple[list[str], list[str]]:
    """Problems and warnings of a local branch compared with its `origin` copy."""
    ref, origin = _local(branch), _remote(branch)
    local, remote = gitops.rev(repo, ref), gitops.rev(repo, origin)
    if local is None or remote is None or local == remote:
        return [], []
    if gitops.is_ancestor(repo, local, remote):
        return [f"{name}: local {branch} is behind origin/{branch}; pull it first"], []
    if gitops.is_ancestor(repo, remote, local):
        n = gitops.count(repo, f"{origin}..{ref}")
        return [], [
            f"{name}: local {branch} has {n} commits not on origin; they go into the release"
        ]
    return [f"{name}: local {branch} and origin/{branch} diverged"], []


def order_check(
    entry: RepoEntry, includes: tuple[str, ...] | list[str], base_ref: str
) -> tuple[list[str], list[str], list[str]]:
    """R11 and the chain part of R10 on the includes, before anything is merged.

    Returns (problems, warnings, suggested order).
    """
    repo, name = entry.path, entry.name
    names = list(includes)
    problems: list[str] = []
    warnings: list[str] = []
    refs: dict[str, str] = {}
    for branch in names:
        ref = _ref(repo, branch)
        if ref is None:
            problems.append(f"{name}: {branch} exists neither locally nor on origin")
            continue
        refs[branch] = ref
        found, noted = against_origin(repo, name, branch)
        problems += found
        warnings += noted
    if len(refs) < len(names):
        return problems, warnings, names

    allowed = {key for branch in names for key in text.keys_of(branch)}
    for branch in names:
        foreign: list[str] = []
        for _, subject in gitops.commits(repo, f"{base_ref}..{refs[branch]}", merges=False):
            foreign += [k for k in text.keys_of(subject) if k not in allowed and k not in foreign]
        problems += [
            f"{name}: {branch} carries commits of {key}, which is not in this repo's include list"
            for key in foreign
        ]

    own = {b: gitops.count(repo, f"{base_ref}..{refs[b]}") > 0 for b in names}
    shown = base_ref.removeprefix("refs/remotes/")
    problems += [
        f"{name}: {b} is already in {shown}; take it out of the release"
        for b in names
        if not own[b]
    ]
    contains = {
        a: {b for b in names if b != a and own[b] and gitops.is_ancestor(repo, refs[b], refs[a])}
        for a in names
    }
    problems += [f"{name}: {p}" for p in migrations.containment_problems(names, contains)]
    before = {(b, a) for a, inner in contains.items() for b in inner}
    order, cycle = migrations.suggested_order(names, before)
    problems += [f"{name}: {p}" for p in cycle]

    if entry.alembic:
        try:
            base = migrations.revisions(gitops.sources_at(repo, base_ref, entry.alembic))
            steps = [
                (b, migrations.revisions(gitops.sources_at(repo, refs[b], entry.alembic)))
                for b in names
            ]
            problems += [f"{name}: {p}" for p in migrations.chain_problems(base, steps)]
        except migrations.MigrationUnreadable as error:
            problems.append(f"{name}: {error}")
    return problems, warnings, order


def mirror(
    entry: RepoEntry, code: str, copy: str, env: Environment, base_branch: str
) -> tuple[list[str], list[str]]:
    """R4: the copy only adds the environment branch; (problems, files where it differs from the
    code)."""
    repo, name = entry.path, entry.name
    env_ref = _remote(env.branch)
    base = _remote(base_branch)
    code_ref, copy_ref = _ref(repo, code) or code, _ref(repo, copy) or copy
    problems: list[str] = []
    if not gitops.is_ancestor(repo, code_ref, copy_ref):
        problems.append(f"{name}: {copy} does not contain {code}")
    if not gitops.is_ancestor(repo, env_ref, copy_ref):
        problems.append(f"{name}: {copy} does not contain origin/{env.branch}")
    from_env = {sha for sha, _ in gitops.commits(repo, f"{code_ref}..{env_ref}")}
    merge_migrations: set[str] = set()
    for sha, subject in gitops.commits(repo, f"{code_ref}..{copy_ref}", merges=False):
        if sha in from_env:
            continue
        merge_migration = _merge_migration(entry, sha)
        if merge_migration is not None:
            merge_migrations.add(merge_migration)
            continue
        problems.append(f"{name}: {copy} has commits of its own: {sha[:7]} {subject}")
    differs = gitops.diff_names(repo, code_ref, copy_ref)
    env_files = set(gitops.diff_names(repo, base, env_ref))
    for path in differs:
        if path not in env_files and path not in merge_migrations:
            problems.append(
                f"{name}: {copy} differs from {code} in {path}, which {env.branch} does not change"
            )
    return problems, differs


def _merge_migration(entry: RepoEntry, sha: str) -> str | None:
    """The path when commit `sha` only adds one Alembic migration under the repo's `alembic`
    folder whose `down_revision` is exactly the heads just before it (two or more): the merge
    migration the user adds in a copy when the environment side has two heads."""
    if not entry.alembic:
        return None
    changed = gitops.changed_files(entry.path, sha)
    if len(changed) != 1:
        return None
    status, path = changed[0]
    folder = entry.alembic.rstrip("/") + "/"
    if status != "A" or not path.startswith(folder) or not path.endswith(".py"):
        return None
    try:
        added = migrations.parse_revision(gitops.read_at(entry.path, sha, path) or "", path)
    except migrations.MigrationUnreadable:
        return None
    before = heads_at(entry, f"{sha}^")
    if added is None or len(before) < 2:
        return None
    if len(added.down) != len(before) or set(added.down) != set(before):
        return None
    return path


def heads_at(entry: RepoEntry, ref: str) -> list[str]:
    """The Alembic heads at `ref` ([] without `alembic`, or when a migration is unreadable)."""
    if not entry.alembic:
        return []
    try:
        return migrations.heads(
            migrations.revisions(gitops.sources_at(entry.path, ref, entry.alembic))
        )
    except migrations.MigrationUnreadable:
        return []


def template_headings(entry: RepoEntry, tip: str | None, base_branch: str = "master") -> list[str]:
    content = gitops.read_at(entry.path, tip or f"{gitops.REMOTE}/{base_branch}", TEMPLATE_PATH)
    if content is None:
        return list(DEFAULT_HEADINGS)
    found: list[str] = []
    fence: str | None = None
    for line in content.splitlines():
        marker = line.lstrip()[:3]
        if marker in ("```", "~~~"):
            fence = None if fence == marker else fence or marker
        elif fence is None and line.startswith("## "):
            found.append(line.rstrip())
    return found or list(DEFAULT_HEADINGS)


def _commit_problems(name: str, repo: Path, commits: list[tuple[str, str]]) -> list[str]:
    problems: list[str] = []
    for sha, subject in commits:
        short = sha[:7]
        if len(subject) > text.MAX_SUBJECT:
            problems.append(
                f"{name}: commit {short} has {len(subject)} characters in the subject; "
                f"the limit is {text.MAX_SUBJECT}"
            )
        if not text.SUBJECT.match(subject):
            problems.append(f"{name}: commit {short} subject does not match type(TS-N): text")
        if "co-authored-by:" in gitops.message(repo, sha).lower():
            problems.append(f"{name}: commit {short} carries a Co-Authored-By trailer")
    return problems


def _own_commits(
    entry: RepoEntry,
    shape: str,
    base: str,
    code_ref: str,
    copies: list[tuple[str, str]],
) -> list[tuple[str, str]]:
    """R5 scope (Ruling 9): what the tool makes, not what the user's task branches carry.
    `copies` is (copy ref, environment ref) per copy."""
    repo = entry.path
    found = gitops.commits(repo, f"{base}..{code_ref}", merges=True, first_parent=True)
    if shape == "single":
        found = [(s, m) for s, m in found if text.MASTER_TEXT in m]
    for copy_ref, env_ref in copies:
        from_env = {sha for sha, _ in gitops.commits(repo, f"{code_ref}..{env_ref}")}
        found += [
            c for c in gitops.commits(repo, f"{code_ref}..{copy_ref}") if c[0] not in from_env
        ]
    return list(dict.fromkeys(found))


def _alembic_heads(state: RepoState, entry: RepoEntry, tip: str, copies: dict[str, str]) -> None:
    try:
        revs = migrations.revisions(gitops.sources_at(entry.path, tip, entry.alembic))
        state.heads["code"] = migrations.heads(revs)
        for name, ref in copies.items():
            revs = migrations.revisions(gitops.sources_at(entry.path, ref, entry.alembic))
            state.environments[name].heads = migrations.heads(revs)
    except migrations.MigrationUnreadable as error:
        state.problems.append(f"{entry.name}: {error}")
        return
    problem = heads_problem(entry.name, state.code_branch, state.heads.get("code", []))
    if problem:
        state.problems.append(problem)
    for name, env in state.environments.items():
        problem = heads_problem(entry.name, f"the {name} copy", env.heads)
        if problem:
            state.problems.append(f"{problem}; run ws release new --env {name}")


def assess(
    config: ReleaseConfig,
    entry: RepoEntry,
    includes: tuple[str, ...],
    day: date,
    folder: Path,
    envs: tuple[Environment, ...] | None = None,
) -> RepoState:
    """Reads the repo: nothing is created, merged or pushed. `folder` is the release folder;
    `envs` are the environments in scope (the defaults when `None`)."""
    repo, name = entry.path, entry.name
    base = _remote(config.base_branch)
    envs = config.defaults() if envs is None else envs
    shape = "single" if len(includes) == 1 else "multi"
    release_branch = f"release/{text.compact(day)}"
    code_branch = includes[0] if shape == "single" else release_branch
    code_ref = _ref(repo, code_branch)
    tip = gitops.rev(repo, code_ref) if code_ref else None
    state = RepoState(
        repo=name,
        shape=shape,
        includes=tuple(includes),
        code_branch=code_branch,
        tip=tip,
        worktree=None,
        environments={
            env.name: EnvState(env.name, env.branch, f"{code_branch}{env.suffix}") for env in envs
        },
        ahead=0,
        behind=0,
        remote=gitops.rev(repo, _remote(code_branch)) is not None,
        heads={},
    )
    order_problems, order_warnings, _ = order_check(entry, includes, base)
    state.problems += order_problems
    state.warnings += order_warnings

    if shape == "single" and _ref(repo, release_branch):
        state.problems.append(
            f"{name}: {release_branch} exists but the repo has one include; "
            "a single include uses its own branch"
        )
    _tracking(state, repo, code_branch, config)
    if tip is None or code_ref is None:
        return state
    if shape == "multi":
        found, noted = against_origin(repo, name, code_branch)
        state.problems += found
        state.warnings += noted

    checked_out = gitops.checked_out_at(repo, code_branch)
    state.worktree = str(checked_out) if checked_out else None
    state.behind = gitops.count(repo, f"{tip}..{base}")
    state.ahead = gitops.count(repo, f"{base}..{tip}")
    if state.behind:
        state.problems.append(
            f"{name}: master moved, merge it ({state.behind} commits of origin/master missing)"
        )
    if shape == "multi" and state.ahead == 0:
        state.problems.append(
            f"{name}: {code_branch} has no commits ahead of origin/{config.base_branch}"
        )
    state.headings = template_headings(entry, tip, config.base_branch)

    copies: dict[str, str] = {}
    pairs: list[tuple[str, str]] = []
    for env in envs:
        side = state.environments[env.name]
        env_ref = _remote(env.branch)
        if gitops.rev(repo, env_ref) is None:
            state.problems.append(
                f"{name}: {gitops.REMOTE}/{env.branch} does not exist; "
                f"the {env.name} side cannot be checked"
            )
            continue
        copy_ref = _ref(repo, side.copy)
        if copy_ref is None:
            state.problems.append(
                f"{name}: {side.copy} missing; run ws release new --env {env.name}"
            )
            continue
        side.exists = True
        copies[env.name] = copy_ref
        _tracking(state, repo, side.copy, config)
        found, noted = against_origin(repo, name, side.copy)
        state.problems += found
        state.warnings += noted
        if gitops.is_ancestor(repo, copy_ref, env_ref):
            side.merged = True
            continue
        pairs.append((copy_ref, env_ref))
        problems, differs = mirror(entry, code_branch, side.copy, env, config.base_branch)
        state.problems += problems
        side.differs = tuple(differs)

    state.problems += _commit_problems(
        name, repo, _own_commits(entry, shape, base, code_ref, pairs)
    )
    if entry.alembic:
        _alembic_heads(state, entry, tip, copies)
    return state


def _tracking(state: RepoState, repo: Path, branch: str, config: ReleaseConfig) -> None:
    upstream = gitops.upstream(repo, branch)
    if upstream in {f"origin/{branch}" for branch in config.protected}:
        state.problems.append(
            f"{state.repo}: {branch} tracks {upstream}; branches cut from master are --no-track"
        )


def pr_text_problems(
    state: RepoState,
    env: Environment | None,
    draft: PrDraft,
    body: str,
    day: date,
    template: str,
    refs: set[str],
    slugs: dict[str, str],
) -> list[str]:
    """R6 on one PR draft; `body` is the rendered body, `draft.body` the file's own."""
    name = state.repo
    problems: list[str] = []
    title = draft.title
    if env is not None:
        if not title.endswith(env.pr_suffix):
            problems.append(f"{name}: {env.name} title must end with {env.pr_suffix!r}")
        else:
            title = title[: -len(env.pr_suffix)]
        if len(draft.title) > MAX_COPY_TITLE:
            problems.append(f"{name}: {env.name} title has more than {MAX_COPY_TITLE} characters")
    if state.shape == "multi":
        if not re.match(rf"^release {text.compact(day)}: .+", title) or text.keys_of(title):
            problems.append(f"{name}: title must be 'release {text.compact(day)}: text', no key")
    else:
        if not SINGLE_TITLE.match(title):
            problems.append(f"{name}: title must be 'type(TS-N): text'")
        line = release_folder.release_line(day)
        if line not in body:
            problems.append(f"{name}: the description lacks '{line}'")
    wanted = {key for branch in state.includes for key in text.keys_of(branch)}
    for key in sorted(wanted - set(draft.tasks)):
        problems.append(f"{name}: tasks lacks {key}, which an include carries")
    for key in draft.tasks:
        if template.format(key=key) not in body:
            problems.append(f"{name}: the description lacks the link of {key}")
    lines = {line.strip() for line in body.splitlines()}
    for heading in state.headings:
        if heading not in lines:
            problems.append(f"{name}: the description lacks the heading {heading!r}")
    for bad in release_folder.bad_placeholders(body, refs):
        problems.append(f"{name}: unresolved or unknown placeholder {bad}")
    for repo_name, slug in slugs.items():
        for match in re.finditer(rf"{re.escape(slug)}#\d+", draft.body):
            problems.append(f"{name}: {match.group(0)} written literally; write {{pr:{repo_name}}}")
    return problems
