"""Unit tests for skills/rozi-orchestration/scripts/orchestrate.py."""

from __future__ import annotations

import json
import os
import stat
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "skills/rozi-orchestration/scripts/orchestrate.py"
HEAVY = SCRIPT.with_name("heavy")


FAKE_ROZI = """#!/usr/bin/env python3
import json
import os
import sys
from pathlib import Path

log_path = Path(os.environ["FAKE_ROZI_LOG"])
with log_path.open("a", encoding="utf-8") as handle:
    handle.write(json.dumps(sys.argv[1:]) + "\\n")

mode = os.environ.get("FAKE_ROZI_MODE", "ready")
args = sys.argv[1:]

if "worktrees" in args:
    idx = args.index("worktrees")
    sub = args[idx + 1]
    if sub == "create":
        branch = args[idx + 2]
        out = {"worktree": {"path": f"/tmp/wt/{branch}", "branch": branch}}
        if mode == "unignored":
            out["unignored"] = ".worktrees"
        print(json.dumps(out))
        raise SystemExit(0)
    if sub == "exclude":
        print(".worktrees/ is excluded in .git/info/exclude")
        raise SystemExit(0)
    if sub == "list":
        lock = None
        if mode == "stale-lock":
            lock = {"reason": "pid 99999", "stale": True}
        elif mode == "live-lock":
            lock = {"reason": "pid 1234", "stale": False}
        print(json.dumps({
            "worktrees": [
                {"path": "/tmp/repo", "branch": "main", "linked": False, "lock": None},
                {"path": "/tmp/wt/feat-a", "branch": "feat-a", "linked": True, "lock": lock},
            ]
        }))
        raise SystemExit(0)
    if sub == "unlock":
        raise SystemExit(0)
    if sub == "remove":
        print("Deleted local branch feat-a")
        raise SystemExit(0)

if "layout" in args:
    idx = args.index("layout")
    sub = args[idx + 1]
    if sub == "get":
        print(json.dumps({
            "ok": True,
            "data": {
                "workspaces": [
                    {
                        "index": 1,
                        "layout": "master" if mode == "already-master" else "dwindle",
                        "panes": [
                            {"id": 1, "order": 0, "floating": False},
                            {"id": 7, "order": 1, "floating": False},
                        ],
                    },
                    {"index": 2, "layout": "dwindle", "panes": []},
                    {
                        "index": 3,
                        "layout": "dwindle",
                        "panes": [{"id": 9, "order": 0, "floating": False}],
                    },
                ]
            },
        }))
        raise SystemExit(0)
    if sub == "set":
        print(json.dumps({"ok": True, "data": {"changed": True}}))
        raise SystemExit(0)

if "pane" in args and "swap" in args:
    print(json.dumps({"ok": True, "data": {"changed": True}}))
    raise SystemExit(0)

if "split" in args:
    print(json.dumps({"ok": True, "data": {"id": 42, "accepted": True, "pty_ready": True}}))
    raise SystemExit(0)

if "pane" in args and "close" in args:
    print(json.dumps({"ok": True, "data": {"closed": True}}))
    raise SystemExit(0)

if "capture-pane" in args:
    print("Do you trust the contents of this directory?\\n> Yes, trust")
    raise SystemExit(0)

if "agents" in args:
    idx = args.index("agents")
    sub = args[idx + 1]
    if sub == "launch":
        if mode == "unavailable":
            print(json.dumps({"ok": False, "error": "launcher unavailable"}))
            raise SystemExit(1)
        print(json.dumps({"ok": True, "data": {"id": 42, "accepted": True, "pty_ready": True}}))
        raise SystemExit(0)
    if sub == "wait":
        if mode == "blocked":
            print(json.dumps({"ok": False, "code": "agent-blocked", "error": "trust prompt"}))
            raise SystemExit(1)
        print(json.dumps({"ok": True, "data": {"state": "idle"}}))
        raise SystemExit(0)
    if sub == "get":
        print(json.dumps({
            "ok": True,
            "data": {
                "agent": "codex",
                "handle": "codex-7",
                "native_session": "sess-xyz",
                "pane": 42,
                "state": "blocked" if mode == "blocked" else "idle",
                "blocker": {"kind": "trust", "reset": None} if mode == "blocked" else None,
                "ref": {"pane": {"pane_id": 42, "generation": 1, "session_instance": "abc"}, "incarnation": 1},
            },
        }))
        raise SystemExit(0)
    if sub == "list":
        print(json.dumps({
            "ok": True,
            "data": [
                {
                    "agent": "codex",
                    "handle": "codex-7",
                    "native_session": "sess-xyz",
                    "pane": 42,
                    "state": "working",
                    "blocker": None,
                    "ref": {"pane": {"pane_id": 42, "generation": 1, "session_instance": "abc"}, "incarnation": 1},
                }
            ],
        }))
        raise SystemExit(0)

print(f"unhandled fake rozi args: {args}", file=sys.stderr)
raise SystemExit(1)
"""


class OrchestrateScriptTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.fake_rozi = self.root / "rozi"
        self.fake_rozi.write_text(FAKE_ROZI, encoding="utf-8")
        self.fake_rozi.chmod(self.fake_rozi.stat().st_mode | stat.S_IEXEC)
        self.log_path = self.root / "calls.jsonl"
        self.roster = self.root / "roster.json"

    def run_cli(
        self, *args: str, mode: str = "ready", rozi_pane: str | None = None
    ) -> subprocess.CompletedProcess[str]:
        env = os.environ.copy()
        env["ROZI_BIN"] = str(self.fake_rozi)
        env["FAKE_ROZI_LOG"] = str(self.log_path)
        env["FAKE_ROZI_MODE"] = mode
        if rozi_pane is None:
            env.pop("ROZI_PANE", None)
        else:
            env["ROZI_PANE"] = rozi_pane
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            capture_output=True,
            text=True,
            env=env,
            check=False,
        )

    def calls(self) -> list[list[str]]:
        if not self.log_path.exists():
            return []
        return [json.loads(line) for line in self.log_path.read_text(encoding="utf-8").splitlines()]

    def test_spawn_creates_worktree_splits_and_records_roster(self):
        proc = self.run_cli(
            "spawn",
            "--workstream",
            "parser",
            "--branch",
            "feat-a",
            "--base",
            "origin/main",
            "--workspace",
            "2",
            "--roster",
            str(self.roster),
            "--",
            "codex",
            "-c",
            "sandbox_workspace_write.network_access=true",
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual(data["handle"], "codex-7")
        self.assertEqual(data["pane"], 42)
        self.assertEqual(data["worktree"], "/tmp/wt/feat-a")
        self.assertEqual(data["status"], "ready")

        roster = json.loads(self.roster.read_text(encoding="utf-8"))
        self.assertEqual(roster["workstreams"]["parser"]["native_session"], "sess-xyz")

        calls = self.calls()
        self.assertIn("--here", calls[1])
        self.assertIn("split", calls[1])
        self.assertIn("--workspace", calls[1])

    def test_spawn_uses_launcher_id_verbatim_and_waits_in_the_same_session(self):
        endpoint = ["--runtime-dir", "/tmp/lab", "--remote", "workbox", "--session", "dev"]
        proc = self.run_cli(
            "spawn", *endpoint, "--workstream", "review", "--worktree", "/tmp/my repo",
            "--workspace", "2", "--launcher", "custom:Deep review", rozi_pane="7",
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(json.loads(proc.stdout)["handle"], "codex-7")
        launch, wait, get = self.calls()
        self.assertEqual(launch, [
            *endpoint, "agents", "launch", "custom:Deep review", "--cwd", "/tmp/my repo",
            "--format", "json", "--title", "review", "--workspace", "2",
        ])
        self.assertEqual(wait[:10], [*endpoint, "agents", "wait", "--target", "42"])
        self.assertEqual(get[:10], [*endpoint, "agents", "get", "--target", "42"])

    def test_spawn_launcher_failure_never_falls_back_to_split(self):
        proc = self.run_cli(
            "spawn", "--workstream", "ui", "--branch", "feat-a", "--launcher", "claude",
            "--direction", "down", "--split-ratio", "0.3", rozi_pane="7", mode="unavailable",
        )
        self.assertEqual(proc.returncode, 1)
        self.assertIn("launcher unavailable", proc.stderr)
        _, launch = self.calls()
        self.assertEqual(launch, [
            "--here", "agents", "launch", "claude", "--cwd", "/tmp/wt/feat-a", "--format", "json",
            "--title", "ui", "--target", "7", "--direction", "down", "--split-ratio", "0.3",
        ])

    def test_spawn_requires_one_launch_method_before_creating_a_worktree(self):
        for flags in ([], ["--launcher", " "], ["--launcher", "codex", "--", "claude"]):
            with self.subTest(flags=flags):
                proc = self.run_cli("spawn", "--workstream", "ui", "--branch", "feat-a", *flags)
                self.assertNotEqual(proc.returncode, 0)
                self.assertIn("--launcher", proc.stderr)
                self.assertEqual(self.calls(), [])

    def test_spawn_blocked_returns_screen_and_exit_2(self):
        proc = self.run_cli(
            "spawn",
            "--workstream",
            "ui",
            "--branch",
            "feat-a",
            "--roster",
            str(self.roster),
            "--",
            "claude",
            mode="blocked",
        )
        self.assertEqual(proc.returncode, 2)
        data = json.loads(proc.stdout)
        self.assertEqual(data["status"], "blocked")
        self.assertEqual(data["error_code"], "agent-blocked")
        self.assertIn("Do you trust", data["screen"])

        roster = json.loads(self.roster.read_text(encoding="utf-8"))
        self.assertEqual(roster["workstreams"]["ui"]["status"], "blocked")
        self.assertNotIn("screen", roster["workstreams"]["ui"])

        # Refreshing once unblocked clears stale error fields and marks status ready.
        ref = self.run_cli("roster", "refresh", str(self.roster), mode="ready")
        self.assertEqual(ref.returncode, 0, ref.stderr)
        after = json.loads(self.roster.read_text(encoding="utf-8"))
        self.assertEqual(after["workstreams"]["ui"]["status"], "ready")
        self.assertNotIn("error", after["workstreams"]["ui"])
        self.assertNotIn("error_code", after["workstreams"]["ui"])

    def test_spawn_excludes_unignored_worktree_when_requested(self):
        proc = self.run_cli(
            "spawn",
            "--workstream",
            "docs",
            "--branch",
            "feat-a",
            "--exclude-unignored",
            "--no-wait",
            "--",
            "claude",
            mode="unignored",
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue(any("exclude" in call for call in self.calls()))

    def test_roster_update_refresh_and_show(self):
        self.run_cli(
            "spawn",
            "--workstream",
            "parser",
            "--branch",
            "feat-a",
            "--roster",
            str(self.roster),
            "--",
            "codex",
        )
        upd = self.run_cli(
            "roster",
            "update",
            str(self.roster),
            "parser",
            "--request-id",
            "rq_123456",
            "--status",
            "dispatched",
        )
        self.assertEqual(upd.returncode, 0, upd.stderr)

        # Add a remote workstream to ensure local refresh does not clobber it.
        roster = json.loads(self.roster.read_text(encoding="utf-8"))
        roster["workstreams"]["remote-ws"] = {
            "handle": "claude-1",
            "session": "backend",
            "remote": "workbox",
            "state": "idle",
        }
        self.roster.write_text(json.dumps(roster), encoding="utf-8")

        ref = self.run_cli("roster", "refresh", str(self.roster))
        self.assertEqual(ref.returncode, 0, ref.stderr)
        self.assertIn("rozi:codex-7", ref.stdout)
        self.assertIn("working", ref.stdout)
        self.assertIn("rq_123456", ref.stdout)

        after = json.loads(self.roster.read_text(encoding="utf-8"))
        self.assertEqual(after["workstreams"]["remote-ws"]["state"], "idle")

    def test_cleanup_auto_unlocks_stale_lock_and_closes_pane(self):
        self.run_cli(
            "spawn",
            "--workstream",
            "parser",
            "--branch",
            "feat-a",
            "--roster",
            str(self.roster),
            "--",
            "codex",
        )
        proc = self.run_cli(
            "cleanup",
            "--roster",
            str(self.roster),
            "--workstream",
            "parser",
            "--close-pane",
            mode="stale-lock",
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertTrue(data["unlocked"])
        self.assertTrue(data["removed"])
        calls = self.calls()
        self.assertTrue(any("unlock" in call for call in calls))
        self.assertTrue(any("pane" in call and "close" in call for call in calls))
        self.assertTrue(any("remove" in call and "--delete-branch" in call for call in calls))

        roster = json.loads(self.roster.read_text(encoding="utf-8"))
        self.assertEqual(roster["workstreams"]["parser"]["status"], "cleaned")
        self.assertEqual(roster["workstreams"]["parser"]["state"], "cleaned")
        shown = self.run_cli("roster", "show", str(self.roster))
        self.assertEqual(shown.returncode, 0, shown.stderr)
        self.assertIn("cleaned", shown.stdout)

    def test_cleanup_refuses_live_lock_without_flag(self):
        proc = self.run_cli("cleanup", "feat-a", mode="live-lock")
        self.assertEqual(proc.returncode, 2)
        self.assertIn("live lock", proc.stderr)
        self.assertFalse(any("unlock" in call for call in self.calls()))

    def test_remote_without_session_is_rejected_for_spawn(self):
        proc = self.run_cli(
            "spawn",
            "--workstream",
            "api",
            "--branch",
            "feat-a",
            "--remote",
            "workbox",
            "--",
            "codex",
        )
        self.assertEqual(proc.returncode, 1)
        self.assertIn("--remote requires --session", proc.stderr)

    def test_spawn_in_same_workspace_sets_master_and_promotes_caller(self):
        proc = self.run_cli(
            "spawn",
            "--workstream",
            "worker-a",
            "--branch",
            "feat-a",
            "--no-wait",
            "--",
            "codex",
            rozi_pane="7",
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        calls = self.calls()
        verbs = [" ".join(c[1:3]) for c in calls]
        self.assertIn("layout set", verbs)
        self.assertIn("pane swap", verbs)
        self.assertLess(verbs.index("layout set"), verbs.index("split --cwd"))
        self.assertLess(verbs.index("pane swap"), verbs.index("split --cwd"))
        swap_call = next(c for c in calls if "swap" in c)
        self.assertIn("--target", swap_call)
        self.assertEqual(swap_call[swap_call.index("--target") + 1], "7")
        self.assertEqual(swap_call[swap_call.index("--with") + 1], "1")
        split_call = next(c for c in calls if "split" in c)
        self.assertEqual(split_call[split_call.index("--target") + 1], "7")
        self.assertNotIn("--workspace", split_call)

    def spawn_layouts(self, *flags: str) -> list[list[str]]:
        self.log_path.unlink(missing_ok=True)
        proc = self.run_cli(
            "spawn", "--workstream", "w", "--branch", "feat-a", *flags, "--no-wait", "--", "codex",
            rozi_pane="7",
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertFalse(any("swap" in c for c in self.calls()))
        return [c for c in self.calls() if "layout" in c and "set" in c]

    def test_spawn_in_empty_workspace_uses_grid(self):
        for workspace in ("2", "4"):  # listed as empty, and not listed at all
            calls = self.spawn_layouts("--workspace", workspace)
            self.assertEqual(len(calls), 1)
            self.assertEqual(calls[0][calls[0].index("--workspace") + 1 :][:2], [workspace, "grid"])

    def test_spawn_leaves_occupied_workspace_and_kept_layout_alone(self):
        self.assertEqual(self.spawn_layouts("--workspace", "3"), [])
        self.assertEqual(self.spawn_layouts("--keep-layout"), [])


class HeavyScriptTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        # Private lock files, so a real benchmark on this machine cannot stall the tests.
        self.script = Path(tmp.name) / "heavy"
        self.script.write_text(HEAVY.read_text(encoding="utf-8").replace("/tmp/", f"{tmp.name}/"))
        self.script.chmod(0o755)
        self.log = Path(tmp.name) / "log"
        self.env = {k: v for k, v in os.environ.items() if k != "HEAVY_MODE"}

    def start(self, mode: str, name: str, seconds: float) -> subprocess.Popen:
        body = f"echo +{name} >> {self.log}; sleep {seconds}; echo -{name} >> {self.log}"
        return subprocess.Popen(
            [str(self.script), mode, "sh", "-c", body], env=self.env, stderr=subprocess.DEVNULL
        )

    def order(self, *jobs: tuple[str, str, float]) -> list[str]:
        procs = []
        for job in jobs:
            procs.append(self.start(*job))
            time.sleep(0.3)
        for proc in procs:
            self.assertEqual(proc.wait(timeout=20), 0)
        return self.log.read_text(encoding="utf-8").split()

    def test_builds_overlap(self):
        self.assertEqual(self.order(("build", "a", 1), ("build", "b", 1)), ["+a", "+b", "-a", "-b"])

    def test_bench_runs_alone_and_ahead_of_later_builds(self):
        jobs = (("build", "a", 1.2), ("bench", "b", 0.5), ("build", "c", 0.1))
        self.assertEqual(self.order(*jobs), ["+a", "-a", "+b", "-b", "+c", "-c"])

    def test_nested_and_exit_status(self):
        def run(*args: str) -> int:
            return subprocess.run(
                [str(self.script), *args], env=self.env, stderr=subprocess.DEVNULL, timeout=10
            ).returncode

        heavy = str(self.script)
        self.assertEqual(run("bench", heavy, "build", "sh", "-c", "exit 7"), 7)
        self.assertEqual(run("build", heavy, "bench", "true"), 64)
        self.assertEqual(run("nonsense", "true"), 64)


if __name__ == "__main__":
    unittest.main()
