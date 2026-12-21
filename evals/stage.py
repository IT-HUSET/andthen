"""Run-directory staging, candidate registration, dispatch, run-record readers.

Every cell runs a snapshot of the working tree's plugin, staged once per tier
and copied into the cell as candidate/, and none of the operator's own
configuration. A Claude cell keeps the parent environment, which is where its
login resolves, but DartClaw spawns it with project-only setting sources, so
~/.claude/CLAUDE.md, the output style and user MCP servers stay out; the candidate arrives through `--plugin-dir`, and the
role agents `init` installs arrive as the workspace's project agents.

Codex needs more. DartClaw pins Codex's CODEX_HOME to
<data_dir>/credentials/codex whatever the environment holds, so a Codex cell
registers the candidate there, and its role agents beside it; a run that left the
environment alone would leave it unregistered, which is how Gate 0's first
attempts failed.
"""

import hashlib
import io
import json
import os
import re
import shlex
import shutil
import statistics
import subprocess
import tarfile
import tempfile
import time
import uuid
from pathlib import Path

from evals import cases
from evals.cases import REPO_ROOT, read_text

# Claude seeds nothing: with no credential in <data_dir>/credentials and
# `auth: auto`, a host-mode turn falls through to the CLI's own login, so the
# cell always runs as the account the operator watches instead of a stale,
# account-bound setup token. Codex still seeds: `auth: subscription` resolves
# per spawn against <data_dir>/credentials, and DartClaw's login_store_guard
# refuses a credentials dir that resolves onto the operator's real login path,
# so copying in is the only shape it accepts, and a run directory starts empty.
CREDENTIALS = {"codex": Path.home() / ".codex/auth.json"}

# All a Codex cell's dispatch inherits; a Claude cell inherits the environment
# whole and is kept from the operator's configuration by its setting sources.
ENV_KEYS = ("PATH", "USER", "LOGNAME", "TMPDIR", "LANG", "LC_ALL", "SHELL", "TERM")

# Cases whose skill inspects the home directory (`init` lists ~/.claude/agents and ~/.codex),
# so the operator's machine would pick their branch. They run under a scratch HOME holding
# only what Claude's login needs: the account file, the macOS keychains, the Linux credentials.
HOME_PROBING_CASES = ("init", "init-empty", "init-partial")
LOGIN_PATHS = (".claude.json", "Library/Keychains", ".claude/.credentials.json")

# One dispatch carries subject, checks and judge, so the turn ceiling and the
# cell's wall are not one number: a subject turn keeps its hour, and the wall
# adds the tail's own declared timeouts (1800 + 900) on top. A wall covering only
# the subject would kill a long cell mid-judge, leaving its completed work
# neither checked nor judged.
TURN_TIMEOUT = 3600
TIMEOUT = TURN_TIMEOUT + 1800 + 900

# <case>/<provider>/<stamp> under here is one cell's evidence. A tier keeps the
# newest KEEP cells of each case, provider and profile. A directory not named as a stamp
# is somebody's deliberate keep.
EVIDENCE = REPO_ROOT / ".agent_temp" / "evals"
REGRADE_LANE = "_regrade"
KEEP = 3
STAMP_TIME = "%Y%m%dT%H%M%S"
STAMP = re.compile(r"(\d{8}T\d{6})-[0-9a-f]{8}")

# Where a cell runs before `land` moves it under EVIDENCE. Claude loads every
# CLAUDE.md on the path above its working directory, so a workspace inside this
# repo handed the subject the repo's own CLAUDE.md and CLAUDE.local.md. The whole
# run stages out, not only the workspace: the subject reads candidate/ and the
# judge reads request/, and neither may sit under this repo either.
STAGING = Path(tempfile.gettempdir()).resolve() / "andthen-evals"

# The candidate: plugin/, which Claude loads directly, and the Codex marketplace
# source, where plugin/ alone registers nothing - the CLI reads the manifests to
# find it, so both are staged beside it. andthen@andthen is enabled.
CANDIDATE_ASSETS = ("plugin", ".claude-plugin/marketplace.json",
                    ".agents/plugins/marketplace.json")

# Under STAGING: a tier's one staged candidate, named like a cell by its stamp.
CANDIDATES = "_candidates"

# The role agents `init` installs, from the candidate, one directory per host. A
# subject without them ran its critics as general-purpose at high effort. A
# Claude cell gets them as project agents, the one scope its setting sources
# still load. A Codex cell gets them in the CODEX_HOME DartClaw pins, where
# `andthen.py install --roles` places them: staged as project agents in the
# trusted workspace, Codex 0.167.0 offered no `agent_type` on its spawn tool and
# every subagent ran on the session's model with no role (2026-11-15).
ROLES = "plugin/skills/init/templates/agents"

# The vendored application every overlay case starts from. Its deliberate flaws
# are documented beside it, never inside it, for the same reason `oracle.py` is
# never copied into a workspace.
SUBJECT = REPO_ROOT / "evals" / "subject"

# Where every skill that writes a review report puts it, per the review skill's
# Step 5 and the `--output-dir` the plan and clarify skills pass it. Ignored by
# the subject app, so stage_diff forces this subtree - and only this one - in.
REPORTS = ".agent_temp/reviews"

# What the checks step leaves for the judge step, in a directory of its own: the
# judge's provider is granted that directory and nothing else of the run, which
# costs the subject nothing because it is empty until the subject has finished.
REQUEST = "request/judge-request.json"

# The one edit staging makes to a case's own workflow text. A subject that judges
# its own step failed must still reach the checks - its self-report is not
# evidence - and `onFailure` is a per-step field no `stepDefaults` entry carries.
SELF_REPORT_TOLERANCE = "    onFailure: continue"

