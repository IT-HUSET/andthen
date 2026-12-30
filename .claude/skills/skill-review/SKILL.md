---
description: Review a skill bundle, a prompt-like file (`AGENTS.md`, a guideline, an agent definition), or a change to them for conflicts, text past its allowance, and dropped parsed contracts, returning findings, a branch ledger, and a ship-ready verdict; `--fix` rewrites from the ledger. Trigger on 'review this skill change', 'is this AGENTS.md lean', 'tighten this prompt'.
argument-hint: "[--fix] [--output-dir <path>] <skill directory, prompt-like file, or a change to them>"
---

# Skill Review

Reviews what a prompt's text makes the model do and what it costs.
Frontmatter validity is the host validator's job.

## Input

`$ARGUMENTS` minus flags, and the request around it, name the scope: a skill bundle, one or more prompt-like files (an instruction file, a guideline, an agent definition, an output style, a task-start document), or a change to them, such as a diff, a commit range, or the working tree's edits.
Read the working tree as it stands, because that is what the next commit ships.

- `--fix` rewrites the scope from the branch ledger, and a direct imperative in the request ("tighten", "rewrite") counts as `--fix`.
  Only it edits.
  After the review, read [`fix.md`](references/fix.md) and follow it.
- `--output-dir <path>` writes the report there as `skill-review-<stem>.md`, or `skill-review-<stem>-fix.md` under `--fix`.
  Without it the report prints inline.

## Rules

- Start each subagent with no inherited conversation history.
- Read [`SKILL-AUTHORING-GUIDELINES.md`](../../../docs/SKILL-AUTHORING-GUIDELINES.md) (the guideline) whole before the review.
  It is the rubric, and every finding cites its rule.
- When the scope holds a shipped skill or a shared reference, read [`SKILL-CONTRACTS.md`](../../../docs/SKILL-CONTRACTS.md) (the contracts) whole.
- The loaded path is the files one load pays for: a bundle's `SKILL.md`, every reference it names, and `agents/openai.yaml`, or a file plus what it pulls in on the same turn.
- Findings and the ledger cover the scope, judged in its loaded path.
  For a change, the scope is the changed text, removed lines included.
- `../../../plugin/references/review-calibration.md` owns the Anti-Leniency Protocol, Scope Discipline, the Structured Finding Contract, and the Findings Filter, so a remediation reader parses this report like any other.
  The Critic posture in `../../../plugin/references/lens-adversarial.md` is the finding pass.
- Collect the Project Rules Context per `../../../plugin/references/intent-and-rules-context.md`, including what the `Decisions` document records on the scope and the surfaces a parsed contract's reader lives in: README sections, tests, eval cases, Key Dev Commands.
- The size ledger is `wc -c` per loaded file, their sum, and how often that text loads: a skill when it fires, an instruction file or guideline every turn, an agent definition every spawn, a task-start document nearly every run.
  It is the only size claim, so "too long" without its numbers is no finding.
- A task-start document (`LEARNINGS.md`, `DECISIONS.md`) is data.
  Review it for Duplication, Sediment, and each entry's truth against the code and the current skills.

## Review

### 1. Conflict audit

Audit conflicts across the loaded path, the project instruction file, and the host prompt.

### 2. Critic pass

Attack the scope against the guideline.
Search the shipped surface and the project's docs for each rule the scope states, because a paraphrase of a rule stated elsewhere is Duplication however well each copy reads.
Each finding names the span (file and line), the guideline rule it fails, and what the model does differently because of it.
A two-readings finding names both readings and the result of each.

### 3. Branch ledger

