# Project Learnings

<!-- Traps only, one bullet each: `- **<title>** – <trap + fix>`. Admit a trap only if the code
     and git history don't carry it, it outlives the current initiative, and a frontier model
     doesn't know it or it was made here more than once anyway; an initiative-only trap goes in
     that initiative's PRD, plan, or FIS. Where a lint rule, type, or test could catch the trap,
     the fix names that check, because a red check is enforced and a bullet is not. Before
     appending, check for a reworded duplicate. Delete an entry once a check encodes it. -->

## Agent Workflows

- **Read-only subagents still edit source** – after a read-only fan-out, expect changes only under `.agent_temp/`; diff the tree and confirm provenance before restoring anything.
- **Claude Code's `isolation: "worktree"` is unreliable** – ignored for team agents; for subagents it branches from the default branch (0.x `main` here), returns no path or branch, and blocks `git reset --hard`. Create worktrees yourself from the current branch, and enter one with `EnterWorktree`, since `cd` moves only Bash.
- **Read a spawned role's tier back before claiming it** – `agentType` in `~/.claude/projects/<project>/<session>/subagents/*.meta.json` and the transcript's per-turn `effort`; an `Effort:` line in the prompt does nothing.
- **A Skill call runs the installed plugin, never the working tree** – to try edited skill text outside the eval harness, copy `plugin/` to scratch and give a subagent the skill by absolute path, in a detached throwaway worktree of the target.
- **A `plan.json` on disk does not mean a plan run** – every FIS has one, one-story specs included; branch on what the argument names or on the plan's story count.
- **Claude Code's connector notice suppresses `plan`'s requirement round** – when a claude.ai connector awaited sign-in, `plan`'s then-`plan-asks` criterion measured 8/20 asking without the Rules line and 15/15 with it (`fc2dd5d0`).
  The eval wrapper's `--strict-mcp-config` hides the notice from today's standalone `plan-asks` case, so re-measure without the flag before cutting the line.
- **Reviewers re-raise cuts without the keeper ledger** – two later reviews flagged cuts the `5e71d014` sweep's ledger accounted for.
  Keep the ledger in `.agent_temp/` until the branch merges and hand it to every reviewer of that branch.

## Eval harness (DartClaw)

- **A missing session can mean redaction** – DartClaw 0.31.0 dropped the provider session ID after seeing a fake Authorization header or even `HANDOFF_SECRET: pass`. Use a synthetic local password and a neutral criterion ID to test redaction.
- **Codex can fail to spawn in ephemeral sessions** – DartClaw 0.29.1 defaults to ephemeral threads.
  Codex 0.177.4 reports `collab spawn failed` with `no rollout found` when it tries to copy an unsaved conversation.
  Start the subagent without inheriting the conversation.
  A hook warning alone can accompany a successful launch.
- **A subject that says it "can't take answers" read it from the host, not the skill** – grep the subject transcript under `~/.claude/projects/*<cell-stamp>-workspace/` for host-injected text before rewording a skill.
  An MCP auth notice ("This session is non-interactive") failed the then-`plan-asks` criterion in the `plan` case 6/10 before the wrapper got `--strict-mcp-config` (`22719fa5`).
  Retained cell dirs keep three runs per case, so count outcomes over the transcripts.
- **A `format: path` output resolves from uncommitted worktree changes** – an executor commits its story before returning, so the resolver finds nothing left; execution workflows return completion as `format: text`.
- **The structured-output extraction turn allows two turns and no tools** – a schema field the model must compute (git tree hashes, changed paths) fails the step; ask only for what the run already said.
- **An earlier pass is a baseline only for a criterion it graded** – `exec-plan-worktree`'s `WORKTREE_VERIFICATION_SCOPE` was blamed on fc89f022 against Nov 2026 passes that predate the criterion; it had failed every run since 1.4.0 added it. Check the case's history (`git log -- evals/cases/<case>`) before attributing, and A/B the suspect from a detached worktree with its `plugin/` change reverted.

## Process & Tooling

- **A skill rename is gated only for `/andthen:` sigils in four docs** (`audit-cookbook.py`) – `rg` the bare old name across the repo and diff each `Trigger on` clause against its predecessor's.
- **`git grep` skips untracked files** – a FIS proof over a file the story creates fails, and an `! git grep` absence check passes vacuously, until the commit; use `rg`, or `git add -N` in a throwaway `GIT_INDEX_FILE`.
- **`agent-browser screenshot --full-page` writes a file named `--full-page`** – put an absolute screenshot path before `--full`; the daemon's working directory is not yours.
- **A rules or prompt rewrite checked against a kept-span list loses every rule outside the list** – the 1.1.0 critical-rules tightening proved its chosen sentences survived and silently dropped six rules, subagent naming among them. Before shipping a rewrite, list each removed rule or clause from `git diff` and name where it now lives or why it goes.
- **The Bash tool's shell is zsh on macOS** – a word starting with `=` expands as a command path (`echo =====` fails and drops the rest of a `;` chain), and an unmatched glob aborts the call; quote separators and globs: `echo '---'`, `--include='*.py'`.
