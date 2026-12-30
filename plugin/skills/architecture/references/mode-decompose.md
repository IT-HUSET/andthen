# Architecture – Decompose Mode

The recommendation is the least worst combination of trade-offs, argued from evidence.

## Workflow

### Step 1 – Map the Boundary

Map all coupling points crossing the proposed boundary.

### Step 2 – Score Drivers

Score Ford/Richards' six disintegration drivers and four integration drivers. Each gets **Strong / Moderate / Weak / N/A** with its evidence.

Qualifiers that decide whether a driver counts:

- Service scope and function is **never sufficient alone** – it needs a second driver.
- Code volatility is scored from commit history per subdirectory.
- Scalability is scored from measured load; a subsystem needing ~10x the resources of its neighbours is the signal.
- Fault tolerance may be satisfied by container-level isolation without any logical split.
- Extensibility counts only with *actual* extension consumers.
- Shared code scores as an integration driver only when it is genuinely reusable infrastructure rather than a missing service.

### Step 3 – Connascence at Boundary

Classify the connascence type of each cross-boundary coupling point and compute severity scores.

### Step 4 – Consumer Analysis _(libraries and SDKs)_

Trace the dependency tree of 3-5 consumer profiles, real use cases with code, to compute each one's **forced LOC waste** (imported but unused) and the shared kernel across them.
Report per profile as `Profile | Use case | LOC needed | LOC forced | Waste %`, graded on the calibration's consumer-waste thresholds.

### Step 5 – Evaluation Matrix

Apply the 4-criteria check:

- (a) zero external deps – can the package stay pure language;
- (b) independent consumer use – would an external developer import it alone, with a concrete example;
- (c) acyclic dependency graph post-split;
- (d) low breaking-change cost – mechanical migration under ~5 files.

A **package or library extraction** needs all of a+b+c.
A **service split** is gated by Step 2's driver scores plus (c).
(d) is not gating: a low cost raises confidence, and a high one lowers it or pushes toward **Defer**, never toward **Keep**.

### Step 6 – Recommendation

Produce one of **Split** / **Merge** / **Keep** / **Defer** with a confidence level (High/Medium/Low).

- **Split signals** – the module description needs "and"; subsets with different change frequencies; consumers using disjoint subsets; consumer waste or barrel size past the calibration's thresholds; instability says stable while the contents are volatile.
- **Merge signals** – two packages that always change together; packages in a cycle; one reachable only transitively through the other; very high Ca on a tiny package (over-extracted).

Once a split is decided, name the migration path:

- component-based decomposition where a modular structure already exists, verifying quantum independence and SDP in the new graph;
- tactical forking for a big ball of mud;
- Strangler Fig or Branch by Abstraction whenever the old path must keep serving traffic.

A **Defer** verdict is only complete with its decomposition triggers – the conditions that reopen it: a third consumer with different needs, an external contributor maintaining a subsystem, a barrel or a profile's consumer waste past the calibration's split threshold, a subsystem reused outside the original project, or a pre-1.0 review.

## Output

Decompose-mode report opens with an Executive Summary and How to Read This Report (compact legend for decomposition drivers, connascence terms, and any abbreviations used), then carries the Step 1–6 artifacts in order.
