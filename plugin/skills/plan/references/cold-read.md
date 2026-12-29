# Cold Read

Fresh readers do the executor's job on the reviewed spec, against the code, and are graded against an answer key written before they run.
It finds what one rubric pass leaves: a spec that disagrees with the code, another document or itself, and a passage that reads two ways.

## Workflow

### 1. Write the key

Before any reader runs, write the answers you expect to the questions in § 2 for every story.
Keep the key outside the working tree, in the host's scratch or temp directory, because a reader that can open it can satisfy it.

### 2. Dispatch the readers

Spawn fresh `reviewer` subagents in one parallel batch, each over about three stories, or one over a single FIS.
Give each only the FIS and `plan.json` paths and the open items Preflight will close.
Its brief is to read the spec and the repository, write nothing, ask nothing, and return per story:

- the problem;
- the mechanism, as files and symbols;
- the first action;
- what has already been ruled out;
- the done test, as commands and thresholds;
- the open questions for the owner;
- `STALE:` every place the spec disagrees with the code, another project document or itself (a symbol, path, threshold, copy string or cited `file:line`), ranked by how much it would change what gets built.

Each answer cites its evidence and flags every guess.
A story's prerequisite that an earlier story has not built yet is no finding, and neither is a guess on a listed open item.

### 3. Grade

Grade each answer against the key:

- **match** – it leads to the same work;
- **miss** – it leads to different work, because the spec reads two ways or the key was wrong;
- **reader-knows-more** – the reader found what the key lacked, so check whether the spec needs it;
- **stale** – a `STALE:` item, confirmed at its source before any edit, because a reader misreads code and documents too.

### 4. Fix

Apply only the edits `self-review.md` § The contract's Fix bar allows.
A Fix-bar edit, like self-review's `Applied:` edits, is not authoring and gets no re-review.
Every other finding becomes a Note with its `blocks:` value, routed as a self-review Note is.
Sweep each finding's category across the spec set, every copy string, threshold or citation of its kind, not only the line named, and treat each hit as a finding of its own.

### 5. Repeat

Run the next round with new readers on the fixed spec, at most three rounds in all.
Stop after a round with no miss and no stale item that changes what gets built.
In the closing reply, report the rounds and what the last one found, because a clean round shows only that new readers agreed with the key, and a key you wrote without authoring the FIS cannot show an omission.
