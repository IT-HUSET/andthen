# Skill-Authoring Guidelines

- [Skill contracts](SKILL-CONTRACTS.md) define what every skill must do.
- `SKILL.md` and the files it loads implement that behaviour.
- [Testing Strategy](TESTING-STRATEGY.md) § Promises and Their Proof maps each promise an eval proves to its evidence.

## The one test

Apply this test when writing or reviewing skills, references, agent definitions, instruction files and output styles.
For models and effort, see `docs/ROLE-PINS.md` and `docs/MODEL-EFFORT-SELECTION-GUIDE.md`.

**Would the agent achieve the intended outcome without this line?**
If yes, omit a proposed line or remove existing text under § Branch ledger.
In doubt, omit a new line unless failure would be destructive.

Keep what only the author knows about the product, audience, environment, quality bar, contracts and judgment calls.
Give a reason in one clause only where a rule overrides the model's default.

### What, not how

Sort each instruction before judging its words, because the two kinds have different bars.

| Kind | Holds | Bar for a cut |
|---|---|---|
| **What** | Purpose, outcome and gate; a person's decisions; authority and guards; dispatches; parsed contracts; project facts; a rule against the model's default; a `plugin/README.md` promise | Shorten, never lose; withdrawing it is a named decision |
| **How** | Technique, checklists of common craft, order that protects nothing, planning scaffolds, rationale for a default, a case the general rule decides, an off-path case short of a destructive guard | Goes once the outcome, gate or guard it served stands on that path |
| Unsure | – | Keep, shortened |

Where the table leaves doubt, text is how when removing it changes neither which files are written nor a parsed contract, and no question, dispatch, stop or report line, on any path.
Method written for today's model becomes a ceiling for the next one.

### What no longer belongs

- **Pressure language** and hedges distort requirements.
  Reserve emphasis for a tested fix to one underweighted instruction.
- **Thinking scaffolds** and requests to show reasoning.
  Set depth through effort.
- **Step choreography** for judgment or host mechanics.
  Prescribe a sequence only where one order alone is safe.
- **Prohibitions** without a constraint or reproduced failure to explain them.
  State the desired behaviour and check.
- **Anchoring examples** except several varied, labelled illustrations of a format-sensitive output.
- **Numeric output shaping** and brevity reminders.
  State the audience and outcome.
- **Fossils** such as retired-model workarounds, unenforced rules and periodic reminders.
- **Update suppressors** that silence progress.
- **Ask-first reflexes** on safe actions.
  Define done and reserve confirmation for destructive, irreversible, external or scope-expanding acts.
- **Verification nagging** about routine checks.
  Dispatch fresh reviewers for independent checks, periodically on long builds.
- **Host rules**, repository summaries, truisms and grader coaching.

## Writing

State the outcome, constraints and evidence of success.
Make the scope explicit and resolve readings that would yield different actions.
Preserve deliberate discretion without adding steps, thresholds or examples.

- **Leading words** – reuse one familiar term verbatim per concept.
  Retain definitions unless the cold probe in the `skill-review` skill recognises the term.
  Then keep only what the project adds.
  Coin a term only if plain words fail.
- **Gates** – end each phase on observable evidence.
  Remove a gate that repeats its step.
  Sharpen the current gate first and hide later phases behind a fresh subagent only if runs rush ahead.
- **Dispatch** – name the skill the subagent invokes, arguments it cannot derive and the return shape the caller parses.
  Describe the target in words.
  Pass only actual switches (`--fix`, `--quick`, `--auto`) as flags.
  The loaded skill is the **Single Authority** on procedure and any mode or lens derived from the target.
  Tell GPT explicitly when to dispatch in parallel.

Keep one concern per paragraph and one rule per sentence, including its reason where needed.

- Write instructions as plain commands and definitions as statements.
  Name the actor unless it is the reader.
  Give each sentence one condition and action.
- Split prose with two or more of `:`, `;` and ` – `.
  Remove filler while preserving bindings and leading words.
  Contrast only a failure a recorded run produced.
- Reflow edited paragraphs and bullets to one sentence per source line.
  Name the subject of each sentence or merge dependent fragments.
- Give three or more instructions or parallel items a lead line and one bullet each.
  Number ordered items and separate adjacent lists at the same indent with prose.
- List lookup data by key.
  Use phrases in tables (`tests/test_table_legibility.py` caps cells at 200 chars).
- Bind shared names once (“`Learnings` and `Tech Debt` are Project Document Index entries”), then use them bare.
- Reuse tested vendor snippets verbatim only in instruction files and output styles.
- Name the model each mitigation targets and re-audit prompt-like files at every model release.

## Skills

A skill is a folder – `SKILL.md` plus optional references and scripts – that an agent discovers by its description and loads on demand.

