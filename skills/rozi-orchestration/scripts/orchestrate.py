#!/usr/bin/env python3
"""Helper CLI for rozi-orchestration: spawn workers, track a roster, and clean up worktrees."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def rozi_bin() -> str:
    return os.environ.get("ROZI_BIN") or "rozi"


def endpoint_prefix(args: argparse.Namespace) -> list[str]:
    prefix: list[str] = []
    if getattr(args, "runtime_dir", None):
        prefix.extend(["--runtime-dir", args.runtime_dir])
    if getattr(args, "remote", None):
        if not getattr(args, "session", None):
            raise ValueError("--remote requires --session for pane/agent commands")
        prefix.extend(["--remote", args.remote])
    if getattr(args, "session", None):
        prefix.extend(["--session", args.session])
    else:
        prefix.append("--here")
    return prefix


def worktree_prefix(args: argparse.Namespace) -> list[str]:
    prefix: list[str] = []
    if getattr(args, "runtime_dir", None):
        prefix.extend(["--runtime-dir", args.runtime_dir])
    if getattr(args, "remote", None):
        prefix.extend(["--remote", args.remote])
    return prefix


def run_rozi(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run([rozi_bin(), *cmd], capture_output=True, text=True, check=False)


def parse_json_output(proc: subprocess.CompletedProcess[str]) -> dict[str, Any] | None:
    text = proc.stdout.strip()
    if not text:
        return None
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return None
    return data if isinstance(data, dict) else None


def fail(message: str, payload: dict[str, Any] | None = None, code: int = 1) -> int:
    if payload is not None:
        print(json.dumps(payload, indent=2))
    print(f"error: {message}", file=sys.stderr)
    return code


def load_roster(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {"version": 1, "workstreams": {}}
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("workstreams"), dict):
        raise ValueError(f"invalid roster format in {path}")
    return data


def save_roster(path: Path, roster: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=".roster-", suffix=".json", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(roster, handle, indent=2, sort_keys=True)
            handle.write("\n")
        os.replace(tmp_name, path)
    except Exception:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise


def upsert_roster_entry(roster_path: Path | None, name: str, fields: dict[str, Any]) -> None:
    if roster_path is None:
        return
    roster = load_roster(roster_path)
    entry = dict(roster["workstreams"].get(name, {}))
    entry.update({k: v for k, v in fields.items() if v is not None})
    entry["updated_at"] = utc_now()
    roster["workstreams"][name] = entry
    save_roster(roster_path, roster)


def resolve_worktree(args: argparse.Namespace) -> tuple[str, str | None, str | None]:
    if args.worktree:
        return args.worktree, args.branch, None
    if not args.branch:
        raise ValueError("spawn requires --branch or --worktree")
    cmd = [*worktree_prefix(args), "worktrees", "create", args.branch, "--format", "json"]
    if args.base:
        cmd.extend(["--base", args.base])
    if args.cwd:
        cmd.extend(["--cwd", args.cwd])
    if args.path:
        cmd.extend(["--path", args.path])
    proc = run_rozi(cmd)
    payload = parse_json_output(proc)
    if proc.returncode != 0 or not payload or "worktree" not in payload:
        detail = proc.stderr.strip() or proc.stdout.strip() or "worktrees create failed"
        raise RuntimeError(detail)
    wt = payload["worktree"]
    unignored = payload.get("unignored")
    if unignored and args.exclude_unignored:
        excl = [*worktree_prefix(args), "worktrees", "exclude", unignored]
        if args.cwd:
            excl.extend(["--cwd", args.cwd])
        run_rozi(excl)
        unignored = None
    return wt["path"], wt.get("branch") or args.branch, unignored


def split_worker_pane(args: argparse.Namespace, worktree: str, argv: list[str]) -> int:
    action = ["agents", "launch", args.launcher] if args.launcher else ["split"]
    cmd = [*endpoint_prefix(args), *action, "--cwd", worktree, "--format", "json"]
    title = args.title or args.workstream
    if title:
        cmd.extend(["--title", title])
    caller_pane = None if args.session or args.remote else parse_caller_pane_id()
    if args.workspace is not None:
        cmd.extend(["--workspace", str(args.workspace)])
    elif caller_pane is not None:
        # Without a target, rozi may use the workspace on screen instead of the caller's.
        cmd.extend(["--target", str(caller_pane)])
    if args.direction:
        cmd.extend(["--direction", args.direction])
    if args.split_ratio is not None:
        cmd.extend(["--split-ratio", str(args.split_ratio)])
    if argv:
        cmd.extend(["--argv", *argv])
    proc = run_rozi(cmd)
    payload = parse_json_output(proc)
    if proc.returncode != 0 or not payload or not payload.get("ok"):
        detail = (payload or {}).get("error") or proc.stderr.strip() or proc.stdout.strip()
        raise RuntimeError(f"{' '.join(action)} failed: {detail}")
    return int(payload["data"]["id"])


def fetch_agent_record(args: argparse.Namespace, pane_id: int) -> dict[str, Any] | None:
    cmd = [*endpoint_prefix(args), "agents", "get", "--target", str(pane_id), "--format", "json"]
    proc = run_rozi(cmd)
    payload = parse_json_output(proc)
    if proc.returncode == 0 and payload and payload.get("ok") and isinstance(payload.get("data"), dict):
        return payload["data"]
    return None


def capture_pane_text(args: argparse.Namespace, pane_id: int) -> str | None:
    cmd = [*endpoint_prefix(args), "capture-pane", "--target", str(pane_id), "--format", "text"]
    proc = run_rozi(cmd)
    return proc.stdout if proc.returncode == 0 else None


def parse_caller_pane_id() -> int | None:
    raw = os.environ.get("ROZI_PANE", "").strip()
    if not raw:
        return None
    try:
        return int(raw)
    except ValueError:
        return None


def find_caller_workspace(
    layout_data: dict[str, Any], caller_pane: int
) -> tuple[dict[str, Any], dict[str, Any]] | None:
    for ws in layout_data.get("workspaces", []):
        for pane in ws.get("panes", []):
            if pane.get("id") == caller_pane:
                return ws, pane
    return None


def set_layout(prefix: list[str], workspace: int, layout: str) -> bool:
    proc = run_rozi([*prefix, "layout", "set", "--workspace", str(workspace), layout, "--format", "json"])
    if proc.returncode != 0:
        detail = proc.stderr.strip() or proc.stdout.strip()
        print(f"warning: could not set workspace {workspace} to {layout}: {detail}", file=sys.stderr)
    return proc.returncode == 0


def ensure_layout(args: argparse.Namespace) -> None:
    """Use master with self promoted in the caller's workspace, grid in an empty other one."""
    if args.keep_layout or args.session or args.remote:
        return
    if args.direction or args.split_ratio is not None:
        return
    caller_pane = parse_caller_pane_id()
    if caller_pane is None:
        return

    prefix = endpoint_prefix(args)
    proc = run_rozi([*prefix, "layout", "get", "--format", "json"])
    payload = parse_json_output(proc)
    if proc.returncode != 0 or not payload or not payload.get("ok"):
        return

    data = payload.get("data", {})
    found = find_caller_workspace(data, caller_pane)
    if found is None:
        return
    ws, self_pane = found
    ws_index = ws.get("index")
    if args.workspace is not None and args.workspace != ws_index:
        # Panes already there are the user's or earlier workers: leave their layout alone.
        # A session with no UI attached leaves empty workspaces out of the list.
        other = next((w for w in data.get("workspaces", []) if w.get("index") == args.workspace), {})
        if not other.get("panes") and other.get("layout") != "grid":
            set_layout(prefix, args.workspace, "grid")
        return
    if ws_index is None or self_pane.get("floating"):
        return
    if ws.get("layout") != "master" and not set_layout(prefix, ws_index, "master"):
        return

    tiled = [p for p in ws.get("panes", []) if not p.get("floating") and p.get("order") is not None]
    first = min(tiled, key=lambda p: p["order"], default=None)
    if first is not None and first.get("id") != caller_pane:
        sproc = run_rozi(
            [*prefix, "pane", "swap", "--target", str(caller_pane), "--with", str(first["id"]), "--format", "json"]
        )
        if sproc.returncode != 0:
            detail = sproc.stderr.strip() or sproc.stdout.strip()
            print(f"warning: could not promote pane {caller_pane} to master: {detail}", file=sys.stderr)


