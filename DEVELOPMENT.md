# Development

AndThen has no build step, because it is a skill bundle.

## Testing

Run every command from the repo root.
In the run-one-test row, `{file}` is a dotted module path (not a slash path) and `{test}` is `Class.method`.

| Tier | Command | Description |
|------|---------|-------------|
| fast | `python3 -m unittest discover -s tests && python3 evals/test_checks.py && python3 scripts/validate-plugin.py` | Per-change gate: every `tests/` suite (the shipped-surface word budget included), the evals checks, and the plugin content check |
| full | `python3 -m unittest discover -s tests && python3 evals/test_checks.py && python3 scripts/validate-plugin.py && python3 scripts/audit-cookbook.py && python3 scripts/andthen.py install --loose --dry-run --skills-dir .agent_temp/loose-preview` | Before a release or merge: the fast tier plus the CI release checks (cookbook and README invocations) and the loose-skill packaging preview |
| run one test | `python3 -m unittest {file}.{test}` | One test, e.g. `python3 -m unittest tests.test_audit_cookbook.FiringTest.test_missing_skill_fires` |
| eval smoke | `python3 -m evals.run smoke --provider both --jobs 5` | Live run of a few minutes: seven cells under the 300 s smoke bar on both hosts |
| eval full | `python3 -m evals.run full --provider both --jobs 5` | Live run before a release: every case on Claude plus smoke on Codex; case names in place of a tier run just those |
| eval lean | `python3 -m evals.run full --provider both --jobs 16 --profile lean` | Diagnostic run of the same cases with reduced model effort. Use `eval full` for release evidence. |
| eval compare | `python3 -m evals.compare <case> --provider claude --baseline <git-ref> --jobs 10 [--cap 20] [--criterion <id>]` | Live A/B of the working tree's `plugin/` against the ref's on one case, until `evals/decide.py` calls it or `--cap` per arm |
| eval regrade | `python3 -m evals.regrade <retained-run> [--rubric <rubric.json>] [--profile <name>]` | Live judge only, reusing the original check outcomes and saved subject evidence |
| shipped-surface words | `find plugin -name '*.md' ! -name README.md ! -path '*/templates/agents/copilot/*' -print0 \| xargs -0 cat \| wc -w` | The count `tests/surface-budget.json` caps, equal to the test's `surface_words()` |
| plan check | `python3 evals/validate_plan.py docs/temp/specs/<feature>/plan.json` | Stdlib schema check of one `plan.json`: `OK:` or one `ERROR:` line per violation |

Before running a live eval (`eval smoke`, `eval full`, `eval lean`, `eval compare`, `eval regrade`):

- Ask the user first, because each run spends their subscription.
- Read `evals/README.md`, and `AGENTS.md` § General Principles for the Codex gate and the no-edit rule while a tier runs.
- Check the prerequisites: `dartclaw-workflow` (DartClaw 0.26.1 or later) and the CLI and subscription credentials of each host the run names (`claude`, `codex`), or for `eval regrade` only the selected judge's credentials.

Other cautions:

- Read `evals/README.md` before authoring an eval case.
- Count the shipped surface with the `shipped-surface words` row, never an inline script, which the repo hook blocks.
- `plan check` needs no `jsonschema`, which is not installed.
- Run `python3 scripts/andthen.py install --loose` only with `--skills-dir` or `--dry-run`.
  Bare, it refuses while the local Codex plugin is installed, and otherwise writes into `~/.agents/skills`.
  `validate-plugin.py` and the `--dry-run` preview write nothing, so run the preview on its own when you touch loose-skill packaging.

## Refreshing your installs

Run `python3 scripts/andthen.py install` to refresh your own installs from this checkout.

