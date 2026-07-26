"""Doc-pins for the 2026-07-25 owner-directed dispatch-supervision widening.

The 2026-07-24 rule said "worker", which in Forge's vocabulary is a
BUILDER -- so a sequentially-dispatched VERIFIER was never covered, and one
ran ~1.5h against a live dev server with a 0-byte result and no flag. These
pins guard the three fixes: role-agnostic supervision, an absolute
wall-clock OVERTIME ceiling (every other watchdog check is relative), and
reaping the dev-server PIDs a killed dispatch started.
"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _common import (  # noqa: E402
    REPO_ROOT,
    _cached_read_text,
    conventions_corpus,
)

KERNEL = REPO_ROOT / "skills" / "kernel" / "SKILL.md"


def _norm(text):
    return " ".join(text.split())


class TestWideningConventions(unittest.TestCase):
    def test_section_exists_and_is_dated(self):
        self.assertIn(
            "## Dispatch supervision widening — 2026-07-25 (owner-directed)",
            conventions_corpus.corpus_text(),
        )

    def test_supervision_is_role_agnostic(self):
        # The whole defect: "worker" read as builder-only.
        c = _norm(conventions_corpus.corpus_text())
        self.assertIn("EVERY sequentially-dispatched agent regardless of "
                      "role", c)
        self.assertIn('wherever it says "worker," read "dispatched agent."', c)

    def test_no_role_is_exempt_for_needing_its_result(self):
        # The exact rationalization that caused both runaways.
        c = _norm(conventions_corpus.corpus_text())
        self.assertIn("No role is exempt on the grounds that the kernel needs "
                      "its result", c)

    def test_overtime_threshold_is_defined_and_absolute(self):
        c = _norm(conventions_corpus.corpus_text())
        self.assertIn("`dispatch-minutes` (default 25), flag OVERTIME", c)
        self.assertIn("INDEPENDENT of transcript shape", c)
        self.assertIn("watchdog-dispatch-minutes", c)

    def test_overtime_is_surfaced_not_auto_killed(self):
        # A long-but-legitimate dispatch must not be silently executed.
        c = _norm(conventions_corpus.corpus_text())
        self.assertIn("surfaced for a human/kernel decision, not auto-killed",
                      c)

    def test_empty_result_is_a_corroborating_signal(self):
        c = _norm(conventions_corpus.corpus_text())
        self.assertIn("`<task-id>.result`", c)
        self.assertIn("0 bytes at the moment OVERTIME fires", c)

    def test_kill_reaps_recorded_server_pids(self):
        c = _norm(conventions_corpus.corpus_text())
        self.assertIn("SHALL reap the PIDs recorded for that dispatch", c)
        self.assertIn("never by image name", c)


class TestWideningKernelWiring(unittest.TestCase):
    def test_kernel_states_every_agent_and_the_ceiling(self):
        k = _norm(_cached_read_text(KERNEL))
        self.assertIn("Covers EVERY agent incl. verifiers", k)
        self.assertIn("25m OVERTIME ceiling", k)
        self.assertIn("reaps that dispatch's server PIDs", k)

    def test_kernel_keeps_the_2026_07_24_background_rule(self):
        # The widening amends the prior rule; it must not displace it.
        k = _norm(_cached_read_text(KERNEL))
        self.assertIn("A sequential worker runs in the BACKGROUND, awaited "
                      "(never foreground-blocked)", k)


class TestOvertimeWatchdog(unittest.TestCase):
    def _watchdog(self):
        sys.path.insert(0, str(REPO_ROOT / "tools"))
        import watchdog  # noqa: E402
        return watchdog

    def test_default_is_twenty_five_minutes(self):
        self.assertEqual(self._watchdog().DEFAULTS["dispatch-minutes"], 25.0)

    def test_check_overtime_exists_with_optional_task_dir(self):
        import inspect
        params = inspect.signature(self._watchdog().check_overtime).parameters
        self.assertIn("task_dir", params)
        self.assertIsNone(params["task_dir"].default)


if __name__ == "__main__":
    unittest.main()
