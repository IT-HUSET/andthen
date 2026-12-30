# Fix

After the review, with `--fix`:

1. Copy the scope's files into the project's agent temp directory (the session's when the project names none), never inside the target, because uncommitted text no commit can restore. A shared file the scope loads stays read-only unless it is in scope.
2. List every parsed contract in the copy, not a sample. Where the target has eval cases, take the baseline the guideline's § Proof describes, asking first because they are live runs.
3. Use one writer per bundle, deleting before rewording (§ Proof), because parallel writers re-expand each other's cuts.
   - Apply every Fix-routed finding and every ledger cut that meets the guideline's § Cuts and has no finding.
   - Keep the size ledger's sum flat or smaller except for a flagged correctness fix, reshape markup, a split's heading and load line, or skeleton headings.
     Justify each increase in the ledger.
4. Apply a cut behaviour, or a move that changes a registration (an asset list, a manifest entry, a Project Document Index entry, an `@import`, a frontmatter `name`), only when the request approves it. Otherwise keep the text and list it under `Decisions` as proposed. An applied one goes under `Decisions` for the commit message, with `SURFACED:` for any document outside the scope that still states it.
5. Run a mechanical set diff of the copy against the rewrite by command, over code spans, flags, paths, numbers, and named output strings. Every parsed contract survives byte-exact, and every other absence answers to a cut row.
6. Give a fresh reviewer subagent (the installed `reviewer` role when available, else a generic subagent on the session's model and effort) the guideline's § Branch ledger, the copy, the rewrite, and the ledger.
   Omit this skill from the dispatch because it would start a second review.
   The reviewer reports
   - Each kept row, found or missing.
   - Whether each claimed keeper preserves a cut what on every affected path.
   - Any difference the ledger missed in either direction, with the input and outcomes that expose it.

   Where no subagent can be spawned, check these yourself and say the assurance is weaker.
7. Verify the rewrite against the copy and the baseline per the guideline's § Proof.
   - Restore lost contracts and missing kept rows byte-exact from the copy.
     Restore a cut what the same way if its claimed keeper is unconfirmed on any affected path.
   - Give each missed difference its row.
     Restore the original where a what changed unclearly or without approval, and remove unintended additions.
   - Run the named validators, the project's fast tier, the target's own test, and the baseline evals.
     Restore affected text from the copy on regression or unresolved material risk.

**Gate**:
- The copy's path, parsed-contract list, and eval baseline from before the first edit.
- The set diff's command and result.
- Every kept row found, each keeper of a cut what confirmed on every affected path and each difference approved or restored.
- Every cut behaviour under `Decisions`.
- The size ledger before and after.
- Validators, fast tier, test and evals green, or absent by name.
- Each retained behaviour matches or beats its baseline. Report approved differences, evidence gaps and what was restored.

One pass, no loop.
