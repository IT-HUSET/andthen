# ADR-022: `init` asks only what it cannot infer

## Status
Accepted. Recorded 2026-09-25.

Amended 2026-09-25: the Proportionality ask fires only when a fact is absent. A recorded `unknown` is an answer and is never asked again; the proposal sizes it as "anchor unavailable". This narrows the Decision's "absent or `unknown`".

Amended 2026-10-14: the Index lists only documents that exist. The full Index cost about 6,200 characters on every turn of every session and subagent, most of it for documents a project had not created. `init` now writes the preamble, the `Agent Temp` entry, and an entry for each document it finds or seeds. The first skill that writes any other document adds its entry from the catalog in `project-document-templates.md` § Index entries, directly or through `init seed <entry>`, so default locations and entry text keep one home. This replaces the Decision's "with the full Project Document Index" and retires the 2026-09-28 `Learnings` exception: a first `Learnings` write seeds from its template like every other document. `init`'s closing summary also offers the template-backed documents not created yet. An existing full Index keeps working, because a listed document whose file is missing is created on its first write like an unlisted one.

Amended 2026-12-03: a folder location counts as a document here. A skill whose first write lands at a folder's default (`Specs & Plans`, `ADRs`, `Research`, `Design System`, `Wireframes`, `Mockups`) adds its entry, and `init` indexes a non-empty folder at its default path, because `clarify`, `plan` and `decide` wrote `docs/specs/` and `docs/adrs/` with no entry, so a session outside those skills never learned where the FIS and ADRs live.

Amended 2026-12-03, on the maintainer's decision: `init` seeds `Product` as the bare template, `Decisions` and `Learnings`, and before writing asks one multi-select question on `Roadmap`, `Tech Debt` and `Ubiquitous Language`, beside the empty-repository question. Every project then has a home for decisions and learnings from its first session, and the documents a run creates no longer depend on which summary offer a user takes up. This replaces "in an existing repository that means no questions", the consequence that `init` finishes without questions on an existing codebase, and first-write creation for those three. The optional documents move from the closing summary into that question. The Proportionality facts are still asked at the first proposal, because a template line still showing its options reads as unanswered.

Amended 2026-12-07, at the maintainer's word: `Roadmap` leaves that question, which now lists `Tech Debt` and `Ubiquitous Language`, because product-scope `clarify` writes the Roadmap document as a queue of features and creates it through `init seed Roadmap`, which stays. `init`'s closing summary also ends by telling the user to commit the setup, and push it where there is a remote, before the first feature: a story's worktree holds only what is committed, and the feature-branch question needs the remote's default branch. A newcomer run of 1.4.2 reached `exec-plan` with nothing committed.

Amended 2026-12-09, at the maintainer's word: the Index catalog's defaults lean on community files. `Key Dev Commands` defaults to `DEVELOPMENT.md` at the root, merged into an existing one, and a project's `docs/KEY_DEVELOPMENT_COMMANDS.md` keeps working through its entry. `init` also indexes a `CONTRIBUTING.md` at the root, in `.github/` or in `docs/` as `Contributing`, an entry no skill writes, and ADRs kept outside `docs/adrs/`, found through `.adr-dir` or by their content, which narrows the 2026-12-03 "non-empty folder at its default path". Rationale: `Decisions` § Project documents.

## Context

`init` is a new user's first contact with AndThen. Before any value, it asks about seven questions:

- project context;
- three Proportionality facts;
- the level for the role agents;
- whether review reports are ignored or committed;
- the optional documents;
- adopting the critical rules;
- the brownfield `describe` offer.

It also scaffolds six Core documents, two base directories and `.gitignore` entries. Its path loads 8,547 words, plus 1,640 when optional content applies. Among comparable skill sets, Pocock's setup asks three questions and Superpowers asks none.

What depends on the scaffolding:

- **Already handle a missing document:**
  - `Product`: its four consumers "say the anchor was unavailable and let the user set it";
  - `Decisions`: seeded from its template "when missing" (`mode-trade-off.md:76`);
  - `Testing Strategy`: an unanswered item is recorded as an assumption.
- **Say nothing about absence:** the readers of `Architecture`, `Key Dev Commands` and `Learnings`. `Key Dev Commands` matters most, because it is "the one source for every skill that runs a check" (`verification-evidence.md:7`).
- **Evals:** the `now-what-uninitialized` case covers routing only, not `init`'s behaviour.

The precedent is Still Current "Tracker setup is first-use, not an `init` gate".

**Weighted criteria:**

