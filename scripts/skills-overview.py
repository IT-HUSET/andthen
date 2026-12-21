#!/usr/bin/env python3
"""Emit the README figures: assets/skills-overview.svg, assets/choose-path.svg,
assets/records-and-models.svg and assets/start-a-project.svg.

The overview serves two roles: GitHub's README renders it through <img> (static,
dark-mode aware via prefers-color-scheme); opened directly from raw GitHub
(image/svg+xml, inline styles allowed, scripts blocked) the CSS-only
hover/focus hotspots show each skill's purpose in the bottom panel.
choose-path, the which-skill-starts-the-work flowchart, records-and-models, who
writes and reads the records that describe a project, and start-a-project, the steps
after init in a new project and in an existing codebase, are static.

Rerun after a skill is added, renamed, or removed – the layout is computed,
the inventory, the one-line purposes, and the routing questions are the tables below.
"""
from pathlib import Path

W = 1160
BX, BW = 24, W - 48          # band x / width
BR = BX + BW                 # band right edge
LX = BX + 22                 # flow start inside a band
BH = 44                      # step box height
PANEL_H = 86
SANS = "ui-sans-serif, -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

out = []


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x, y, s, cls="t1", size=13, anchor="start", family=SANS, weight=None, spacing=None):
    a = [f'x="{x:.0f}"', f'y="{y:.0f}"', f'class="{cls}"', f'font-size="{size}"', f'font-family="{family}"']
    if anchor != "start":
        a.append(f'text-anchor="{anchor}"')
    if weight:
        a.append(f'font-weight="{weight}"')
    if spacing:
        a.append(f'letter-spacing="{spacing}"')
    out.append(f'<text {" ".join(a)}>{esc(s)}</text>')


def band(x, y, w, h, cls, kicker, title, sub):
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" class="{cls}"/>')
    text(x + 22, y + 26, kicker, "kick", 11, family=MONO, spacing="0.12em")
    text(x + 22, y + 50, title, "t1", 16, weight="600")
    for i, ln in enumerate(sub if isinstance(sub, list) else [sub]):
        text(x + 22, y + 69 + i * 16, ln, "t2", 12)


