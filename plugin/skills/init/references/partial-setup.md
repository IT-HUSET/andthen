# Partial Setup

Repairing a project that already has `CLAUDE.md` and/or `AGENTS.md`: the defaults it applies, and the offers passed to Step 3.

## Host files

If both `CLAUDE.md` and `AGENTS.md` exist without the thin import, offer the conversion to the Step 2a layout.
Taken up, merge any CLAUDE.md-only content into `AGENTS.md`, then rewrite `CLAUDE.md` to `@AGENTS.md` plus a `## Claude Code` section for genuinely Claude-specific instructions.
Until then, apply the defaults below to the file that holds the Index, else to `AGENTS.md`.

If only one exists, repair it, and offer its counterpart when a host in play does not read it.
Taken up:

- an existing `AGENTS.md` gets a thin `CLAUDE.md` import;
- an existing `CLAUDE.md` alone is promoted (`git mv CLAUDE.md AGENTS.md`), and the thin `CLAUDE.md` import is created.

## Apply the defaults

Apply these:

- **Unlisted documents**: for each AndThen document or folder found without an Index entry, append its line from `project-document-templates.md` § Index entries at the path where it was found, in the shape the Index already uses, never rewriting the Index.
- **First-write sentences**: make the Index preamble's match `CLAUDE.template.md`'s.
- **Project Overview**: when empty or a `TODO`, fill it per Step 2a.
- **Missing sections**: add them to the root agent instruction file(s), leaving no `TODO`, per Step 2a. In the thin-import layout they belong in `AGENTS.md`, never the thin `CLAUDE.md`.
- **Seeded documents**: when Step 1 found a manifest, derive tiers as in Step 2a.
  Seed missing documents per Step 2a, last, and merge any derived tiers into an existing `Key Dev Commands` document that lacks them.
- **Gitignore hygiene**: apply per Step 2a.

**Gate**: Every AndThen document or folder found has an Index entry and the preamble's first-write sentences match the template's; no section this run wrote holds a `TODO`; `.gitignore` carries both entries; each document Step 2a seeds that applies exists, and with a manifest `Key Dev Commands` declares the tiers; nothing else was created – then Step 3.
