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

1. Require version `"2"`. Before committing or pushing, verify the publishing branch points to `headSha` and its pending changes would leave that commit’s tree intact. On mismatch request a fresh handoff. Push `headSha` directly; use `head` and `base` unless the host supplies the branches.
2. Use the supplied title and body. For `gh`, write the body beside the attachments so its relative paths resolve.
3. Upload the attachments, such as with `gh pr edit <number> --body-file <that file> --attach <path>#<alt>`, or `--attach <path>` for a recording.
4. Remove from the body the reference to each file it could not upload.
5. Where a kept bundle's `plan.json` carries `shipped` with `pr` null, it may set `pr` to the pull request's URL, then commit and push that.
