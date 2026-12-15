# Product Mode

Deltas to the `andthen:clarify` skill's steps at product scope; everything the body states and this file does not override still holds.

**Step 1** – `OUTPUT_DIR` is not under the Specs & Plans root and the input dispatch is skipped: product mode writes the **Project Document Index** `Product` row, default `<project_root>/docs/PRODUCT.md`. A document there that is absent, or does not yet say what the product is, is written fresh, keeping every section it already fills. Anything else is a baseline: `INPUT` is the delta, and Step 3 updates it in place.

**Step 2** – the questions are the product template's sections.
The playback round recommends cutting the first unbuilt theme into features in build order, in place of the body's which-feature-first question.

**Step 3** – write the product template in product-template.md at the resolved `Product` path, in place of a `prd.md`.
Then write the `Roadmap` document, unless one exists: one line per feature of that theme, then one line per later theme.

**Step 4** – validates the saved document as the body states, minus the checks that are PRD-shaped (user stories, Success Metrics rows, problem-solution fit, Executive Summary). It is this mode's only validation.

**Step 5 does not run** – product mode has no reviewer.

**Step 6 does not run** – this mode writes `Non-Goals` in Step 3.

**Step 7 does not run** – the tracker holds a feature's PRD, and the `Product` document stays in the repo.

**Follow-up** – an Open Question marked `For:` closes on the `andthen:clarify` skill on `"<Product document> – <their answers, or where they are>"`, run once they answer. Otherwise, when the next feature is known, close on the `andthen:clarify` skill in `--mode feature` on the first local `Roadmap` entry, else the first feature confirmed in playback. For a tracker Roadmap, use the selected issue URL or tell the user to pick an issue there and pass its URL to `clarify`.
After the feature handoff or tracker pick instruction, add one `Or, to map who owns which part first:` line with the `andthen:domain` command in `--mode subdomains,contexts` where the interview named several teams.
Where the `Product` document leaves open a technical choice every feature builds on, also add the body's `Or:` line, with the `andthen:decide` command on the `Product` document naming the choice.
For a feature outside the local queue, add its description or selected URL to either command as context for the next interview; a requirement of one feature heard here travels the same way, on its `Roadmap` line or that command, never into the `Product` document.
