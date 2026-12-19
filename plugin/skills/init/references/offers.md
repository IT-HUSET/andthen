# Offers

The procedures behind Step 4.

## Role agents

Compare what is installed at both levels, for the hosts in play, against the templates.
Name each differing file and ask before replacing it.
With nothing installed, ask the level:

- **User** – a personal default across projects: `agents/` under `$CLAUDE_CONFIG_DIR` / `$CODEX_HOME` / `$COPILOT_HOME`, defaulting to `~/.claude` / `~/.codex` / `~/.copilot`.
- **Project** – `.claude/agents/`, `.codex/agents/`, `.github/agents/`, sharing the pins with the team.
  Copilot also loads `.claude/agents/`, whose Claude model aliases it cannot use; the `.github/agents/` file of the same name takes precedence.

Create nothing under a host whose home directory is absent.
Definitions load at session start, so the roles take effect next session.

## Project rules

Adopt into the project instruction file by default, so the policy travels with the checkout into CI and containers.
An existing policy – custom, referenced, or a copy of the template – is replaced only when the user asks for an update, with the diff shown first.

**Adopt** – place the guideline body in the root instruction file (`AGENTS.md` in the shared layout, never the thin `CLAUDE.md`) under its own `# Critical Rules and Guardrails` heading.
Rewrite only from that heading to the next heading, of any level, that is not one of the guideline's own, so surrounding content and customizations survive.
A symlinked instruction file is never written through: report it and stop, since the target lives outside the project.

**Skip** – add the standalone marker `<!-- AndThen critical rules: skipped -->` to each owning instruction file where adoption was declined (`AGENTS.md` alone in the shared layout).

After placing a rules block, tell the user its rules are defaults to read through and change or delete, and for the project file name those least likely to fit what Step 1 found.

**Gate**: Project policy adopted, preserved, or explicitly declined.

## Personal rules

User-level rules take the same bounded block and read-through note in each host's user instruction file, in the same home as the role agents above; skip an absent home.
Copilot's is `copilot-instructions.md`.

**Gate**: only requested personal configuration changed.

## Conversation style

Conversation style is independent of rules adoption: configure it from `concise-critical.md` for the requested hosts only.

- **Claude Code**: the installed plugin registers `<plugin-name>:concise-critical`; otherwise copy the style to the host's `output-styles/` and use `concise-critical`.
  Merge `outputStyle` into user `settings.json`, preserving other keys; report a project setting that shadows it.
- **Codex**: put the style body below its frontmatter into top-level `developer_instructions` in user `config.toml`, above the first table header.
  Preserve existing instructions and other settings.
- **Copilot**: it has no style setting, so put the style body below its frontmatter into user `copilot-instructions.md` between `<!-- andthen-style -->` and `<!-- /andthen-style -->` markers, replacing that block on a re-run.

Never replace an existing style choice or rewrite an unparseable configuration.
Tell the user configuration changes take effect next session.

**Gate**: only requested personal configuration changed.

## Sub-project instruction files

For each sub-project taken up, generate a lightweight agent instruction file: the sub-project's name and description, its key development commands (inline table), and any conventions that differ from the root.

Mirror the root file choice – `CLAUDE.md`, `AGENTS.md`, or both.
Both uses the same thin-import pattern.
`@` paths resolve relative to the importing file, so the sub-project `CLAUDE.md` imports its sibling `AGENTS.md`.

Update the root `Key Dev Commands` document (**Project Document Index**), if created, with per-sub-project sections.
