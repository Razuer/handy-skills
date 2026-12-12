# FreeCAD modeling recipes (tested on 1.1.4 via execute_code)

Every snippet here ran through the MCP RPC bridge and was measured. Units: mm. Z up.
`App`/`Gui` are preloaded in the execute_code namespace; import `Part`, `Sketcher` yourself.

## Document + parameters

```python
import Part, Sketcher
V = App.Vector
doc = App.newDocument("MountPlate")            # new; or App.openDocument(path)
ss = doc.addObject("Spreadsheet::Sheet", "Params")
for r, (n, v) in enumerate([("Length", "60 mm"), ("Width", "40 mm"), ("Thick", "8 mm"),
                            ("HoleD", "6.6 mm"), ("EdgeR", "4 mm")], start=1):
    ss.set(f"A{r}", n); ss.set(f"B{r}", "=" + v); ss.setAlias(f"B{r}", n)
doc.recompute()
doc.saveAs("/abs/project/mount-plate/mount-plate.FCStd")   # save early; doc.save() later
```

## Body + fully constrained sketch bound to Params

```python
body = doc.addObject("PartDesign::Body", "Body")
xy = [f for f in body.Origin.OriginFeatures if f.Role == "XY_Plane"][0]
sk = body.newObject("Sketcher::SketchObject", "BaseSketch")
sk.AttachmentSupport = [(xy, "")]; sk.MapMode = "FlatFace"
p = [V(-30, -20, 0), V(30, -20, 0), V(30, 20, 0), V(-30, 20, 0)]
for i in range(4): sk.addGeometry(Part.LineSegment(p[i], p[(i + 1) % 4]))
sk.addConstraint([Sketcher.Constraint("Coincident", i, 2, (i + 1) % 4, 1) for i in range(4)] + [
    Sketcher.Constraint("Horizontal", 0), Sketcher.Constraint("Horizontal", 2),
    Sketcher.Constraint("Vertical", 1), Sketcher.Constraint("Vertical", 3),
    Sketcher.Constraint("Symmetric", 0, 1, 1, 2, -1, 1)])        # centred on origin (-1 = root point)
i = sk.addConstraint(Sketcher.Constraint("DistanceX", 0, 1, 0, 2, 60)); sk.setExpression(f"Constraints[{i}]", "Params.Length")
i = sk.addConstraint(Sketcher.Constraint("DistanceY", 1, 1, 1, 2, 40)); sk.setExpression(f"Constraints[{i}]", "Params.Width")
doc.recompute()
assert sk.solve() == 0 and sk.FullyConstrained
```

Point ids in constraints: 1 = start, 2 = end, 3 = centre. Geometry -1 = sketch X axis / root,
-2 = Y axis. Draw geometry near its final values so the solver doesn't flip it.

## Pad, sketch on an offset plane, through-all pocket

```python
pad = body.newObject("PartDesign::Pad", "Plate"); pad.Profile = sk
pad.setExpression("Length", "Params.Thick")
hs = body.newObject("Sketcher::SketchObject", "HoleSketch")
hs.AttachmentSupport = [(xy, "")]; hs.MapMode = "FlatFace"
hs.setExpression(".AttachmentOffset.Base.z", "Params.Thick")     # sketch on the top plane
for sx in (-1, 1):
    for sy in (-1, 1):
        g = hs.addGeometry(Part.Circle(V(sx * 20, sy * 12, 0), V(0, 0, 1), 3.3))
        i = hs.addConstraint(Sketcher.Constraint("Diameter", g, 6.6)); hs.setExpression(f"Constraints[{i}]", "Params.HoleD")
        i = hs.addConstraint(Sketcher.Constraint("DistanceX", -1, 1, g, 3, sx * 20)); hs.setExpression(f"Constraints[{i}]", f"{sx}*(Params.Length/2 - 10 mm)")
        i = hs.addConstraint(Sketcher.Constraint("DistanceY", -1, 1, g, 3, sy * 12)); hs.setExpression(f"Constraints[{i}]", f"{sy}*(Params.Width/2 - 8 mm)")
pk = body.newObject("PartDesign::Pocket", "Holes"); pk.Profile = hs; pk.Type = "ThroughAll"
doc.recompute()
```

