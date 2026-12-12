# Observed FreeCAD traps

Seen on FreeCAD 1.1.4 + freecad-mcp 0.1.30 unless noted. Each was reproduced, not guessed.

## Toponaming: dress-up picks lost on the first parameter change
- A Fillet whose `Base` was set by name (`(pad, ["Edge1", ...])`) right after the model was
  built went `Invalid` with `?Edge1 ...` on the **first** change of any driving value (sketch
  dimension via `Params`, or even `Pad.Length`). Recompute, `touch()` everything, or save+reopen
  did not help. Changing a parameter and restoring it **before** picking did: later changes
  (length, width, thickness) kept the fillet valid. → `settle()` then `pick()`.
- If a dress-up is already broken (`fc_report` shows `lost_refs`), re-`pick` it with world
  points valid for the current parameters; the new picks survived further changes.
- Better still: avoid the pick. Round plan-view corners in the sketch.

## A broken feature leaves a stale but plausible body
- With the Tip feature `Invalid`, `Body.Shape` kept returning the last good shape: volume
  and bbox looked fine while the parameters said otherwise, and STEP/STL export happily wrote
  the stale shape. Always check `fc_report()["broken"]` before measuring or exporting
  (`export()` refuses).

## Spreadsheet aliases
- Aliases equal to unit symbols are rejected (`Invalid alias`): `W`, `T`, `t` failed; `D`, `R`
  happened to work. Use descriptive names (`Width`, `Thick`).
- Re-setting an alias already used raises `Alias already defined`.
- Write values as `"=60 mm"` (with unit) so expressions carry units; bare `"60"` is unitless.

## Script failures leave partial state
- An exception mid-`execute_code` keeps everything created before it (a new document, half a
  body). Check `list_documents`/`get_objects` and delete or close before retrying, or the retry
  makes `Body001`, `Sketch001`, `SmokeTest001`.
- Wrap risky edits: `doc.openTransaction("edit")` … `doc.commitTransaction()`, and
  `doc.abortTransaction()` in `except`.

## Visual
- Sketches made by script stay visible (GUI commands hide them); screenshots then show white
  outlines around the solid. `hide_sketches()` before `get_view`.

## Origin
- `body.Origin.OriginFeatures` order: X_Axis, Y_Axis, Z_Axis, XY_Plane, XZ_Plane, YZ_Plane
  (index 3 = XY). Pick by `.Role`/`.Name` instead of index when it matters.

## Patterns can fall outside the body (sugar-doser, 1.1.4)
- A scripted `PartDesign::PolarPattern` did **not** become the body's Tip. The next feature
  (a fillet) was inserted before it, leaving the pattern past the Tip and out of the solid,
  with no error anywhere. `fc_report` now lists such features under `broken` as `beyond_tip`.
  After creating a pattern, `body.Tip = pattern` before adding anything else.

## Loft from a rectangle to a circle bulges
- A ruled `SubtractiveLoft` from a 4-edge rectangle to a 1-edge circle produced a twisted
  surface that left the bore (x −37 on a R33.5 bore) and cut the body into 2 solids with the
  volume unchanged. Split the circle into 4 arcs, one per rectangle edge, in the same order
  and direction (both CCW, first vertices matching): each ruled face then stays in the convex
  hull. Check `tool.common(outside_ring).Volume == 0` and `optimalBoundingBox()` (the plain
  BoundBox of B-spline faces is loose).
- Closing a loop of concentric arcs with 4 coincident junctions is **redundant** (`solve()` −2).
  Join 3 junctions with Coincident and the last one with a DistanceX on the closing point.

## Picks on a full circle
- A full circular edge has its seam at +X: a pick point there touches the circle and the seam
  edge. Pick circles at (0, R, z).

## Renders
- `View.saveImage` on a document just created in the same call ignored the requested camera
  (`viewRear()` then saved a random angle). Use the RPC `get_active_screenshot(view, w, h, None)`
  (XML-RPC from the shell, base64 PNG) to write renders.

## Primitives without attachment use Placement
- A `PartDesign::SubtractiveSphere` (any additive/subtractive primitive) with `MapMode`
  `Deactivated` ignores `AttachmentOffset`: expressions on `.AttachmentOffset.Base.x` did nothing,
  so the sphere sat at the origin and cut 8 211 mm³ out of the key instead of a 111 mm³ dimple.
  Put the expressions on `.Placement.Base.x/y/z`. A tapered Pocket's `TaperAngle` is negative to
  shrink inward along the pocket direction (+45 grew outward).