Build the guideline's § Branch ledger, including its comparison in both directions for a change.
Give each branch and aspect its span, skeleton section on a bundle and allowance verdict.
For each cut record the characters freed, whether it held a what or a how (the guideline's § What, not how), and what the guideline's § Cuts asks of that kind, or mark it `decision`.
Mark an added instruction without a cause `no cause`.
Where the contracts cover the file, mark `design change` an instruction that waits for one and a concept a change adds without the maintainer's yes in the request or a recorded decision, and `–` an instruction that serves no line.
Name in the row any requirement or finding that asks for a `no cause` instruction.
Where that requirement's source records that the user kept the instruction against the Decision Rule, the mark is `decision`.
Grade text past its allowance as a finding only when a change adds it, it is a truism, or the guideline's `What no longer belongs` catalogue names it.

### 4. Leading-word probe

Probe every cut to a leading word in one run of `python3 scripts/cold-probe.py <prompt-file>`, the prompt under `.agent_temp/`, carrying none of the target's text and asking per term `recognised: yes | partly | no` and the behaviour it implies.
The script loads no instruction file, so the answer is not borrowed from rules that already define the term.
A recognised term replaces the span, keeping what the project adds beyond the probe's answer; otherwise the span stays.
Without the `claude` CLI, probe with a no-tools subagent (the installed `worker` role agent when available, else a generic subagent on the session's model and effort).
A term its loaded instructions or skill descriptions name cannot be probed cold there and keeps its definition.

### 5. Filter

Run the Findings Filter as Devil's Advocate over the scope: does the span fail the rule, does the model do worse because of it, and is the severity the one below?
Withdraw a finding whose fix would add an instruction without a cause, because the guideline holds a review finding's sentence to the test of any added one.
For a finding that a change's cut lost behaviour, name the what that is gone, the keeper the cut relies on and the run path where it fails, because a cut whose commit message names no decision claims a keeper.
Report the `Filter summary` line and each withdrawal's falsifier.

### Severity and readiness

- CRITICAL – an instruction conflict, or a parsed contract dropped, broken, or contradicted: a dispatch naming a skill or argument that does not exist, a parsed token misspelt.
- HIGH – in what a change adds: text past its allowance, an instruction marked `no cause`, an instruction or concept marked `design change`, a paraphrase of a rule stated elsewhere, an instruction with two readings, an instruction in a shared reference that only some of its skills need.
  In a rewrite: a behaviour change without an authorizing decision, or a cut whose keeper fails on an affected path.
  Anywhere: a skill that disagrees with its contract, a trigger-surface defect, a phase without a gate, a procedure at a dispatch site.
- MEDIUM – in text no change adds: a concept the skill meets its purpose without, a rule paraphrased across files, a truism or catalogue span, an instruction with two readings, text in the wrong file by the file rule.
  Anywhere: a rule against the model's default without its reason, data in running prose, a step or rule whose three or more instructions run as one paragraph, a task-start document entry no longer true.
- LOW – a paragraph carrying several concerns, a packed sentence, a source line holding more than one sentence, a leading word not reused, a missing table of contents, an unqualified tool name.

The readiness line is `Blocked` on any CRITICAL, else `Needs Fixes` on any HIGH or three or more MEDIUM, else `Ready`.
It names the host validator the target still has to pass (`claude plugin validate` inside a Claude Code plugin, the loose-skill installer when the project ships one) or says none applies.

**Gate**:

- every loaded file is in the size ledger;
- the conflict audit has a result;
- every branch, aspect and concept has its row, as does each instruction removed, replaced or added, including changes in scope;
- the size ledger names, for each file a change grew, the rows or the reshape behind the growth;
- every leading-word cut carries its probe result;
- every surviving finding carries `Class:` and `Routing:`.

The following always route `Note`, each with its fix written as `SURFACED: <what> – <what would resolve it>`:

- A change to a parsed contract.
- A move that changes a registration.
- A skill that disagrees with its contract, or an instruction or concept marked `design change`.
- A `no cause` instruction a requirement asks for, because cutting it fails that requirement.

## Output

After the readiness line, the size ledger names each proposed cut and its saving, even on `Ready`.
Then report the conflict audit, the findings in the contract's shape, the branch ledger, the `Filter summary`, and `Critic Coverage`.
Under `--fix`, add every item of the gate in `fix.md`.
