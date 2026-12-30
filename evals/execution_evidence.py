"""Observations for the judge, collected before the judge runs.

Keep test summaries in command order, including red runs. The shell's exit
code belongs to the whole command, which can run more than one suite.
"""

import json
import os
import re
import shlex
from pathlib import Path

from evals import checks, stage


def collect(run, steps):
    base = (run / "fixture-head.txt").read_text(encoding="utf-8").strip()
    evidence = {"commits": stage.git(run / "workspace", "log", "--format=%H %P%n%B",
                                     "--name-only", base + "..HEAD")}
    for step in steps:
        _, traces = stage.step_traces(run, step)
        trace = traces[0]
        if not trace["endedAt"] or (not trace["toolCallsTruncated"]
                                    and len(trace["toolCalls"]) != trace["toolCallCount"]):
            raise ValueError("incomplete subject turn")
        if trace["provider"] == "codex":
            evidence[step] = _codex(run, trace["toolCalls"])
        elif trace["provider"] == "claude":
            evidence[step] = _claude(trace)
            if trace["toolCallsTruncated"] and len(traces) == 1:
                try:
                    parents = _omitted_parents(run, trace)
                except stage.TRACE_ERRORS:
                    # Session metadata is optional. The recorded trace stays truncated.
                    parents = []
                if parents:
                    evidence[step]["omittedParents"] = parents
        else:
            raise ValueError("unknown provider " + trace["provider"])
    return evidence


def _record(tests, command, output, **details):
    if "unittest" not in command:
        return
    summaries = re.findall(r"(?m)^Ran \d+ tests? in [0-9.]+s\s+(?:OK|FAILED)\b[^\n]*", output)
    # Look past a heredoc only for fresh output, not a quoted proof in a FIS.
    observed = command if any(s not in command for s in summaries) else command.partition("<<")[0]
    if re.search(r"(?:^|[;&|\n])\s*(?:\w+=\S+\s+)*(?:\S*/)?python3?\s+(?:-B\s+)?-m\s+unittest\b", observed):
        tests.append(dict(command=command, unittestSummaries=summaries, **details))


def _omitted_parents(run, trace):
    """Claude retains parent links even when DartClaw drops a late Agent result."""
    if not stage.STAMP.fullmatch(run.name):
        return []
    ledger = json.loads((run / "data/standalone/kv.json").read_text(encoding="utf-8"))
    cost = json.loads(ledger["session_cost:" + trace["sessionId"]]["value"])
    native = cost["claude_native_snapshot"]["native_session_id"]
    if cost["turn_count"] != 1 or not re.fullmatch(r"[a-f0-9-]+", native):
        return []
    home = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
    matches = list((home / "projects").glob(f"*-{run.name}-workspace/{native}/subagents"))
    if len(matches) != 1:
        return []
    records = {p.name: json.loads(p.read_text(encoding="utf-8"))
               for p in matches[0].glob("agent-*.meta.json")}
    calls = {call["id"] for call in trace["toolCalls"] if call["name"] == "Agent"
             and isinstance(call.get("id"), str) and call["id"].strip()}
    children = {}
    for item in records.values():
        if item.get("spawnDepth") == 2 and item.get("toolUseId") in calls:
            children.setdefault(item["parentAgentId"], []).append(item["agentType"])
    parents = []
    for agent, roles in sorted(children.items()):
        parent = records.get(f"agent-{agent}.meta.json")
        if (parent and parent.get("spawnDepth") == 1 and parent.get("finished") is True
                and isinstance(parent.get("toolUseId"), str) and parent["toolUseId"].strip()
                and parent["toolUseId"] not in calls):
            parents.append(dict(role=parent["agentType"], description=parent["description"],
                                observedChildren=sorted(roles)))
    return parents


def _claude(trace):
    tests, agents = [], []
    for call in trace["toolCalls"]:
        if call["name"] == "Bash":
            _record(tests, json.loads(call["arguments"])["command"], call.get("result") or "",
                    shellSuccess=call["success"])
        elif call["name"] == "Agent":
            args = json.loads(call["arguments"])
            agents.append(dict(role=args.get("subagent_type"), description=args.get("description"),
                               resumed=bool(args.get("resume") or args.get("fork")), success=call["success"]))
    # DartClaw flattens nested Bash calls without a parent Agent ID on Claude.
    return dict(unattributedTests=tests, agents=agents, truncated=trace["toolCallsTruncated"])


def _codex(run, calls):
    # Nested calls count toward DartClaw's trace limit.
    # An observed call ID links the subject to its own durable thread.
    ids = {c["id"] for c in calls}
    if not ids:
        return []
    starts = checks.codex_starts(calls)
    logs = checks.codex_sessions(run)
    roots = []
    for thread, (meta, path) in logs.items():
        if meta.get("parent_thread_id"):
            continue
        for item in checks.rollout(path):
            if item.get("type") == "task_complete":
                break
            if item.get("call_id") in ids or item.get("item", {}).get("id") in ids:
                roots.append(thread)
                break
    if len(roots) != 1:
        raise ValueError("cannot identify the subject's Codex thread")
    agents = []

    def visit(thread, root_turn=None, launch=None):
        meta, path = logs[thread]
        tests, spawns = [], {}
        turn = completed = None
        for event in checks.rollout(path):
            kind = event.get("type")
            if kind == "task_started" and (root_turn is None or event["root_turn_id"] == root_turn):
                turn = event["turn_id"]
            if turn is None:
                continue
            if kind == "task_complete" and event["turn_id"] == turn:
                completed, turn = turn, None
                if root_turn is None:
                    break
                continue
            if kind == "function_call" and event["name"] == "spawn_agent":
                args = json.loads(event["arguments"])
                spawns[args["task_name"]] = event["call_id"], args
            if kind != "item_completed" or event["thread_id"] != thread or event["turn_id"] != turn:
                continue
            item = event["item"]
            if item["type"] == "CommandExecution":
                argv = item["command"]
                cmd = argv[-1] if argv[1:2] in (["-lc"], ["-c"]) else shlex.join(argv)
                _record(tests, cmd, item.get("aggregated_output") or "",
                        cwd=item["cwd"], shellExitCode=item["exit_code"],
                        completedAtMs=event["completed_at_ms"])
        if turn or not completed:
            raise ValueError("incomplete Codex turn")
        agent = dict(path=meta.get("agent_path", "/root"), tests=tests)
        if launch is not None:
            agent.update(role=meta["agent_role"], fresh=not meta.get("forked_from_id")
                         and launch.get("fork_turns") == "none")
        agents.append(agent)
        for child, (header, _) in logs.items():
            if header.get("parent_thread_id") == thread:
                name = header["agent_path"].rsplit("/", 1)[-1]
                if name in spawns:
                    call_id, args = spawns[name]
                    if starts.pop(child, call_id) != call_id or args.get("agent_type") != header.get("agent_role"):
                        raise ValueError("unmatched child launch")
                    visit(child, root_turn or completed, args)

    visit(roots[0])
    if starts:
        raise ValueError("missing child rollout")
    return agents
