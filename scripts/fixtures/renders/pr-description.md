Sign-in protects the session cookie from page scripts and buffers audit events during outages.
Five tests passed, but the queue can drop events and its fix came after review.
The merge reviewer needs to check that trade-off against [FR2](prd.md#fr2-sign-in-audit-trail).

## Outcomes and proof

- **S01** A page script cannot read the session cookie. At `9c4e2a7`, tests.auth.test_session passed both tests.
- **S02** One audit row per attempt remains unmet with the queue full after review. The bound drops the oldest row.
- **S02** Sign-in during an outage passed at `9c4e2a7` in tests.audit.test_signin_log (3 tests). No rerun after the queue change is documented.

The run logs are local.

Review: code FAIL and gap PASS at `9c4e2a7`. Both verdicts predate the fix for the review's one HIGH finding, the unbounded audit queue, and no review re-ran them. Security and outcome were not reviewed.

## Door and blast radius

Two-way door. A wrong cookie flag signs every user out on their next request, and a wrong audit write slows sign-in. Reverting the merge restores the old cookie code, but sessions issued meanwhile keep their flags until they expire, and the audit rows written stay in the store.

## Where to read closely

- `src/auth/session/cookie.ts` sets the flags for every session, so an error there reaches every user.
- The audit queue drops its oldest row when full. No check can judge whether losing a row beats slowing sign-in.
- No security or outcome review ran, `src/auth/session/refresh.ts` was not reviewed, and `npm run test:e2e` was skipped.
- `src/audit/log/write.ts` changed after the review at `9c4e2a7`, in the commit that bounded the queue.

## What stays open

The product owner still needs to settle the [refresh event question](prd.md#open-questions).
After bundle deletion, the story IDs below are the remaining references to those stories.

## Decided without asking

| Choice | Where | Would change it |
|---|---|---|
| The fixer bounded the queue at 1,000 rows to cap memory growth during retries. Older events can be lost during an outage. | scripts/fixtures/renders/prd.md | A PRD latency or memory budget that sizes the queue. |
| S01 checks cookie flags in the sign-in header, leaving cross-site embeds untested. The example records no author or reason for this proof scope. | S01 | A PRD line naming the cross-site policy. |
| The author of the refresh fallback kept `signin` to preserve `signin \| signout`, so counts include refreshes. The author’s role is unknown. | S02 | The PRD's open question on refresh events being settled. |
| A reported drift moves audit writes after the response, so sign-in can finish before the row exists. Attribution and rationale are missing. | S02 | - |

<details>
<summary>Per-story detail</summary>

S01 moved cookie construction into one helper that every handler calls. S02 added a buffered audit writer with a 1,000-row bound.

</details>

<details>
<summary>Ship summary (tables for tooling)</summary>

## Ship summary

PRD: scripts/fixtures/renders/prd.md

| Story | Plan | Outcome | Requirements | Outcome proof |
|---|---|---|---|---|
| S01 | scripts/fixtures/renders/plan.json | [OC01] A page script cannot read the session cookie. | FR1 | tests.auth.test_session, 2 passed at 9c4e2a7 (local log) |
| S02 | scripts/fixtures/renders/plan.json | [OC01] Every sign-in attempt leaves one audit row. | FR2 | unmet with the queue full after review, no rerun recorded |
| S02 | scripts/fixtures/renders/plan.json | [OC02] A degraded audit store never fails a sign-in. | FR2 | tests.audit.test_signin_log, 3 passed at 9c4e2a7 (local log), no rerun recorded |

| Lens | Verdict | Reviewed commit | Remediated |
|---|---|---|---|
| code | FAIL | 9c4e2a7 | yes |
| gap | PASS | 9c4e2a7 | yes |
| security | not reviewed | - | - |
| outcome | not reviewed | - | - |

| Read closely | Files | Note |
|---|---|---|
| most-harm | `src/auth/session/cookie.ts` | Sets the flags for every session. |
| no-check | `src/audit/log/write.ts` | Dropping the oldest row when the queue is full trades audit completeness for sign-in latency. |
| unchecked | - | No security or outcome review ran. |
| unchecked | `src/auth/session/refresh.ts` | The code review marked it not reviewed. |
| unchecked | - | `npm run test:e2e` was skipped. |
| after-review | `src/audit/log/write.ts` | The queue bound landed after the review at `9c4e2a7`. |

Undo: reverting the merge restores the old cookie code, but sessions issued meanwhile keep their flags until they expire, and the audit rows written stay.

</details>
