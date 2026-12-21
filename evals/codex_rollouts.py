#!/usr/bin/env python3
"""Keep parent and child rollouts for freshSubagents and executionEvidence.

Remove this stdio adapter when DartClaw can request durable threads directly.
Its 0.29.1 default leaves no record of the spawn arguments.
"""
import json
import os
import subprocess
import sys


def main():
    if sys.argv[1:] == ["--filter"]:
        for line in sys.stdin.buffer:
            message = json.loads(line)
            if message.get("method") == "thread/start":
                message["params"]["ephemeral"] = False
                line = (json.dumps(message) + "\n").encode()
            sys.stdout.buffer.write(line)
            sys.stdout.buffer.flush()
        return
    if "app-server" in sys.argv[1:]:
        # Let DartClaw supervise Codex itself, including signals and early exits.
        reader = subprocess.Popen([sys.executable, __file__, "--filter"],
                                  stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        os.dup2(reader.stdout.fileno(), sys.stdin.fileno())
    os.execvp("codex", ["codex", *sys.argv[1:]])


if __name__ == "__main__":
    main()
