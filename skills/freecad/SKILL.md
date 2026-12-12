---
name: freecad
description: Entry point for FreeCAD modeling through the FreeCAD MCP server (neka-nat/freecad-mcp tools such as execute_code, get_objects, get_view, create_object). Use when the user wants a part, enclosure, bracket, plate or assembly built, edited or exported in FreeCAD, an .FCStd file changed, a FEM check run, or the FreeCAD MCP set up or repaired. Defines project layout, git checkpoints, parametric rules and verification.
---

# FreeCAD (MCP)

Priority: the user's explicit instructions, then this skill. The CAD-agnostic engineering
references of the `solidcraft` skill (sizing, DfAM, threads, fits, print prep) apply here too;
SolidCraft command shapes do not.

## 1. Tools

The MCP server is `freecad` (tools appear as `mcp__freecad__*`). It talks XML-RPC to an addon
inside the FreeCAD GUI on 127.0.0.1:9875. Start every session with `get_rpc_status`
(health, addon version, version check), then `list_documents`.

- RPC refused / tools say no connection: FreeCAD isn't running or its server isn't started.
  Read [environment setup](references/environment-setup.md); launching FreeCAD is allowed.
- No `mcp__freecad__*` tools at all: the server isn't registered or the session predates it.
  Follow the same reference; ask before changing client config.

Build almost everything with **`execute_code`** (Python on the GUI thread, shared persistent
namespace). `create_object`/`edit_object` are fine for single primitives or one property.
Pass `include_screenshot: false` on every intermediate call; look with `get_view` at stage ends.
`execute_code_headless` (separate `freecadcmd`) for OCCT work that may crash or run for minutes
(helical threads, lofts, sweeps, many-tool booleans); it must open and save the `.FCStd` itself,
then `reload_document`. Never touch the document from `execute_code_async` except via `commit()`.

**Load the helpers first** (once per FreeCAD process; reload after a FreeCAD restart):

```python
exec(open("<this skill>/scripts/fc_helpers.py").read())   # resolve the real path first
```

They give `fc_report`, `edges_at`, `faces_at`, `pick`, `set_params`, `get_params`, `settle`,
`check_params`, `hide_sketches`, `export` (see the docstrings). Use them instead of writing
your own verification code.

## 2. Project location and layout

Location rules as in the `solidcraft` skill: user-named place, else the existing project, else
cwd if empty, else a new kebab-case child folder. Say the absolute path. Never search all of $HOME.
Before closing or replacing a document open in the GUI with unsaved changes, ask.

```
<name>/
  <name>.FCStd     the design (source of truth in git)
  README.md        what it is, parameters, print/assembly notes, status table
  AGENTS.md        ≤40 lines: constraints, decisions, preferences, file map
  reference/       user-supplied inputs only
  renders/  step/  print/  (print-manifest.json next to print/)
  .gitignore       *.FCBak, *.FCStd1, __pycache__/, print/prepared/
```

No build scripts, `*.py`, evidence dumps, `-v2` copies or backups in the project. The model
is the `.FCStd`; edit it in place. Throwaway scripts and test exports go in the scratchpad.
FreeCAD writes `*.FCBak` backups next to saved files: keep them ignored.

## 3. Git checkpoints

This skill authorizes local commits in the design's own project repo (never push/amend/rebase).
No repo yet: `git init`, `.gitignore`, commit the scaffold. Commit after each stage that verifies,
before risky changes, before/after each user revision, and at delivery. Save the document first
(`doc.save()`), and never commit with `fc_report` showing `broken` unless the message says
`WIP: broken`. Message: `<stage>: <change>; <measured numbers>`. Rejected direction:
`git tag rejected/<idea>`. Restore: `git checkout <ref> -- <name>.FCStd`, then `reload_document`.
Within a session, `doc.openTransaction("x")` / `doc.abortTransaction()` or `App.ActiveDocument.undo()`
roll back quickly.

## 4. Modeling rules

Recipes with tested code: [modeling recipes](references/modeling-recipes.md). Traps observed
on FreeCAD 1.1.4: [geometry traps](references/geometry-traps.md). Read both before a first build.

1. **Numbers first.** Parameters, expected volume and bbox after each stage, world points for
   each edge/face you will pick. Write them in AGENTS.md.
2. **Parameters live in one Spreadsheet named `Params`** with descriptive aliases
   (`Length`, `WallThick`; never a unit symbol like `W`, `T`, `t`, `m`, `s`, `h`). Every size
   that must follow a parameter is an expression (`setExpression`), never a typed number.
3. **PartDesign Body per part**: sketch → Pad/Pocket/Revolution → dress-ups. Every sketch fully
   constrained (`solve()==0` and `FullyConstrained`), with size constraints bound to `Params`.
   Name every feature (`body.newObject(type, "DescriptiveName")`).
4. **Prefer sketch-level geometry over 3D picks:** round plan-view corners with sketch arcs,
   put holes in a sketch and pocket them. Use 3D Fillet/Chamfer for edges a sketch can't express.
5. **Before any edge/face pick, call `settle()`**, then `pick(feature, [world points])`.
   Picks made on a never-changed model broke on the first parameter change (toponaming).
6. One `execute_code` per stage, ending with `doc.recompute()` and `print(fc_report())`.
   A failed script leaves its half-built objects behind: inspect and delete or abort them.
7. Edit, don't rebuild: change `Params`, a feature property, or re-`pick` a broken dress-up.

## 5. Verification

- Every claim needs a predicted number and a measured one. A pocket that leaves the volume
  unchanged missed; a pad that adds a second solid didn't touch.
- **`fc_report()` `broken` must be empty.** A broken feature leaves the body showing its last
  good (stale) shape, so the volume looks plausible while it is wrong.
- Hole/boss positions from cylindrical faces (`f.Surface.Center`, `Radius`, `Axis`), not volume.
- Parametric check: `check_params([{...}, {...}])` covering each parameter's range ends;
  every trial `broken: []` and volumes as predicted; restored values match.
- `hide_sketches()` then `get_view` (Isometric plus the view that shows the change).
- Exports via `export(obj, path)` (refuses broken docs; STL reports mesh vs CAD volume,
  solid, non-manifold). Reopen exported STEP with `Part.read` and compare volume.
- A check you couldn't run is UNVERIFIED, never silently replaced with a weaker one.

## 6. Delivery

One STL/3MF per printable part in `print/`, STEP in `step/`. For print prep and overhang audit
use the `solidcraft` skill's `scripts/prepare_prints.py` and its print-preparation reference
(mesh-only, CAD-agnostic). README ends with Geometry / Assembly & motion / Mesh status, each
PASS / FAIL / UNVERIFIED with evidence. No Manufacturing row (user preference). Final reply: that table, commit hash, open items.

## 7. Keeping this skill current

Add a lesson only if it is universal, observed (a reproduced trap or real defect), and would
otherwise cost a failed build. Engine traps → geometry-traps.md; working code → modeling-recipes.md;
setup → environment-setup.md. Note the FreeCAD version it was seen on. Tell the user what changed.

## Reference guidance

| Task | Read |
|---|---|
| Setup, repair, update, headless | [environment setup](references/environment-setup.md) |
| Any build or edit | [modeling recipes](references/modeling-recipes.md), [geometry traps](references/geometry-traps.md) |
| Sizing, DfAM, tolerances, threads | `solidcraft` skill references (CAD-agnostic parts) |
| FEM | `run_fem_analysis` tool docs; force needs explicit units (`"1000 N"`) |
