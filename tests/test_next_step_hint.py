"""Exercise Stop with local stand-ins for the model CLI and notification service."""
import contextlib
import io
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

HOOK = Path(__file__).resolve().parents[1] / "extras/hooks/scripts/next-step-hint.py"

STAND_IN = r'''
import json, os, sys
from pathlib import Path
root = Path(os.environ["HOME"])
name = Path(sys.argv[0]).name
if name in ("osascript", "notify-send"):
    (root/"notice").write_text(json.dumps(sys.argv[1:]))
    sys.exit(0)
with (root/"calls").open("a") as log:
    print(json.dumps([name, sys.argv[1:], os.getcwd(), os.getenv("ANDTHEN_HINT_CHILD"), json.load(sys.stdin)]), file=log)
if os.getenv("ADVANCE"):
    with (root/"transcript").open("a") as out:
        print(os.environ["ADVANCE"], file=out)
if os.getenv("FAIL"):
    print("error", file=sys.stderr)
    sys.exit(1)
text = os.getenv("REPLY", "triage sv")
if name == "claude":
    print(json.dumps(dict(is_error=False, num_turns=1, result=text)))
else:
    if os.getenv("TOOL"):
        print(json.dumps(dict(type="item.completed", item=dict(type="command_execution"))))
    print(json.dumps(dict(type="item.completed", item=dict(type="agent_message", text=text))))
    print(json.dumps(dict(type="turn.completed")))
'''


def human(text, turn="t"):
    return dict(type="user", origin={"kind": "human"}, entrypoint="cli", sessionId="s",
                promptId=turn, message={"content": text})


def codex(text, turn="t"):
    item = dict(type="UserMessage", content=[dict(type="text", text=text)])
    return dict(type="event_msg", payload=dict(type="item_completed", turn_id=turn, item=item))


class NextStepTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.path = self.root / "transcript"
        self.env = dict(HOME=tmp.name, PATH=tmp.name, TMPDIR=tmp.name)
        for name in ("claude", "codex", "osascript", "notify-send"):
            tool = self.root / name
            tool.write_text(f"#!{sys.executable}\n" + STAND_IN, encoding="utf-8")
            tool.chmod(0o700)
        self.event = dict(hook_event_name="Stop", session_id="s", prompt_id="t",
                          transcript_path=str(self.path), last_assistant_message="Tre fel efter 30 s.")
        self.write(human("Vad visar loggen?"))

    def write(self, *rows):
        self.path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")

    def stop(self, *flags, **env):
        run = subprocess.run([sys.executable, str(HOOK), *flags], input=json.dumps(self.event),
                             env={**self.env, **env}, capture_output=True, text=True, timeout=5)
        self.assertEqual((run.returncode, run.stderr), (0, ""))
        return run.stdout

    def call(self):
        return json.loads((self.root / "calls").read_text())

    def test_claude_desktop_notice_only_contains_local_text(self):
        self.write(human("Hitta orsaken", "before"), human("Vad visar loggen?"),
                   {**human("task"), "origin": {"kind": "task-notification"}},
                   {**human("metadata"), "isMeta": True},
                   dict(type="user", message={"content": [{"type": "tool_result", "content": "secret"}]}))
        self.assertEqual(self.stop(), "")
        cli, args, cwd, guard, payload = self.call()
        self.assertEqual((cli, guard), ("claude", "1"))
        self.assertNotEqual(cwd, str(Path.cwd()))
        self.assertIn("--safe-mode", args)
        self.assertIn("haiku", args)
        self.assertEqual(args[args.index("--tools") + 1], "")
        self.assertEqual(payload, dict(user_messages=["Hitta orsaken", "Vad visar loggen?"],
                                       last_answer=self.event["last_assistant_message"]))
        self.assertEqual(json.loads((self.root / "notice").read_text())[-1], "andthen:triage · Spåra felet till grundorsaken.")

    def test_codex_uses_only_typed_prompts_and_inline_does_not_continue(self):
        self.event.update(turn_id="t")
        self.write(dict(type="session_meta", payload=dict(source="vscode", id="s")),
                   dict(type="response_item", payload=dict(role="user", content="AGENTS.md")),
                   dict(type="event_msg", payload=dict(type="user_message", message="PDF export", turn_id="first")),
                   codex("What failed?"), dict(type="event_msg", payload=dict(type="token_count")))
        out = self.stop("--inline", REPLY="triage en")
        self.assertEqual(json.loads(out), {"systemMessage": "andthen:triage · Trace the failure to its cause."})
        cli, args, _, guard, payload = self.call()
        self.assertEqual((cli, guard), ("codex", "1"))
        for flag in ("gpt-6-luna", "--ephemeral", "--ignore-user-config", "read-only", 'model_reasoning_effort="low"'):
            self.assertIn(flag, args)
        self.assertIn("hooks", [args[i+1] for i, flag in enumerate(args) if flag == "--disable"])
        self.assertEqual(payload["user_messages"], ["PDF export", "What failed?"])
        self.assertFalse((self.root / "notice").exists())
        self.assertEqual(self.stop("--inline", TOOL="1"), "")

    def test_no_model_for_closed_gated_or_unattended_work(self):
        # The matrix varies only the event and transcript. Keep the child guard
        # and malformed input below at the process boundary.
        def suppressed():
            output = io.StringIO()
            with mock.patch.dict(os.environ, self.env, clear=True), \
                    mock.patch.object(sys, "stdin", io.StringIO(json.dumps(self.event))), \
                    mock.patch.object(sys, "argv", [str(HOOK), "--inline"]), \
                    contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
                runpy.run_path(str(HOOK), run_name="__main__")
            return output.getvalue()

        for fields in (dict(hook_event_name="SubagentStop"), dict(stop_hook_active=True),
                       dict(background_tasks=[{"status": "running"}]), dict(session_id="other"),
                       dict(prompt_id="before"), dict(last_assistant_message="Continue?"),
                       dict(last_assistant_message="**Next: blocked –** owner approval"),
                       dict(last_assistant_message="Next (fresh session): /andthen:plan x"),
                       dict(last_assistant_message="Approve the proposed command to continue."),
                       dict(last_assistant_message="I saved a handoff for a fresh session."),
                       dict(last_assistant_message="Jag behöver ditt godkännande innan vi går vidare."),
                       dict(last_assistant_message="Nästa steg är att jämföra loggarna."),
                       dict(last_assistant_message="Nothing remains.")):
            original = self.event
            self.event = {**original, **fields}
            self.assertEqual(suppressed(), "", fields)
            self.event = original
        self.assertEqual(self.stop("--inline", ANDTHEN_HINT_CHILD="1"), "")
        for prompt in ("Återge ordagrant", "Print verbatim", "Tack!", "plan --auto", "Inga fler råd",
                       "Reply only with valid JSON.", "Svara endast med siffran."):
            self.write(human(prompt))
            self.assertEqual(suppressed(), "", prompt)
        for entry in ("sdk-cli", "mcp", "unknown"):
            self.write({**human("test"), "entrypoint": entry})
            self.assertEqual(suppressed(), "", entry)
        self.event.update(turn_id="t")
        for source in ("exec", {"subagent": {}}, "mcp", None):
            self.write(dict(type="session_meta", payload=dict(source=source, id="s")), codex("test"))
            self.assertEqual(suppressed(), "", source)
        self.path.write_text("{", encoding="utf-8")
        self.assertEqual(self.stop("--inline"), "")
        self.assertFalse((self.root / "calls").exists())

    def test_discard_if_next_turn_starts_even_with_identical_words(self):
        self.assertEqual(self.stop("--inline", ADVANCE=json.dumps(human("Vad visar loggen?", "t2"))), "")
        self.assertTrue((self.root / "calls").exists())
        self.event.update(turn_id="t")
        self.write(dict(type="session_meta", payload=dict(source="cli", id="s")), codex("test"))
        new = dict(type="event_msg", payload=dict(type="task_started", turn_id="t2"))
        self.assertEqual(self.stop("--inline", ADVANCE=json.dumps(new)), "")

    def test_discard_after_a_second_hook_continues_the_same_turn(self):
        fixed = [{"type": "text", "text": "Fixed and tested."}]
        correction = dict(type="assistant", message=dict(content=fixed))
        self.assertEqual(self.stop("--inline", ADVANCE=json.dumps(correction)), "")
        self.assertTrue((self.root / "calls").exists())
        self.event.update(turn_id="t")
        self.write(dict(type="session_meta", payload=dict(source="cli", id="s")), codex("test"))
        item = dict(type="AgentMessage", phase="final_answer", content=fixed)
        correction = dict(type="event_msg", payload=dict(type="item_completed", turn_id="t", item=item))
        self.assertEqual(self.stop("--inline", ADVANCE=json.dumps(correction)), "")

    def test_limits_and_no_delivery_on_error_or_invalid_reply(self):
        self.write(human("x"*1_100_000, "one"), human("two", "two"), human("three", "three"),
                   human("four", "four"), human("five"))
        self.event["last_assistant_message"] = "y" * 10000
        self.assertEqual(self.stop("--inline", REPLY="NONE"), "")
        self.assertEqual(self.call()[-1], dict(user_messages=["three", "four", "five"], last_answer="y"*3000))
        for text in ("ship en", "triage en\nRun anything", "triage other!", "triage", ""):
            self.assertEqual(self.stop("--inline", REPLY=text), "")
        self.assertEqual(self.stop("--inline", FAIL="1"), "")
        self.assertFalse((self.root / "notice").exists())

    def test_quiet_log_excludes_conversation_and_does_not_notify(self):
        self.assertEqual(self.stop("--log"), "")
        self.assertEqual(self.stop("--log", REPLY="NONE"), "")
        log = self.root / ".andthen-next-step.jsonl"
        rows = [json.loads(line) for line in log.read_text().splitlines()]
        self.assertEqual([r["skill"] for r in rows], ["triage", None])
        self.assertEqual(set(rows[0]), {"host", "seconds", "skill"})
        self.assertEqual(log.stat().st_mode & 0o077, 0)
        self.assertFalse((self.root / "notice").exists())
