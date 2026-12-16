# Report Annotation Mechanics

The two marks Phase 5 writes into the input report: the `## Remediation Status` section and the `**Remediated**:` header line. Both are exact, so a re-run on the same report never duplicates them.

- **Limited repairs** preserve each unselected finding’s prior status, evidence and choices verbatim.
  Only an unselected finding with no prior status gets `UNRESOLVED` as outside this round.
  Preserve outstanding checks and review obligations.
- **Replace the section when it exists**: find the LAST line that starts at column 0 with `## Remediation Status` and is not inside a fenced code block, and overwrite from that line to EOF.
- **Append it otherwise**, with a leading blank line.
- **One bullet per finding, in the report's finding order**: `- **Finding {N} - {title}** - {STATUS} - {one-line evidence or justification}`.
  - `{N}` is the report's finding number, so a reader joins each bullet to its finding. A report that numbers no findings gets `**{finding title or short quote}**` instead.
  - `{STATUS}` is the Phase 4 re-check status: `RESOLVED`, `PARTIALLY RESOLVED`, `UNRESOLVED`, `DEFERRED`, or `SURFACED`.
  - A `SURFACED` justification names the upstream route as `routed Note`, never as a `Routing:` tag, which a parser would read as the finding's own. Otherwise it names the Phase 2 Intent anchor or reading, or the unattended recommendation against the finding.
  - Keep current `ASSUMPTION:` lines, including delegated choices, plus decision references and sourced corrections in that evidence line.
- Include the round's `Reviewed:` line with applicable prior independent coverage and any review still due, including when this round makes no edits.
- **Header marker, written once**: append this line verbatim to the report's bold-label header under the H1, unless already marked. Omit it on a report without that header.

  ```markdown
  **Remediated**: fixes applied after this verdict – see `## Remediation Status`
  ```

  It carries no counts and no verdict: a count goes stale on the next pass, and only a review issues a verdict.
