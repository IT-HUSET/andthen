# Pull Request Handoff

> What `ship --no-push` leaves for the caller that pushes the branch and opens the pull request, such as a workflow host.
> Hosts parse `pull-request.json` as specified here, so write its keys and the body's references exactly.

## Output

Write `pull-request.json` and each attachment file beside it into the output folder, and nothing else there.

### `pull-request.json`

```json
{"schemaVersion": "1", "base": "<branch>", "head": "<branch>", "title": "<title>", "body": "<body>", "attachments": [{"path": "<path>", "alt": "<alt text>"}]}
```

- `schemaVersion` – the string `"1"`, raised by a change a host must read differently.
- `base` – the pull request's base branch.
- `head` – the branch holding the handed-off commit.
- `title`, `body` – the pull request's title and body, the body ending on the Ship summary.
- `attachments` – one entry per kept capture and SVG, `[]` with none:
  - `path` – the file's path relative to the folder holding `pull-request.json`, its name free of spaces and `#`, because `--attach <path>#<alt>` splits at the first `#`;
  - `alt` – its alt text, or `null` for a recording, which GitHub plays without alt text.

The body references each attachment above the Ship summary as `![<alt text>](<path>)`, a recording's alt text its file name, because `gh pr edit --attach` rewrites only that form to the uploaded file.

### What the host does

1. Push `head`, then open the pull request against `base` with `title` and `body`.
2. Write `body` to a file in the handoff folder, because `gh` resolves the body's paths from that file's directory.
3. Upload the attachments, such as with `gh pr edit <number> --body-file <that file> --attach <path>#<alt>`, or `--attach <path>` for a recording.
4. Remove from the body the reference to each file it could not upload.
5. Where a kept bundle's `plan.json` carries `shipped` with `pr` null, it may set `pr` to the pull request's URL, then commit and push that.