- `--claude-only`, `--codex-only` and `--copilot-only` narrow it, and `--dry-run` previews it.
- It uninstalls and reinstalls on every host it finds and diffs the cache against `plugin/`, because Claude Code and Codex cache by version and an in-place update keeps the stale copy.
- It places nothing in your home folder beyond the plugin unless you pass `--roles` (role agents) or `--trust` (Codex trust in `config.toml`).
  The rules and the output style stay `init`'s.
- Never install a copy under another plugin name, because the name is the `andthen:` namespace and a renamed copy's skills call the installed release's.

## GitHub Pages

The public guide follows `main`.
In the repository's [Pages settings](https://github.com/IT-HUSET/andthen/settings/pages), select **GitHub Actions** as the publishing source once.
After that, a change to the site that reaches `main` deploys through [Publish AndThen site](.github/workflows/pages.yml).
To publish the current version again, run that workflow from the Actions tab with `main` selected.

The workflow uploads `index.html`, `site/` and `assets/`.
Its deployment link gives the live address, by default `https://it-huset.github.io/andthen/`.
For a local preview, open the repository's `index.html` in a browser.

## Release

Publish only with the user's authorization, because a push without it has waited hours for approval in an unattended run.

1. Bump the version per § Version bump below, unless the branch's first commit already did.
   Set `## [<version>]` in `CHANGELOG.md` to `## [<version>] – <date>`, with the date from `date +%Y-%m-%d` at tag time (rename `## [Unreleased]` if that is still the heading).
   Run the `full` tier, then commit titled `<version>`.
2. Refresh your installs on every host (§ Refreshing your installs) and restart sessions, because Claude Code and Codex cache by version and a session otherwise loads the previous release's skills.
3. Open the feature branch's pull request into `develop`, wait for its checks, and squash-merge with title `<version>` and a message pointing to its CHANGELOG section.
4. Run `git fetch origin`, tag the squash merge's commit with `git tag -a v<version> -m <version> <sha>`, and publish the tag with `git push origin v<version>`.
   Leave `main` in place while real users test the tagged version on `develop`.

### Promoting to `main`

After the maintainer accepts that testing:

1. Run `git fetch origin`.
2. Verify that the tagged commit contains `origin/main` and belongs to `origin/develop`:
   `git merge-base --is-ancestor origin/main 'v<version>^{commit}'` and `git merge-base --is-ancestor 'v<version>^{commit}' origin/develop`.
3. Promote that exact commit with `git push origin 'v<version>^{commit}:refs/heads/main'`.

A rejected fast-forward means `main` holds work the tested commit lacks.
Integrate it and test a new version rather than moving the tag or forcing the push.

### Patch release into `main`

A patch whose pull request targets `main` (`AGENTS.md` § Git Remotes) replaces steps 3–4 of § Release.

1. Put the version bump and the dated `CHANGELOG.md` heading in the pull request, dated the day you merge and tag, because nothing is committed to `main` outside a pull request.
2. Once it merges, run `git fetch origin`, then `git tag -a v<version> -m <version> origin/main`, then `git push origin v<version>`.
3. Carry `develop` onto that commit.
   Where the two refs were level, run `git push origin origin/main:refs/heads/develop`.
   Otherwise run `git merge origin/main` on `develop` and push the result, because a `develop` holding its own pre-release work cannot be fast-forwarded.

### Version bump

A version bump is one commit titled with the version.
It:

- sets the version in `CHANGELOG.md`, the `andthen` entry of `.claude-plugin/marketplace.json`, and both `plugin.json` files (`plugin/.claude-plugin/plugin.json`, `plugin/.codex-plugin/plugin.json`), while `.agents/plugins/marketplace.json` carries none;
- opens `## [<version>]` in `CHANGELOG.md`, renaming `## [Unreleased]` when present.

CI fails on version skew and reads only the first bracketed semver in `CHANGELOG.md`, so the heading's date can wait for the tag.
A pre-release bump renames its release's one cumulative section to `## [<version>-rc.N]` instead of opening another, and the release renames it `## [<version>] – <date>`.