| Item | Loads | Limit |
|---|---|---|
| `name`, `description` | Every turn, every installed skill | Name 1–64 chars, lowercase, hyphens, matching the directory; description 1,024 chars |
| All descriptions | Every turn | Codex: 2% of the window, or 8,000 chars when unknown |
| Body | On trigger, then stays | Under 500 lines, under 5k tokens |
| References, scripts | On explicit read or run | One level deep; a table of contents past 100 lines |
| Instruction files | Every turn | Codex `AGENTS.md` chain 32 KiB; `CLAUDE.md` under 200 lines |

Put standing rules and anything needed late in a long run early because compaction retains only the first 5,000 tokens per re-attached skill and 25,000 in total.
The body loads once, so use hooks for compulsory actions.

### Frontmatter

- Codex reads `agents/openai.yaml` and derives the `/command` from the directory.
- Omit `model`, `effort`, `disable-model-invocation` and `user-invocable` from shipped skills (`docs/DECISIONS.md`).
- Pair `context: fork` with `agent` only for an actionable task that can run without conversation history.
- `allowed-tools` grants pre-approval without sandboxing.

### Description – the trigger surface

Agents see only the description before triggering.
Codex trims the end, then drops skills over budget.
`tests/test_surface_budget.py` caps shipped descriptions at 400 chars.

- State what the skill does, when it applies and its inputs in users’ words.
  Put the trigger first.
  Avoid first and second person.
- Name an intent category and add one boundary clause for a confusing neighbour.
- Reserve calibrated urgency for the description.
  Cut steering, menus, examples and procedures before dropping any inputs or trigger conditions.
- Explain every description term in the body.
  Match `argument-hint` exactly to accepted inputs and align the Codex default prompt with both.

### The body

Follow the **Product** Decision Rule for the main path, including each mode's own common cases.
Leave rare cases to the user's prompt and Cookbook, except a one-sentence guard against a destructive failure.
**Destructive** means losing or reverting someone else's work or taking an irreversible action.
A **silent** failure escapes all downstream gates, tests and reviewers on the main path.

**Text allowance by aspect.**
Each line serves one aspect.
Cut excess and unprompted behaviour under § Branch ledger.

| Aspect | Allowance |
|---|---|
| Purpose | 1–3 sentences opening the body |
| Input | One sentence placing `$ARGUMENTS`; a line per flag, and per input shape only where it loads a different file |
| Main flow | One short step per phase: what it achieves, and the gate that shows it done |
| Common variation | One sentence, at the step it changes |
| Guard against a destructive failure | One sentence, at the step it guards |
| Case off the main path: rare input, re-entry, recovery, legacy state | Only the destructive guard above |
| Parsed contract | Exact and once, in a template or data list |
| Project fact the model cannot know | One line |
| Reason for a rule | One clause, only where the rule runs against the model's default |
| What the model does unprompted | None |
| Another skill's or file's behaviour | A mention, never a restatement |
| One host's quirk | None; a Learning, unless a one-line fix is proven on that host |

A **parsed contract** covers every skill description and each token, shape, path or line a skill, script, hook or test reads.
Include instruction-file rules other skills, hooks or user instructions depend on and each index entry resolved by name.
For an agent definition, include frontmatter and its role's tier contract.

**Skeleton.**
Use these sections in order, omitting unused ones.
References continue the same headings.

| Section | Holds |
|---|---|
| Opening lines | Purpose |
| `## Input` | `$ARGUMENTS` and the flags |
| `## Rules` | Standing rules for the whole run, a few lines |
| `## Workflow` | Steps in run order, each ending on its gate, a step of more than one sentence under a `### N. Name` heading; a branch loads its reference at the step |
| `## Output` | What is written where, and the shapes other files parse |
| `## Follow-up` | The one next command |

`$ARGUMENTS` is raw substitution and `argument-hint` validates nothing.

**Flow.**
Give each case one applicable rule and point every repeated fact to its one home.
Test one input or artifact condition at each branch.
Move nested flows to a reference or another skill.

Only `--auto` suppresses prescribed questions (`docs/DECISIONS.md`).
Read `plugin/references/unattended-runs.md` only then.
Unattended amendments require an existing baseline.
Discovery interviews stay attended.

### Scripts and references

Use scripts for deterministic work and specify whether to read or run them.
Running loads only the output.
Qualify MCP tools as `Server:tool`.

**The file rule.**
Keep text every run needs in the body.
Move a conditional branch longer than a few paragraphs to a reference selected by flag, mode or host.
References may also hold rubrics, schemas and contracts.
Keep delegated procedures in the skill the subagent invokes.
Treat dispatch as a separate run when judging what every run loads.
For example, `exec-plan` routes a FIS to `references/story.md`.
Keep rules needed by only some consumers in those skills.
Once placement is right, path size alone justifies no split.

