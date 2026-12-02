# Preflight

Close the caller's open items before an unattended executor takes the FIS or plan bundle.
The calling skill names where each answer lands.

**Items** come from the caller, including unresolved self-review `Notes:` and `Scope trades:`.

- Do no detection pass of your own.
- A sign-off or manual check the source gives a person is an item too: ask where the run stops for their look, and never swap it for an agent gate, which drops the requirement where nobody sees it go.
  Its answer goes in the closing reply, never in a FIS, because no FIS task or scenario waits on a person.
- A mechanical defect, such as a broken anchor or a form-less proof, is fixed, never asked.

**Cite, then ask** – a fork closes on evidence only where you cite, per item, the line in the code, the source or the `Decisions` document that settles it, a `blocks: empirical` item only on a test, a run or a code line on the path the claim describes, and a scope trade only on a line that weighed its floor and rejected it.
A reading you drew is your recommendation, never the source's: ask it, or state it as yours. Ask what survives once, in one sitting, one item per question: where it bites, the recommendation first as the preselected choice with its reason, then the real alternatives with their observable consequence. The asking turn ends on the question, never on a report of what was produced: use the host's structured user-input tool wherever it holds the turn for the answer, otherwise the reply. Questions past the tool's per-call limit go in consecutive calls, with nothing done between them. Never offer a defer, skip or later option, nor say what happens without an answer. Offer a deeper skill to a user who wants its record, per the Note's `blocks:` value: an ADR (the `andthen:decide` skill, recommended when the choice binds beyond this work or is costly to reverse), a spike (the `andthen:spike` skill), or a PRD amendment (the `andthen:clarify` skill); an accepted one goes under `Decided:` with its command, which quotes the answer it records. It is a record, not the next step: the run does not stop for it. An accepted scope trade is a requirements answer; otherwise it writes nothing.

**Integrate once** – each answer into the prose that owns it, as the decision, replacing any `ASSUMPTION:` line it answers, with no patch transcript, decision-history section or re-review: a second copy drifts.

- A ratified recommendation ("take your recommendations") is an answer too.
- Use an `ASSUMPTION: <what was assumed> – <what would change it>` line for a recommendation left unanswered after the run stopped to ask – one it continued past was not asked, however the question was sent.
- An item never put to the user has no assumption without `--auto` or the caller's `blocks: no` route.
- Scope trades are never assumed.

**Ending** – the closing reply gives these blocks, then exactly one next command:

- `Approach:` – the ID and name of each story Preflight closes, then what its FIS's `**Approach**:` line and any `**Why this over the floor**:` line say.
  Read both from the FIS as it now stands, and word them for a person deciding whether to open it.
- `Decided:` and `Assumed:` – every item, each `Decided:` line naming what settled it (the user's answer, the line it cites, or your own reading), empty blocks omitted.

Before asking, clear any `ASSUMPTION:` lines for the items you ask.
The reply that asks ends on its last question and answers none of it, because a question behind its own recorded answer reads as settled.
No verdict line and no status of Preflight's own: every story it closes stays `pending` with its FIS.
`OVERSIZE:` is advice the caller asks about, never a decision.
