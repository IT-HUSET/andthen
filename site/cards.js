const storyLookup = ["Worker", "Look up evidence if intent is unclear"];
const seedCheckDocs = ["Subagent", "Seed missing check docs if delegated"];
const storyHandoffs = [
  storyLookup,
  ["Implementer", "Simplify the story’s hunks"],
  ["Code reviewer", "Review and fix every story"],
  ["Visual reviewer", "Validate screens if UI changed"],
];

const reviewStory = [
  "Review and fix", "Fresh reviewer",
  "The story owner requests review --quick --fix against the spec. The reviewer applies Fix findings, leaves repairs uncommitted, and returns all findings. If the host cannot spawn a subagent, the story owner performs the diff review and records that fallback.",
];
const reviewScreens = [
  "Validate changed UI", "Fresh reviewer",
  "A separate reviewer runs visual-validation and captures the affected screens. The story owner fixes critical or major defects and sends affected views back for checking. Missing evidence for a required view blocks completion.",
];
const finalPlanChecks = [
  "Check combined work", "Session",
  "Once any story is done, the plan session runs integrated and deferred checks on the combined revision. With --no-full-tier, full-only checks stay with the caller. Each repair round goes to a fresh implementer running triage --auto. It returns uncommitted repairs and evidence. The plan session reruns affected checks and commits the repair, or reports the outstanding failure.",
  [["Implementer", "Triage a failing final check"]],
];
const planReviewHandoff = [
  "Hand off plan review", "Session",
  "Report each completed story’s review and the combined verification. When work is complete, print review --fix for the finished stories in a fresh session. That follow-up starts separately from this run.",
];

function execStoryRun(dispatched) {
  const owner = dispatched ? "Story implementer" : "Session";
  const complete = [
    "Recheck and commit", owner,
    "Rerun the proofs invalidated by repairs. Record what reviewed the change, resolved and open findings, and the proof of completion. Mark the story done and commit the story, its simplification, and its review fixes together.",
  ];
  return {
    name: dispatched ? "Inside a plan story" : "One story",
    output: dispatched ? "Reviewed story commit and evidence returned to the plan" : "A verified story commit, plan status, and a report",
    loop: [1, 3], loopLabel: "if a proof fails", optional: {5: true},
    rows: [
      [[dispatched ? "Take the assignment" : "Check story inputs", owner, dispatched
        ? "The plan starts a fresh implementer for one ready story. It reads the matching plan row and spec, owns that row, and works in the assigned checkout."
        : "Check the spec and its matching plan row. Ask before proceeding with unfinished dependencies, or stop if unattended.", [seedCheckDocs]]],
      [["Build and test", owner, "Implement each task and run its checks. When reading the intent, related decisions, and code still leaves a factual gap, dispatch a worker for reconnaissance or a documentation lookup.", [storyLookup]]],
      [["Simplify the story", "Fresh implementer", "Once the last task’s check passes, a different subagent runs simplify-code --auto on only this story’s hunks. Its edits stay uncommitted, so the story’s proofs and review see them."]],
      [["Run story proofs", owner, dispatched
        ? "Run focused story proofs and checks. Record broad checks for the plan session to run on the combined revision."
        : "Execute the story’s proofs, checklist, and full tier, or fast with --no-full-tier. Repair objective failures before requesting review."]],
      [reviewStory],
      [reviewScreens],
      [complete],
      ...(dispatched
        ? [[["Return story report", owner, "Return the commit, proof, Reviewed line, open findings, and discoveries to the plan session. The plan session owns integrated checks."]]]
        : [[["Report the story", owner, "Report the commit, the proof, and which findings were fixed and which remain open."]]]),
    ],
  };
}