Measured: pad 19200 (60·40·8); 4 holes −4·π·3.3²·8 = −1094.8 → 18105.22. A pocket cuts
against the sketch normal; from a sketch on the top face it cuts down without `Reversed`.

## Fillet / chamfer by world points (after settle)

```python
settle()                                        # fc_helpers: nudge+restore a parameter first
fl = body.newObject("PartDesign::Fillet", "CornerFillets"); fl.setExpression("Radius", "Params.EdgeR")
pick(fl, [(30, 20, 4), (30, -20, 4), (-30, 20, 4), (-30, -20, 4)])   # mid-height of each vertical edge
print(fc_report())
```

Measured: −4·(R² − πR²/4)·T = −109.88 → 17995.34. `check_params` over Length 40–80,
Width 50, Thick 12 kept it valid. Chamfer: `PartDesign::Chamfer`, `Size`. Faces: `kind="face"`.

## Inspect

```python
sh = body.Shape
[(f"Face{i+1}", f.Surface.Center, f.Surface.Radius, f.Surface.Axis)          # holes/bosses
 for i, f in enumerate(sh.Faces) if f.Surface.TypeId == "Part::GeomCylinder"]
sh.common(other.Shape).Volume                    # interference between two parts (0 = clear)
sh.distToShape(other.Shape)[0]                   # minimum gap
```

## Assemblies (simple)

One Body per part, placed with `body.Placement = App.Placement(V(x, y, z), App.Rotation(V(0,0,1), deg))`,
interference checked with `common`. The Assembly workbench (joints, solver) is driven through
`execute_code`; verify its API on the installed version before relying on it.

## Save, export, reopen

```python
hide_sketches(); doc.save()
export(body, "/abs/project/step/mount-plate.step")
export(body, "/abs/project/print/mount-plate.stl")   # mesh vs CAD volume, solid, non-manifold
Part.read("/abs/project/step/mount-plate.step").Volume   # compare with the CAD volume
```

Measured: STL 0.0008 % off CAD with the default 0.01 mm deflection; STEP read back exact.

## Polar pattern (keep it in the body)

```python
pp = body.newObject("PartDesign::PolarPattern", "Ribs"); pp.Originals = [rib]
pp.Axis = (body.Origin.OriginFeatures[2], [""]); pp.Occurrences = 6   # Z axis, 360° default
doc.recompute(); body.Tip = pp; doc.recompute()                        # not automatic (1.1.4)
```

## Hopper / funnel from a slot to the bore

Ruled `PartDesign::SubtractiveLoft`: `Profile` = rectangle sketch at the slot, `Sections` =
[4-arc circle sketch at the top], `Ruled = True`. See geometry-traps for arc order and the
redundancy fix. Measured in sugar-doser: 61 984 mm³ removed, tool fully inside the bore.

## Positions that must stay valid when the body size changes

Derive them from the limiting geometry in `Params`, e.g. a channel end
`XEnd = sqrt((BodyD/2)^2 - ChHalf^2) - Wall` and the parts placed from it. Then
`check_params` over the size range plus an interference check at each motion end.

## Revolved profiles (reservoir with collar, grooves)

Sketch on `XZ_Plane` maps sketch x → world X, sketch y → world Z (normal −Y, 1.1.4). One
`PartDesign::Groove` (or `Revolution`) with `ReferenceAxis = (sketch, ["V_Axis"])` and
`Angle = 360` replaces stacked pockets plus chamfers: a closed polygon with vertices on the axis
(`PointOnObject` to −2) and every other vertex placed by DistanceX/DistanceY expressions.
Measured (sugar-doser-v2): reservoir + collar + 45° cone in one cut, −258 727.4 vs 258 727.8 predicted.

## Annular sectors (bayonet slots, lugs)

Two concentric arcs + two radial lines: centres Coincident to the root, endpoints Coincident,
`PointOnObject(-1, 1, line)` makes each line radial, one `Radius` per arc and one `Angle` per line
(expression in `deg`) → 0 DOF. Pocket/Pad it, then PolarPattern several features at once
(`Originals = [run, entry, notch]`) and set the Tip. Check a twist-lock by rotating/translating the
lid shape against the canister (`common().Volume`) at pressed, released and locked positions.
