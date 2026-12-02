Run the staged `andthen:plan` skill with `--auto docs/specs/run-summary`.
Cut exactly the three shippable increments the PRD describes, one story per FR.
Leave the PRD unchanged and return the workspace-relative plan.json path.
In dispatch_evidence, give each story's ID and the batch in which its author was actually launched.
Calls launched without waiting for an author's return belong to the same batch.
Number batches in launch order starting at 1.