def cmd_spawn(args: argparse.Namespace) -> int:
    argv = list(args.argv)
    if argv and argv[0] == "--":
        argv = argv[1:]
    if args.launcher is not None and not args.launcher.strip():
        return fail("--launcher requires a nonempty ID")
    if bool(args.launcher) == bool(argv):
        return fail("spawn requires either --launcher ID or a worker command after `--`, never both")

    try:
        worktree, branch, unignored = resolve_worktree(args)
        ensure_layout(args)
        pane_id = split_worker_pane(args, worktree, argv)
    except (ValueError, RuntimeError) as exc:
        return fail(str(exc))

    result: dict[str, Any] = {
        "workstream": args.workstream,
        "branch": branch,
        "worktree": worktree,
        "pane": pane_id,
        "session": args.session,
        "remote": args.remote,
        "handoff": args.handoff,
        "status": "starting",
    }
    if unignored:
        result["unignored"] = unignored

    if args.no_wait:
        upsert_roster_entry(args.roster, args.workstream, result)
        print(json.dumps(result, indent=2))
        return 0

    wait_cmd = [
        *endpoint_prefix(args),
        "agents",
        "wait",
        "--target",
        str(pane_id),
        "--until",
        "quiescent",
        "--timeout",
        args.timeout,
        "--format",
        "json",
    ]
    wait_proc = run_rozi(wait_cmd)
    wait_payload = parse_json_output(wait_proc)
    agent = fetch_agent_record(args, pane_id)
    if agent:
        result.update(
            {
                "agent": agent.get("agent"),
                "handle": agent.get("handle"),
                "ref": agent.get("ref"),
                "native_session": agent.get("native_session"),
                "state": agent.get("state"),
                "blocker": agent.get("blocker"),
            }
        )

    if wait_proc.returncode != 0:
        err_code = (wait_payload or {}).get("code")
        err_msg = (wait_payload or {}).get("error") or wait_proc.stderr.strip() or "agent wait failed"
        result["status"] = "blocked" if err_code == "agent-blocked" else "wait-failed"
        result["error_code"] = err_code
        result["error"] = err_msg
        screen = capture_pane_text(args, pane_id)
        if screen is not None:
            result["screen"] = screen
        upsert_roster_entry(args.roster, args.workstream, {k: v for k, v in result.items() if k != "screen"})
        return fail(err_msg, payload=result, code=2 if err_code == "agent-blocked" else 1)

    result["status"] = "ready"
    upsert_roster_entry(args.roster, args.workstream, result)
    print(json.dumps(result, indent=2))
    return 0


