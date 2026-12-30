# Refactor Invariants

Cross-file invariant pass for the `code` and `gap` lenses, loaded when the diff shape fires a trigger below.
Findings merge into the primary lens's findings.


## Trigger Conditions (any one)

- Diff deletes a file, public symbol, exported member, or configuration/schema key
- Diff renames or moves a symbol or file (git rename detection, or grep-detectable rename)
- Diff introduces a cache, memoized value, or "resolve once, consume many" result
- Diff moves a check between lifecycle stages (load-time → runtime, build-time → install-time, sync → async, validator → caller precondition, …)
- Diff generates artifacts that must obey the same rules as authored ones (codegen, synthetic config, scaffolded steps)
- Diff migrates data shape across a schema/storage boundary (frontmatter relocation, column move, file-format change)
- Diff threads a new required parameter through helper signatures


## Invariant Checks

Apply only the checks whose trigger fired. Every finding is backed by project-native search evidence (`rg`, `ast-grep`, IDE find-references, a language LSP), never asserted from memory.

1. **Deletion completeness** – no reference to a deleted symbol, file, or key remains in any package's code, tests (deleted, not skipped; orphan fixtures cleaned), registration sites (routes, exports, DI containers, manifests, build configs), documentation, or downstream skills, CLIs, scripts, and external tooling.
2. **Resolve-once, consume-many** – every consumer of a cache, memoized result, or resolved value the diff introduces reads that value.
   A second derivation site is a finding even when it yields the same value today, because the two desync silently.
3. **Lifecycle relocation** – when a check moves between lifecycle stages:
   - old call sites are removed, not commented or feature-gated;
   - tests exist at the new stage **and would fail against the pre-change code**;
   - documentation and consumers that assumed the old timing are updated.
4. **Generated-artifact obedience** – every synthetic artifact the diff introduces passes the validators, precondition checks, and invariants authored artifacts satisfy.
5. **Schema / data migration** – a contract test comparing pre/post resolved behavior proves equivalence, not a reading of the code, because inlined defaults, fallback chains, and override precedence drift silently.
6. **Parameter threading** – when a new parameter encodes a correctness invariant, every call site provides it.
   Making such a parameter defaulted or optional is a finding, because it masks the call sites that should have been updated.