window.skillCards = [
  {
    id: "init",
    group: "Planning",
    purpose: "Give AndThen a home for project instructions, documents, and check commands.",
    agents: "One worker subagent seeds the missing documents. The four role agents are offered for future sessions.",
    modes: [
      {
        name: "Workflow",
        output: "Project instructions, document index, and starter documents",
        forks: {"2":"existing setup?"},
        rows: [
          [["Inspect the project","Session","Find configured hosts, existing documents, and the project’s check commands."]],
          [["Choose starter docs","You + session","If optional documents are missing, choose which to create. An empty repository also needs a description of the project."]],
          [
            ["Write instructions","Session","If no instructions exist, write the host-appropriate files with the Project Document Index."],
            ["Fill setup gaps","Session","If instructions exist, preserve their content and fill in missing sections and index entries."],
          ],
          [["Seed missing docs","Worker","One worker subagent creates any missing starter and selected optional documents, with check commands when a manifest is present."]],
          [["Offer extras","Session","Offer role agents, critical rules, and other setup help that fits the project. Each offer takes effect when accepted. The summary ends by telling you to commit and push the setup."]],
        ],
      },
    ],
  },
  {
    id: "now-what",
    group: "Discovery",
    purpose: "Find the right AndThen skill for where you are right now.",
    agents: "The current session chooses the route. Any subagent work belongs to the skill it invokes next.",
    modes: [
      {
        name: "Workflow",
        output: "A next skill command or a named blocker",
        forks: {"1":"active work?"},
        rows: [
          [["Inspect state","Session","Check setup, the codebase, and active workflow artifacts independently."]],
          [
            ["Resume active work","Session","Read the current requirements, plan, or review evidence to identify what the work needs next."],
            ["Find a starting point","Session","Route missing setup to init, unmapped code to describe, or a new request to the skill it needs. With no request named, offer the roadmap's first feature."],
          ],
          [["Clarify if needed","You + session","Ask only if the project state and your request leave a meaningful ambiguity."]],
          [["Offer the next skill","Session","Name one next skill and offer to run it where the route allows. A shipping handoff or a named blocker ends the run."]],
        ],
      },
    ],
  },
  {
    id: "clarify",
    group: "Discovery",
    purpose: "Turn an idea into agreed requirements, a product vision, or a short brief.",
    agents: "A worker can look up facts and an implementer can weigh sources. A fresh reviewer checks the product requirements document (PRD), with an in-session fallback when nested subagents are unavailable. Product scope and brief mode skip that review.",
    modes: [
      {
        name: "Feature requirements",
        output: "A reviewed product requirements document",
        loop: [1,2],
        loopLabel: "if you correct it",
        optional: {"5":true},
        rows: [
          [["Find the gaps", "Session", "Read the idea, issue, or draft and identify what it leaves open. If research will answer a gap, give each subagent one concrete question and ask for evidence with sources.", [["Worker", "Look up a fact when needed"], ["Implementer", "Weigh sources when needed"]]]],
          [["Interview in rounds","You + session","Work through users, which feature comes first when the idea holds several, outcomes, edge cases, and scope. The session offers a recommendation for each open decision."]],
          [["Confirm the outcome","You + session","Confirm the proposed outcome, scope, and open questions. A correction sends the interview back to what changed."]],
          [["Write the PRD", "Session", "Save the product requirements document with testable criteria and success measures. On the first write to the default Specs & Plans location, a worker calls init to add its entry.", [["Worker", "Add the missing Specs & Plans entry"]]]],
          [["Check the PRD","Reviewer","A fresh reviewer applies small fixes and surfaces questions, with an in-session fallback where nested subagents are unavailable."]],
          [["Resolve notes if any","You + session","Discuss the notes the reviewer returns and update the PRD with your answers. Notes it marks non-blocking go under the PRD's assumptions instead. Requirement gaps can reopen the interview, while unresolved design or feasibility questions can carry forward."]],
          [["Update the roadmap","Session","Take this feature's line off ROADMAP.md and add a line for each deferred part that could ship on its own. Then suggest plan, or ui-ux-design when design comes first, offering decide for a consequential technical choice."]],
        ],
      },
      {
        name: "Brief",
        output: "intent.md with open questions and recommendations",
        rows: [
          [["Frame the idea", "Session", "Choose the smallest coherent framing for the idea and identify the questions that matter.", [["Worker", "Look up a fact when needed"], ["Implementer", "Weigh sources when needed"]]]],
          [["Ask key questions","You + session","Discuss the outcome and constraints until there is enough clarity to share. Open questions can travel with the brief."]],
          [["Write the brief", "Session", "Save the brief as intent.md with what you agreed and a recommendation for each open question. On the first write to the default Specs & Plans location, a worker calls init to add its entry.", [["Worker", "Add the missing Specs & Plans entry"]]]],
          [["Share and revisit","Next session","Edit or share the brief. A later clarify run takes its answers as a starting point."]],
        ],
      },
      {
        name: "Product vision",
        output: "PRODUCT.md with vision and roadmap themes, and ROADMAP.md with the features in build order",
        rows: [
          [["Frame the product", "Session", "Read the product brief and any existing product document. Focus on the product as a whole.", [["Worker", "Look up a fact when needed"], ["Implementer", "Weigh sources when needed"]]]],
          [["Discuss direction","You + session","Agree on target users, principles, Non-Goals, project constraints, and roadmap themes."]],
          [["Confirm the vision","You + session","Check that the agreed direction reflects what you want the product to become, and cut the first theme into features, each the smallest part that gives users something on its own, or keep it whole."]],
          [["Write and validate","Session","Write or update PRODUCT.md, then ROADMAP.md: one line per feature of the first theme, then one per later theme. Check it in the current session."]],
          [["Start the first feature","Next session","Take the roadmap's first line into feature-scope clarify. Where several teams will own parts, domain can map them first, and decide can settle a technical choice every feature builds on."]],
        ],
      },
    ],
  },
  {
    id: "domain",
    group: "Discovery",
    purpose: "Model the business, its boundaries, and the language people use to describe it.",
    agents: "A worker seeds missing project documents or scans parts of a large codebase for glossary terms. A fresh reviewer filters findings and recommendations in contexts and event-storming runs.",
    modes: [
      {
        name: "Subdomains",
        output: "Subdomains in the Domain Map or a proposal",
        forks: {"2":"attended or unattended"},
        rows: [
          [["Find capabilities", "Session", "Use the product’s value proposition and evidence from requirements, existing code, or a prior event storm. Ask for missing stage, scale, and technical non-goals before proposing classifications. A worker seeds Product when recording those answers creates the document.", [["Worker", "Seed Product if needed in an attended run"]]]],
          [["Classify subdomains","Session","Propose which capabilities set the business apart, which support it, and which are generic."]],
          [
            ["Confirm the map", "You + session", "Confirm or correct the classifications before they go into the Domain Map. A worker seeds the document on its first write.", [["Worker", "Seed the Domain Map on first write"]]],
            ["Present the proposal","Session","An unattended run prints the proposed classifications and records the assumptions behind them."],
          ],
        ],
      },
      {
        name: "Bounded contexts",
        output: "A contexts report and, when accepted, a Domain Map update",
        forks: {"2":"attended or unattended"},
        rows: [
          [["Read the subdomains", "Session", "Start from an existing classification or run the subdomains mode first. Ask for missing stage, scale, and technical non-goals before proposing boundaries. A worker seeds Product when recording those answers creates the document.", [["Worker", "Seed Product if needed in an attended run"]]]],
          [["Draw boundaries","Session","Group responsibilities into bounded contexts and propose how they exchange information. For existing code, show the current and target integrations."]],
          [
            ["Register on approval", "You + session", "Confirm the contexts, ownership, and integrations before writing the Domain Map. A worker seeds the document if it is missing.", [["Worker", "Seed the Domain Map on first write"]]],
            ["Keep proposals","Session","An unattended run keeps the proposed boundaries and integrations in the report."],
          ],
          [["Filter findings","Reviewer","A fresh reviewer checks the recommendations against the evidence and the project’s scale and stage."]],
          [["Write the report","Session","Report the findings and recommendations, with links to the Domain Map when registered. A first registration hands off to the roadmap's first feature."]],
        ],
      },
      {
        name: "Glossary",
        output: "A Ubiquitous Language glossary",
        rows: [
          [["Gather terms", "Session", "Read domain sources and the existing glossary. Workers can scan assigned areas of a large codebase.", [["Worker", "Scan assigned areas in large codebases"]]]],
          [["Resolve terminology","Session","Identify duplicates and ambiguous meanings, and preserve the terms the project has already settled."]],
          [["Write the glossary", "Session", "Group the terms by bounded context when a map exists. A worker seeds the glossary on its first write.", [["Worker", "Seed the glossary on first write"]]]],
        ],
      },
      {
        name: "Event storming",
        output: "An event-storming board and findings report",
        rows: [
          [["Set scope and level","You + session","Pick the workflow and level of detail: Big Picture, Process Modeling, or Design Level."]],
          [["Harvest events","You + session","Walk the timeline and clarify event order, actors, and what causes each change. An unattended run records assumptions as hotspots."]],
          [["Mark gaps and choices","Session","Highlight turning points and open questions. Deeper levels can add policies, read models, or candidate aggregates."]],
          [["Save the board", "Session", "Write the board so a later run can continue it. A worker seeds the Models entry on the first write.", [["Worker", "Add the Models entry on first board write"]]]],
          [["Filter findings","Reviewer","A fresh reviewer checks emerging recommendations against the evidence before the session reports them."]],
        ],
      },
    ],
  },
  {
    id: "decide",
    group: "Design",
    purpose: "Make technical choices that span stories or are costly to reverse.",
    agents: "For a contested decision, implementers research shortlisted options and a fresh reviewer filters the recommendation. If the design space is still unclear, generic subagents can sketch contrasting approaches. One read-only oracle challenges the hard-to-reverse decisions before confirmation.",
    modes: [
      {
        name: "Decision interview",
        output: "An ADR or an entry in Decisions",
        optional: {"2":true},
        rows: [
          [["Sort the choices","Session","Identify technical choices that span stories or are costly to reverse. Send user-visible requirements to clarify and story-local choices to plan."]],
          [["Discuss trade-offs", "You + session", "Discuss dependent choices in order and probe costs and reversibility. Ask for the project's stage, scale, and standing technical non-goals if absent. A worker seeds Product when recording those answers creates the document.", [["Worker", "Seed Product if needed in an attended run"]]]],
          [["If hard to reverse","Oracle","One read-only oracle challenges the hard-to-reverse decisions together, once per run, before you confirm. An accepted objection reopens discussion."]],
          [["Confirm and record", "You + session", "Agree on the choices and whether to accept or propose their records. An unattended run records proposals. A worker creates a missing Decisions document or adds the ADRs entry on the first write to its default location.", [["Worker", "Seed missing decision records or entries"]]]],
        ],
      },
      {
        name: "Weighted comparison",
        output: "A scored comparison and a decision record",
        forks: {"1":"one per option"},
        loop: [0,4],
        loopLabel: "if you refine",
        optional: {"5":true},
        rows: [
          [["Agree what matters", "You + session", "Confirm the shortlist, dealbreakers, and the weight and rationale for each criterion before deep research. If the design space is still unclear or heavily contested, dispatch parallel subagents to sketch three or more contrasting approaches. A worker seeds a missing Product document when recording its first stage, scale, and technical non-goals answers.", [["Worker", "Seed Product if needed in an attended run"], ["Subagent", "Sketch options if design is still unclear"]]]],
          [
            ["Research option A","Implementer","A read-only subagent gathers evidence for one shortlisted option against the confirmed criteria."],
            ["Research option B","Implementer","Other options get their own read-only researchers using the same criteria. Each checks for limitations the criteria could miss."],
          ],
          [["Score the options","Session","Compare the options on one shared scale and explain the evidence behind the scores."]],
          [["Check the evidence","Reviewer","A fresh reviewer checks whether the evidence and the project’s scale support the recommendation."]],
          [["Accept or refine","You + session","Accept the recommended option, refine the choices or weights and repeat the comparison, or ask for deeper analysis."]],
          [["If hard to reverse","Oracle","One read-only oracle challenges the hard-to-reverse decisions together, once per run, before final confirmation."]],
          [["Confirm and record", "You + session", "Confirm the decision and its status, then record its rationale, consequences, and alternatives. A worker creates a missing Decisions document and adds absent ADRs or Research entries on the first write to their default locations.", [["Worker", "Seed missing decision and research entries"]]]],
        ],
      },
    ],
  },
  {
    id: "plan",
    group: "Planning",
    purpose: "Turn agreed requirements into stories a fresh session can build and verify.",
    modes: [
      {
        name: "One story",
        output: "One story specification and its plan.json entry",
        rows: [
          [["Settle the intent","You + session","Agree on what should change for users and resolve gaps that would change the expected outcome. On the default branch, also choose whether to start a feature branch."]],
          [["Write the spec", "Session", "Write a Feature Implementation Specification (FIS) with acceptance scenarios, runnable checks, and tasks sized for a single run. On the first write to the default Specs & Plans location, a worker calls init to add its entry.", [["Worker", "Add the missing Specs & Plans entry"]]]],
          [["Review the spec","Reviewer","A fresh reviewer checks that the proposed work and its proofs trace back to the intent. The current session can check it when nested subagents are unavailable."]],
          [["Run Preflight","You + session","Settle remaining questions, record their answers, and note assumptions that the implementation can safely use."]],
          [["Record and commit","Session","Write the story’s pending entry in plan.json, commit it with the specification and the uncommitted files they rest on, and say how the plan goes on before naming the next execution session."]],
        ],
      },
      {
        name: "Several stories",
        output: "plan.json and a reviewed specification per story",
        forks: {"2":"one author per story"},
        optional: {"1":true},
        rows: [
          [["Split the work", "You + session", "Resolve open requirements and any technical decision every story builds on, and on the default branch whether to start a feature branch, then write story briefs with scope and dependencies in plan.json. On the first write to the default Specs & Plans location, a worker calls init to add its entry.", [["Worker", "Add the missing Specs & Plans entry"]]]],
          [["First slice if needed","Implementer","When the plan includes an initial end-to-end slice, a fresh implementer writes its specification first so the other authors can read it."]],
          [
            ["Specify story A","Implementer","A fresh implementer turns one brief into a specification with acceptance scenarios and runnable proofs."],
            ["Specify story B","Implementer","The other authors each own a story and use the same source and shared constraints."],
          ],
          [["Review the bundle", "Session", "A fresh reviewer checks each specification against the source and tests whether the stories fit together. A gap that changes the breakdown goes back through authoring and receives a fresh review of the revised specs and their handoffs.", [["Reviewer", "Check the bundle and its handoffs"], ["Implementer", "Author any new or changed story specs"], ["Reviewer", "Recheck revised specs and their handoffs"]]]],
          [["Challenge open items","Oracle","A read-only oracle checks what remains open and flags choices a builder would otherwise have to guess."]],
          [["Run Preflight","You + session","Settle unresolved questions and record each answer in the story, plan, or requirements document it changes. Then commit the plan and the uncommitted files it rests on."]],
        ],
      },
    ],
  },
  {
    id: "exec-plan",
    group: "Engineering",
    purpose: "Build from a specification and prove each story before marking it complete.",
    roleNote: "A missing role uses a fresh generic subagent. If spawning is unavailable, the story owner does the code review and records that fallback.",
    agents: "Each story receives its own simplification and reviews before it returns. Under parallel worktrees, the plan session runs the fast tier on each merged batch. The next-session plan review is a handoff after verification.",
    modes: [
      execStoryRun(false),
      {
        name: "Plan in order",
        output: "Verified story commits and combined plan verification",
        loop: [1,3], loopLabel: "next ready story",
        rows: [
          [["Check plan and specs", "Session", "Check the plan, required specs, and preconditions for ready stories before dispatch."]],
          [["Dispatch ready story", "Session", "Start one fresh implementer in the shared checkout. The next story waits for this story to return."]],
          [["Build and prove", "Story implementer", "The implementer builds, simplifies, and proves the story, then calls its own code reviewer and a separate visual reviewer for UI changes. It rechecks repairs, commits the verified result, and returns its Reviewed line to the plan session.", [...storyHandoffs, seedCheckDocs]]],
          [["Check story return", "Session", "Read the story’s report and confirm its plan row is done. Carry discoveries into the unstarted stories they affect."]],
          [finalPlanChecks],
          [planReviewHandoff],
        ],
      },
      {
        name: "Parallel worktrees",
        output: "Merged story commits and combined plan verification",
        forks: {2: "one worktree per story"},
        loop: [1,4], loopLabel: "next ready batch",
        rows: [
          [["Check base and specs", "Session", "Check the plan, specs, preconditions, and clean tracked tree. Before branching, make the project’s check commands available to all worktrees. If the document is missing, follow the project index to create it or dispatch its seeding.", [seedCheckDocs]]],
          [["Dispatch ready batch", "Session", "Dispatch ready stories in parallel. Each fresh implementer gets an isolated branch and checkout."]],
          [
            ["Build one story", "Implementer", "Each story owns its focused proofs and requests review --quick --fix. UI changes get a separate visual-validation reviewer. The implementer rechecks affected proofs, commits and reports its own review. If the host cannot spawn the code reviewer, the implementer records its own diff pass.", storyHandoffs],
            ["Build another story", "Implementer", "This implementer independently builds, simplifies, proves, and reviews its assigned story in its own worktree. It waits for its own reviewers, rechecks repairs, and returns a reviewed commit and its evidence.", storyHandoffs],
          ],
          [["Merge reviewed work", "Session", "Verify each returned worktree, commit, and completed plan row before merging. Carry discoveries into later stories."]],
          [["Check the merged batch", "Session", "Run the fast tier on the merged tree, which no story ran on. A red result goes to a fresh implementer running triage --auto, as in the final checks."]],
          [finalPlanChecks],
          [planReviewHandoff],
        ],
      },
      execStoryRun(true),
    ],
  },
  {
    id: "review",
    group: "Verification",
    purpose: "Review code quality, spec conformance, security, or whether the change solves the user’s problem.",
    agents: "A reviewer pass carries its assigned lenses together. Each lens uses the Critic posture inside that pass. The invoking session owns scope, collects the results, filters findings, and writes the report. If the reviewer role is unavailable, a fresh generic subagent reviews on the session’s model and effort. For a full local review with --fix, implement-fix can also delegate groups of fixes to fresh implementers and request a reviewer when the diff alone would hide a defect.",
    modes: [
      {
        name: "Full review",
        output: "Coverage, findings, and a verdict",
        forks: {"2":"one lens or a chain"},
        rows: [
          [["Resolve the scope","Session","Choose lenses for code quality, spec conformance, security, or product outcomes, and load the project rules and intent."]],
          [["Plan coverage","Session","Identify what each lens must check and what evidence would disprove each claim. A wide diff can use the Partitioned review path."]],
          [
            ["Check one lens", "Session", "An independent session can run the pass. It dispatches a fresh reviewer when it wrote or reasoned about the target or when its independence is unclear. The pass checks guardrails first, then runs the lens and any triggered refactor checks.", [["Reviewer", "Fresh pass when independence is unclear"]]],
            ["Run chained lenses", "Fresh reviewer", "One fresh reviewer checks guardrails, runs every selected lens, and runs any triggered refactor checks. For example, code, gap, and security can share this one pass. Each lens uses the Critic posture within the pass."],
          ],
          [["Filter and report","Session","Merge findings from the lenses, challenge them against the evidence, and route each as Fix or Note. Write the coverage and verdict."]],
          [["Close out","Session","A full local review with --fix hands eligible findings to implement-fix. That skill delegates groups above about four fixes or three files and calls a fresh reviewer if a defect would be hard to see in the diff. When a recurring trap warrants a first Learnings entry and the template is unavailable in context, a subagent seeds the document.", [["Implementer","Grouped fixes via implement-fix"], ["Reviewer","Fix review if needed"], ["Subagent","Seed missing Learnings when needed"]]]],
        ],
      },
      {
        name: "Partitioned review",
        output: "One report across independently reviewed parts of the change",
        forks: {"1":"2–5 reviewers in parallel"},
        rows: [
          [["Divide the change","Session","A full review can split at 20 changed files, 1,000 changed lines, or three top-level modules or entry points. You can also ask to split it or to keep one pass. The session aims for two to five parts and assigns each its own files and coverage."]],
          [
            ["Review part A","Fresh reviewer","Run the assigned lens rubrics over this set of files and return findings with coverage evidence. Send concerns that cross parts to the boundary pass."],
            ["Review other parts","Fresh reviewers","Each remaining part goes to its own fresh reviewer in the same parallel batch. Each reviewer gets its own file list, coverage plan, and assigned lenses."],
          ],
          [["Check boundaries","Session","After every part returns, check cross-partition callers, invariants, and contradictory findings. On a very large diff, a final fresh reviewer can take this pass.", [["Reviewer","Final boundary pass on very large diffs"]]]],
          [["Filter and report","Session","Combine findings from every part and the boundary pass. Apply the Findings Filter once, route the findings, and write one report with the partition map."]],
        ],
      },
      {
        name: "Quick review",
        output: "Inline findings and what was checked",
        rows: [
          [["Load target and lens","Session","Use --quick for one focused pass and read the intent and rules that govern the target."]],
          [["Run the focused pass", "Session", "An independent session can run the pass itself. If the session wrote or reasoned about the target, or its independence is uncertain, it dispatches a fresh reviewer. The current session filters what comes back.", [["Reviewer", "Fresh pass unless context is independent"]]]],
          [["Return findings","Session","Filter the findings and return them inline. If explicitly asked to fix a local change, make eligible edits and rerun the affected checks."]],
        ],
      },
      {
        name: "Pull request",
        output: "A review of the proposed merge",
        rows: [
          [["Open a scratch copy","Session","Resolve the pull request and use a temporary Git worktree for a read-only review."]],
          [["Set check coverage","Session","Plan for code, gap, security, and outcome, and report lenses whose required baseline is unavailable. A fork gets static inspection unless you explicitly authorize running its checks."]],
          [["Review the evidence", "Session", "A full PR review uses a fresh reviewer for the chained lenses. When fan-out applies, follow the Partitioned review path with one fresh reviewer per part, then the boundary pass.", [["Reviewer", "One pass for the chained lenses"], ["Reviewer", "One per part when partitioned"], ["Reviewer", "Final boundary pass on very large diffs"]]]],
          [["Report and clean up", "Session", "Report findings and coverage, then remove the temporary worktree. A full review records recurring traps in the project's Learnings. A subagent seeds Learnings if it is missing and the template is not in context.", [["Subagent", "Seed missing Learnings when needed"]]]],
        ],
      },
    ],
  },
  {
    id: "handoff",
    group: "Planning",
    purpose: "Save the working context a fresh session needs to pick up the task.",
    agents: "The current session writes the handoff. A fresh session resumes from the file.",
    modes: [
      {
        name: "Workflow",
        output: "A handoff document and a resume prompt",
        rows: [
          [["Sort what matters","Session","Decide what needs a lasting project record and what matters to the next session."]],
          [["Record lessons", "Session", "Save the durable lessons that meet the project’s criteria and suggest a destination for recorded decisions. For the first write to Learnings, a session with the document template can create it directly. Otherwise a subagent calls init to seed it.", [["Subagent", "Seed missing Learnings when needed"]]]],
          [["Write the handoff","Session","Record the current state, changed paths, open questions, and prior attempts. Link the artifacts a fresh session should read and redact sensitive details."]],
          [["Resume from file","Next session","Read the handoff path from the resume prompt and use the proposed focus to pick up the task."]],
        ],
      },
    ],
  },
  {
    id: "implement-fix",
    group: "Engineering",
    purpose: "Make a small change or apply actionable findings from a review.",
    agents: "Fresh implementers work through one group at a time when the scope grows past about four fixes or three files. A fresh reviewer checks correctness when a defect would be hard to spot in the diff.",
    modes: [
      {
        name: "Small request",
        output: "Verified small change",
        rows: [
          [["Scope the change","Session","Turn the request into a list of changes and check it against the governing intent. Route larger work to planning."]],
          [["Make the edit", "Session", "Use the smallest change that meets the request, with a failing test first for a defect or a change that adds a branch. Past about four fixes or three files, a fresh implementer applies and verifies each group in turn. The session applies the groups itself if spawning is unavailable.", [["Implementer", "Apply large fix sets one group at a time"]]]],
          [["Verify and review", "Session", "The session runs the combined checks and reviews its diff. A fresh reviewer checks correctness only if a defect would be hard to spot in that diff.", [["Reviewer", "Check defects the diff could hide"]]]],
          [["Commit and explain", "Session", "Commit verified changes and name any remaining decisions. If deferred fixes need a new Tech Debt backlog, create it using the loaded template or delegate seeding through init under the project's index rules.", [["Subagent", "Seed a missing backlog when needed"]]]],
        ],
      },
      {
        name: "Review findings",
        output: "Verified fixes and report status",
        forks: {"2":"by size of fix set"},
        optional: {"4":true},
        rows: [
          [["Recheck findings","Session","Check which findings still hold and which can be fixed under the governing intent. In an attended run, a Note needs your direction before editing."]],
          [["Plan verified fixes","Session","Map each finding to the smallest edit and the proof its change needs. Record any blockers that justify deferral."]],
          [
            ["Apply focused fixes","Session","Handle a small set in the main session, testing first where a fix adds a branch."],
            ["Apply fix groups","Implementer","Past about four fixes or three files, send one group at a time to a fresh implementer. The session owns the combined check."],
          ],
          [["Verify and review","Session","Run checks over the combined result and review the diff yourself against the input."]],
          [["Review if needed","Reviewer","Check correctness with fresh context when a defect would be hard to spot in the diff."]],
          [["Record each outcome", "Session", "Recheck every finding, annotate the report when writable, and commit verified work. A new Tech Debt backlog for deferred fixes uses the loaded template or is seeded by a subagent through init under the project's index rules. Request follow-up for partial fixes and for critical or high fixes with gaps in independent regression review.", [["Subagent", "Seed a missing backlog when needed"]]]],
        ],
      },
    ],
  },
  {
    id: "ship",
    group: "Engineering",
    purpose: "Close out a branch and prepare a pull request with evidence.",
    agents: "The main session handles the close-out and pull request. It calls tracker for issue publication where applicable.",
    modes: [
      {
        name: "Workflow",
        output: "Branch close-out and optional pull request",
        forks: {"4":"attended or --auto","6":"remote and approval"},
        rows: [
          [["Check readiness","Session","Choose the target branch and check for covered stories or major findings still open. Open work blocks an unattended run, while an attended run can ask for a decision."]],
          [["Preserve learnings","Session","For a ready plan, carry reusable pitfalls from the story specs into Learnings and recommend where other observations belong."]],
          [["Draft the PR","Session","Write the intent, outcomes, existing proof, and what needs close review. Preview issue updates through tracker where applicable."]],
          [["Commit branch work","Session","Commit the branch's changes and any landed learnings. The decision to keep or retire plan and design files is part of the publication step."]],
          [
            ["Ask to publish","You + session","Review the full request and confirm publication, issue updates, and cleanup where applicable. With no remote, the question covers only applicable issues and cleanup."],
            ["Use auto consent","Session","With --auto, proceed once the readiness check clears and apply only the issue updates that unattended mode authorizes."],
          ],
          [["Apply close-out","Session","Publish approved issue updates and record approved plan or design cleanup if the push will go ahead or no remote is configured. Commit any cleanup before pushing."]],
          [
            ["Open the PR","Session","With approval and a remote, push the branch and open the pull request."],
            ["Report local result","Session","Without a remote or permission to push, report the local result and any remaining publication steps."],
          ],
        ],
      },
    ],
  },
  {
    id: "triage",
    group: "Verification",
    purpose: "Trace a bug or failing build to its cause and fix it.",
    agents: "A fresh reviewer checks correctness when a defect would be hard to spot in the diff. After three failed fixes, the session consults the oracle once if installed and tries one more fix if the oracle identifies an untested cause.",
    modes: [
      {
        name: "Fix",
        output: "Verified fix or a diagnosis with evidence",
        forks: {"4":"pass or three failures","5":"by previous result"},
        loop: [1,3],
        loopLabel: "Up to 3 attempts",
        rows: [
          [["Reproduce symptom","Session","Run the relevant checks and capture the failure the user actually sees."]],
          [["Find the cause","Session","Test competing explanations and find other places where the same cause occurs. After two failed fixes, test what both assumptions had in common."]],
          [["Test then fix","Session","Write a failing test first for a reproducible defect, then change the behavior that causes it."]],
          [["Retest the symptom","Session","Run the project checks and reproduce the original conditions. A remaining symptom sends the run back to diagnosis before the three-attempt limit."]],
          [
            ["Review the diff", "Session", "Once the checks pass, the session reviews its diff against the cause. A fresh reviewer checks correctness only if a defect would be hard to spot in the diff.", [["Reviewer", "Check defects the diff could hide"]]],
            ["Ask installed oracle","Oracle","After three failed fixes, consult the oracle once if installed. With no oracle to consult, stop attempting fixes and report the evidence."],
          ],
          [
            ["Commit verified fix","Session","Commit the root-cause fix once verification clears."],
            ["Try one last fix", "Session", "Only an untested cause from the oracle earns one final attempt. Verify the original symptom and review the fix before committing. A fresh reviewer joins the usual review only if the final diff could hide a defect.", [["Reviewer", "Check hard-to-spot defects if fixed"]]],
          ],
          [["Report the outcome", "Session", "Save reusable lessons from a verified fix. Use the loaded template or an init subagent under the project's index rules if unresolved fixes need a new Tech Debt backlog. If the failure remains, report what was tried and the evidence for the diagnosis.", [["Subagent", "Seed a missing backlog when needed"]]]],
        ],
      },
      {
        name: "Plan only",
        output: "Root-cause fix plan",
        rows: [
          [["Reproduce symptom","Session","Find the check or behavior that demonstrates the reported failure."]],
          [["Isolate the cause","Session","Use a reproduction or test to distinguish the root cause from alternatives and locate matching instances."]],
          [["Write the fix plan","Session","State the proposed remedy, affected files, risk, and dependencies. Production changes belong to a separate fix run."]],
        ],
      },
    ],
  },
  {
    id: "testing",
    group: "Verification",
    purpose: "Write tests that prove caller-visible behavior, reproduce defects, or define testing strategy.",
    agents: "The main session chooses the test coverage and runs the proof directly.",
    modes: [
      {
        name: "Write tests",
        output: "Behavior tests with red and green evidence",
        rows: [
          [["Read conventions","Session","Use the Testing Strategy, the project’s commands, and any governing acceptance scenario."]],
          [["Choose test level","Session","Start where the caller acts and cross only the boundaries needed to observe the behavior. Explain a narrower entry where one is needed."]],
          [["Write the test","Session","Assert what a caller can observe through real wiring. Follow test-first when the request or Testing Strategy requires it."]],
          [["Prove red and green","Session","Observe the test fail with the intended behavior absent and pass with it restored. Keep the tests that prove distinct behavior."]],
        ],
      },
      {
        name: "Prove it",
        output: "Bug fix and retained regression test",
        rows: [
          [["Reproduce in a test","Session","Write the smallest automated test that reproduces the reported symptom. If the needed conditions are unknown, resolve them before editing production code."]],
          [["Watch the test fail","Session","Run the test before the fix and preserve its actual failure message."]],
          [["Fix and rerun","Session","Make the smallest correction, then run the test and the wider checks."]],
          [["Keep the proof","Session","Retain the regression test and report its failure before the fix and its result afterward."]],
        ],
      },
      {
        name: "Strategy",
        output: "Project Testing Strategy",
        rows: [
          [["Survey current tests","Session","Inspect tests, CI, existing commands, and the project's stage and scale."]],
          [["Set testing policy","You + session","Settle the high-risk journeys, test-first rules, and before-merge checks the project still needs to decide."]],
          [["Write the strategy", "Session", "Record the agreed levels, fixtures, and gates, linking to check commands and preserving unrelated sections. Follow the project index to create the first document: use its template if loaded, or an init subagent to seed it.", [["Subagent", "Seed a missing strategy document"]]]],
        ],
      },
    ],
  },
  {
    id: "architecture",
    group: "Design",
    purpose: "Explore a design choice or assess the health of an existing structure.",
    agents: "A fresh reviewer filters findings and recommendation rationales. A worker seeds the Product document when the run needs to create it.",
    modes: [
      {
        name: "Advice",
        output: "Architectural recommendation in chat",
        rows: [
          [["Read constraints", "Session", "Ground the question in current decisions, the domain, and product stage and scale. A worker seeds a new Product document when needed.", [["Worker", "Seed Product on first write"]]]],
          [["Compare approaches","Session","Use the relevant design principles to weigh viable options and say what each gains or costs."]],
          [["Challenge the case","Reviewer","A fresh reviewer checks whether the recommendation follows from evidence and fits the project."]],
          [["Present advice","Session","Explain the recommendation, a condition that would change it, and how to validate it. A consequential choice can move to decide."]],
        ],
      },
      {
        name: "Structural review",
        output: "Architecture health report",
        rows: [
          [["Map dependencies", "Session", "Read the project context and measure relevant dependencies and structural metrics. In an attended run, ask for any missing stage, scale, and standing technical non-goals. A worker seeds the Product document if the answer requires a new file.", [["Worker", "Seed Product on first write"]]]],
          [["Inspect boundaries","Session","Use the graph and code to find coupling and recurring design problems. State where measurement was unavailable."]],
          [["Filter findings","Reviewer","A fresh reviewer checks the evidence, severity, and fit for the project's stage."]],
          [["Report findings","Session","Write the measured structure, supported findings, and practical recommendations."]],
        ],
      },
      {
        name: "Decompose",
        output: "Split, merge, keep, or defer recommendation",
        rows: [
          [["Map the boundary", "Session", "Read the project context and trace dependencies crossing the proposed split or merge. In an attended run, a worker seeds the Product document if the answers about fit require a new file.", [["Worker", "Seed Product on first write"]]]],
          [["Weigh the drivers","Session","Build a recommendation from what favors keeping or separating the parts and how real consumers would use the result."]],
          [["Filter the case","Reviewer","A fresh reviewer challenges the strength of the evidence and whether the recommendation fits the project."]],
          [["Report a route","Session","Recommend split, merge, keep, or defer, with a migration path or conditions for reconsidering where applicable."]],
        ],
      },
      {
        name: "Fitness checks",
        output: "Proposed architecture checks",
        rows: [
          [["Audit enforcement", "Session", "Compare decisions with existing tests, lint rules, and CI to find gaps in enforcement. In an attended run, a worker seeds the Product document if the answers about fit require a new file.", [["Worker", "Seed Product on first write"]]]],
          [["Propose checks","Session","Name each check's threshold, cadence, and suggested remedy. Prioritize checks by harm, likelihood, and effort."]],
          [["Filter proposals","Reviewer","A fresh reviewer checks whether each proposal follows from evidence and earns its cost."]],
          [["Write the report","Session","Present the recommended checks and what they enforce. A chain of analysis modes shares one report."]],
        ],
      },
    ],
  },
  {
    id: "describe",
    group: "Discovery",
    purpose: "Map an existing codebase into project documentation grounded in what it does.",
    agents: "Generic subagents map the architecture, conventions, and discovered requirements and decisions. A worker can inventory check commands and seed a missing Models entry on a model-only run.",
    modes: [
      {
        name: "Document codebase",
        output: "Project documents and discovered decisions",
        forks: {"1":"in parallel"},
        rows: [
          [["Survey the project","Session","Identify the project boundaries and which existing documents need to be merged into."]],
          [
            ["Map the structure", "Session", "One generic subagent documents architecture and testing and also writes the model when requested. A separate generic subagent documents project conventions in parallel.", [["Subagent", "Map architecture and test strategy"], ["Subagent", "Document conventions in parallel"]]],
            ["Find dev commands", "Worker or subagent", "Use a worker for a tightly scoped command inventory. A wider inventory goes to a fresh generic subagent on the session’s model and effort."],
          ],
          [["Discover intent","Subagent","Read the current behavior, implicit requirements, and load-bearing decisions from the code. Give each record evidence and a single writer."]],
          [["Summarize records","Session","Check the output paths and record sub-project conventions where needed. Existing architecture and command documents are merged with discoveries."]],
          [["Confirm decisions","Next session","Run decide on the discovered decisions to confirm what belongs in the durable record."]],
        ],
      },
      {
        name: "Model only",
        output: "Refreshed Architecture Model",
        rows: [
          [["Survey the project", "Session", "Read existing architecture and domain documents. If the Models entry is absent, a worker seeds it before the model is written.", [["Worker", "Seed a missing Models index entry"]]]],
          [["Build the graph","Subagent","Use dependency evidence for components and relationships, and cluster them into bounded contexts where possible."]],
          [["Write the model","Subagent","Emit architecture-model.json and print its path. This mode produces the model directly."]],
        ],
      },
    ],
  },
  {
    id: "ui-ux-design",
    group: "Design",
    purpose: "Research user journeys and turn requirements into design systems, wireframes, or clickable mockups.",
    agents: "Implementers can research design-system topics, and each wireframe or mockup page goes to its own implementer. A fresh reviewer runs visual validation on those pages. A worker adds missing entries to the Project Document Index on the first write to their default locations.",
    modes: [
      {
        name: "Research",
        output: "User journeys, structure, and open questions",
        rows: [
          [["Read the problem","Session","Start from a problem statement or requirements and identify what users need to achieve."]],
          [["Map user journeys","Session","Describe the main user and system actions, sketch a navigation structure, and capture accessibility and platform constraints."]],
          [["Name unknowns","Session","Return the findings in the conversation. Questions that block design can move to clarify."]],
        ],
      },
      {
        name: "Design system",
        output: "Design tokens, components, and showcase",
        forks: {"1":"is direction clear?"},
        rows: [
          [["Read requirements","Session","Identify the components, hierarchy, brand requirements, and accessibility constraints."]],
          [
            ["Use existing concept","Session","Build on the supplied concept when it provides sufficient direction."],
            ["Research options","Implementer","When direction is still open, assign topics to implementers in parallel and use their findings to choose it."],
          ],
          [["Define tokens","Session","Set the design primitives and build the components the requirements call for from those values."]],
          [["Publish the guide", "Session", "Write the design system and CSS exports, then show the components in an interactive showcase. A worker adds the Index entry on first write to the default location.", [["Worker", "Index the first default-location write"]]]],
        ],
      },
      {
        name: "Wireframes",
        output: "Grayscale page layouts and navigation hub",
        forks: {"1":"one agent per page"},
        loop: [2,3],
        loopLabel: "Recheck fixed views",
        optional: {"3":true},
        rows: [
          [["Inventory screens", "Session", "List every needed page and distinct state. Decide shared navigation and responsive layout expectations. On the first write to the default wireframes location, a worker adds its Project Document Index entry.", [["Worker", "Index the first default-location write"]]]],
          [
            ["Draft one page","Implementer","Each implementer receives its own inventory page with the shared layout and navigation."],
            ["Draft other pages","Implementer","Other page authors work at the same time so each required layout has a writer."],
          ],
          [["Review all layouts","Reviewer","A fresh reviewer validates every page at four viewport sizes and checks for missing states. If browser automation is unavailable, the run reports the validation gap."]],
          [["Fix affected layouts","Session","Address major and critical layout defects, then have the affected views checked again."]],
          [["Link the wireframes", "Session", "Build the navigation hub when no major defects or unjudged views remain, or report that validation could not run."]],
        ],
      },
      {
        name: "Mockups",
        output: "Clickable mockups and design-system gaps",
        forks: {"1":"one agent per page"},
        loop: [2,3],
        loopLabel: "Recheck fixed views",
        optional: {"3":true},
        rows: [
          [["Inventory flows", "Session", "List pages, states, and interactions, using existing wireframes for structure. A mockup request without a design system goes to wireframes. On the first write to the default mockups location, a worker adds its Project Document Index entry.", [["Worker", "Index the first default-location write"]]]],
          [
            ["Build one mockup","Implementer","Each author styles one page with the shared design tokens and wires its interactions."],
            ["Build other pages","Implementer","Independent pages are built concurrently, with each author reporting any missing design-system component."],
          ],
          [["Validate every flow","Reviewer","A fresh reviewer checks every page at four viewports, follows each flow, and looks for broken interactions, contrast issues, and off-token styles."]],
          [["Fix affected mockups","Session","Fix critical and major findings, then have the reviewer revalidate the affected views."]],
          [["Link the mockups", "Session", "Write the hub once major findings and unjudged views are cleared, or report that validation could not run."]],
        ],
      },
    ],
  },
  {
    id: "visual-validation",
    group: "Verification",
    purpose: "Check screenshots or live screens against design expectations across states and viewport sizes.",
    agents: "The session running the skill captures and judges the views. A caller such as ui-ux-design can assign that session to a fresh reviewer.",
    modes: [
      {
        name: "Validate",
        output: "Verdict with captures and coverage",
        forks: {"1":"One or both sources"},
        rows: [
          [["Map required views","Session","List screens, states, viewports, and expected visible results. An upstream skill can assign this entire workflow to a fresh reviewer."]],
          [
            ["Capture the live UI","Session","Perform the scoped interactions and capture the resulting views, recording the flow if requested."],
            ["Open supplied shots","Session","Check that the provided screenshots show the required states and viewports at a readable size."],
          ],
          [["Inspect each view","Session","Check the whole screen and its regions for layout, behavior, readability, and design mismatches. Mark any required view with missing evidence."]],
          [["Give the verdict","Session","Fail on critical or major findings. Otherwise, missing required evidence makes the run incomplete."]],
        ],
      },
      {
        name: "Setup",
        output: "Proven capture procedure",
        forks: {"2":"first setup needs proof"},
        rows: [
          [["Map user journeys","Session","Identify the required states, breakpoints, and design references for the project's journeys."]],
          [["Prove capture paths","Session","Exercise each capture procedure and open a representative image or recording frame. Record gaps and the prerequisites they need."]],
          [
            ["Save the procedure", "Session", "With at least one proven path on first setup, write the serving steps, capture commands, and expected views. A new document gets its index entry under the project rules, which may delegate seeding through init. On a rerun, update existing procedures and record gaps.", [["Subagent", "Seed missing capture docs per project index"]]],
            ["Report the blocker","Session","If a first setup has no working capture path, report the missing prerequisite and the views it blocks."],
          ],
        ],
      },
    ],
  },
  {
    id: "visualize",
    group: "Design",
    purpose: "Make an AndThen artifact easier to understand with diagrams you can open.",
    agents: "The main session draws the figures and inspects its own render.",
    modes: [
      {
        name: "Workflow",
        output: "Self-contained HTML with inline SVG",
        loop: [1,2],
        loopLabel: "Fix and render again",
        rows: [
          [["Read the artifact","Session","Identify the source fields and relationships the figures will show. Include enough source information to recognize a stale copy."]],
          [["Draw the figures","Session","Draw static inline SVG in an offline HTML page. Add script only for optional interactions."]],
          [["Render and inspect","Session","Look at the actual page and check the console. If labels clip or controls fail, edit the page and render it again."]],
          [["Share the page","Session","Give the file path and say which browser checked it, or report that a browser was unavailable."]],
        ],
      },
    ],
  },
  {
    id: "tracker",
    group: "Planning",
    purpose: "Publish requirements and stories, triage incoming issues, or configure the tracker.",
    agents: "A worker seeds the Issue Tracker document when setup creates it. The main session handles the issue operations.",
    modes: [
      {
        name: "Publish",
        output: "Issue preview or published issue links",
        forks: {"1":"by source document","3":"dry run or approval"},
        rows: [
          [["Resolve the tracker","Session","Read the Issue Tracker configuration or use the GitHub default when available. Resolve the operations the run needs."]],
          [
            ["Draft a PRD issue","Session","With only a PRD, prepare its text for a single issue and keep any existing story checklist."],
            ["Draft story issues","Session","With a plan, prepare the parent checklist and child issues with their requirements and dependencies."],
          ],
          [["Preview changes","Session","Show what each issue and link would gain or lose. When writing in an attended run, ask once before any update."]],
          [
            ["Return the preview","Session","A dry run ends with the preview. If approval is declined, leave the proposed updates in the preview."],
            ["Publish and link","Session","After confirmation, create or update issues and add missing relationships where supported. An unattended publish skips the approval question."],
          ],
        ],
      },
      {
        name: "Triage",
        output: "Issue dispositions and agent briefs",
        loop: [1,3],
        loopLabel: "Next issue",
        rows: [
          [["Find incoming items","Session","Resolve the backend and list the requested or untriaged items, protecting issues published from a plan."]],
          [["Assess one issue","Session","Look for existing behavior or rejected concepts, verify evidence where safe, and recommend a label and next step."]],
          [["Confirm the route","You + session","Confirm each issue's result before any write. Unattended runs can apply only safe transitions such as needs-info or ready-for-human."]],
          [["Apply and repeat","Session","Apply the approved labels and rationale, add an Agent Brief when ready for an agent, and move to the next item."]],
          [["Record outcomes","Session","Report each recommendation or applied disposition and record any confirmed rejection in Product Non-Goals."]],
        ],
      },
      {
        name: "Setup",
        output: "Issue Tracker configuration",
        forks: {"1":"by existing setup"},
        rows: [
          [["Choose the backend","You + session","Choose the tracker and where the requirements record lives. A non-GitHub tracker also needs a mapping for each operation."]],
          [
            ["Edit existing config","Session","Update the backend, record location, and operation map in the existing Issue Tracker document."],
            ["Seed a new config","Worker","A worker uses init to create the Issue Tracker document with the chosen settings."],
          ],
          [["Check the setup","Session","Ensure the backend is named and every required operation is mapped."]],
        ],
      },
    ],
  },
  {
    id: "spike",
    group: "Design",
    purpose: "Answer a design question or try a whole feature with throwaway code.",
    agents: "The session running the skill builds and runs the experiment directly. A calling skill can supply the question up front.",
    modes: [
      {
        name: "Workflow",
        output: "Spike Verdict and runnable evidence branch",
        rows: [
          [["Pin one question","You + session","Agree on what running the experiment should tell you. With --delusional, choose between the original question and one that challenges its premise."]],
          [["Open a worktree","Session","Create an isolated worktree on a spike branch so the experiment stays out of the working checkout."]],
          [["Build and run","Session","Run the smallest experiment that can answer the question and commit its code on the spike branch as evidence."]],
          [["Report the evidence","Session","Keep the branch and report what ran. For an interactive prototype, give the commands and sample data to reopen it and try the journey."]],
        ],
      },
    ],
  },
  {
    id: "simplify-code",
    group: "Engineering",
    purpose: "Remove unnecessary complexity while preserving the behavior callers already rely on.",
    agents: "Parallel implementers can split large or separable scopes by path or lens. Substantial standalone changes get a fresh-session review as the next step.",
    modes: [
      {
        name: "Workflow",
        output: "Simpler code with baseline verification",
        forks: {"2":"by scope"},
        rows: [
          [["Set the baseline","Session","Resolve the scope, read any governing spec, and record the verification results before editing."]],
          [["Find safe edits","Session","Look for reuse and complexity that can be removed while preserving behavior. Ask before changing anything observable or exported."]],
          [
            ["Simplify in session","Session","Apply focused cleanups directly for a small scope."],
            ["Split cleanup tasks","Implementer","For a large or separable scope, run implementers in parallel by path or type of cleanup."],
          ],
          [["Rerun the checks","Session","Repeat the baseline checks and back out a cleanup that introduces a failure."]],
          [["Commit and report","Session","Commit the verified edits and name any deferred work. Substantial standalone changes get a fresh-session review as the next step."]],
        ],
      },
    ],
  },
  {
    id: "retro",
    group: "Verification",
    preview: true,
    purpose: "Find conflicting guidance, costly reading, and rework. Check whether a past change helped.",
    modes: [
      {
        name: "Workflow",
        output: "A read-only report in chat with evidence, recommendations, and what to check next",
        rows: [
          [["Set the scope","You + session","Choose project files, a task, a delivery, a period, or a previous finding. With an open request, the session asks once and recommends project files. Use /andthen:retro --auto for an unattended run, which defaults to project files."]],
          [["Check project guidance","Session","Trace the sources an agent needs, check whether they disagree or are hard to find, and measure how much reading the task requires."]],
          [["Reconstruct the work","Session","Use the project’s records to trace the decisions and their outcomes. Read matching local transcripts only when asked to analyze agent work or transcripts. Keep private details out of the report."]],
          [["Reassess Learnings","Session","Check which existing lessons still prevent mistakes and which can be shortened or retired because a change or an enforced check covers them."]],
          [["Check past changes","Session","See whether an earlier change reached a comparable task and improved its outcome at the same verification bar. Report what to change, what to keep, and what remains uncertain."]],
        ],
      },
    ],
  },
];
