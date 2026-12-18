# Pull Request Handoff

Write only `pull-request.json` and its attachments to the output folder.

### `pull-request.json`

```json
{"schemaVersion": "2", "base": "<branch>", "head": "<branch>", "headSha": "<full commit ID>", "title": "<title>", "body": "<body>", "attachments": [{"path": "<path>", "alt": "<alt text>"}]}
```

- `headSha` is the full lowercase hexadecimal ID of the prepared commit. `head` and `base` name the PR branches.
- End `body` with the Ship summary. Above it reference each kept capture or SVG as `![<alt text>](<path>)` so upload rewrites the link.
- List those files in `attachments`, or `[]` for none. Use files inside the handoff folder, with relative paths free of spaces and `#`. Honor the host’s count, size and format limits; report any omitted capture. For recordings use the filename in the body and `null` for `alt`.

### What the host does

Never report a push or PR from the local draft alone.
Before retrying a push or PR creation, check what the host already has.
Report the branch pair and revision each confirmed stage reached: push, hosted draft, open PR or merge.
Report unconfirmed stages and deployment as unknown.

Before any initial commit, push or PR creation, require all of the following:

- Version `"2"`.
- The branches the host will use, including any it was told to use instead, equal `head` and `base`.
- The publishing tip matches `headSha` and pending changes preserve its tree.
- Current authorization covers the action on that branch pair and revision.
  Handoff consent covers preparation only.

If either branch, the tip or the tree differs, require a fresh preview and handoff.

1. Push `headSha` directly to the approved head.
2. Use the supplied title and body.
   For `gh`, write the body beside the attachments so its relative paths resolve.
3. Upload the attachments, such as with `gh pr edit <number> --body-file <that file> --attach <path>#<alt>`, or `--attach <path>` for a recording.
4. Remove from the body the reference to each file it could not upload.
5. With a retained `shipped` plan and null `pr`, the host may commit the PR URL.
   Push only with authorization covering that URL-only commit directly atop `headSha` on the same branch.
