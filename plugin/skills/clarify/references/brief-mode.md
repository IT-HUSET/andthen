# Brief Mode

Deltas to the `andthen:clarify` skill's steps under `--brief`; everything the body states and this file does not override still holds. Feature scope only: Step 1 does not resolve product scope from the state of the `Product` document, and at product scope the flag is a no-op, because that scope already writes one document.

The subject is whatever needs sharpening: a feature before its PRD, or a decision, a plan, a proposal. The project anchors the body reads (`Product`, `Architecture`, the glossary) bind only where the subject is this product's.

**Step 1** – an existing `intent.md` is amended in place, touched sections only, never rewritten. On a subject that is not a feature, the gap list is the intent doc's own sections rather than the PRD's, and the Vague-Input Bailout infers the narrowest coherent framing where a feature would get the smallest coherent MVP.

**Step 2** – the interview may stop earlier than a PRD's, where the user says the picture is clear enough to share or the remaining answers sit with someone else, whose questions go to the document, not a reply list. What is still open becomes the intent doc's Open Questions, not a gap to close here – a technical fork included, since a brief never pauses for it (answer-by-deciding) – and the gate takes each one recorded there in place of "no blocking ambiguities". The document replaces only the closing confirmation, never the rounds before it: its edit is the correction. On a subject that is not a feature, the questions are the intent doc's sections and the forks between them.

**Step 3** – write `OUTPUT_DIR/intent.md` from the Intent Document template in intent-template.md: the five sections plus the `Decisions Log` of what the interview settled, with `> **Source**:` populated as the body states. Each Open Question carries a recommendation and alternatives, as a question in the rounds does, and who answers it where the user named someone, worded so that reader can answer it there without the interview.

**Steps 4–7 do not run** – their checks are PRD-shaped, nothing in an intent doc is settled enough for a reviewer or a Non-Goal, and there is no PRD to publish. Verify only the `Source` line and the body's sharpness test on Open Questions.

**Follow-up** – nothing downstream yet; print `Edit and share intent.md.` on its own line, then the `Next (fresh session):` line naming the `andthen:clarify` skill on `<OUTPUT_DIR>`, with `--brief` for a non-feature subject.
