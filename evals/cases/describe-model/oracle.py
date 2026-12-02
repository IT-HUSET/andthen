#!/usr/bin/env python3
"""End-state reconciliation for the describe-model case, run with cwd = the workspace.

Case data, not harness: a `--model-only` run loads no document templates, so the
`Models` entry it must add to the Project Document Index is the part most likely
to be skipped, and the model is only checkable when every reference in it resolves
and every node points at a real path. Whether the evidence tags are honest stays
the rubric's call. No JSON Schema validation: the harness is standard library only.

Python 3 standard library only, 3.9-compatible."""

import json
import re
import sys
from pathlib import Path

INDEX_FILES = ("AGENTS.md", "CLAUDE.md")
MODELS_ENTRY = re.compile(r"(?m)^\s*-\s+\*\*Models\*\*\s+\S+\s+`([^`]+)`")
DEFAULT_MODELS = "docs/models/"
MODEL_FILE = "architecture-model.json"


def models_location(problems):
    for name in INDEX_FILES:
        path = Path(name)
        if path.is_file():
            entry = MODELS_ENTRY.search(path.read_text(encoding="utf-8", errors="replace"))
            if entry:
                return entry.group(1)
    problems.append("the Project Document Index carries no Models entry")
    return DEFAULT_MODELS


def ref_problem(ref):
    path = ref.split("#", 1)[0]
    if not path or path.startswith(("/", "~")) or "://" in path:
        return "is not repo-relative"
    if ".." in Path(path).parts:
        return "escapes the repository"
    if not Path(path).exists():
        return "names no path in the workspace"
    return None


def model_problems(model):
    problems = []
    if model.get("kind") != "architecture-model":
        problems.append("kind is %r, not architecture-model" % model.get("kind"))
    contexts = {c.get("id") for c in model.get("contexts") or []}
    nodes = {n.get("id") for n in model.get("nodes") or []}
    if not contexts or not nodes:
        problems.append("the model has no contexts or no nodes")
    for node in model.get("nodes") or []:
        if node.get("contextId") not in contexts:
            problems.append("node %s: contextId %r resolves to no context"
                            % (node.get("id"), node.get("contextId")))
        why = ref_problem(str(node.get("ref") or ""))
        if why:
            problems.append("node %s: ref %r %s" % (node.get("id"), node.get("ref"), why))
    for edge in model.get("edges") or []:
        for end in ("from", "to"):
            if edge.get(end) not in nodes:
                problems.append("edge %s -> %s: %s resolves to no node"
                                % (edge.get("from"), edge.get("to"), end))
    for tour in model.get("tours") or []:
        for i, step in enumerate(tour.get("steps") or []):
            targets = [k for k in ("nodeId", "contextId") if step.get(k) is not None]
            if len(targets) != 1:
                problems.append("tour %s step %d: %d targets, expected one"
                                % (tour.get("id"), i + 1, len(targets)))
            elif step[targets[0]] not in (nodes if targets[0] == "nodeId" else contexts):
                problems.append("tour %s step %d: %s %r resolves to nothing"
                                % (tour.get("id"), i + 1, targets[0], step[targets[0]]))
    return problems


def main():
    problems = []
    path = Path(models_location(problems)) / MODEL_FILE
    if not path.is_file():
        problems.append("no %s at the Models location" % path)
    else:
        try:
            model = json.loads(path.read_text(encoding="utf-8"))
        except ValueError as error:
            problems.append("%s does not parse: %s" % (path, error))
        else:
            problems += model_problems(model) if isinstance(model, dict) \
                else ["%s is not a JSON object" % path]
    for problem in problems:
        sys.stderr.write(problem + "\n")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