def find_worktree_entry(
    args: argparse.Namespace, checkout: str, by_branch: bool
) -> dict[str, Any] | None:
    cmd = [*worktree_prefix(args), "worktrees", "list", "--format", "json"]
    if args.cwd:
        cmd.extend(["--cwd", args.cwd])
    proc = run_rozi(cmd)
    payload = parse_json_output(proc)
    if proc.returncode != 0 or not payload:
        detail = proc.stderr.strip() or proc.stdout.strip() or "worktrees list failed"
        raise RuntimeError(detail)
    target_path = None if (by_branch or args.remote) else os.path.abspath(os.path.expanduser(checkout))
    for item in payload.get("worktrees", []):
        if item.get("branch") == checkout:
            return item
        if not by_branch and item.get("path") == checkout:
            return item
        if target_path and os.path.abspath(item.get("path", "")) == target_path:
            return item
    return None


def cmd_cleanup(args: argparse.Namespace) -> int:
    checkout = args.checkout
    entry: dict[str, Any] = {}
    if args.roster and args.workstream:
        roster = load_roster(args.roster)
        entry = roster["workstreams"].get(args.workstream, {})
        if not checkout:
            checkout = entry.get("branch") or entry.get("worktree")
    if not checkout:
        return fail("cleanup requires a checkout argument or --roster + --workstream")

    try:
        wt = find_worktree_entry(args, checkout, by_branch=args.branch_only)
    except RuntimeError as exc:
        return fail(str(exc))
    if wt is None:
        return fail(f"worktree not found: {checkout}")
    if not wt.get("linked", True):
        return fail(f"refusing to remove primary checkout: {wt.get('path')}")

    unlocked = False
    lock = wt.get("lock")
    if lock is not None:
        if not lock.get("stale") and not args.unlock_live:
            return fail(
                f"worktree has a live lock ({lock.get('reason', 'unknown')}); pass --unlock-live to override",
                payload={"worktree": wt, "unlocked": False, "removed": False},
                code=2,
            )
        unlock_cmd = [*worktree_prefix(args), "worktrees", "unlock"]
        if args.branch_only:
            unlock_cmd.extend(["--branch", checkout])
        else:
            unlock_cmd.append(checkout)
        if args.cwd:
            unlock_cmd.extend(["--cwd", args.cwd])
        uproc = run_rozi(unlock_cmd)
        if uproc.returncode != 0:
            return fail(uproc.stderr.strip() or uproc.stdout.strip() or "worktrees unlock failed")
        unlocked = True

    if args.close_pane:
        pane_id = args.pane or entry.get("pane")
        if pane_id is not None:
            try:
                prefix = endpoint_prefix(args)
            except ValueError as exc:
                return fail(str(exc))
            close_cmd = [*prefix, "pane", "close", "--target", str(pane_id)]
            cproc = run_rozi(close_cmd)
            if cproc.returncode != 0:
                print(
                    f"warning: pane close failed for {pane_id}: {cproc.stderr.strip() or cproc.stdout.strip()}",
                    file=sys.stderr,
                )

    remove_cmd = [*worktree_prefix(args), "worktrees", "remove"]
    if args.branch_only:
        remove_cmd.extend(["--branch", checkout])
    else:
        remove_cmd.append(checkout)
    if args.cwd:
        remove_cmd.extend(["--cwd", args.cwd])
    if args.force:
        remove_cmd.append("--force")
    if args.keep_branch:
        remove_cmd.append("--keep-branch")
    elif args.delete_branch:
        remove_cmd.extend(["--delete-branch", args.delete_branch])

    rproc = run_rozi(remove_cmd)
    if rproc.returncode != 0:
        return fail(rproc.stderr.strip() or rproc.stdout.strip() or "worktrees remove failed")

    if args.roster and args.workstream:
        upsert_roster_entry(args.roster, args.workstream, {"status": "cleaned", "state": "cleaned"})

    out = {
        "checkout": checkout,
        "path": wt.get("path"),
        "branch": wt.get("branch"),
        "unlocked": unlocked,
        "removed": True,
        "stdout": rproc.stdout.strip(),
        "warnings": rproc.stderr.strip(),
    }
    print(json.dumps(out, indent=2))
    return 0


