# Domain – Contexts Mode

Discover or audit bounded contexts, the subdomains each owns, and the integration patterns between them, report the maps as tables, and register the accepted one in the `Domain Map`.

## Workflow

### Step 1 – Baseline
Read the classification from the `Domain Map`'s Subdomains section.
Under `--auto` the earlier `subdomains` proposal stands in for it, in the report only.

Report any divergence between the context ids and names in `architecture-model.json` under `Models` and the accepted map.

### Step 2 – Bounded Context Discovery and Sizing
Propose bounded contexts, each with its name, purpose (one sentence), the subdomains it owns, the owning team and code location (or "to be determined"), and the sizing rationale.
Size them on the calibration's heuristics. When sizing is contested, its cognitive-load ceiling settles it.

Fill the Bounded Context Canvas (DDD Crew, Tune) as a per-context appendix for a context the report's Bounded Contexts table cannot carry.

For brownfield: name observed contexts (modules, services, packages) and note the gap to the target context list.

When the context analysis contradicts a classification, propose the reclassification alongside the context list.
Step 7 writes it, and under `--auto` it stays in the report.

**Gate**: the context list and any proposed reclassification, confirmed or corrected by the user before Step 3 builds on them.

### Step 3 – Integration Patterns
Build the map as a table: every ordered pair of contexts that exchange data, the named pattern from the calibration's nine, and a one-line rationale.
A pair with several channels under different patterns gets a row per channel, naming it.
A symmetric pattern (Partnership, Shared Kernel, Separate Ways) is one row naming its peers.

For brownfield, produce two tables: **Current** (what exists in code today) and **Target** (what it should look like).

### Step 4 – Ubiquitous-Language Touchpoints
For each context, name the 3–8 vocabulary items whose meaning is contested or load-bearing.

### Step 5 – Drift Findings _(brownfield only)_
For each delta across three inputs – the code-observed Current table, the registered `Domain Map` document (when one exists), and the proposed Target table – name the gap, the likely root cause, and the smallest move that would close it.

### Step 6 – Recommendations
Synthesize:

- which subdomains warrant immediate investment (core);
- which generic mechanisms to extract from a core context (Evans' distillation);
- which integration patterns need to change (and toward what);
- which contexts are sized wrong;
- which UL touchpoints are blocking communication.

Each recommendation names a framework or principle (Evans, Khononov, Tune, the 9-pattern catalog) and a concrete next step.
Hand-offs:

- Bounded-context boundary contested, or a generic mechanism to extract from a core context → the `andthen:architecture` skill in `--mode decompose`.
- Strategic decisions need fitness-function enforcement → the `andthen:architecture` skill in `--mode fitness`.
- Per-context UL extraction → this skill in `--mode glossary`, with Step 4's touchpoint names as its seed list.
- The domain is unfamiliar → this skill in `--mode event-storming` first, then back into `--mode contexts`.

### Step 7 – Register in the Domain Map

Register the **accepted Target** map, or **Current** when a brownfield audit confirms it is the intended shape, in the `Domain Map` document.

**Gate**: explicit user acceptance of the map.
An unattended run skips this step, and its completion summary carries `domain map not registered – needs acceptance`.

- Write the **Bounded Contexts** rows (each with its Subdomains owned, Team, and Code location) and the **Integration Patterns** rows from the accepted map. A Bounded Contexts table without the Subdomains owned, Team, or Code location column gains it.
- Edit no section `subdomains` owns, except to write an accepted reclassification into Subdomains and a declined one under Open Questions. Leave every other section of a hand-curated map byte-identical.
- **Idempotent per context and per pair plus channel.** Update matching rows in place.
  A new channel gets its own row for the pair.
  At that point, fill in the prior row's channel if blank.
  Keep every row for lineage.
- With an `architecture-model.json` under `Models`, the report's Domain Map Registration recommends the `andthen:describe` skill with `--model-only`, so the model's contexts take the registered ids.

## Output

Contexts-mode report must include:

1. **Executive Summary** – scope, path (greenfield / brownfield), one-paragraph synthesis of the strategic shape and the one or two findings that change the conversation
2. **How to Read This Report** – legend for subdomain types (core / supporting / generic), 9-pattern catalog short-names, and any "current/target" notation used in brownfield runs
3. The Step 2–6 artifacts in order – Drift Findings brownfield only – and **Domain Map Registration**, where the map was registered (the `Domain Map` document path), omitted when the user declines.
