# UI/UX – Design System Mode

Turn feature requirements into a focused design system: essential visual language, design tokens, component styles, and documentation.

Bound from `ARGUMENTS`:

- `CONCEPT_DIR` – optional: a concept design, mockups, or an existing design system.
- `OUTPUT_DIR` – the `Design System` document location (default `docs/design-system`).

## Workflow

### Phase 1: Input analysis

Extract from `REQUIREMENTS` the components needed, the visual hierarchy, and the brand, platform, and accessibility requirements.

### Phase 2: Design research

Run parallel implementer subagents for research unless `CONCEPT_DIR` gives sufficient direction.
Give each its topic and relevant Phase 1 requirements and ask for a findings summary.
Save substantial research only, under `<project_root>/.agent_temp/research/design/`.

**Gate**: the component list and visual direction are settled.

### Phase 3: Design tokens

Keep the **canonical** `DESIGN.md` front matter (Phase 5) in sync with its CSS custom property export for web use, `OUTPUT_DIR/tokens.css`.
Use these names in the CSS export.

- Colors: `--color-{role}[-{variant}]` (`--color-primary`, `--color-primary-dark`, `--color-gray-50` through `--color-gray-900`, `--color-success`, `--color-error`)
- Typography: `--font-{property}` and `--text-{size}` (`--font-sans`, `--font-normal: 400`, `--text-xs` through `--text-3xl`)
- Spacing: `--space-{n}` on an 8px base grid (`--space-1` through `--space-8`)
- Layout: `--container`, `--mobile: 640px`, `--tablet: 768px`, `--desktop: 1024px`
- Effects: `--shadow-{level}` (3 levels), `--radius[-{variant}]` (3 variants), `--transition`

Choose distinctive typography and a dominant color with clear accents.
Avoid generic AI aesthetics and default stacks.
Use semantic colors (success, error, warning) only when needed.

### Phase 4: Component styles

Write each component's base and variant styles in `OUTPUT_DIR/components.css`.

**Gate** – `components.css` uses design tokens for all values, with none hardcoded.

### Phase 5: Documentation and showcase

Use the DESIGN.md format for `OUTPUT_DIR/DESIGN.md`.
Start with machine-readable YAML front matter between `---` fences, keyed by category.

- `colors:` – role → CSS color value (hex, rgb, oklch)
- `typography:` – named text style → `family`, `size`, `weight`, `lineHeight`, `letterSpacing`
- `rounded:` – border-radius scale
- `spacing:` – spacing scale (8px base grid)
- `components:` – named UI element → token-referencing properties (`backgroundColor`, `textColor`, `padding`, `rounded`, …)

In the human-readable Markdown body, explain why and when to use each design choice.
Keep applicable sections in order – **Overview, Colors, Typography, Layout, Elevation & Depth, Shapes, Components, Do's and Don'ts**.

Build an interactive `OUTPUT_DIR/showcase.html` with

- every color swatch and its hex value,
- the typography scale and a spacing visualization,
- live examples of every component variant, interactive states and code snippets,
- a light/dark theme toggle where applicable.

**Gate**: every `tokens.css` property has its `DESIGN.md` front-matter value.