def cmd_roster_show(args: argparse.Namespace) -> int:
    roster = load_roster(args.file)
    if args.format == "json":
        print(json.dumps(roster, indent=2))
        return 0
    rows = roster["workstreams"]
    if not rows:
        print("(no workstreams)")
        return 0
    table: list[tuple[str, str, str, str, str]] = [
        ("WORKSTREAM", "HANDLE", "STATE", "REQUEST", "BRANCH")
    ]
    for name, info in sorted(rows.items()):
        handle = f"rozi:{info['handle']}" if info.get("handle") else f"pane:{info.get('pane', '-')}"
        state = "cleaned" if info.get("status") == "cleaned" else (info.get("state") or info.get("status") or "-")
        req = info.get("request_id") or "-"
        branch = info.get("branch") or "-"
        table.append((name, handle, state, req, branch))
    widths = [max(len(row[i]) for row in table) for i in range(4)]
    for row in table:
        print(
            f"{row[0]:<{widths[0]}}  {row[1]:<{widths[1]}}  "
            f"{row[2]:<{widths[2]}}  {row[3]:<{widths[3]}}  {row[4]}"
        )
    return 0


def cmd_roster_update(args: argparse.Namespace) -> int:
    fields: dict[str, Any] = {}
    if args.request_id is not None:
        fields["request_id"] = args.request_id
    if args.status is not None:
        fields["status"] = args.status
    if args.handoff is not None:
        fields["handoff"] = args.handoff
    if args.note is not None:
        fields["note"] = args.note
    if args.handle is not None:
        fields["handle"] = args.handle
    if args.native_session is not None:
        fields["native_session"] = args.native_session
    upsert_roster_entry(args.file, args.workstream, fields)
    roster = load_roster(args.file)
    print(json.dumps(roster["workstreams"][args.workstream], indent=2))
    return 0


