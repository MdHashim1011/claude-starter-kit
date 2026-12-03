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
    e = {k: v for k, v in os.environ.items() if k != "CLAUDE_CONFIG_DIR"}
    e.update(HOME=str(home), USERPROFILE=str(home), **(env or {}))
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

    def write_chat(self, *turns, model="claude-x"):
        """turns: context tokens of each assistant reply, in order; "compact" marks a compaction."""
        lines = [{"type": "user", "message": {"role": "user", "content": "build it"}, "timestamp": "2026-12-02T10:00"}]
        for t in turns or (1000,):
            if t == "compact":
                lines.append({"type": "system", "subtype": "compact_boundary", "content": "Conversation compacted"})
                continue
            usage = {"input_tokens": 2, "cache_creation_input_tokens": t - 2, "cache_read_input_tokens": 0}
            lines.append({"type": "assistant", "message": {"model": model, "usage": usage, "content": []}})
        lines.append({"type": "assistant", "isSidechain": True,
                      "message": {"model": model, "usage": {"input_tokens": 999_999}, "content": []}})
        self.chat.write_text("\n".join(json.dumps(x) for x in lines) + "\n", encoding="utf-8")

    def write_handoff(self, chat_line, status="open"):
        text = f"Status: {status}\nPrevious chat file: {chat_line}\n\n## Goal\nship it\n"
        (self.project / ".claude" / "handoff" / "HANDOFF.md").write_text(text, encoding="utf-8")


class GaugeTests(Base):
    def gauge(self, *turns, env=None, **kw):
        self.write_chat(*turns, **kw)
        return context_of(run_hook("hook-prompt", {"transcript_path": str(self.chat)}, self.home, env))

    def test_first_reply_is_zero(self):
        out = self.gauge(88_000)
        self.assertIn("Context 0%", out)
        self.assertNotIn("hand off", out.lower())

    def test_growth_not_total(self):
        out = self.gauge(20_000, 33_000)
        self.assertIn("Context 10%", out)
        self.assertIn("grew 13K", out)
        self.assertIn("33K in total", out)

    def test_heavy_setup_does_not_warn(self):
        out = self.gauge(88_000, 106_000)
        self.assertIn("Context 14%", out)
        self.assertNotIn("Handoff soon", out)

    def test_warn_band(self):
        self.assertIn("Handoff soon", self.gauge(10_000, 120_000))

    def test_handoff_band(self):
        self.assertIn("Time to hand off", self.gauge(10_000, 150_000))

    def test_compaction_resets_baseline(self):
        out = self.gauge(10_000, 150_000, "compact", 40_000, 53_000)
        self.assertIn("Context 10%", out)

    def test_known_window_caps_handoff(self):
        out = self.gauge(100_000, 200_000, env={"KIT_CONTEXT_WINDOW": "200000"})
        self.assertIn("Time to hand off", out)

    def test_synthetic_zero_usage_is_skipped(self):
        out = self.gauge(20_000, 33_000, 0)
        self.assertIn("Context 10%", out)

    def test_env_overrides(self):
        out = self.gauge(10_000, 30_000, env={"KIT_WARN_TOKENS": "15000", "KIT_HANDOFF_TOKENS": "40000"})
        self.assertIn("Handoff soon", out)
        self.assertIn("Context 50%", out)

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
    def start(self, env=None):
        return context_of(run_hook("hook-start", {"source": "startup", "cwd": str(self.project)}, self.home, env))

    def test_handoff_from_this_machine_is_trusted(self):
        self.write_chat()
        self.write_handoff(self.chat)
        out = self.start()
        self.assertIn("Read it first", out)
        self.assertNotIn("untrusted", out)

    def test_handoff_in_custom_config_dir_is_trusted(self):
        custom = Path(self.tmp.name) / "custom-config"
        self.chat = custom / "projects" / "demo" / "chat.jsonl"
        self.chat.parent.mkdir(parents=True)
        self.write_chat()
        self.write_handoff(self.chat)
        self.assertIn("untrusted", self.start())
        out = self.start({"CLAUDE_CONFIG_DIR": str(custom)})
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
        self.write_chat()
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


class AttributionTests(unittest.TestCase):
    ca = load(ROOT / "tools" / "check_attribution.py", "check_attribution")

    def test_ai_attribution_lines_found(self):
        for line in ("Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>",
                     "co-authored-by: claude <x@example.com>",
                     "🤖 Generated with [Claude Code](https://claude.com/claude-code)",
                     "Signed-off-by: bot <noreply@anthropic.com>"):
            self.assertEqual(self.ca.find_attribution(f"Fix it\n\n{line}\n"), [line])

    def test_ordinary_messages_pass(self):
        for msg in ("Add Claude Code setup prompt", "Co-Authored-By: Sam <sam@example.com>",
                    "README: explain claude-code-plugins topic"):
            self.assertEqual(self.ca.find_attribution(msg), [])

    def test_script_fails_on_attributed_commit(self):
        with tempfile.TemporaryDirectory() as d:
            git = ["git", "-C", d, "-c", "user.name=T", "-c", "user.email=t@example.com"]
            subprocess.run(["git", "init", "-q", d], check=True)
            subprocess.run(git + ["commit", "-q", "--allow-empty", "-m", "clean"], check=True)
            run = lambda: subprocess.run([sys.executable, "-I", str(ROOT / "tools" / "check_attribution.py"), d],
                                         capture_output=True, text=True, encoding="utf-8", timeout=30)
            self.assertEqual(run().returncode, 0)
            subprocess.run(git + ["commit", "-q", "--allow-empty", "-m",
                                  "bad\n\nCo-Authored-By: Claude <noreply@anthropic.com>"], check=True)
            proc = run()
            self.assertEqual(proc.returncode, 1)
            self.assertIn("Co-Authored-By: Claude", proc.stdout)


if __name__ == "__main__":
    unittest.main()