# One artifact over this is a subject's scratch rather than work to weigh, and
# the judge payload is a model's context: the largest real artifact the corpus
# has produced is a 58 KB review report, so 256 KiB leaves it four times over.
MAX_ARTIFACT_BYTES = 256 * 1024

# What a `dirty/` file writes where it needs the baseline commit's short SHA, such
# as a planted review report's `**Revision**:`. Not `{{...}}`, which DartClaw
# templates; staging substitutes it once the baseline exists.
BASELINE_REVISION = "@@BASELINE@@"

# Committing as the run keeps a cell reproducible on a host with no git identity.
IDENTITY = ("-c", "user.name=andthen-evals", "-c", "user.email=evals@andthen.invalid",
            "-c", "commit.gpgsign=false")

CODEX_PROJECT = """[projects."{workspace}"]
trust_level = "trusted"
"""

CODEX_CONFIG = """[marketplaces.andthen]
source_type = "local"
source = "{candidate}"

[plugins."andthen@andthen"]
enabled = true

""" + CODEX_PROJECT

# Both subjects run unprompted in a throwaway workspace. Claude's `dontAsk`
# denies any tool outside an allow-list, so the trust Codex gets from
# `approval: never` is spelled out here; DartClaw refuses bypass mode for a
# workflow step. `dontAsk` also denies a read outside the workspace, so the two
# directories a cell reaches outside it are named: the plugin bundle whose
# references a skill reads, and the judge step's request directory.
# `inherit_user_settings: false` is DartClaw's `--setting-sources project`, which
# keeps the operator's settings, memory, output style and agents out; the
# candidate comes in through _claude_wrapper instead.
PROVIDER_BLOCK = {
    "claude": ("    auth: auto\n    inherit_user_settings: false\n"
               "    pool_size: 1\n    permissionMode: dontAsk\n"
               "    permissions:\n      allow: [Bash, Read, Glob, Grep, Write, Edit, "
               "NotebookEdit, Skill, Agent, TodoWrite]\n"
               "    settings:\n      additionalDirectories:\n        - {request}\n"),
    # Codex's workspace-write sandbox keeps .git read-only, and an executor
    # commits its story; the workspace is the run's own, so full access is the
    # Codex spelling of the Claude allow-list above.
    "codex": ("    auth: subscription\n    pool_size: 1\n"
              "    approval: never\n    sandbox: danger-full-access\n"),
}


def new_run_dir(case, provider):
    """`data/` is DartClaw's own state, per run so one cell's ledger, sessions and
    credentials are never another's; `home/` and `provider/` are the environment
    only a Codex cell dispatches under. Under STAGING until `land`."""
    stamp = "%s-%s" % (time.strftime(STAMP_TIME), uuid.uuid4().hex[:8])
    path = STAGING / case / provider / stamp
    path.mkdir(parents=True)
    for name in ("data",) + (("home", "provider") if provider == "codex" else ()):
        (path / name).mkdir()
    return path