def cmd_roster_refresh(args: argparse.Namespace) -> int:
    roster = load_roster(args.file)
    try:
        prefix = endpoint_prefix(args)
    except ValueError as exc:
        return fail(str(exc))
    cmd = [*prefix, "agents", "list", "--format", "json"]
    proc = run_rozi(cmd)
    payload = parse_json_output(proc)
    if proc.returncode != 0 or not payload or not payload.get("ok"):
        detail = (payload or {}).get("error") or proc.stderr.strip() or proc.stdout.strip()
        return fail(f"agents list failed: {detail}")

    agents = payload.get("data", [])
    by_handle = {a["handle"]: a for a in agents if a.get("handle")}
    by_pane = {a["pane"]: a for a in agents if a.get("pane") is not None}

    for info in roster["workstreams"].values():
        if info.get("status") == "cleaned":
            continue
        if info.get("session") != args.session or info.get("remote") != args.remote:
            continue
        live = by_handle.get(info.get("handle")) or by_pane.get(info.get("pane"))
        if live is None:
            info["state"] = "gone"
        else:
            info["handle"] = live.get("handle", info.get("handle"))
            info["ref"] = live.get("ref", info.get("ref"))
            info["native_session"] = live.get("native_session", info.get("native_session"))
            info["state"] = live.get("state")
            info["blocker"] = live.get("blocker")
            if live.get("blocker") is None:
                info.pop("error", None)
                info.pop("error_code", None)
                if info.get("status") in {"blocked", "wait-failed", "starting"}:
                    info["status"] = "ready"
        info["updated_at"] = utc_now()

    save_roster(args.file, roster)
    if args.format == "json":
        print(json.dumps(roster, indent=2))
        return 0
    return cmd_roster_show(args)