| Criterion | Weight |
|---|---|
| First-contact weight | 30 |
| Robust when a document is missing | 25 |
| Proportionality anchor kept | 20 |
| Migration cost | 15 |
| Words loaded on the `init` path | 10 |

## Decision

**`init` asks only what it cannot infer.** In an existing repository that means no questions. In an empty one it means one: what the project is.

**`init` writes:**

- the root instruction file or files, with the full Project Document Index, so every later first write knows its location;
- `Key Dev Commands`, pre-filled from the manifest scripts, when the project has a manifest;
- the `.agent_temp/` and review-report `.gitignore` entries. Review reports are ignored by default, and the closing summary says how to commit them instead.

**First write creates the other Core documents** (`Product`, `Architecture`, `Testing Strategy`, `Decisions`, `Learnings`). One shared rule covers this: a document the Index names but that does not exist yet reads as empty, and the first skill that writes to it creates it from its template at the Index location.

*Amended 2026-09-28: "from its template" binds every first writer except `Learnings`, which opens with its one-line header comment instead, as the Index preamble now says; S03 had shipped "at the path" to keep `project-document-templates.md` out of the loose-skill bundles. A skill that does not carry that file has a subagent invoke the `andthen:init` skill with `seed <entry>`, so no bundle gains it.*

**The first proposal skill asks for the Proportionality facts.** When the `Product` facts are absent or `unknown`, the first skill that proposes a design asks for all three as one question and writes the answers to `PRODUCT.md`. Those skills are `clarify`, `plan` and `architecture`. An unattended run keeps today's behaviour: it says the anchor was unavailable and sizes nothing against assumed scale.

**Offered in the closing summary, never gated:** the role agents, the critical rules, `describe --mode codebase` for an existing codebase, per-sub-project instruction files in a monorepo, and the optional documents (Roadmap, Ubiquitous Language). The Issue Tracker document stays first-use.

*Amended 2026-12-03 and 2026-12-07 (Status): the optional documents moved into `init`'s question, and `Roadmap` then left it for product-scope `clarify`.*

## Consequences

**Easier**

- On an existing codebase, `init` finishes with no questions.
- The Proportionality questions come when a proposal needs them, from a skill that is already talking with the user.
- The `init` path loads fewer words.
- A project carries no empty Core documents it has not used yet.

**Harder**

- Three reader sites gain a first-write clause through the shared rule: `verification-evidence.md` for `Key Dev Commands`, the Learnings appenders, and `describe` for `Architecture`.
- The proposal skills gain a small write path to `PRODUCT.md`.
- A project whose every proposal runs unattended may never set its Proportionality facts. Today the same project records `unknown`.
- Role agents and critical rules move from default-offered to summary-offered, so fewer projects may adopt them.

**Unchanged**

- The Project Document Index and its default locations.
- Tracker setup at first use.
- Rules adoption through `init`, when asked.

## Alternatives Considered

1. **A – one combined question that includes the Proportionality facts, with the Index and `Key Dev Commands` scaffolded and the rest on first write.** Rejected by a small margin (385 against 395). It asks in every repository, including existing ones where nothing else needs asking.
2. **C – one question, but all six Core stubs still scaffolded.** Rejected (385). It keeps empty documents, the reading of six templates, and most of the first-contact weight.
3. **Floor option: keep `init` as it is and only reword its questions.** Rejected (350). It is the most robust and keeps the anchor. It also keeps the roughly seven-question, six-document first contact that decides whether AndThen feels lightweight.

## Project Compliance

- **Product.** "Lightweight: make individual skills useful without adopting the whole pipeline." "Flexible: respect existing project locations." The Decision Rule favours the smallest setup that meets the verification bar. `Key Dev Commands`, the one document verification depends on, is still created up front.
- **Settled decisions.** It extends "Tracker setup is first-use" to the other Core documents, and keeps "`init` wires the rules and role agents in prose, not a script".

## References

- Research, 2026-09-25: copying templates by file operation instead of reading them saves 1,100–3,700 words on the `init` path, and splitting `project-document-templates.md` per document saves about 2,700 under this Decision, at the cost of about 11 new shared references. An Index-and-`Key Dev Commands` scaffold needs one template of about 180 words.
- Dependency check, 2026-09-25: the six readers of `docs/specs/` resolve it through the Index's `Specs & Plans` entry, and none states behaviour when it is missing; nothing depends on `docs/guidelines/`. Hence no base directories.
- Related: Still Current "Tracker setup is first-use, not an `init` gate".
