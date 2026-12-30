# Domain – Glossary Mode

Read the codebase, docs, and conversation as source material.

## Workflow

### 1. Gather context

Merge into the existing `Ubiquitous Language` document.
Regenerate it in full only when the user asks, because that discards curated terms.

Explore for domain-relevant sources, focused on `INPUT` when it is given, including the `Product` document.
On a large codebase, spawn `worker` subagents whose prompts carry the source areas to scan and a read-only scope.

**Gate**: every source area in scope is scanned.

### 2. Extract domain terms

Extract each source's domain terms, actions, states, rules and relationships included, and leave out technical jargon such as framework and library names.
Note every inconsistency: one concept named differently across files.

### 3. Resolve ambiguity and synonymy

- **Synonym clusters** – terms for the same concept get one **canonical term**.
- Qualify **overloaded terms** by bounded context, e.g. "account" as user, billing or bank account.
- **Merge** new terms into the existing glossary, marking additions `(new)` and changes `(updated)`.

**Gate**: each term belongs to one cluster, is marked overloaded or stands alone with its meaning unconfirmed.
Keep unconfirmed terms out of synonym lists. Resolve or list every Step 2 inconsistency.

### 4. Write the glossary

Group the `## [Domain Cluster]` headings by the `Domain Map`'s bounded contexts when it has them, and draw the `Bounded Context` values from them, so the glossary and the map stay aligned.
Without contexts, group by its subdomains and leave the `Bounded Context` column empty.
Without a Domain Map, group by domain theme.

Write each `## Overloaded Terms` context exactly as a cluster heading or `Bounded Context` value spells it, so a reader can join each meaning to its context.

Write the `Ubiquitous Language` document keeping its shape: cluster tables, then `## Overloaded Terms`.
Each Definition says only what the term is and where it lives.

## Output

Print the output path.
