# UI/UX – Mockups Mode

Turn feature requirements into clickable, hi-fi HTML Mockups of every page and flow, built on the project's design system, so the builder and customers judge the design before anything is built.

Bound from `ARGUMENTS`:

- `DESIGN_DIR` – required: the `Design System` location holding `DESIGN.md`, or the design-system mode's `OUTPUT_DIR` earlier in this run.
- `WIREFRAMES` – the feature's folder under the `Wireframes` location, when it exists.
- `OUTPUT_DIR` – `<Mockups location>/<feature>/` (default location `docs/mockups`), the feature named as `REQUIREMENTS` names it.

A Mockup folder is frozen and standalone: it links nothing outside itself, so it opens anywhere and stays what was approved after the design system changes.

## Workflow

### Phase 1: Inventory

In `OUTPUT_DIR/inventory.md` list

- every required page and distinct state,
- each flow's ordered pages and interactions,
- shared navigation and page chrome.

Read `WIREFRAMES` when present and leave the folder untouched.
Mockups may change the layout without listing the changes.

**Gate**: every page, state, and flow the requirements imply is in the inventory.

### Phase 2: Mockup creation

#### 2.1 Mockup principles

- Copy `tokens.css`, `components.css`, and the assets the pages use from `DESIGN_DIR` into `OUTPUT_DIR`, and style every page from them, so it renders from disk with no server.
- Without `tokens.css` in `DESIGN_DIR`, write it into `OUTPUT_DIR` from `DESIGN.md`'s front matter.
- Write realistic text drawn from `REQUIREMENTS`, and a labelled placeholder for each image.
- Make every inventory flow walkable through linked pages and in-page interactions (dialogs, tabs, error and empty states, form steps).
  Store no data and run no data logic.
- Build what the design system lacks from its tokens, and report it.

#### 2.2 Parallel creation

Dispatch one implementer subagent per inventory page in parallel.
Each writes only its page, never re-entering this mode because that repeats inventory and validation per page.

Give each subagent

- Section 2.1 and the shared navigation and page chrome verbatim,
- the copied stylesheet paths and its `OUTPUT_DIR/[page-name].html` target,
- the page's purpose and content, plus links and interactions from the inventory's flows.

Each returns its path and what it built beyond the design system.
Write `OUTPUT_DIR/design-system-gaps.md` listing any additions.

**Gate**: every page in the inventory has a Mockup.

### Phase 3: Validation

Spawn a fresh reviewer subagent to invoke the `andthen:visual-validation` skill on every Mockup page at all four viewports.
The reviewer judges against `DESIGN_DIR` and `REQUIREMENTS`, never `WIREFRAMES`.

- Mobile 375×667
- Tablet 768×1024
- Desktop 1280×800
- Wide 1920×1080

Have the reviewer save screenshots to `OUTPUT_DIR/screenshots/[page]-[viewport].png`, overriding the default capture directory.
Request the report at `OUTPUT_DIR/validation-report.md`.

If the reviewer finds no automation that can set viewports and capture screenshots, report validation as not run and explain why.
Manual browsing does not qualify.

Ask the reviewer to report

- text and UI component contrast below WCAG 2.x AA;
- colour and size values outside the design system's tokens;
- a click-through of every inventory flow, naming each link or interaction that leads nowhere;
- any network request a page makes when opened over `file://`.

Fix each P1 and P2 finding and re-validate what the fix touched.

**Gate**: the report holds no open P1 or P2 finding and no `not judged` region, or validation is reported as not run.

### Phase 4: Hub

In `OUTPUT_DIR/index.html` link each page with its title and purpose.
Stamp the hub with the design system used – its `DESIGN.md` path and that file's last-change date.

**Gate**: `index.html` links every inventory page and carries the stamp.
