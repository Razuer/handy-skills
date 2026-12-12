# FreeCAD MCP environment

Server: [neka-nat/freecad-mcp](https://github.com/neka-nat/freecad-mcp) (MIT). Two parts that
must have the **same version**: an addon inside FreeCAD (XML-RPC on 127.0.0.1:9875) and a
stdio MCP server run by `uvx`. `get_rpc_status` → `version_check` flags a mismatch.

## This machine (set up 2026-11-09)

| Item | Value |
|---|---|
| FreeCAD | 1.1.4, Arch package `freecad`; `freecad` (GUI), `freecadcmd` (headless) |
| User data dir | `~/.local/share/FreeCAD/v1-1/` (`FreeCAD.getUserAppDataDir()`) |
| Addon | `~/.local/share/FreeCAD/v1-1/Mod/FreeCADMCP/` (v0.1.30) |
| Addon settings | `~/.local/share/FreeCAD/v1-1/freecad_mcp_settings.json`, `auto_start_rpc: true`, localhost only, no token |
| MCP entry | user scope in `~/.claude.json`: `freecad` → `<mise uv>/uvx freecad-mcp@0.1.30` (pinned to match the addon) |

Auto-start is on, so launching FreeCAD starts the RPC server once the GUI has loaded.

## Diagnose

```sh
python3 -c "import socket,xmlrpc.client;socket.setdefaulttimeout(3);s=xmlrpc.client.ServerProxy('http://127.0.0.1:9875');print(s.ping(),s.get_rpc_status())"
pgrep -a -i freecad
claude mcp get freecad
```

| Observed | Action |
|---|---|
| Connection refused, no FreeCAD process | Launch: `setsid -f freecad >"$SCRATCH/freecad.log" 2>&1 </dev/null`, poll the ping above for ≤60 s |
| FreeCAD running, port closed | Auto-start off or failed: ask the user to pick the **MCP Addon** workbench → **Start RPC Server**; check Report view |
| `gui_dispatch` `stuck` | A GUI task is still running; wait, then ask before restarting FreeCAD (unsaved work) |
| `version_check` mismatch | Update both sides (below) |
| No `mcp__freecad__*` tools | Entry missing or session predates it: `claude mcp get freecad`; the user runs `/mcp` (reconnect) or restarts Claude Code |

Never restart or kill FreeCAD with unsaved documents without asking. Keep the RPC server on
localhost: `execute_code` runs arbitrary Python as the user.

## Update (both sides together)

```sh
D=$(mktemp -d) && git clone -q --depth 1 https://github.com/neka-nat/freecad-mcp "$D/src"
V=$(grep -oP '<version>\K[^<]+' "$D/src/addon/FreeCADMCP/package.xml")
rm -rf ~/.local/share/FreeCAD/v1-1/Mod/FreeCADMCP && cp -r "$D/src/addon/FreeCADMCP" ~/.local/share/FreeCAD/v1-1/Mod/
claude mcp remove freecad -s user && claude mcp add -s user freecad -- "$(command -v uvx)" "freecad-mcp@$V"
```

Check that PyPI has `$V` (`uvx freecad-mcp@$V --help`) before switching. Then restart FreeCAD
(ask first) and reconnect the MCP client. After a FreeCAD major update (`v1-2`), the data dir
changes: copy the addon and the settings file into the new versioned folder.

## Options

`--only-text-feedback` (no screenshots ever, `get_view` still works), `--freecadcmd <cmd>`
(headless binary; auto-detected here as `freecadcmd`), `--host`/`FREECAD_MCP_TOKEN` for a
remote FreeCAD. GUI calls have a 90 s default budget; pass `timeout` (≤1800) to `execute_code`
for long STEP imports/exports. A started GUI task can't be cancelled.

## Without the GUI

`freecadcmd -c "<python>"` or `freecadcmd script.py` runs the same API (no `FreeCADGui`,
no screenshots). `fc_helpers.py` works there (`hide_sketches` is a no-op). Use it only when the
user chose a headless route or for crash-prone OCCT work via `execute_code_headless`.