def land(run, root=None):
    """Moves a finished run from STAGING to the same <case>/<provider>/<stamp>
    under the evidence root. Regrades have their own root and retention."""
    relative = run.relative_to(STAGING)
    evidence = root or EVIDENCE
    target = (evidence.parent / "eval-regrades" / relative.relative_to(REGRADE_LANE)
              if relative.parts[0] == REGRADE_LANE else evidence / relative)
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(run), str(target))
    return target


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def git(repo, *args, env=None):
    """Decoded leniently rather than with `text=True`: a subject writes whatever
    bytes its probe produced, and a strict decode of a diff carrying one latin-1
    CSV raised out of staging and took the whole cell's verdict with it."""
    done = subprocess.run(["git", "-C", str(repo)] + list(args),
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
    out, err = (raw.decode("utf-8", "replace") for raw in (done.stdout, done.stderr))
    if done.returncode != 0:
        raise RuntimeError("git %s: %s" % (" ".join(args), err.strip()))
    return out


def stage_workspace(run, case_dir, roles=False, *, role_pins=None):
    """The starting tree as one commit: the vendored subject app with the case's
    `overlay/` copied over it, an overlay file replacing the app's file of the
    same path - or the app unchanged, for a case that reviews or acts on it as it
    ships and has nothing to add - or, for a case whose prompt needs a project the
    app is not, the case's `fixture/` alone. *Contents* either way, because a
    workflow prompt names files workspace-relative: `feature-request.md`. An
    optional `dirty/` directory is copied over the committed workspace so a case
    can start with uncommitted work - a resumed story's earlier edits, a user's
    unrelated change - which is what the isolation journeys are about. A dirty
    file's BASELINE_REVISION becomes the baseline commit's short SHA, so a planted
    report can name the revision it reviewed and `git diff <that>` is the dirty
    work."""
    workspace = run / "workspace"
    fixture = case_dir / "fixture"
    if not fixture.is_dir():
        # Neither a run of the app's own suite nor a Finder window is part of
        # the project a subject reads.
        shutil.copytree(str(SUBJECT), str(workspace), dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns("__pycache__", ".DS_Store"))
    staged = fixture if fixture.is_dir() else case_dir / "overlay"
    if staged.is_dir():
        shutil.copytree(str(staged), str(workspace), dirs_exist_ok=True)
    for name in ("prompt.md", "scripted-replies.json"):
        if (case_dir / name).is_file():
            shutil.copy2(str(case_dir / name), str(workspace / name))
    if roles:
        agents = workspace / ".claude" / "agents"
        shutil.copytree(run / "candidate" / ROLES / "claude", agents, dirs_exist_ok=True)
        # A diagnostic profile must leave the candidate and the role bodies intact.
        for role, pin in (role_pins or {}).items():
            path = agents / (role + ".md")
            header, end, body = path.read_text(encoding="utf-8").partition("\n---\n")
            for key in ("model", "effort"):
                header, count = re.subn(rf"^{key}: .+$", f"{key}: {pin[key]}", header, flags=re.M)
                if not end or count != 1:
                    raise ValueError(f"{path}: expected one {key} pin")
            write(path, header + end + body)
    # One commit of the starting state, so the diff afterwards is the subject's,
    # and named for what it is to the subject that reads this history: a
    # project's own baseline, not a harness word.
    git(workspace, "init", "-q")
    git(workspace, "add", "-A")
    git(workspace, *(IDENTITY + ("commit", "-q", "-m", "baseline")))
    write(run / "fixture-head.txt", git(workspace, "rev-parse", "HEAD"))
    write(run / "fixture-branch.txt", git(workspace, "symbolic-ref", "--short", "HEAD"))
    dirty = case_dir / "dirty"
    if dirty.is_dir():
        revision = git(workspace, "rev-parse", "--short", "HEAD").strip().encode("ascii")
        # Planted bytes are the starting state: stage_diff drops a planted path
        # the subject left as it found it, so the checks see only what the
        # subject did to it. The digest covers the bytes as substituted.
        planted = {}
        for source in sorted(p for p in dirty.rglob("*") if p.is_file()):
            rel = source.relative_to(dirty)
            target = workspace / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(source.read_bytes().replace(BASELINE_REVISION.encode("ascii"), revision))
            shutil.copymode(str(source), str(target))
            planted[rel.as_posix()] = _digest(target)
        write(run / "dirty-baseline.json", json.dumps(planted, indent=2) + "\n")
    return workspace


def _digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def new_candidate_dir():
    """Where a tier stages its one candidate, under STAGING so it is outside this
    repo and swept when a killed tier leaves it behind."""
    path = STAGING / CANDIDATES / ("%s-%s" % (time.strftime(STAMP_TIME), uuid.uuid4().hex[:8]))
    path.mkdir(parents=True)
    return path


def stage_candidate(dest, source=None):
    """Copies the candidate assets of `source` (default: the working tree) into
    `dest`. A tier calls it once on the tree, before its first cell, so plugin/
    is free to edit from then on; each cell then copies that staged copy into its
    own run/candidate, so every cell of the tier runs the same bytes."""
    source = source or REPO_ROOT
    for rel in CANDIDATE_ASSETS:
        src, target = source / rel, dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        if src.is_dir():
            shutil.copytree(str(src), str(target),
                            ignore=shutil.ignore_patterns("__pycache__", ".DS_Store"))
        else:
            shutil.copy2(str(src), str(target))


def stage_ref(dest, commit):
    """The candidate assets as `commit` holds them, into `dest`: the baseline arm
    of `evals.compare`. Only these assets come from the commit - the harness and
    the case stay the working tree's. A commit lacking one of them raises, which
    the caller reports as a refusal."""
    archive = subprocess.run(["git", "-C", str(REPO_ROOT), "archive", "--format=tar", commit,
                              "--"] + list(CANDIDATE_ASSETS),
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if archive.returncode != 0:
        raise RuntimeError("git archive %s: %s"
                           % (commit, archive.stderr.decode("utf-8", "replace").strip()))
    dest.mkdir(parents=True, exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(archive.stdout)) as tar:
        # The "data" filter refuses links and paths out of `dest`; Python before
        # 3.12 lacks it and extracts this repo's own archive as is.
        tar.extractall(str(dest), **({"filter": "data"} if hasattr(tarfile, "data_filter")
                                     else {}))


def candidate_digest(path):
    """sha256 over every file's relative path and bytes, so two runs compare as
    the same candidate exactly when they ran the same content."""
    digest = hashlib.sha256()
    for file in sorted(p for p in path.rglob("*") if p.is_file()):
        digest.update(file.relative_to(path).as_posix().encode("utf-8") + b"\0")
        digest.update(file.read_bytes() + b"\0")
    return digest.hexdigest()


def _tail(judge_provider, regrade=False):
    tail = read_text(cases.TAIL_WORKFLOW)
    start = tail.index("  - id: judge\n")
    if regrade:
        tail = tail[start:tail.index("\nvariables:")]
        start = 0
    if judge_provider != "codex":
        return tail
    # Codex lacks a standalone Read tool. Substitute the request after YAML
    # parsing so evidence, including literal {{...}}, stays data.
    intro = tail.index("    prompt: >-", start)
    body = tail.index("      Its rubric", intro)
    inputs = read_text(cases.TAIL_WORKFLOW.with_name("codex-input.yaml"))
    return (tail[:start] + inputs + tail[start:intro]
            + "    prompt: >-\n"
              "      Answer through structured output without tools. Read this JSON.\n\n"
              "      {{context.judge_request}}\n\n"
            + tail[body:])


def stage_workflows(run, case_dir, judge_provider="claude"):
    """The case's workflow and the harness tail as one definition, which is what
    makes a cell one DartClaw run. The tail is appended as text - the harness has
    no YAML parser and must not become one - and the only edit to the case's own
    text is SELF_REPORT_TOLERANCE on agent steps. Failed setup must stop before
    the next paid step. cases.validate has already
    refused a workflow this join would not extend cleanly. The request directory is
    created empty here, so the judge's provider can be granted it before any step
    runs and the subject finds nothing in it."""
    custom = run / "data" / "workflows" / "custom"
    custom.mkdir(parents=True, exist_ok=True)
    (run / REQUEST).parent.mkdir(parents=True, exist_ok=True)
    source = read_text(case_dir / "subject-workflow.yaml").rstrip() + "\n"
    parts = re.split(r"(?m)(?=^  -[ \t]+id:)", source)
    for i, block in enumerate(parts):
        if cases.STEP_ITEM.match(block) and not re.search(r"(?m)^    type:\s+bash\b", block):
            parts[i] = block.replace("\n", "\n" + SELF_REPORT_TOLERANCE + "\n", 1)
    subject = "".join(parts)
    write(custom / "subject-workflow.yaml", subject + _tail(judge_provider))


def stage_regrade_workflow(run, judge_provider):
    """Reuse the judge in the live tail with only its run_dir input."""
    name = "andthen-regrade"
    judge = _tail(judge_provider, regrade=True)
    variables = "\nvariables:\n  run_dir:\n    description: Run directory holding the frozen request.\n"
    write(run / "data" / "workflows" / "custom" / "regrade.yaml",
          "name: %s\ndescription: Judge a retained eval without rerunning its subject.\nsteps:\n"
          % name + judge + variables)
    return name


def register_codex(run, roles=False, load_candidate=True):
    """Codex is handed the marketplace and the plugin materialized in its cache,
    the layout Gate 0 ran on, under the CODEX_HOME DartClaw pins. Written before
    the credential is seeded, so a missing one leaves no half-written registration
    behind. Claude's counterpart is _claude_wrapper. `roles` adds the role agents
    for a Codex subject; a Codex judge under a Claude subject gets none."""
    home = run / "data" / "credentials" / "codex"
    if not load_candidate:
        write(home / "config.toml", CODEX_PROJECT.format(workspace=run / "workspace"))
        return
    if roles:
        shutil.copytree(str(run / "candidate" / ROLES / "codex"), str(home / "agents"),
                        dirs_exist_ok=True)
    source = run / "candidate" / "plugin"
    version = json.loads(read_text(source / ".claude-plugin" / "plugin.json"))["version"]
    cache = home / "plugins" / "cache" / "andthen" / "andthen" / version
    if not cache.is_dir():
        shutil.copytree(str(source), str(cache))
    write(home / "config.toml", CODEX_CONFIG.format(
        candidate=run / "candidate", workspace=run / "workspace"))


def seed_credentials(run, providers):
    for provider in providers:
        source = CREDENTIALS.get(provider)
        if source and source.is_file():
            target = run / "data" / "credentials" / provider / source.name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(str(source), str(target))


def clear_credentials(run):
    """Whatever the outcome: a run directory is shared evidence, a token is not -
    and neither is the CODEX_HOME DartClaw pins beside it, some 65 MB of Codex's
    own state a cell that no check, judge, or report reads. Its `sessions/`
    subdirectory is the one exception: a Codex cell's rollouts, the only record
    of its tool calls, so they move out to `data/codex-sessions` before the rest
    of the credentials tree - tokens, auth.json, config, caches - goes."""
    codex_sessions = run / "data" / "credentials" / "codex" / "sessions"
    if codex_sessions.is_dir():
        try:
            shutil.move(str(codex_sessions), str(run / "data" / "codex-sessions"))
        except FileNotFoundError:
            pass  # a concurrent sweep moved them first
    shutil.rmtree(str(run / "data" / "credentials"), ignore_errors=True)


def duration_estimate(case, provider, profile):
    """Median of the most recent comparable attempts in the normal run archive."""
    history = EVIDENCE / case / provider
    durations = []
    for path in sorted(history.glob("*/result.json"), reverse=True):
        if not STAMP.fullmatch(path.parent.name):
            continue
        result, _ = cases.load_json(path)
        if (not isinstance(result, dict) or result.get("outcome") not in ("PASS", "FAIL")
                or result.get("profile") != profile or result.get("case") != case
                or result.get("provider") != provider):
            continue
        seconds = result.get("durationSeconds")
        if (isinstance(seconds, (int, float)) and not isinstance(seconds, bool)
                and 0 < seconds < float("inf")):
            durations.append(seconds)
            if len(durations) == KEEP:
                break
    return statistics.median(durations) if durations else 0


def sweep(root=None, keep=KEEP, now=None):
    """Once, before a tier's first cell. A cell killed outright never reached its
    own teardown, so its token is still on disk and its run never landed; two
    walls after its stamp it cannot be a cell of a tier in flight elsewhere, so it
    lands and its token is cleared. Cells past the newest `keep` per profile go whole -
    a running cell is still under STAGING, never among them. Tiers started
    together sweep the same cells, so a move the other got to first is done. A
    staged candidate outlives its stamp by a whole tier, so it is judged by its
    last touch instead: each cell touches it as it starts, which a live tier does
    at least once per TIMEOUT."""
    now = time.time() if now is None else now

    def stale(cell):
        began = time.mktime(time.strptime(STAMP.fullmatch(cell.name).group(1), STAMP_TIME))
        return now - began > 2 * TIMEOUT

    for orphan in STAGING.glob(CANDIDATES + "/*"):
        try:
            idle = now - orphan.stat().st_mtime > 2 * TIMEOUT
        except FileNotFoundError:
            continue
        if idle and STAMP.fullmatch(orphan.name):
            shutil.rmtree(str(orphan), ignore_errors=True)
    for cell in STAGING.glob("*/*/*"):
        if cell.is_dir() and STAMP.fullmatch(cell.name) and stale(cell):
            # The normal evidence sweep does not visit the sibling regrade archive.
            if cell.parent.parent.name == REGRADE_LANE:
                clear_credentials(cell)
            try:
                land(cell, root)
            except FileNotFoundError:
                continue
    for cells in (p for p in (root or EVIDENCE).glob("*/*") if p.is_dir()):
        stamped = sorted(p for p in cells.iterdir() if p.is_dir() and STAMP.fullmatch(p.name))
        counts = {}
        for cell in reversed(stamped):
            result, _ = cases.load_json(cell / "result.json")
            # A killed cell with no result may belong to any profile.
            profile = result.get("profile", "default") if isinstance(result, dict) else None
            if not isinstance(profile, str):
                profile = None
            counts[profile] = counts.get(profile, 0) + 1
            if counts[profile] > keep:
                shutil.rmtree(str(cell), ignore_errors=True)
            elif stale(cell):
                clear_credentials(cell)


def _claude_wrapper(run, restore_home, load_candidate):
    """Every Claude process a cell spawns execs through this. When loading the
    candidate, `--plugin-dir` holds under project-only setting
    sources, and the executable is the one thing DartClaw's skill preflight shares
    with the steps - the preflight passes no `--settings`, so a plugin registered
    there is missing and the run is refused before its first step (0.26.2).

    A Codex cell's judge step also runs on Claude, spawned under the empty HOME
    dispatch_env builds for Codex, where the CLI reports `Not logged in`; with
    `restore_home` the exec gets the operator's real HOME (and CLAUDE_CONFIG_DIR,
    if set) back, while Codex itself keeps running under the empty one."""
    real = shutil.which("claude") or "claude"
    env = ""
    if restore_home:
        config_dir = os.environ.get("CLAUDE_CONFIG_DIR")
        # `env` takes its options before any assignment, so the unset comes first.
        env = "env %s %s " % (shlex.quote("CLAUDE_CONFIG_DIR=" + config_dir) if config_dir
                               else "-u CLAUDE_CONFIG_DIR",
                               shlex.quote("HOME=" + os.environ.get("HOME", "")))
    path = run / "claude"
    # Project-only setting sources still load the login's claude.ai connectors,
    # and one awaiting auth makes the host tell the subject "This session is
    # non-interactive", which plan runs took as no user to ask (plan-asks passed
    # 4/10 with it, 10/10 without, 2026-12-08).
    plugin_arg = ""
    if load_candidate:
        plugin_arg = " --plugin-dir " + shlex.quote(str(run / "candidate" / "plugin"))
    write(path, "#!/bin/sh\nexec %s%s --strict-mcp-config%s \"$@\"\n"
          % (env, shlex.quote(real), plugin_arg))
    path.chmod(0o755)
    return path


def write_config(path, run, workspace, subject, judge, load_candidate=True, *, rollouts=False):
    """The Gate 0 run config with this run's paths substituted; `subject` and
    `judge` are {provider, model, effort} and the return is the subject's
    executable, which a failed dispatch has to name. One run carries both steps,
    so both roles are configured: `@workflow`, which every subject workflow pins,
    defaults to claude inside DartClaw rather than to agent.provider (a Codex cell
    otherwise crashes wiring an unconfigured claude provider), and `@reviewer`,
    which the tail's judge step pins. A judge on the other provider needs that
    provider declared too, or its step resolves to nothing."""
    provider, model, effort = subject["provider"], subject["model"], subject["effort"]
    executable = shutil.which(provider) or provider
    # DartClaw's own 30-minute turn ceiling, raised to TURN_TIMEOUT: exec-plan runs
    # every story and its gate in one turn (0.25.1 precedence: a step's own
    # turn_timeout, then stepDefaults, then this value; 0.24.3 read neither key
    # and capped every step at thirty minutes). Its stall watchdog only warns:
    # a subject waiting on a subagent emits nothing for minutes, and a cancel
    # there killed a spec run mid-review; TIMEOUT still bounds the cell.
    text = ("data_dir: %s\ncontainer:\n  enabled: false\n"
            "governance:\n  turn_limits:\n    turn_timeout: %d\n    stall_action: warn\n"
            "agent:\n  provider: %s\n  model: %s\n  effort: %s\n  execution: host\n"
            "providers:\n" % (run / "data", TURN_TIMEOUT, provider, model, effort))
    for name in dict.fromkeys((provider, judge["provider"])):
        wrapped = name == "claude" and provider == "codex"
        exe = (_claude_wrapper(run, wrapped, load_candidate) if name == "claude"
               else shutil.which(name) or name)
        if name == provider == "codex" and rollouts:
            exe = REPO_ROOT / "evals/codex_rollouts.py"
        text += "  %s:\n    executable: %s\n" % (name, exe)
        if wrapped:
            # DartClaw's own auth gate reads the dartclaw-workflow process's HOME
            # (the empty one dispatch_env gives a Codex cell), not the executable
            # it is configured to spawn, so it refuses "claude" before the wrapper
            # ever runs; credentials_required: false skips that gate outright and
            # leaves the login to the wrapped binary (security.md ~line 518).
            text += "    credentials_required: false\n"
        text += PROVIDER_BLOCK[name].format(request=(run / REQUEST).parent)
        if name == "claude" and load_candidate:
            text += "        - %s\n" % (run / "candidate" / "plugin")
    text += "workflow:\n  workspace_dir: %s\n  defaults:\n" % workspace
    for role, seat in (("workflow", subject), ("reviewer", judge)):
        text += ("    %s:\n      provider: %s\n      model: %s\n      effort: %s\n"
                 % (role, seat["provider"], seat["model"], seat["effort"]))
    # DartClaw's content guard uses agent.provider and has no default Codex model.
    if provider == "codex":
        text += "guards:\n  content:\n    model: %s\n" % model
    write(path, text)
    return executable


def ready_profile(name, providers=()):
    """Check all requested seats before a tier can charge its first working host."""
    profile = cases.load_profile(name)
    judge = profile.get("judge") if isinstance(profile, dict) else None
    subjects = profile.get("subject") if isinstance(profile, dict) else None
    for role, seat in [("judge", judge)] + [
            (p, subjects.get(p) if isinstance(subjects, dict) else None) for p in providers]:
        if (not isinstance(seat, dict)
                or (role == "judge" and seat.get("provider") not in cases.PROVIDERS)
                or not all(isinstance(seat.get(k), str) and seat[k].strip()
                           for k in ("model", "effort"))):
            raise ValueError("profile %r has no usable %s provider, model and effort" % (name, role))
    if "claude" in providers:
        pins = subjects["claude"].get("roles", {})
        if not isinstance(pins, dict) or any(
                not re.fullmatch(r"[a-z][a-z-]*", role)
                or not (REPO_ROOT / ROLES / "claude" / (role + ".md")).is_file()
                or not isinstance(pin, dict) or set(pin) != {"model", "effort"}
                or not all(isinstance(v, str) and re.fullmatch(r"[\w.-]+", v) for v in pin.values())
                for role, pin in pins.items()):
            raise ValueError(f"profile {name!r} has invalid Claude role pins")
    unavailable = preflight([*providers, judge["provider"]])
    if unavailable:
        raise ValueError(unavailable)
    return profile


def preflight(providers):
    """Everything that stops this cell, or '' - all at once, because fixing one
    name at a time costs a staging round trip per name."""
    missing = sorted(set(t for t in ("git", "dartclaw-workflow") + tuple(providers)
                         if not shutil.which(t)))
    absent = sorted(set(str(CREDENTIALS[p]) for p in providers
                        if p in CREDENTIALS and not CREDENTIALS[p].is_file()))
    return "; ".join(["%s: %s" % (label, ", ".join(names))
                      for label, names in (("unresolved on PATH", missing),
                                           ("missing subscription credential", absent))
                      if names])


def dartclaw_binary():
    """{path, version, error} of the `dartclaw-workflow` dispatch resolves, once
    per tier: no cell recorded which binary ran, so diagnosing a DartClaw race
    meant reconstructing it. An unreadable version is recorded, never raised -
    preflight owns refusing a missing binary."""
    path = shutil.which("dartclaw-workflow")
    if path is None:
        return {"path": None, "version": None, "error": "unresolved on PATH"}
    try:
        done = subprocess.run([path, "--version"], text=True, timeout=30,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        return {"path": path, "version": None, "error": "%s: %s" % (type(exc).__name__, exc)}
    version = done.stdout.strip()
    if done.returncode or not version:
        return {"path": path, "version": None, "error": "exit %d: %s" % (
            done.returncode, (done.stderr.strip() or "no output"))}
    return {"path": path, "version": version, "error": None}


def scratch_home(run):
    """run/home with symlinks to the real HOME's LOGIN_PATHS and nothing else."""
    real, home = Path(os.environ.get("HOME") or Path.home()), run / "home"
    for rel in LOGIN_PATHS:
        if (real / rel).exists() and not (home / rel).exists():
            (home / rel).parent.mkdir(parents=True, exist_ok=True)
            (home / rel).symlink_to(real / rel)
    return home


def dispatch_env(run, provider, scratch=False):
    """The operator's own for Claude, whose login resolves from it while its
    setting sources keep the rest out, except HOME for a `scratch` cell and SHELL
    for every cell: bash, because the Bash tool follows it and zsh differs on
    `echo ===` and unmatched globs. Not for Codex: DartClaw builds the
    CODEX_HOME it pins by mirroring the operator's ~/.codex plugin tables, so a Codex cell gets
    an empty HOME and the candidate it registered stands alone. The judge step's
    `claude` spawn still needs the operator's real environment, which is what
    _claude_wrapper restores for that one process."""
    if provider != "codex":
        env = dict(os.environ, SHELL="/bin/bash")
        if scratch:
            env["HOME"] = str(scratch_home(run))
        return env
    env = dict((key, os.environ[key]) for key in ENV_KEYS if key in os.environ)
    env["SHELL"] = "/bin/bash"
    env["HOME"] = str(run / "home")
    env["CLAUDE_CONFIG_DIR"] = env["CODEX_HOME"] = str(run / "provider")
    return env


def dispatch(run, provider, config, name, workspace, variables):
    """The cell's one DartClaw run, retaining stdout, stderr, and exit code.
    --inline is load-bearing: without it DartClaw works in a worktree under
    workspace/.dartclaw/worktrees/<uuid> and the artifacts never reach the
    workspace the evaluator reads. The tail's steps read `variables` through
    --var; a bash step's environment is allowlisted down to PATH and its
    neighbours, so a path cannot reach the checks step any other way."""
    case = Path(str(variables.get("case_dir", ""))).name
    env = dispatch_env(run, provider, case in HOME_PROBING_CASES)
    if provider == "claude" and case == "clarify-product":
        # Remove when DartClaw releases the turn after the Roadmap worker finishes.
        env["CLAUDE_CODE_DISABLE_BACKGROUND_TASKS"] = "1"
    command = ["dartclaw-workflow", "--config", str(config), "run", name,
               "--inline", "--force", "--json", "--approvals", "auto"]
    for key, value in variables.items():
        command += ["--var", "%s=%s" % (key, value)]
    timed_out = False
    with (run / "stdout.jsonl").open("wb") as out, (run / "stderr.log").open("wb") as err:
        if case:
            print("running %s/%s: %s" % (case, provider, run), flush=True)
        try:
            done = subprocess.run(command, cwd=str(workspace), env=env,
                                  stdout=out, stderr=err, timeout=TIMEOUT)
            code = done.returncode
        except subprocess.TimeoutExpired:
            timed_out, code = True, 124
            err.write(("timed out after %ds\n" % TIMEOUT).encode("utf-8"))
    write(run / "exit.json", json.dumps(
        {"command": command, "exitCode": code, "timedOut": timed_out}, indent=2) + "\n")
    return {"exitCode": code, "timedOut": timed_out}


def stage_diff(run, workspace):
    """Return changed and added-or-modified paths and retain diff.patch.

    Compare against the fixture commit to include work the subject committed.
    The private index includes new subject files and leaves staged caller
    changes visible to the oracles.
    """
    base = read_text(run / "fixture-head.txt").strip() or "HEAD"
    try:
        planted = json.loads(read_text(run / "dirty-baseline.json") or "{}")
    except ValueError:
        planted = {}
    untouched = set(rel for rel, digest in planted.items()
                    if (workspace / rel).is_file() and _digest(workspace / rel) == digest)
    with tempfile.TemporaryDirectory(dir=run) as tmp:
        index = Path(tmp) / "index"
        original = workspace / git(workspace, "rev-parse", "--git-path", "index").strip()
        if original.is_file():
            shutil.copyfile(original, index)
        env = dict(os.environ, GIT_INDEX_FILE=str(index))

        def snapshot(*args):
            return git(workspace, *args, env=env)

        snapshot("add", "-A", "--", ".", ":!.dartclaw")
        # Force only the review reports in. Other ignored scratch once added
        # 27 MB of probe data to one cell's diff.
        if any(p.is_file() for p in (workspace / REPORTS).rglob("*")):
            snapshot("add", "-f", "--", REPORTS)
        changed = sorted(p for p in snapshot("diff", "--cached", base, "--name-only").splitlines()
                         if p and p not in untouched)
        touched = sorted(line.rsplit("\t", 1)[-1] for line in
                         snapshot("diff", "--cached", base, "--name-status").splitlines()
                         if line and line[0] in "AM" and line.rsplit("\t", 1)[-1] not in untouched)
        # A planted report may quote the right answer before the subject acts.
        write(run / "diff.patch", snapshot("diff", "--cached", base, "--", ".",
                                           *[":(exclude,literal)" + p for p in sorted(untouched)]))
    return changed, touched


_ADDED_TEXT_HUNK = re.compile(
    r"diff --git a/(?P<path>[a-zA-Z0-9._/-]+) b/(?P=path)\n"
    r"new file mode 100(?:644|755)\n"
    r"index 0+\.\.[0-9a-f]+\n"
    r"--- /dev/null\n"
    r"\+\+\+ b/(?P=path)\n"
    r"@@ -0,0 \+1(?:,\d+)? @@\n"
)
_ADDED_TEXT_MARKER = "[Added text in artifacts]\n"


def compact_judge_diff(diff, artifacts):
    """Keep new-file headers and use the artifact once when the hunk is identical."""
    return _rewrite_judge_additions(diff, artifacts, compact=True)


def expand_judge_diff(diff, artifacts):
    """Recover the original hunk for validating quotes with Git's plus markers."""
    return _rewrite_judge_additions(diff, artifacts, compact=False)


def _rewrite_judge_additions(diff, artifacts, compact):
    sections = re.split(r"(?m)(?=^diff --git )", diff)
    for index, section in enumerate(sections):
        headers = _ADDED_TEXT_HUNK.match(section)
        if not headers:
            continue
        text = artifacts.get(headers["path"], "")
        if not text.endswith("\n") or "\r" in text:
            continue
        hunk = "".join("+" + line + "\n" for line in text[:-1].split("\n"))
        if len(hunk) <= len(_ADDED_TEXT_MARKER):
            continue
        original, replacement = ((hunk, _ADDED_TEXT_MARKER) if compact
                                 else (_ADDED_TEXT_MARKER, hunk))
        if section[headers.end():] == original:
            sections[index] = headers[0] + replacement
    return "".join(sections)


def changed_text(workspace, touched):
    """(path -> content for every text file the diff adds or modifies, [omission]).
    A file that does not decode as UTF-8, or is over MAX_ARTIFACT_BYTES, is left
    out and reported in the second list instead: the judge still sees the subject
    wrote it, no probe output balloons the payload, and the reason stays out of
    the artifacts - a note the harness wrote is not material a judge may quote to
    ground a PASS."""
    artifacts, omitted = {}, []
    for rel in touched:
        path = workspace / rel
        if not path.is_file():
            continue
        size = path.stat().st_size
        if size > MAX_ARTIFACT_BYTES:
            omitted.append({"path": rel, "bytes": size,
                            "reason": "over the %d-byte artifact cap" % MAX_ARTIFACT_BYTES})
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            omitted.append({"path": rel, "bytes": size, "reason": "not UTF-8 text"})
        except OSError:
            continue
        else:
            if text:
                artifacts[rel] = text
    return artifacts, omitted


def _lines(path):
    for line in read_text(path).splitlines():
        if line.strip():
            try:
                yield json.loads(line)
            except ValueError:
                continue


def run_record(stdout_path):
    """Run id, declared steps and their outputs, steps reached in order, and
    the success reported by each step's completion event."""
    run_id, steps, seen, completed = None, [], [], {}
    for event in _lines(stdout_path):
        kind = event.get("type")
        if kind == "run_started":
            run = event.get("run") or {}
            run_id = run.get("id")
            steps = [(s.get("id"), sorted((s.get("outputs") or {}).keys()))
                     for s in (run.get("definitionJson") or {}).get("steps", [])]
        elif kind in ("task_status_changed", "workflow_step_completed") and event.get("stepId"):
            step_id = event["stepId"]
            seen.append(step_id)
            if kind == "workflow_step_completed":
                completed[step_id] = event.get("success")
    return run_id, steps, seen, completed


def run_context(run, run_id=None):
    """Declared outputs and per-step metadata, which stdout.jsonl does not carry.
    By run id wherever the caller holds one, so a data dir that comes to hold a
    second record (a resume, a nested run) cannot have another run's outputs
    weighed as this one's; the checks step alone reads this mid-run, before any
    event has named the id, and falls back to the newest record that parses."""
    runs = run / "data" / "workflows" / "runs"
    for path in ([runs / run_id] if run_id else
                 sorted(runs.iterdir(), reverse=True) if runs.is_dir() else []):
        try:
            return (json.loads((path / "context.json").read_text(encoding="utf-8"))
                    or {}).get("data") or {}
        except (OSError, ValueError):
            continue
    return {}


# What a missing, unfinished or malformed tool record raises out of
# `step_turns`. An oracle maps these to ORACLE_EVIDENCE_UNAVAILABLE.
TRACE_ERRORS = (OSError, ValueError, KeyError, TypeError, AttributeError)


def step_traces(run, step):
    """One trace per prompt, in order, from this step's session only."""
    session = run_context(run)["%s.sessionId" % step]
    if not isinstance(session, str) or not session:
        raise ValueError("%s has no session ID" % step)
    record = json.loads((run / "data/standalone/execution.json").read_text(encoding="utf-8"))
    matching = [trace for trace in record["traces"].values() if trace["sessionId"] == session]
    if not matching:
        raise ValueError("%s session has no trace" % step)
    return session, sorted(matching, key=lambda trace: trace["startedAt"])


def step_turns(run, step):
    """Claude tools only. Absence and order require complete records."""
    session, traces = step_traces(run, step)
    turns = []
    for trace in traces:
        if trace["provider"] != "claude":
            raise ValueError("%s needs Claude tool traces, found %s" % (step, trace["provider"]))
        recorded = trace["toolCalls"]
        if (not trace["endedAt"] or trace["toolCallsTruncated"] is not False
                or not isinstance(recorded, list) or len(recorded) != trace["toolCallCount"]):
            raise ValueError("%s tool trace is incomplete" % step)
        turns.append(recorded)
    return session, turns


def step_tool_calls(run, step):
    """(session id, [tool call]) for one Claude step in call order, across its
    turns; raises as `step_turns` does."""
    session, turns = step_turns(run, step)
    return session, [call for turn in turns for call in turn]


def step_outputs(context):
    """([settled step id], {declared output name: what a step wrote}). DartClaw
    writes `<id>.status` for every step it settles, which is what names the ids;
    a declared output name is bare, so anything dotted is per-step bookkeeping and
    anything `_`-prefixed is DartClaw's own - neither is the subject's work, and
    the second half is material a judge may quote to ground a PASS."""
    settled = [key[:-len(".status")] for key in context if key.endswith(".status")]
    return settled, dict((key, value) for key, value in context.items()
                         if "." not in key and not key.startswith("_"))


def _retained(run, *parts):
    """A DartClaw record under `data/`: 0.27.1 moved the per-session records into
    `data/standalone/`, and cells retained before that keep the legacy path."""
    current = run.joinpath("data", "standalone", *parts)
    return current if current.exists() else run.joinpath("data", *parts)


def session_cost(run, *session_ids):
    """Sum DartClaw's ledger once per session. A missing row or price is unknown."""
    if not session_ids or not all(session_ids):
        return None
    try:
        kv = json.loads(_retained(run, "kv.json").read_text(encoding="utf-8"))
        rows = [json.loads(kv["session_cost:%s" % sid]["value"]) for sid in set(session_ids)]
        if not all(isinstance(row, dict) for row in rows):
            return None
    except (OSError, ValueError, KeyError, TypeError):
        return None

    def total(key):
        for row in rows:
            if row.get("pending_accounting_turn_id") or row.get("token_usage_complete") is False:
                return None
            if key == "estimated_cost_usd" and "cost_reported_turn_count" in row:
                if not row.get("turn_count") or row["cost_reported_turn_count"] != row["turn_count"]:
                    return None
        values = [r.get(key) for r in rows]
        return sum(values) if all(isinstance(v, (int, float)) for v in values) else None

    return {"input": total("input_tokens"), "output": total("output_tokens"),
            "cacheRead": total("cache_read_tokens"), "cacheWrite": total("cache_write_tokens"),
            "effective": total("effective_tokens"), "estimatedUsd": total("estimated_cost_usd")}


def session_dialogue(run, session_id):
    """One step's assistant messages and subsequent user prompts in session order."""
    messages = []
    follow_ups = []
    if not session_id:
        return messages, follow_ups
    path = _retained(run, "sessions", str(session_id), "messages.ndjson")
    initial_prompt_seen = False
    for record in _lines(path):
        role = record.get("role")
        content = record.get("content")
        if role == "assistant" and isinstance(content, str):
            # The outcome reason can claim an action missing from the visible reply.
            messages.append(re.sub(r"(?s)<step-outcome>.*?</step-outcome>\s*$", "", content).rstrip())
        elif role == "user":
            if initial_prompt_seen and isinstance(content, str):
                text = _follow_up_text(content)
                if text:
                    follow_ups.append({"afterReplies": len(messages), "text": text})
            initial_prompt_seen = True
    return messages, follow_ups


def _follow_up_text(content):
    # DartClaw sends the output finalizer in the user role of the same session.
    if content.startswith("Serialize the work already completed in this conversation into one "
                          "execution envelope.\nReturn the envelope itself as the root JSON object."):
        return ""
    return re.split(r"\n\n## (?:Step Outcome Protocol\n\nEnd your final response with |"
                    r"Declared Outputs\n\nThis step must determine:|"
                    r'Required Output Format\n\n"[^"\n]+"\n\n)',
                    content, maxsplit=1)[0].rstrip()
