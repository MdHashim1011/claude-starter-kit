"""Unit tests for the kit's scripts. Standard library only, no network.

Run from the repo root:  python -I tests/test_kit.py -v
"""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KIT = ROOT / "plugins" / "starter-kit" / "scripts" / "kit_context.py"
HYGIENE = ROOT / "plugins" / "starter-kit" / "skills" / "kit-writing" / "scripts" / "text_hygiene.py"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run_hook(mode, payload, home, env=None):
    e = dict(os.environ, HOME=str(home), USERPROFILE=str(home), **(env or {}))
    return subprocess.run([sys.executable, "-I", str(KIT), mode], input=json.dumps(payload),
                          capture_output=True, text=True, encoding="utf-8", env=e, timeout=30)


def context_of(proc):
    return json.loads(proc.stdout)["hookSpecificOutput"]["additionalContext"] if proc.stdout.strip() else ""


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name) / "home"
        self.chat = self.home / ".claude" / "projects" / "demo" / "chat.jsonl"
        self.chat.parent.mkdir(parents=True)
        self.project = Path(self.tmp.name) / "project"
        (self.project / ".claude" / "handoff").mkdir(parents=True)

    def tearDown(self):
        self.tmp.cleanup()

    def write_chat(self, tokens):
        usage = {"input_tokens": tokens, "cache_creation_input_tokens": 0, "cache_read_input_tokens": 0}
        lines = [{"type": "user", "message": {"role": "user", "content": "build it"}, "timestamp": "2026-12-02T10:00"},
                 {"type": "assistant", "message": {"model": "claude-x", "usage": usage, "content": []}}]
        self.chat.write_text("\n".join(json.dumps(x) for x in lines) + "\n", encoding="utf-8")

    def write_handoff(self, chat_line, status="open"):
        text = f"Status: {status}\nPrevious chat file: {chat_line}\n\n## Goal\nship it\n"
        (self.project / ".claude" / "handoff" / "HANDOFF.md").write_text(text, encoding="utf-8")


class GaugeTests(Base):
    def gauge(self, tokens):
        self.write_chat(tokens)
        return context_of(run_hook("hook-prompt", {"transcript_path": str(self.chat)}, self.home))

    def test_low_usage_is_short(self):
        out = self.gauge(13_000)
        self.assertIn("Context 10%", out)
        self.assertNotIn("hand off", out.lower())

    def test_warn_band(self):
        self.assertIn("Handoff soon", self.gauge(110_000))

    def test_handoff_band(self):
        self.assertIn("Time to hand off", self.gauge(140_000))

    def test_missing_transcript_is_silent(self):
        proc = run_hook("hook-prompt", {"transcript_path": str(self.chat) + ".none"}, self.home)
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(proc.stdout.strip(), "")

    def test_bad_stdin_never_breaks_session(self):
        e = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home))
        proc = subprocess.run([sys.executable, "-I", str(KIT), "hook-prompt"], input="not json",
                              capture_output=True, text=True, env=e, timeout=30)
        self.assertEqual(proc.returncode, 0)


class HandoffPickupTests(Base):
    def start(self):
        return context_of(run_hook("hook-start", {"source": "startup", "cwd": str(self.project)}, self.home))

    def test_handoff_from_this_machine_is_trusted(self):
        self.write_chat(1000)
        self.write_handoff(self.chat)
        out = self.start()
        self.assertIn("Read it first", out)
        self.assertNotIn("untrusted", out)

    def test_handoff_from_elsewhere_is_untrusted(self):
        self.write_handoff("/home/someone/.claude/projects/x/y.jsonl")
        self.assertIn("untrusted", self.start())

    def test_spoofed_path_to_a_common_file_is_untrusted(self):
        settings = self.home / ".claude" / "settings.json"
        settings.write_text("{}", encoding="utf-8")
        self.write_handoff(settings)
        self.assertIn("untrusted", self.start())

    def test_closed_handoff_is_ignored(self):
        self.write_chat(1000)
        self.write_handoff(self.chat, status="closed")
        self.assertEqual(self.start(), "")


class PreCompactTests(Base):
    def test_strict_mode_blocks_auto_only(self):
        auto = run_hook("hook-precompact", {"trigger": "auto"}, self.home, {"KIT_BLOCK_AUTOCOMPACT": "1"})
        manual = run_hook("hook-precompact", {"trigger": "manual"}, self.home, {"KIT_BLOCK_AUTOCOMPACT": "1"})
        self.assertEqual(auto.returncode, 2)
        self.assertEqual(manual.returncode, 0)

    def test_default_adds_summary_instructions(self):
        proc = run_hook("hook-precompact", {"trigger": "auto"}, self.home)
        self.assertEqual(proc.returncode, 0)
        self.assertIn("When summarizing", proc.stdout)


class ChatToolTests(Base):
    def test_user_messages_skip_system_noise(self):
        lines = [{"type": "user", "message": {"role": "user", "content": "<system-reminder>x</system-reminder>keep free tools"}},
                 {"type": "user", "isMeta": True, "message": {"role": "user", "content": "meta"}},
                 {"type": "user", "message": {"role": "user", "content": "<system-reminder>only noise</system-reminder>"}}]
        self.chat.write_text("\n".join(json.dumps(x) for x in lines), encoding="utf-8")
        proc = subprocess.run([sys.executable, "-I", str(KIT), "user-messages", str(self.chat)],
                              capture_output=True, text=True, encoding="utf-8", timeout=30)
        self.assertIn("keep free tools", proc.stdout)
        self.assertIn("=== 1 user messages", proc.stdout)


class HygieneTests(unittest.TestCase):
    th = load(HYGIENE, "text_hygiene")

    def test_hidden_characters_removed(self):
        self.assertEqual(self.th.clean_text("pay​pal‮", False), "paypal")
        self.assertEqual(len(self.th.scan_text("a⁠b")), 1)

    def test_emoji_kept(self):
        for s in ("❤️", "\U0001F468‍\U0001F469‍\U0001F467", "\U0001F44D\U0001F3FD"):
            self.assertEqual(self.th.clean_text(s, False), s)
            self.assertEqual(self.th.scan_text(s), [])

    def test_selector_after_letter_is_flagged(self):
        self.assertEqual(self.th.clean_text("ok️", False), "ok")

    def test_typography_only_with_flag(self):
        self.assertEqual(self.th.clean_text("a—b", False), "a—b")
        self.assertEqual(self.th.clean_text("a—b", True), "a - b")


if __name__ == "__main__":
    unittest.main()
