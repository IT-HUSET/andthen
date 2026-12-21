# UI/UX – Wireframes Mode

Draw low-fidelity HTML wireframes for every required page and screen, showing layout and interactions.

Use the feature name from `REQUIREMENTS` in `OUTPUT_DIR` – `<Wireframes location>/<feature>/` (default location `docs/wireframes`).

## Workflow

### Phase 1: Requirements analysis

#### 1.1 Page inventory

List every page and screen from `REQUIREMENTS` in `OUTPUT_DIR/page-inventory.md`.
Include complex modals and overlays, and error, empty and loading states that need distinct layouts.

```markdown
# Page Inventory
## Pages to Wireframe
1. [page-name] - [brief description]
## Shared Navigation and Page Chrome
## Total: [N] wireframes required
```

**Gate**: `page-inventory.md` lists every page and distinct state.

### Phase 2: Wireframe creation

#### 2.1 Wireframe principles

Show layout and hierarchy with grayscale boxes and placeholders only.
Position major sections, containers (panels, cards), primary navigation and key CTAs with realistic content proportions.

**HTML structure**

- `<!DOCTYPE html>`, `viewport` meta tag and inline CSS in `<style>`
- CSS grid/flex with a `@media (max-width: 768px)` breakpoint
- `system-ui` font, `#f5f5f5` background
- White `.box` containers with `2px solid #ddd`
- `.placeholder` divs with `#e0e0e0` background and `2px dashed #999`
- `.btn` in `#666`

#### 2.2 Parallel creation

Dispatch one implementer subagent per inventory page in parallel.
Each writes only its page, never re-entering this mode because that repeats inventory and validation per page.

Give each subagent

- Section 2.1's HTML structure and the inventory's Shared Navigation and Page Chrome verbatim,
- its `OUTPUT_DIR/[page-name].html` target, page name and purpose,
- key content, sections and responsive requirements.

Each returns its file path.

**Gate** – 100% page coverage, with a separate wireframe for each page and distinct state in the inventory.
Skipping a "similar" one leaves that surface undesigned.

### Phase 3: Validation

#### 3.1 Visual validation

Spawn a fresh reviewer subagent to invoke the `andthen:visual-validation` skill on every wireframe page at all four viewports.
Ask the reviewer to check for missing UI states.

- Mobile 375×667
- Tablet 768×1024
- Desktop 1280×800
- Wide 1920×1080

Have the reviewer save screenshots to `OUTPUT_DIR/screenshots/[page]-[viewport].png`, overriding the default capture directory.
Request a report by page and viewport in `OUTPUT_DIR/validation-report.md`.

If the reviewer finds no automation that can set viewports and capture screenshots, report validation as not run and explain why.
Manual browsing does not qualify.

#### 3.2 Refinement

Fix each P1 and P2 finding and re-validate what the fix touched, then make the pages consistent.

**Gate**: the report holds no P1 or P2 finding and no `not judged` region for any page and viewport, or validation is reported as not run.

### Phase 4: Documentation

Mark every wireframe complete in `OUTPUT_DIR/page-inventory.md`.
Make `OUTPUT_DIR/index.html` a grid with each wireframe's iframe preview, title, short description and file link.

**Gate**: `index.html` links every wireframe in the inventory.
