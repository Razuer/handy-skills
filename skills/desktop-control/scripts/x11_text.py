#!/usr/bin/env python3
"""Last resort for literal single-line ASCII in a focused, verified X window."""

import argparse
import ctypes as C
import json
import os
import re
import subprocess
import sys
import time
from ctypes.util import find_library


def require(condition, reason):
    if not condition:
        raise SystemExit(reason)


def output(*args):
    return subprocess.check_output(args, timeout=3, text=True, stderr=subprocess.DEVNULL).strip()


def load(name):
    lib = find_library(name)
    require(lib, f"Missing library {name}")
    return C.CDLL(lib)


class State(C.Structure):
    _fields_ = [(name, C.c_ubyte) for name in ("group", "locked_group")] + [
        ("base_group", C.c_ushort),
        ("latched_group", C.c_ushort),
        ("mods", C.c_ubyte),
        ("base_mods", C.c_ubyte),
        ("latched_mods", C.c_ubyte),
        ("locked_mods", C.c_ubyte),
        ("compat", C.c_ubyte),
        ("grab", C.c_ubyte),
        ("compat_grab", C.c_ubyte),
        ("lookup", C.c_ubyte),
        ("compat_lookup", C.c_ubyte),
        ("ptr_buttons", C.c_ushort),
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pid", type=int, required=True)
    parser.add_argument("--window", type=lambda s: int(s, 0), help="XID from inspection")
    parser.add_argument("--address", help="Hyprland address, required under XWayland")
    parser.add_argument("--type", action="store_true", help="Read literal text from stdin")
    opt = parser.parse_args()
    require(not opt.type or opt.window, "Specify the inspected XID before typing")
    require(
        opt.pid > 0 and os.stat(f"/proc/{opt.pid}").st_uid == os.getuid(), "Wrong process owner"
    )
    env = os.environ
    require(
        re.fullmatch(r":\d+(?:\.\d+)?", env.get("DISPLAY", "")),
        "Use a local X display on the target",
    )
    require(
        not any(
            env.get(k)
            for k in ("HYPRUSE_READONLY", "HYPRUSE_BACKGROUND", "HYPRUSE_CONFINE", "HYPRUSE_DRYRUN")
        ),
        "Respect the current control restrictions",
    )
    hypr = bool(env.get("HYPRLAND_INSTANCE_SIGNATURE"))

    def session():
        if hypr:
            require(
                json.loads(output("hyprctl", "-j", "locked")).get("locked") is False,
                "Session locked or unknown",
            )
            a = json.loads(output("hyprctl", "-j", "activewindow"))
            require(
                opt.address
                and a.get("address") == opt.address
                and a.get("xwayland")
                and a.get("pid") == opt.pid
                and not a.get("hidden"),
                "Wrong Hyprland target",
            )
        else:
            require(
                env.get("XDG_SESSION_TYPE") == "x11" and not env.get("WAYLAND_DISPLAY"),
                "Unsupported compositor for this fallback",
            )
            sid = env.get("XDG_SESSION_ID")
            require(sid, "Unknown X11 session")
            props = output(
                "loginctl",
                "show-session",
                sid,
                "-p",
                "LockedHint",
                "-p",
                "Active",
                "-p",
                "Type",
                "-p",
                "Display",
            ).splitlines()
            require(
                {"LockedHint=no", "Active=yes", "Type=x11", "Display=" + env["DISPLAY"]}.issubset(
                    props
                ),
                "Cannot confirm an active unlocked X11 session on this display",
            )

    session()
    x = load("X11")
    x.XOpenDisplay.restype = C.c_void_p
    d = C.c_void_p(x.XOpenDisplay(None))
    require(d.value, "Cannot open display")

    def focus():
        win = C.c_ulong()
        revert = C.c_int()
        x.XGetInputFocus(d, C.byref(win), C.byref(revert))
        return win.value

    xid = opt.window or focus()
    require(xid > 1 and xid == focus(), "Wrong focused XID")
    pid = output("xprop", "-notype", "-id", hex(xid), "_NET_WM_PID")
    require(
        re.fullmatch(r"_NET_WM_PID\s*=\s*" + str(opt.pid), pid),
        "Cannot verify focused X window owner",
    )
    if not opt.type:
        print(json.dumps({"pid": opt.pid, "window": hex(xid), "address": opt.address}))
        return
    text = sys.stdin.buffer.read(513)
    require(
        0 < len(text) <= 512 and all(32 <= v < 127 for v in text),
        "Expected 1–512 printable ASCII bytes without newline",
    )
    t = load("Xtst")

    def guard():
        session()
        state = State()
        require(x.XkbGetState(d, 0x100, C.byref(state)) == 0, "Unknown keyboard state")
        require(
            not (state.mods & ~16 or state.group or state.ptr_buttons),
            "Release modifiers, pointer buttons and Caps Lock",
        )
        keys = C.create_string_buffer(32)
        x.XQueryKeymap(d, keys)
        require(not any(keys.raw), "A physical or synthetic key is held")
        require(focus() == xid, "Focus changed. Inspect partial input before retrying")

    def key(sym):
        k = x.XKeysymToKeycode(d, sym)
        for level in (0, 1):
            if k and x.XkbKeycodeToKeysym(d, k, 0, level) == sym:
                return k, level
        raise SystemExit("Layout cannot express this text safely")

    plan = list(map(key, text))
    shift, _ = key(0xFFE1)

    def press(code, down):
        require(t.XTestFakeKeyEvent(d, code, int(down), 0), "XTest refused input")

    for code, shifted in plan:
        guard()
        if shifted:
            press(shift, True)
        try:
            press(code, True)
            press(code, False)
        finally:
            if shifted:
                press(shift, False)
            x.XSync(d, 0)
        time.sleep(0.012)
    print("Typed without Enter. Verify the field before submitting.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.SubprocessError) as e:
        sys.exit(f"Input stopped ({type(e).__name__}). Inspect the target.")
