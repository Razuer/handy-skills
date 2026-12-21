#!/usr/bin/env python3
"""Read session metadata. Optionally check only the commands needed for a task."""

import argparse
import json
import os
import shutil
import subprocess
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--need", nargs="+", metavar="COMMAND", help="Check these commands on PATH")
args = parser.parse_args()
env = os.environ
tools = (
    "hypruse",
    "hyprctl",
    "grim",
    "wtype",
    "busctl",
    "rozi",
    "xprop",
    "loginctl",
    "systemd-run",
    "computer-use-linux",
)
found = {name: shutil.which(name) for name in dict.fromkeys((*tools, *(args.need or ())))}
runtime = Path(env.get("XDG_RUNTIME_DIR", f"/run/user/{os.getuid()}"))
signature = env.get("HYPRLAND_INSTANCE_SIGNATURE")
wayland = env.get("WAYLAND_DISPLAY")
sockets = [p for p in (runtime / "hypr").glob("*/.socket.sock") if p.is_socket()]
report = {
    "node": os.uname().nodename,
    "desktop": env.get("XDG_CURRENT_DESKTOP"),
    "type": env.get("XDG_SESSION_TYPE"),
    "wayland_display": wayland,
    "x_display": env.get("DISPLAY"),
    "hyprland_sockets": len(sockets),
    "selected_hyprland": any(p.parent.name == signature for p in sockets),
    "tools": {name: found[name] for name in (args.need or tools) if found[name]},
}
if args.need:
    report["not_on_path"] = [name for name in args.need if not found[name]]
    report["user_local"] = {}
    for name in report["not_on_path"]:
        path = Path.home() / ".local" / "bin" / name
        if Path(name).name == name and path.is_file() and os.access(path, os.X_OK):
            report["user_local"][name] = str(path)
if report["selected_hyprland"] and found["hyprctl"]:

    def query(what):
        data = subprocess.check_output(
            ["hyprctl", "-j", what], timeout=4, stderr=subprocess.DEVNULL
        )
        return json.loads(data)

    try:
        instance = next(i for i in query("instances") if i["instance"] == signature)
        report["matching_wayland"] = bool(wayland and instance["wl_socket"] == Path(wayland).name)
        report["locked"] = query("locked")["locked"]
    except (OSError, ValueError, StopIteration, KeyError, subprocess.SubprocessError):
        report["locked"] = None
print(json.dumps(report, indent=2))