**Loading a reference.**
Only `SKILL.md` may link or give paths to other files, even in code fences.
Follow `docs/ARCHITECTURE.md` § Reference Syntax in Skill Prompts.

- Link once at first use, one condition per list item, mode cell or flag line.
  Resolve `references/<name>.md` and shared `../../references/<name>.md` from the skill root.
- Continue the body’s step numbering or cite only local steps.
- Later mentions use a bare backticked filename or declared alias.
  Mention only files this body loads or facts about another skill's files.
  `scripts/validate-plugin.py` rejects bare names of unloaded files under `references/`.

## Changing a skill

Read the affected contract and shared rules in `docs/SKILL-CONTRACTS.md`.
Locate its proof in **Testing Strategy** § Promises and Their Proof.
Change the contract by design before adding a main-path rule or taking over a decision the contract assigns to the user or another skill.
A one-sentence guard against a destructive failure needs no contract line.

Rewrite the affected step in place at the same size or smaller.
Preserve behaviour outside the request and limit cleanup to touched files.
Search shipped text for a shared rule before writing it.
Reuse one sentence verbatim across skills, including its leading word.
Add only the local exception.

Treat an instruction with no predecessor in the removed lines as added.
A new condition or action in a retained rule is also an addition.
Give each addition its own row (§ Branch ledger).
Purpose, reasons and project facts take their aspect's allowance.

- **What it serves** – cite a consuming skill’s numbered rule, named line or shared rule, or `–` for none.
- **Cause** – apply the **Product** Decision Rule and explain why the agent needs text to achieve the outcome, prevent the failure or carry the parsed contract.
  A citation, requirement, spec, finding or second opinion alone proves no need.
- **Evidence** – point to an omitted step, unassigned output or wrong instruction.
  For model defaults, show a failing run or explain the likely error.
  A plausible path to a destructive failure suffices.
- **Effort** – first retry a failed run one effort level higher.
  If that fixes it, recommend adjusting the role’s effort pin under `docs/MODEL-EFFORT-SELECTION-GUIDE.md`.

When growth exceeds the shipped word budget, raise `tests/surface-budget.json` in the same commit (ADR-018).
Review the new round ceiling with a few percent headroom as one line.
Every cut follows § Branch ledger regardless of budget.

## Pruning and review

### Conflict audit

Resolve conflicts across the target, its references, project instructions and host prompt first.
Apply the allowances to old and new text on the full invoked path, including every unconditional step and linked file.

### Failure modes

- **Duplication** – repeated meaning on one path or a paraphrase across skills.
- **Sediment** – appended clauses, a rule repeated at two levels of detail, contradictions and history phrasing.
- **Sprawl** – misplaced text under the file rule.
- **No-op** – defaults, host rules, filler, usage blocks, repeated descriptions and the catalogue in § What no longer belongs.
  Resolve disputes by running the skill on the model in question.

### Branch ledger

Give each branch and aspect a verdict under its allowance (keep, one line, move or cut).
For each concept under the **Product** Decision Rule, list its files and whether each consuming skill meets its purpose without it.

Compare instructions in both directions.

1. **Old to new.**
   Give each removed or replaced instruction a row.
   Record when it applies and who must, may or must not do what, and for a what, where each affected path preserves it.
   Include inherited conditions, exceptions and required order even for heading or load-site edits.
   Quote lost or renamed leading words, project terms and parsed tokens and locate their surviving wording or the decision to change them.
2. **New to old.**
   Give each addition a row with every carrying file, aspect, what it serves and its cause (§ Changing a skill).
   Include new conditions on retained actions.
3. **Boundary cases.**
   For a changed what, test both sides of any changed or unclear condition, order or authority.
   Record the distinguishing input and both outcomes where they differ.
   Each difference needs a decision.
   An unresolved reading cannot serve as a keeper.

Count live instructions on the loaded path against the 150–200 threshold.

**Cuts.**
Cut off-path cases however well tested, except for destructive guards.
Judge unreleased text as an addition.
A test or rubric grading a sentence gives no reason to keep it.

- Name the **keeper** of each cut or merged what on every affected path, including modes, flags, attended and unattended runs, first runs, reruns and dispatches.
  Locate the retained instruction, reference or host rule loaded there before use.
  Exclude a dispatched skill’s body, unshipped notes, project documents and READMEs.
- For a cut how, name the outcome, gate or guard it served, or `model default`.
  It needs no eval of its own; the changed skill's cases run once on the finished text (§ Proof).