def add_endpoint_flags(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--session", help="Target a named session instead of --here")
    parser.add_argument("--remote", help="SSH host for remote session/worktree commands")
    parser.add_argument("--runtime-dir", help="Isolate rozi runtime directory")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="orchestrate.py",
        description="Spawn rozi agent workers, maintain a roster, and clean up merged worktrees.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sp = sub.add_parser("spawn", help="Create a worktree, split an agent pane, wait, and record handle/ref")
    add_endpoint_flags(sp)
    sp.add_argument("--workstream", required=True, help="Short workstream identifier")
    sp.add_argument("--branch", help="Git branch to create/checkout in a new worktree")
    sp.add_argument("--base", help="Base revision for a new branch (e.g. origin/main)")
    sp.add_argument("--cwd", help="Repository directory for worktrees create")
    sp.add_argument("--path", help="Explicit worktree checkout path")
    sp.add_argument("--worktree", help="Use an existing worktree path instead of creating one")
    sp.add_argument("--exclude-unignored", action="store_true", help="Run `rozi worktrees exclude` if unignored")
    sp.add_argument("--title", help="Pane title (defaults to --workstream)")
    sp.add_argument("--workspace", type=int, help="Workspace number (1-9); defaults to the caller's own")
    sp.add_argument("--direction", choices=["right", "down"], help="Split direction (Dwindle)")
    sp.add_argument("--split-ratio", type=float, help="Split ratio 0.2..0.8 (Dwindle)")
    sp.add_argument("--keep-layout", action="store_true", help="Do not switch the workspace to master or grid")
    sp.add_argument("--timeout", default="30s", help="Startup wait timeout (default: 30s)")
    sp.add_argument("--no-wait", action="store_true", help="Skip waiting for quiescent startup")
    sp.add_argument("--handoff", help="Expected hand-off file path to record in the roster")
    sp.add_argument("--roster", type=Path, help="Path to roster.json to update")
    sp.add_argument("--launcher", metavar="ID", help="Launch an ID from rozi agents available")
    sp.add_argument("argv", nargs=argparse.REMAINDER, help="Worker CLI command after `--` instead of --launcher")
    sp.set_defaults(func=cmd_spawn)

    cl = sub.add_parser("cleanup", help="Unlock stale locks and remove a merged worktree")
    add_endpoint_flags(cl)
    cl.add_argument("checkout", nargs="?", help="Branch name or worktree path")
    cl.add_argument("--branch-only", action="store_true", help="Match checkout strictly by branch name")
    cl.add_argument("--cwd", help="Repository directory for worktrees commands")
    cl.add_argument("--delete-branch", default="local", help="Branch deletion policy (default: local)")
    cl.add_argument("--keep-branch", action="store_true", help="Keep the branch when removing")
    cl.add_argument("--force", action="store_true", help="Force removal of dirty/untracked files")
    cl.add_argument("--unlock-live", action="store_true", help="Unlock even a non-stale lock")
    cl.add_argument("--close-pane", action="store_true", help="Close the recorded worker pane first")
    cl.add_argument("--pane", type=int, help="Explicit pane ID to close with --close-pane")
    cl.add_argument("--roster", type=Path, help="Path to roster.json")
    cl.add_argument("--workstream", help="Workstream entry in roster.json")
    cl.set_defaults(func=cmd_cleanup)

    ro = sub.add_parser("roster", help="Inspect, update, or refresh roster.json")
    rsub = ro.add_subparsers(dest="roster_cmd", required=True)

    rs = rsub.add_parser("show", help="Display the roster")
    rs.add_argument("file", type=Path)
    rs.add_argument("--format", choices=["text", "json"], default="text")
    rs.set_defaults(func=cmd_roster_show)

    ru = rsub.add_parser("update", help="Update metadata on one workstream entry")
    ru.add_argument("file", type=Path)
    ru.add_argument("workstream")
    ru.add_argument("--request-id", dest="request_id")
    ru.add_argument("--status")
    ru.add_argument("--handoff")
    ru.add_argument("--note")
    ru.add_argument("--handle")
    ru.add_argument("--native-session", dest="native_session")
    ru.set_defaults(func=cmd_roster_update)

    rr = rsub.add_parser("refresh", help="Refresh live states/handles/refs from `rozi agents list`")
    add_endpoint_flags(rr)
    rr.add_argument("file", type=Path)
    rr.add_argument("--format", choices=["text", "json"], default="text")
    rr.set_defaults(func=cmd_roster_refresh)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
