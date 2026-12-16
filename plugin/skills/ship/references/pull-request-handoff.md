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

A local draft proves preparation only.
Check current host evidence before retrying.
Name the actual branch pair and revision for push, hosted draft, open PR or merge.
Leave unconfirmed stages and deployment unknown.

1. Require version `"2"`.
   For initial publication, require the publishing tip to match `headSha` and pending changes to preserve its tree before any commit or push.
   On mismatch require a fresh handoff.
   Push `headSha` directly to the approved head.
   Use `head` and `base` unless the host supplies the branches.
2. Use the supplied title and body. For `gh`, write the body beside the attachments so its relative paths resolve.
3. Upload the attachments, such as with `gh pr edit <number> --body-file <that file> --attach <path>#<alt>`, or `--attach <path>` for a recording.
4. Remove from the body the reference to each file it could not upload.
5. With a retained `shipped` plan and null `pr`, the host may commit the PR URL.
   Push only with authorization covering that URL-only commit directly atop `headSha` on the same branch.