- Any behaviour stated in `plugin/README.md` counts as user-visible.
  For shipped, user-visible main-path behaviour, loss is silent when no criterion grades it unprompted and no downstream gate or reviewer would catch it.
  When in doubt, keep silent behaviour.
  Restore a cut in one sentence on the evidence required by § Changing a skill.
- The model's default is no keeper for a what, because `eval compare` seldom settles that two versions are equal (`evals/README.md`).
  Keep the text or explicitly withdraw the behaviour.
- Withdrawing behaviour means cutting without a keeper.
  Name the decision in the commit and update or retire the eval in that commit.
  For user-visible withdrawals, also name them in `CHANGELOG.md` and remove the promise from `plugin/README.md` or explain how to request it.

**Moves.**
Use the file that already owns the fact and loads before first use on every affected invocation.
Move a gate with its whole step and keep fail-fast checks in the body.
Packing a list into prose saves no instructions.
Exclude markup for splitting sentences or extracting lookup data from the size comparison.

### Proof

Require a test or a case under `evals/cases/` with an observable gate or artifact.
The `skill-review` skill’s `--fix` follows this sequence.

1. Before editing, establish the baseline on the most capable model the file meets.
   Run cases several times in parallel on Claude and the smoke tier on Codex.
2. Delete first, leaving survivors as they are, so the diff shows what went.
   Then merge and reword only where several lines carry one rule or a step no longer reads clearly.
   Test the other tiers.
3. Diff code spans by command to verify byte-exact parsed contracts.
   Have a fresh reviewer locate each kept row.
   For disputes, derive actions independently from both versions on identical boundary inputs before comparing.
4. Re-run the evals.
   Compare whole cases and each affected behaviour separately.
   Check input, turn and evidence in passes and failures on both versions.
   Discard comparisons with leaked answers or inconsistent grading.
   Record evidence or gaps per affected row.
5. Compare efficiency for equivalent verified outcomes at the same bar per **Product** § Success Metrics.
   Include failed attempts and retries.
   Separate subject tokens from judging costs and measure what the user reads.
   File size alone cannot establish savings.

Retain original results alongside retries.
Restore original text on regression or unresolved material risk.
Update the eval with an explicitly approved behaviour change (§ Branch ledger).

## Repository constraints

- Keep shared canonicals in `plugin/references/` wherever they load.
  Each needs at least two consuming skills.
  Move single-consumer files into their skill.
- The `andthen:init` skill offers optional roles for Claude Code, Codex and Copilot (`oracle`, `implementer`, `reviewer`, `worker`).
  Each installed role owns its model and effort.
  No plugin agent auto-loads.
- Follow Skill contracts § Shared rules for fresh dispatch.
  Name the role or specify a generic subagent for judgment.
  Declare a generic fallback once per scope and mark mandatory installed roles at each call.
- Generic subagents inherit session model and effort.
  Give them the task, persona, reference instructions and read-only constraints as applicable.
  Invoke the `andthen:<name>` skill or load the named reference without a role pin.
- In prose put “skill” or “agent” beside `andthen:<name>`.
  Every invocation or delegation verb requires the type.
  “Spawn `andthen:<skill-name>` subagent” passes a skill as an agent type.
  Bare names are allowed in machine contracts, headings, command examples, arguments and assertions that give no invocation instruction.
  Call a delegated agent a **subagent** and avoid kinship metaphors.
- Keep host-specific sigils (`/andthen:<name>`, `$andthen-<name>`) out of `plugin/` skills and references.
  `scripts/validate-plugin.py` rejects sigils there.
  User-facing docs may show commands.
- Audit drift with `rg 'andthen:[a-z-]+' AGENTS.md plugin/ docs/`.

## References

- Skills: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices, https://agentskills.io/specification, https://code.claude.com/docs/en/skills, https://developers.openai.com/codex/skills, https://developers.openai.com/codex/guides/agents-md
- Prompting: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices, https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5, the migration and prompt-audit guides bundled with the Claude Code `claude-api` skill, Claude Code's `/doctor prompt-audit`, https://claude.dev/blog/unhobbling-agent-harnesses/ (Anthropic, 2026-12-08), and https://developers.openai.com/api/docs/guides/latest-model (Astra, with the tested snippets)
- What, not how: Sutton, The Bitter Lesson, http://www.incompleteideas.net/IncIdeas/BitterLesson.html, and Miessler, https://danielmiessler.com/blog/good-and-bad-harness-engineering
- Evidence: IFScale, arXiv:2507.11538; Instruction Stacking Collapse, arXiv:2608.02639; Instruction Adherence in Coding Agent Configuration Files, arXiv:2605.10039; ETH SRI, Evaluating AGENTS.md (2026); The Few-shot Dilemma, arXiv:2509.13196
