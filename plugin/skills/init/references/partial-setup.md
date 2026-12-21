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

- **Unlisted documents**: for each AndThen document or folder found without an Index entry, append its line per Step 2a, in the shape the Index already uses, never rewriting the Index.
- **First-write sentences**: make the Index preamble's match `CLAUDE.template.md`'s.
- **Project Overview**: when empty or a `TODO`, fill it per Step 2a.
- **Missing sections**: add them per Step 2a.
- **Seeded documents** – follow Step 2a for tier derivation, seeding and the `Key Dev Commands` merge.
- **Gitignore hygiene**: apply per Step 2a.

**Gate**: Every AndThen document or folder found has an Index entry, and nothing was created beyond `.gitignore` and the documents Step 2a seeds – then Step 3.