def arrow(x1, y1, x2, y2):
    out.append(f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" class="arrow" marker-end="url(#ah)"/>')


def seg(x1, y1, x2, y2):
    out.append(f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" class="arrow"/>')


def link(x1, y1, x2, y2):
    out.append(f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" class="link" stroke-dasharray="4,4"/>')
    out.append(f'<circle cx="{x1:.0f}" cy="{y1:.0f}" r="3.5" class="dot"/><circle cx="{x2:.0f}" cy="{y2:.0f}" r="3.5" class="dot"/>')


def detail(kicker, lines):
    out.append('<g class="d">')
    out.append(f'<rect x="{BX}" y="{PANEL_Y}" width="{BW}" height="{PANEL_H}" rx="14" class="panel"/>')
    text(BX + 22, PANEL_Y + 26, kicker, "dk", 10.5, family=MONO, spacing="0.12em")
    for i, ln in enumerate(lines if isinstance(lines, list) else [lines]):
        text(BX + 22, PANEL_Y + 48 + i * 18, ln, "db", 13.5)
    out.append('</g>')


def node(x, y, w, h, label, cls, sub=None, size=13, rx=9):
    """A skill box: the name in mono, an optional line under it."""
    out.append(f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" rx="{rx}" class="{cls}"/>')
    ly = y + h / 2 + size * 0.36 - (7 if sub else 0)
    text(x + w / 2, ly, label, cls + "-t", size, anchor="middle", family=MONO, weight="600")
    if sub:
        text(x + w / 2, ly + 15, sub, cls + "-s", 11.5, anchor="middle")


def hot(key, x, y, w, h, label, cls, kicker, body, sub=None, size=13, rx=9, asks=False):
    """A hotspot: box + label, plus a detail block drawn in the bottom panel; asks marks a step that interviews you."""
    out.append(f'<g class="hot" tabindex="0" data-hotspot="{key}">')
    node(x, y, w, h, label, cls, sub, size, rx)
    if asks:
        bubble(x + w - 13, y + min(10, h / 2))
    detail(kicker, body)
    out.append('</g>')


def bubble(cx, cy):
    """A speech bubble: the step interviews you."""
    out.append(f'<rect x="{cx - 6.5:.1f}" y="{cy - 5:.1f}" width="13" height="9" rx="2.5" class="cp"/>')
    out.append(f'<path d="M{cx - 4:.1f},{cy + 3:.1f} l0,4 l4,-4 z" class="cp"/>')


def marker(n, cx, cy, r=10):
    """A numbered human-gate badge, or with n None the hollow ring of an optional read."""
    if n is None:
        out.append(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r * 0.55:.1f}" class="cp-ring"/>')
        return
    out.append(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r}" class="cp"/>')
    text(cx, cy + r * 0.45, str(n), "cp-t", r * 1.25, anchor="middle", family=MONO, weight="700")


class Flow:
    """Left-to-right cursor for a row of boxes and arrows."""
    def __init__(self, x, y, h=BH):
        self.x, self.y, self.h = x, y, h

    def box(self, w, **kw):
        hot(x=self.x, y=self.y, w=w, h=self.h, **kw)
        self.x += w
        return self.x - w / 2

    def stack(self, w, items):
        """Two stacked dashed boxes occupying one step slot – the design stage."""
        h = (self.h - 6) / 2
        for i, kw in enumerate(items):
            hot(x=self.x, y=self.y + i * (h + 6), w=w, h=h, cls="pre", size=11.5, rx=5, **kw)
        self.x += w
        return self.x - w / 2

    def arrow(self, gap=18, gate=None, read=False):
        arrow(self.x + 6, self.y + self.h / 2, self.x + gap, self.y + self.h / 2)
        if gate or read:
            marker(gate, self.x + (gap + 6) / 2, self.y - 12)
        self.x += gap + 6

    def ship(self, gate, **kw):
        """The ship skill and its PR / MR – the last gate, so the badge sits on the pill, not the arrow into it."""
        hot(x=self.x, y=self.y + 7, w=56, h=self.h - 14, label="ship", cls="pill", size=12, rx=15, **kw)
        marker(gate, self.x + 28, self.y - 12)
        self.x += 56


# ---------------------------------------------------------------- document
def begin(w, h, title):
    """Open a figure: both share one palette, so they read as one set in light and dark."""
    out.clear()
    out.append(f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="ttl" font-family="{SANS}">')
    out.append(f'<title id="ttl">{title}</title>')
    out.append(STYLE)
    out.append('<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="ah"/></marker></defs>')
    out.append(f'<rect width="{w}" height="{h}" class="bg"/>')


def write(name):
    out.append('</svg>')
    target = Path(__file__).resolve().parents[1] / "assets" / name
    target.write_text("\n".join(out) + "\n")
    print(f"wrote {target.relative_to(Path.cwd())} {target.stat().st_size} bytes")


STYLE = '''<style>
.bg{fill:#FBF8F3}
.t1{fill:#1A140E}.t2{fill:#5E564C}.t3{fill:#6F665B}
.kick{fill:#2C5738}
.band-flow{fill:#F2F6F3;stroke:#B9D0BD;stroke-width:1.5}
.band-art{fill:#FFFFFF;stroke:#D4C9B3;stroke-width:1.5;stroke-dasharray:6,5}
.band-core{fill:#FFFFFF;stroke:#B9D0BD;stroke-width:1.5}
.band-roles{fill:#F5F0E7;stroke:#D4C9B3;stroke-width:1.5}
.step{fill:#21452C}.step-t{fill:#FBF8F3}.step-s{fill:#B9D0BD}
.exec{fill:#11251A}.exec-t{fill:#FBF8F3}.exec-s{fill:#8DB294}
.tail{fill:#3E6E48}.tail-t{fill:#FBF8F3}.tail-s{fill:#DFEAE1}
.pre{fill:#FFFFFF;stroke:#8DB294;stroke-width:1.5;stroke-dasharray:5,4}.pre-t{fill:#21452C}.pre-s{fill:#5E564C}
.core{fill:#FBF8F3;stroke:#8DB294;stroke-width:1.5}.core-t{fill:#21452C}.core-s{fill:#5E564C}
.role{fill:#E9E1D2}.role-t{fill:#1A140E}.role-s{fill:#5E564C}
.pill{fill:none;stroke:#A84F18;stroke-width:2}.pill-t,.pill-s{fill:#A84F18}
.cp{fill:#A84F18}.cp-t{fill:#FFFFFF}.cp-ring{fill:none;stroke:#A84F18;stroke-width:2}
.card{fill:#FBF8F3;stroke:#D4C9B3;stroke-width:1.5;stroke-linejoin:round}.card-t{fill:#1A140E}.card-s{fill:#5E564C}
.rec{fill:#FBF8F3;stroke:#A84F18;stroke-width:1.5}.rec-t{fill:#1A140E}.rec-s{fill:#5E564C}
.fold{fill:#E9E1D2;stroke:#D4C9B3;stroke-width:1.5;stroke-linejoin:round}
.arrow{stroke:#5E564C;stroke-width:1.8;fill:none}.ah{fill:#5E564C}
.link{stroke:#8A8075;stroke-width:1.3}.dot{fill:#8A8075}
.panel{fill:#11251A}.dk{fill:#E29A63}.db{fill:#FBF8F3}.dh{fill:#8DB294}
.hot{cursor:pointer}.hot:focus{outline:none}
.hot:hover>rect,.hot:focus>rect,.hot:hover>.card,.hot:focus>.card{stroke:#C46326;stroke-width:2.5;stroke-dasharray:none}
.d{display:none;pointer-events:none}.hot:hover .d,.hot:focus .d{display:block}
:root:has(.hot:hover) .hot:focus:not(:hover) .d{display:none}
@media (prefers-color-scheme:dark){
.bg{fill:#0F1A13}
.t1{fill:#FBF8F3}.t2{fill:#C9C0B2}.t3{fill:#A39A8D}
.kick{fill:#8DB294}
.band-flow{fill:#172A1D;stroke:#2C5738}
.band-art{fill:#131C16;stroke:#3D362E}
.band-core{fill:#142218;stroke:#2C5738}
.band-roles{fill:#1C1A15;stroke:#3D362E}
.step{fill:#3E6E48}.step-s{fill:#DFEAE1}
.exec{fill:#2C5738}.exec-s{fill:#B9D0BD}
.tail{fill:#5F8E69}.tail-t,.tail-s{fill:#0F1A13}
.pre{fill:#142218;stroke:#5F8E69}.pre-t{fill:#DFEAE1}.pre-s{fill:#C9C0B2}
.core{fill:#1B2A1F;stroke:#3E6E48}.core-t{fill:#DFEAE1}.core-s{fill:#C9C0B2}
.role{fill:#3D362E}.role-t{fill:#F5F0E7}.role-s{fill:#C9C0B2}
.pill{stroke:#E29A63}.pill-t,.pill-s{fill:#E29A63}
.cp{fill:#E29A63}.cp-t{fill:#11251A}.cp-ring{stroke:#E29A63}
.card{fill:#1A211C;stroke:#3D362E}.card-t{fill:#FBF8F3}.card-s{fill:#C9C0B2}.fold{fill:#3D362E;stroke:#3D362E}
.rec{fill:#1A211C;stroke:#E29A63}.rec-t{fill:#FBF8F3}.rec-s{fill:#C9C0B2}
.arrow{stroke:#C9C0B2}.ah{fill:#C9C0B2}
.panel{fill:#21452C}
.hot:hover>rect,.hot:focus>rect,.hot:hover>.card,.hot:focus>.card{stroke:#E29A63}
}
</style>'''

# ================================================================ skills-overview.svg
H = 892
PANEL_Y = H - PANEL_H - 24
begin(W, H, "AndThen skills and workflow – the one workflow with its three human gates and three optional reads, the design stage, the artifacts they exchange, the standalone skills, and the delegation roles")

text(BX, 40, "AndThen skills and workflow", "t1", 26, weight="700")
text(BX, 62, "Agentic software engineering for AI coding agents – one spec-driven workflow, the artifacts it exchanges, standalone skills on call", "t2", 13)

# panel hint – drawn before the hotspots so their detail blocks overlay it
out.append(f'<rect x="{BX}" y="{PANEL_Y}" width="{BW}" height="{PANEL_H}" rx="14" class="panel"/>')
text(BX + 22, PANEL_Y + 26, "SKILL DETAILS", "dk", 10.5, family=MONO, spacing="0.12em")
text(BX + 22, PANEL_Y + 50, "Hover a skill, artifact, or role to read what it does; click to keep it in view.", "db", 13.5)
text(BX + 22, PANEL_Y + 70, "Use Tab to focus each item and read its description.", "dh", 12.5)

# ------------------------------------------------ the workflow
y = 84
band(BX, y, BW, 226, "band-flow", "THE WORKFLOW", "Idea to merged: you decide, agents build",
     ["Your part: answer the interviews, sign off at the three gates, and read what the rings mark.",
      "Every step reads what the step before it wrote and closes on the printed next command.",
      "clarify and the design stage are optional: decide when a choice binds beyond the work,",
      "UI design where a screen has none."])
ROW_Y = y + 152                       # the one lane, below the header text and the gate badges

# the README's "Where you take part": bubbles interview you, numbered gates sign off what outlives the branch,
# rings are optional reads
LGX = 620
text(LGX, y + 26, "HUMAN-IN-THE-LOOP CHECKPOINTS", "kick", 11, family=MONO, spacing="0.12em")
for i, (n, ln) in enumerate([("ask", "you answer: clarify and decide interview you, plan asks its preflight questions"),
                             (1, "read prd.md"), (2, "read the ADRs, when decide ran"),
                             (3, "PR / MR: settle open Notes, read ship's recommendations, approve push"),
                             (None, "worth a read: the FIS files, each story's report, the review report")]):
    if n == "ask":
        bubble(LGX + 8, y + 44 + i * 16)
    else:
        marker(n, LGX + 8, y + 45 + i * 16, r=7.5)
    text(LGX + 24, y + 49 + i * 16, ln, "t2", 12)

f = Flow(LX, ROW_Y)
CLARIFY_X = f.box(100, key="clarify", label="clarify", cls="pre", size=12, rx=7, sub="when unsure", asks=True,
                  kicker="andthen · clarify",
                  body=["The requirements skill: Discovery & Ideation over an idea, a file or a tracker item – gaps, edge cases, scope boundaries, alternatives.",
                        "Writes prd.md, or PRODUCT.md at product scope, after at least one round of answered questions, then closes on decide, ui-ux-design, or plan."])
f.arrow(gate=1)
# decide sits below, where its link to the ADRs card leaves the stack
DECIDE_X = f.stack(128, [
    dict(key="ui-ux-design", label="ui-ux-design", kicker="andthen · ui-ux-design",
         body=["UX research, design systems, wireframes, and clickable mockups – singly or chained. Validating the built UI is visual-validation."]),
    dict(key="decide", label="decide", asks=True, kicker="andthen · decide",
         body=["Interviews you over the decisions a technical solution needs, recommends each, and deepens a contested one into a weighted trade-off.",
               "Writes ADRs and Decisions lines. Optional: when a choice binds beyond the work or is costly to reverse."]),
])
f.arrow(gate=2)
PLAN_X = f.box(140, key="plan", label="plan", cls="step", sub="one story or several", asks=True,
               kicker="andthen · plan",
               body=["The FIS for the work, from a PRD, a description, a file or an issue URL – one story, or plan.json plus a FIS per story when it needs several.",
                     "Several stories get one fresh authoring subagent each and one cross-cutting review. Self-review, preflight questions, then the exec-plan line."])
f.arrow(read=True)
f.box(150, key="exec-plan", label="exec-plan", cls="exec", sub="one story per session",
      kicker="andthen · exec-plan",
      body=["One story per fresh session: a simplify-code pass, proofs and the full tier, a fresh reviewer, the fixes, then the next story's line.",
            "On a plan directory, unattended or parallel: one fresh exec-plan subagent per ready story, each simplified, the full tier once, then the plan review line."])
f.arrow(read=True)
f.box(224, key="review", label="review", cls="tail", sub="code · gap · security · outcome",
      kicker="andthen · review",
      body=["Proof-led code / gap / security / outcome review over the plan – outcome when it names a PRD – and PR review; a story's own review is one",
            "--quick pass. Proves coverage before the verdict and routes findings into Fix / Note; --fix hands the Fix set to implement-fix. Runs on any diff."])
f.arrow(read=True)
f.box(120, key="implement-fix", label="implement-fix", cls="tail", size=12, sub="the Fix findings",
      kicker="andthen · implement-fix",
      body=["Apply a report's Fix-routed findings – what review --fix runs on its own report – or a small, well-defined request of your",
            "own, as minimal changes across code, specs, and docs, then re-verify once and annotate. No re-review."])
f.arrow()
f.ship(gate=3, key="ship", kicker="andthen · ship",
       body=["Lands what each FIS's Observations hold worth keeping and commits the branch's own work, then shows the PR / MR title and body.",
             "One question: push and open it, and delete plan.json and the FIS files (recommended)? --auto stops before the push."])
assert f.x <= BR - 14, f.x

# ------------------------------------------------ artifacts
y = 326
band(BX, y, BW, 112, "band-art", "ARTIFACTS", "The hand-offs",
     ["plan.json and FIS go", "before the merge unless", "kept; PRD and ADRs stay"])
CX0 = 224
CW, CH = 204, 74
CG = (BR - 22 - CX0 - 4 * CW) / 3
# in flow order (clarify → decide → plan), so the links to the workflow row never cross
cards = [("intent", "intent.md / note", ["a short note or an issue, or", "what clarify --brief writes"],
          "artifact · intent.md or a short note · optional",
          ["Written by hand – a pasted note, a tracker issue, a sentence, the five-section intent.md – or by clarify --brief; read by clarify or plan,",
           "now-what and architecture. clarify folds it into prd.md, plan into the FIS."]),
         ("prd", "prd.md", ["what and why, agreed;", "record in repo or tracker"],
          "artifact · PRD · durable record",
          ["Written by clarify; read by plan and review --mode gap,outcome. Its record outlives the branch in the repo or tracker.",
           "ship asks whether to delete plan.json and FIS before the merge; under Record: tracker a deletion takes prd.md too, after the PRD is published."]),
         ("adr", "ADRs", ["technical decisions by decide,", "indexed in DECISIONS.md"],
          "artifact · architecture decision record · durable",
          ["Written by decide, one per decision with real alternatives, in the ADRs location (default docs/adrs/) and registered in the Decisions document;",
           "a choice with no real alternative gets a one-line Decisions entry instead. Later skills read them as settled, and they outlive the branch."]),
         ("plan-fis", "plan.json + FIS", ["stories, order, status, and", "one spec (FIS) per story"],
          "artifact · plan.json and Feature Implementation Specifications · branch-scoped",
          ["Written by plan: plan.json lists the stories, their dependencies and status; each FIS holds its story's intent, scenarios with runnable",
           "Proof bindings, scope, and tasks. exec-plan builds from them, and a story is done only with the verified line quoting what ran."])]
card = {}
for i, (key, title, desc, kick, body) in enumerate(cards):
    cx = CX0 + i * (CW + CG)
    cy = y + 20
    card[key] = (cx + CW / 2, cy, cy + CH)
    out.append(f'<g class="hot" tabindex="0" data-hotspot="{key}">')
    # a dog-eared note: the card's top-right corner is cut off, and the flap folds down inside it
    x0, x1, y1, F, R = cx, cx + CW, cy + CH, 18, 8
    out.append(f'<path d="M{x0 + R:.1f},{cy} H{x1 - F:.1f} L{x1:.1f},{cy + F} V{y1 - R} '
               f'A{R},{R} 0 0 1 {x1 - R:.1f},{y1} H{x0 + R:.1f} A{R},{R} 0 0 1 {x0:.1f},{y1 - R} '
               f'V{cy + R} A{R},{R} 0 0 1 {x0 + R:.1f},{cy} Z" class="card"/>')
    out.append(f'<path d="M{x1 - F:.1f},{cy} V{cy + F} H{x1:.1f} Z" class="fold"/>')
    text(cx + 14, cy + 24, title, "card-t", 13, family=MONO, weight="700")
    for j, ln in enumerate(desc):
        text(cx + 14, cy + 44 + j * 15, ln, "card-s", 12)
    detail(kick, body)
    out.append('</g>')
assert CG >= 20, CG

# artifact links, once the box geometry is known
link(CLARIFY_X - 10, ROW_Y + BH + 2, card["intent"][0], card["intent"][1] - 2)
link(CLARIFY_X + 10, ROW_Y + BH + 2, card["prd"][0], card["prd"][1] - 2)
link(DECIDE_X, ROW_Y + BH + 2, card["adr"][0], card["adr"][1] - 2)
link(PLAN_X, ROW_Y + BH + 2, card["plan-fis"][0], card["plan-fis"][1] - 2)

# ------------------------------------------------ standalone skills
y = 454
SEC_H = 232
band(BX, y, BW, SEC_H, "band-core", "STANDALONE", "andthen – call any time", "22 skills in all, no pipeline or setup required")
core = [("now-what", "routes you to a skill", "First-stop router – inspects project state (init'd? greenfield? brownfield? mid-flow?) and routes to the right skill."),
        ("init", "sets up your project", ["Set up the workflow structure: CLAUDE.md / AGENTS.md with the Project Document Index, Key Dev Commands,",
                  "and one-line offers for the foundational rules guideline and the four opt-in roles below."]),
        ("handoff", "resume next session", "Compact the conversation into a document a fresh session resumes from; durable fragments go to the Learnings document."),
        ("triage", "debug and fix", ["Investigate, diagnose, and fix build failures, config errors, runtime bugs, regressions, test failures.",
                    "A reproducible bug gets a failing test before the fix. No spec, no plan state."]),
        ("testing", "strategy and tests", ["Test strategy (writes the Testing Strategy document), test authoring, test-first where required, and the Prove-It bugfix flow.",
                     "Suites at every level, E2E included."]),
        ("visual-validation", "UI against its design", "Validate screenshots and built UI against mockups, wireframes, design specs, and baselines; visual regression checks."),
        ("visualize", "artifact as a page", ["Draw an AndThen artifact – a model, a board, a plan, any spec or report – as one self-contained HTML page",
                         "with inline SVG figures, rendered and looked at before it is shown."]),
        ("architecture", "advice and analysis", ["Design advice grounded in CUPID / DDD, in text. review, decompose and fitness run the deep analysis,",
                          "singly or chained. No code changes."]),
        ("domain", "model the domain", ["Model the domain with you as the expert: subdomains, bounded contexts and integrations in the Domain Map,",
                      "the Ubiquitous Language glossary, and event storming."]),
        ("describe", "map the codebase", ["Describe what a project already is: maps the codebase into architecture docs and discovered",
                      "requirements; --model adds the typed architecture model."]),
        ("tracker", "plan to issue tracker", ["The issue tracker: publish projects a plan bundle into a parent and one child issue per story,",
                     "triage labels and routes untriaged items, and setup writes the Issue Tracker document."]),
        ("spike", "build to answer", "Answer one named design question by building a throwaway runnable spike, then report a verdict – evidence, not product."),
        ("simplify-code", "less code, same result", "Behavior-preserving simplification: less complexity, less over-engineering, exact behavior kept."),
        ("retro", "Preview", ["Find where project guidance or agent work led to rework and what to change next.",
                              "Reports in chat. Looks for local transcripts only when asked to analyze agent work or transcripts."])]
COLS = 7
ch, cg = 46, 10
cw = (BW - 44 - (COLS - 1) * cg) / COLS
cx, cy = BX + 22, y + 88
rows = (len(core) + COLS - 1) // COLS
for i, (key, sub, body) in enumerate(core):
    hot(key, cx + (i % COLS) * (cw + cg), cy + (i // COLS) * (ch + cg), cw, ch,
        key, "core", f"andthen · {key}", body, sub=sub, size=12, rx=7)
FOOT_Y = cy + rows * (ch + cg) + 6
text(cx, FOOT_Y, "+ the 8 workflow skills above", "t3", 12)
assert FOOT_Y + 16 <= y + SEC_H, (FOOT_Y, SEC_H)

# ------------------------------------------------ roles
y = 454 + SEC_H + 16
band(BX, y, BW, 64, "band-roles", "ROLES", "", "")
text(BX + 22, y + 48, "Opt-in subagent tiers installed by init; each pins its model and effort.", "t2", 12)
roles = [("oracle", "hard problems", ["Judgment the user assigns it, and hard problems an agent hands over because they exceed its tier: a failure that survives a real fix,",
                                          "a design that will not close. decide, and plan when it cuts several stories, take one read-only second opinion from it, once per run."]),
         ("implementer", "pinned work", ["One fully-specified unit of work: executing a story or spec, research that weighs or synthesises sources,",
                                              "authoring a FIS for a pinned plan story."]),
         ("reviewer", "every review", ["Any review, of any target, returning findings and a verdict. Read-only unless the prompt",
                                    "carries a fix contract."]),
         ("worker", "small tasks", ["One small, well-specified, verifiable subtask: retrieval, scans, mechanical edits, fact lookups against a pinned",
                                             "question. Answers found, never made."])]
rw, rg = 150, 10
rx = BR - 22 - 4 * rw - 3 * rg
for i, (key, tier, body) in enumerate(roles):
    hot("role-" + key, rx + i * (rw + rg), y + 12, rw, 40, key, "role", f"role · {key} · {tier}", body, sub=tier, size=12, rx=20)
assert y + 64 + 16 <= PANEL_Y, (y, PANEL_Y)
write("skills-overview.svg")

# ================================================================ choose-path.svg
# Static, and narrower than the overview so its type stays readable at README width.
# The questions are the README's own tests for each step: "Smaller work" for the first two,
# the workflow's optional steps for the other three.
CW2 = 960
C_BX, C_BW = 24, CW2 - 48
QX, QW, QH = 60, 360, 50          # question column; its centre is the spine
SPINE = QX + QW / 2
SKX, SKW, SKH = 500, 160, 40      # the skill a yes runs
NOTE_X = SKX + SKW + 20           # what that skill leaves you with
PITCH = QH + 46                   # room under a question for the "no" label and a rejoining arrow

# (question, hint, skill, box class, what it does, rejoins the spine?)
questions = [
    ("Is something broken and you don't know why?", "a failing build, a failing test, a bug",
     "triage", "tail", ["Reproduces it, finds the root cause,", "fixes it, runs the checks, and commits."], False),
    ("Is the change small and well understood?", "and within existing decisions",
     "implement-fix", "tail", ["Tests where the change adds a branch,", "the change, the checks, and a commit."], False),
    ("Are the requirements still open?", "the answer would change what you build",
     "clarify", "pre", ["Interviews you, then writes the PRD:", "the problem and what counts as solved."], True),
    ("Is a technical choice costly to reverse?", "or does it reach beyond this work",
     "decide", "pre", ["Settles the choice with you and", "records it as an ADR."], True),
    ("Are there new screens to design first?", "no wireframe or mockup covers them",
     "ui-ux-design", "pre", ["Wireframes or clickable mockups", "for the build to follow."], True),
]
groups = {0: "SMALL WORK · ENDS HERE, WITHOUT A SPEC", 2: "OPTIONAL · THEN ON TO THE NEXT QUESTION"}

B1_Y = 84
ROW0 = B1_Y + 104
B1_H = ROW0 - B1_Y + len(questions) * PITCH - 6
B2_Y = B1_Y + B1_H + 16
CHAIN_Y = B2_Y + 58
B2_H = CHAIN_Y - B2_Y + QH + 22
B3_Y = B2_Y + B2_H + 16
B3_H = 106
CH2 = B3_Y + B3_H + 24

begin(CW2, CH2, "Which AndThen skill starts the work – five yes/no questions that route to triage, implement-fix, clarify, decide or ui-ux-design, then plan, exec-plan, review --fix and ship")
text(C_BX, 40, "Which skill starts the work", "t1", 26, weight="700")
text(C_BX, 62, "Answer from the top – or run now-what, which reads your project state and routes you", "t2", 13)

band(C_BX, B1_Y, C_BW, B1_H, "band-flow", "START HERE", "What do you have?",
     "A yes runs the skill on its right; a no moves down.")
text(SKX, B1_Y + 26, "DOES THE TASK NEED PROJECT SETUP?", "kick", 11, family=MONO, spacing="0.12em")
text(SKX, B1_Y + 49, "Use init to fill the approved gaps.", "t2", 12)
# drawn before the questions, so the last "no" arrow lands on plan above this band
out.append(f'<rect x="{C_BX}" y="{B2_Y}" width="{C_BW}" height="{B2_H}" rx="14" class="band-core"/>')

for i, (q, hint, skill, cls, note, rejoins) in enumerate(questions):
    y = ROW0 + i * PITCH
    mid = y + QH / 2
    if i in groups:
        text(SKX, y - 9, groups[i], "kick", 10.5, family=MONO, spacing="0.1em")
    # a stretched hexagon reads as a decision and still holds a sentence
    out.append(f'<path d="M{QX + 14},{y} H{QX + QW - 14} L{QX + QW},{mid:.0f} L{QX + QW - 14},{y + QH} '
               f'H{QX + 14} L{QX},{mid:.0f} Z" class="core" stroke-linejoin="round"/>')
    text(SPINE, y + 21, q, "t1", 13.5, anchor="middle", weight="600")
    text(SPINE, y + 39, hint, "t2", 12, anchor="middle")
    arrow(QX + QW + 5, mid, SKX - 5, mid)
    text((QX + QW + SKX) / 2, mid - 7, "yes", "kick", 11, anchor="middle", family=MONO, weight="600")
    node(SKX, mid - SKH / 2, SKW, SKH, skill, cls, size=13)
    for j, ln in enumerate(note):
        text(NOTE_X, mid - 3 + j * 16, ln, "t2", 12)
    # the "no" arrow runs to the next question, or from the last one down into plan
    next_y = y + PITCH if i < len(questions) - 1 else CHAIN_Y
    arrow(SPINE, y + QH + 4, SPINE, next_y - 4)
    text(SPINE + 9, y + QH + 16, "no", "kick", 11, family=MONO, weight="600")
    if rejoins:
        # merges into the spine with no head of its own: the spine's arrow carries both into the next question
        out.append(f'<path d="M{SKX + SKW / 2:.0f},{mid + SKH / 2 + 3:.0f} V{y + QH + 26} H{SPINE:.0f}" '
                   f'class="arrow" stroke-linejoin="round"/>')

text(SKX, B2_Y + 26, "THE SPEC-DRIVEN WORKFLOW", "kick", 11, family=MONO, spacing="0.12em")
text(SKX, B2_Y + 44, "Each step runs in a fresh session and prints the next command.", "t2", 12)
x = QX
for j, (label, cls, sub, w) in enumerate([
        ("plan", "step", "writes the spec (a FIS) for each story, one or several", QW),
        ("exec-plan", "exec", "one story per session", 140),
        ("review --fix", "tail", "the change as a whole", 140),
        ("ship", "pill", "the PR, after your yes", 140)]):
    if j:
        arrow(x + 6, CHAIN_Y + QH / 2, x + 18, CHAIN_Y + QH / 2)
        x += 24
    node(x, CHAIN_Y, w, QH, label, cls, sub=sub, rx=QH / 2 if cls == "pill" else 9)
    x += w
assert x <= C_BX + C_BW - 14, x

out.append(f'<rect x="{C_BX}" y="{B3_Y}" width="{C_BW}" height="{B3_H}" rx="14" class="band-roles"/>')
text(C_BX + 22, B3_Y + 26, "AT ANY POINT", "kick", 11, family=MONO, spacing="0.12em")
anytime = [("now-what", "not sure where you are"), ("spike", "only running code can answer it"),
           ("domain", "a new or tangled domain"), ("handoff", "the session has to end mid-work")]
g = 10
w = (C_BW - 44 - (len(anytime) - 1) * g) // len(anytime)   # whole pixels, so box and label centres agree
for j, (label, sub) in enumerate(anytime):
    node(C_BX + 22 + j * (w + g), B3_Y + 40, w, 46, label, "core", sub=sub, size=12, rx=7)
write("choose-path.svg")

# ================================================================ records-and-models.svg
# Static. The rows are the Project Document Index entries that describe the project (ADR-029's
# document set, less Product and Decisions): who writes each, what it answers, who reads it.
# Rerun when a skill starts or stops writing or reading one of them.
RW = 960
R_BX, R_BW = 24, RW - 48
WX, WW, WH = 46, 196, 50          # the writing skill
CX, CWD, CH = 282, 330, 68        # the record
RX = CX + CWD + 34                # the readers
RDW = R_BX + R_BW - 22 - RX       # their box runs to the band's inner edge
RPITCH = CH + 18

# (record, file, question, card class, writer, writer line, readers)
records = [
    ("Event-storm board", "event-storms/<slug>.json", "What happens in the domain, and what is still open?",
     "rec", "domain", "--mode event-storming", ["domain", "visualize"]),
    ("Domain Map", "DOMAIN-MAP.md", "Which parts matter, and which boundary owns each?",
     "core", "domain", "--mode subdomains,contexts",
     ["clarify", "decide", "plan", "architecture", "describe", "domain", "now-what", "visualize"]),
    ("Ubiquitous Language", "UBIQUITOUS_LANGUAGE.md", "What do we call things?",
     "core", "domain", "--mode glossary · clarify adds terms",
     ["clarify", "plan", "review", "handoff", "domain", "visualize"]),
    ("Architecture", "ARCHITECTURE.md", "What is built?",
     "core", "describe", "mapped from the code",
     ["architecture", "clarify", "decide", "domain", "review", "triage", "simplify-code"]),
    ("Architecture model", "architecture-model.json", "What does the code measurably look like?",
     "pre", "describe", "--model · --model-only refreshes", ["plan", "domain --mode contexts", "visualize"]),
]
# (from, to, what flows)
feeds = [
    ("Event-storm board", "Domain Map", "a Big Picture session's subdomain candidates seed subdomains"),
    ("Architecture", "Domain Map", "on existing code, subdomains and contexts start from the built shape"),
    ("Domain Map", "Ubiquitous Language", "glossary groups its terms by the map's bounded contexts"),
    ("Domain Map", "Architecture model", "a bounded context in the model takes its id and name from the map"),
]
legend = [("core", "Markdown record", "kept by people and skills"),
          ("rec", "JSON record", "the session's board; a later run resumes it"),
          ("pre", "JSON projection", "of the code; regenerated, never hand-edited")]

def wrap(items, chars):
    lines, cur = [], ""
    for it in items:
        nxt = f"{cur}, {it}" if cur else it
        if len(nxt) > chars and cur:
            lines.append(cur + ",")
            cur = it
        else:
            cur = nxt
    return lines + [cur]

RB1_Y = 84
RROW0 = RB1_Y + 122
RB1_H = RROW0 - RB1_Y + len(records) * RPITCH + 4
RB2_Y = RB1_Y + RB1_H + 16
RB2_H = 74 + len(feeds) * 24
RB3_Y = RB2_Y + RB2_H + 16
RB3_H = 112
RH = RB3_Y + RB3_H + 24

begin(RW, RH, "What describes your project – the event-storm board, the Domain Map, the Ubiquitous Language, the Architecture document and the architecture model, the skill that writes each, the skills that read it, and how they feed each other")
text(R_BX, 40, "What describes your project", "t1", 26, weight="700")
text(R_BX, 62, "Five records under the document index, each answering one question. None of them is required.", "t2", 13)

band(R_BX, RB1_Y, R_BW, RB1_H, "band-flow", "THE RECORDS", "Who writes each one, and who reads it",
     "domain and describe write them; architecture and decide only read them.")
for x, label in [(WX, "WRITTEN BY"), (CX, "THE RECORD"), (RX, "READ BY")]:
    text(x, RROW0 - 14, label, "kick", 10.5, family=MONO, spacing="0.1em")
for i, (name, path, q, cls, writer, wline, readers) in enumerate(records):
    y = RROW0 + i * RPITCH
    mid = y + CH / 2
    node(WX, mid - WH / 2, WW, WH, writer, "step", sub=wline)
    arrow(WX + WW + 6, mid, CX - 6, mid)
    out.append(f'<rect x="{CX}" y="{y}" width="{CWD}" height="{CH}" rx="9" class="{cls}"/>')
    text(CX + 16, y + 23, name, cls + "-t", 14, weight="600")
    text(CX + 16, y + 41, path, cls + "-s", 11.5, family=MONO)
    text(CX + 16, y + 58, q, cls + "-s", 12)
    arrow(CX + CWD + 6, mid, RX - 6, mid)
    out.append(f'<rect x="{RX}" y="{y}" width="{RDW}" height="{CH}" rx="9" class="card"/>')
    lines = wrap(readers, 30)
    for j, ln in enumerate(lines):
        text(RX + 14, mid + 4 + (j - (len(lines) - 1) / 2) * 17, ln, "card-t", 12.5, family=MONO)

band(R_BX, RB2_Y, R_BW, RB2_H, "band-core", "HOW THEY FEED EACH OTHER", "One record is input to the next", [])
for i, (src, dst, what) in enumerate(feeds):
    y = RB2_Y + 84 + i * 24
    text(WX, y, src, "core-t", 12.5, family=MONO, weight="600")
    arrow(WX + 142, y - 4, WX + 166, y - 4)
    text(WX + 176, y, dst, "core-t", 12.5, family=MONO, weight="600")
    text(WX + 342, y, what, "t2", 12.5)

out.append(f'<rect x="{R_BX}" y="{RB3_Y}" width="{R_BW}" height="{RB3_H}" rx="14" class="band-roles"/>')
text(R_BX + 22, RB3_Y + 26, "THREE KINDS OF RECORD", "kick", 11, family=MONO, spacing="0.12em")
lw = (R_BW - 44 - 2 * 14) // 3
for j, (cls, title, sub) in enumerate(legend):
    x = R_BX + 22 + j * (lw + 14)
    out.append(f'<rect x="{x}" y="{RB3_Y + 40}" width="22" height="16" rx="4" class="{cls}"/>')
    text(x + 32, RB3_Y + 53, title, "t1", 13, weight="600")
    text(x, RB3_Y + 76, sub, "t2", 12)
text(R_BX + 22, RB3_Y + 98, "visualize draws any of them as one HTML page.", "t2", 12)
write("records-and-models.svg")

# ================================================================ start-a-project.svg
# Static. The Cookbook's two starting recipes side by side ("A new project from a brief" and
# "An existing codebase"): each step's command, the file it writes, and where a new session starts.
# Rerun when a recipe's steps change, or the file a step writes.
SW = 960
S_BX, S_BW = 24, SW - 48
S_GAP = 16
LANE_W = (S_BW - S_GAP) // 2
STW, STH = 184, 54                # a step
SPITCH = STH + 34                 # room under a step for the arrow and its label

# (step, box class, line under it, the file it writes, what that file holds, how the next step starts)
FRESH = "fresh session"
lanes = [
    ("NEW PROJECT", "From a brief, or an idea in a sentence", "An empty repository.", [
        ("init", "step", "once per project", "Project Document Index",
         ["PRODUCT.md, DECISIONS.md and", "LEARNINGS.md as empty templates;", "you commit and push them"], FRESH),
        ("clarify", "step", "on the brief or the idea", "PRODUCT.md and ROADMAP.md",
         ["the vision and its themes, then the", "features not started, next on top"], FRESH),
        ("domain", "pre", "--mode subdomains,contexts", "DOMAIN-MAP.md",
         ["Optional: when several teams or", "modules will own the product's parts"], FRESH),
        ("clarify --mode feature", "step", "on the roadmap's first line", "prd.md",
         ["the feature's requirements; its line", "leaves ROADMAP.md, and each next", "feature starts here too"], FRESH),
        ("plan", "step", "asks for a feature branch", "plan.json and a FIS per story",
         ["committed with the PRD; then", "exec-plan, review --fix and ship"], None),
    ]),
    ("EXISTING CODEBASE", "From the code", "History and conventions nobody has written down.", [
        ("init", "step", "once per project", "Project Document Index",
         ["Key Dev Commands from your manifest", "and the same three templates;", "you commit and push them"],
         "init offers it"),
        ("describe", "step", "maps the code", "ARCHITECTURE.md",
         ["plus requirements-discovered.md and", "decisions-discovered.md, as drafts"], FRESH),
        ("decide", "step", "on decisions-discovered.md", "DECISIONS.md",
         ["you confirm the decisions describe", "read out of the code"], FRESH),
        ("clarify --mode product", "pre", "on requirements-discovered.md", "PRODUCT.md and ROADMAP.md",
         ["Optional: the vision and the features,", "with what describe found as source"], FRESH),
        ("your first change", "core", "which skill starts the work", "",
         ["Choose the skill as for any change,", "or clarify the roadmap's first line,",
          "as on the left."], None),
    ]),
]

SB_Y = 84
SROW0 = SB_Y + 98
SB_H = SROW0 - SB_Y + len(lanes[0][3]) * SPITCH - 34 + 22
SL_Y = SB_Y + SB_H + 16
SL_H = 52
SH = SL_Y + SL_H + 24

begin(SW, SH, "Starting a project with AndThen – a new project from a brief, and an existing codebase, each as init and four steps, with the file every step writes")
text(S_BX, 40, "Starting a project", "t1", 26, weight="700")
text(S_BX, 62, "Two ways in, by what you have. Each step is one command, and both end in the ordinary workflow.", "t2", 13)

for li, (kicker, title, sub, steps) in enumerate(lanes):
    lx = S_BX + li * (LANE_W + S_GAP)
    band(lx, SB_Y, LANE_W, SB_H, "band-flow", kicker, title, sub)
    bx = lx + 20
    spine = bx + STW / 2
    nx = bx + STW + 14
    for i, (label, cls, under, wrote, holds, nxt) in enumerate(steps):
        y = SROW0 + i * SPITCH
        mid = y + STH / 2
        node(bx, y, STW, STH, label, cls, sub=under, size=12.5)
        lines = ([wrote] if wrote else []) + holds
        for j, ln in enumerate(lines):
            ly = mid + 4 + (j - (len(lines) - 1) / 2) * 16
            if wrote and j == 0:
                text(nx, ly, ln, "t1", 12, family=MONO, weight="600")
            else:
                text(nx, ly, ln, "t2", 12)
        if nxt:
            arrow(spine, y + STH + 4, spine, y + SPITCH - 4)
            text(spine + 9, y + STH + 21, nxt, "kick", 11, family=MONO, weight="600")

out.append(f'<rect x="{S_BX}" y="{SL_Y}" width="{S_BW}" height="{SL_H}" rx="14" class="band-roles"/>')
out.append(f'<rect x="{S_BX + 22}" y="{SL_Y + 18}" width="22" height="16" rx="4" class="pre"/>')
text(S_BX + 54, SL_Y + 31, "Optional step", "t1", 13, weight="600")
text(S_BX + 180, SL_Y + 31, "Not sure which side you are on, or which step comes next? now-what reads the project and routes you.", "t2", 12.5)
write("start-a-project.svg")
