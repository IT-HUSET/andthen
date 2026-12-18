# Pull Request Section Templates

> The two sections `ship` writes into every pull request body, under a project's template too. `{{…}}` is filled in; a `>` note is guidance, never body text.
>
> Downstream tooling parses the headings, the `PRD:` and `Undo:` labels, the table headers, the lens names, and the tokens as spelled here, so write them exactly.
> Each section occurs once per body.
> Every cell is one line without bold. Write a `|` inside a cell as `\|`, and an absent value as `-`, the ASCII hyphen, never an en or em dash.

## Decided without asking

| Choice | Where | Would change it |
|---|---|---|
| {{role, choice, reason and concrete effect}} | {{the story ID of the FIS that records it, else the `PRD:` value for the PRD, else that file's `path`}} | {{the `ASSUMPTION:` line's second half, or -}} |

> Explain choices for a reader with only the PR after cleanup and squash.
> Link surviving accessible sources in prose.
> In Choice, give the origin and access limits of local or deleted evidence.
> Flag missing attribution or grounds without guessing.
> In Where, keep story IDs after deletion and use `-` for missing or private paths.
> The section is its heading and, directly under it, the table with one row per choice.
> With none, the line `None recorded.` replaces the table.

<details>
<summary>Ship summary (tables for tooling)</summary>

## Ship summary

> This section ends the body, running from its heading to the next `## ` heading or the body's end.
> It restates facts the prose above it already gives, so a viewer can join the pull request to its requirements, proof, and reviews without an agent run.
> Text added to the body later goes above it, outside its `<details>` block.
> Where the host renders no `<details>`, leave out the block's three tag lines.

PRD: {{the requirements file's path at the pull request's head, its tracker issue's URL under `Record: tracker`, or -}}

> One `PRD:` line per distinct requirements source that defines an FR ID the table cites.
> Use the plan's `prd` only when its own `#### FRn:` headings define those IDs, or when no other source defines any.

| Story | Plan | Outcome | Requirements | Outcome proof |
|---|---|---|---|---|
| {{story ID}} | {{plan.json path}} | {{one Expected Outcome bullet verbatim, its `[OCnn]` tag included}} | {{bare FR IDs, comma-separated, such as `FR1, FR3`}} | {{specific test or observation for this outcome, result and revision or explicit gap}} |

> One row per Expected Outcome, grouped per story in plan order, and one row with Outcome `-` for a story whose FIS has none; a `skipped` story has no row.
> Without a plan, each outcome the body states is one untagged row, with Story, Plan, and Outcome proof `-`.
> Requirements are the bare IDs of the Feature Specifications this outcome answers, spelled as the defining PRD's `#### FRn:` headings spell them, without the title (`FR3`, never `FR3: Its title`).
> Write `-` when the outcome answers none, rather than copy a story's whole set onto it.
> With two or more `PRD:` lines, a `PRD` column after `Requirements` carries the outcome's `PRD:` value verbatim.

| Lens | Verdict | Reviewed commit | Remediated |
|---|---|---|---|
| code | {{PASS / FAIL / not reviewed}} | {{Revision}} | {{yes / -}} |
| gap | {{PASS / FAIL / not reviewed}} | {{Revision}} | {{yes / -}} |
| security | {{PASS / FAIL / not reviewed}} | {{Revision}} | {{yes / -}} |
| outcome | {{PASS / FAIL / not reviewed}} | {{Revision}} | {{yes / -}} |

> All four rows, in this order. Each takes the latest review report that ran the lens: the PASS or FAIL its verdict gives the lens, and its `**Revision**` verbatim, a `-dirty` suffix kept.
> Remediated is `yes` on every row a report carrying a `**Remediated**:` line supplies, a mixed report's included, because its verdict predates the fixes and no review has re-run the lens since.
> A lens no report gave a verdict is `not reviewed` with commit and Remediated `-`, and gets an `unchecked` row below. A story's `Reviewed:` line is a quick pass and gives no lens a verdict.

| Read closely | Files | Note |
|---|---|---|
| {{most-harm / no-check / unchecked / after-review}} | {{`path`, comma-separated}} | {{one sentence}} |

> One row per item the body's "Where to read closely" names, its token the bullet it comes from: `most-harm` the files where an error does the most harm, `no-check` a choice no check can judge, `unchecked` a check, lens, or surface skipped, unavailable, or `not reviewed`, and `after-review` work after the latest report's `**Revision**`.
> A review narrowed to stories or paths gets an `unchecked` row naming what it left out.

Undo: {{what undoes the change and what no revert restores, or revert the merge}}

</details>
