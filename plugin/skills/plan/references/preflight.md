# Preflight

Close the caller's open items before an unattended executor takes the FIS or plan bundle.
The calling skill names where each answer lands.

**Items** come from the caller, including unresolved self-review `Notes:` and `Scope trades:`.

- Do no detection pass of your own.
- For a required sign-off, ask when to stop if the source leaves it open.
  An agent cannot sign off for a person.
  Report the stop and record it per `plan-schema.md` § Story prerequisites.
- A mechanical defect, such as a broken anchor or a form-less proof, is fixed, never asked.

**Cite, then ask** – a fork closes on evidence only where you cite, per item, the line that settles it:

- a line in the code, the source or the `Decisions` document;
- for a `blocks: empirical` item, only a test, a run or a code line on the path the claim describes;
- for a scope trade, only a line that weighed its floor and rejected it.

A reading you drew is your recommendation, never the source's: ask it, or state it as yours.
When the user explicitly delegates a choice, cite the delegation and record your recommendation as settled, even for later reviewer questions.
Delegation cannot prove a fact, give sign-off or approve a scope cut.
Ask what survives once, in one sitting:

- Before asking, clear any `ASSUMPTION:` lines for the items you ask.
- Ask one item per question: where it bites, the recommendation first as the preselected choice with its reason, then the real alternatives with their observable consequence.
- The asking turn ends on the question, never on a report of what was produced.
  The reply that asks ends on its last question and answers none of it, because a question behind its own recorded answer reads as settled.
- Use the host's structured user-input tool wherever it holds the turn for the answer, otherwise the reply.
  Questions past the tool's per-call limit go in consecutive calls, with nothing done between them.
- Never offer a defer, skip or later option, nor say what happens without an answer.
- Offer a deeper skill to a user who wants its record, per the Note's `blocks:` value: an ADR (the `andthen:decide` skill, recommended when the choice binds beyond this work or is costly to reverse), a spike (the `andthen:spike` skill), or a PRD amendment (the `andthen:clarify` skill).
  An accepted one goes under `Decided:` with its command, which quotes the answer it records, and the run does not stop for it.
- A scope trade writes nothing unless accepted, and an accepted one is a requirements answer.

**Integrate once** – each answer into the prose that owns it, with no patch transcript, decision-history section or re-review.

- Replace answered `ASSUMPTION:` lines with the decision, its source and what it corrects.
  Ratification counts as an answer.
- When the run stopped to ask and a question stayed unanswered, record its recommendation as an `ASSUMPTION:` line – one it continued past was not asked, however the question was sent.
- An item never put to the user has no assumption without `--auto` or a route the caller names.
- Never assume scope trades.
  Keep the source's scope unless a narrower reading is approved.

**Ending** – the closing reply gives these blocks, then the skill's Follow-up:

- `Approach:` – each story's ID, name and dependencies.
  Point to its FIS's Architecture Decision and explain the final `**Approach**:` and any `**Why this over the floor**:` in the reader's terms.
- `Decided:` – each settlement with its answer or cited evidence, including a person's corrections.
- `Assumed:` – every reading left to the run, including story authors' own choices.
  Omit empty decision blocks.

No verdict line and no status of Preflight's own: every story it closes stays `pending` with its FIS.
