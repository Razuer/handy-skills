"""FreeCAD MCP helpers. Load once per FreeCAD session into the shared namespace:

    execute_code(code='exec(open("<skill>/scripts/fc_helpers.py").read())', include_screenshot=False)

The execute_code namespace persists until FreeCAD exits, so later calls can use
these functions directly. Also works in freecadcmd / execute_code_headless.
All lengths are mm, volumes mm^3.
"""
import json

import FreeCAD as App

_BAD_STATES = ("Invalid", "Error", "Touched")


def fc_report(doc_name=None, sketches=True):
    """Text summary: per-body volume/bbox/validity, broken features, sketch DOF.

    A feature listed under `broken` means the body shape is STALE (it still shows
    the last good result). Never measure or export while `broken` is non-empty.
    """
    doc = App.getDocument(doc_name) if doc_name else App.ActiveDocument
    out = {"doc": doc.Name, "broken": [], "bodies": {}, "sketch_dof": {}}
    for o in doc.Objects:
        bad = [s for s in o.State if s in _BAD_STATES]
        if bad:
            item = {"name": o.Name, "label": o.Label, "state": bad}
            base = getattr(o, "Base", None)
            if isinstance(base, tuple) and len(base) == 2 and any(str(n).startswith("?") for n in base[1]):
                item["lost_refs"] = list(base[1])
            out["broken"].append(item)
        if o.TypeId == "PartDesign::Body" or (o.TypeId.startswith("Part::") and not o.InList):
            sh = getattr(o, "Shape", None)
            if sh is not None and not sh.isNull():
                bb = sh.BoundBox
                out["bodies"][o.Label] = {
                    "volume": round(sh.Volume, 3),
                    "bbox": [round(v, 3) for v in (bb.XMin, bb.YMin, bb.ZMin, bb.XMax, bb.YMax, bb.ZMax)],
                    "solids": len(sh.Solids),
                    "valid": sh.isValid(),
                    "tip": getattr(getattr(o, "Tip", None), "Name", None),
                }
                if o.TypeId == "PartDesign::Body" and o.Tip is not None:
                    feats = [f for f in o.Group if f.isDerivedFrom("PartDesign::Feature")]
                    if o.Tip in feats and feats.index(o.Tip) < len(feats) - 1:
                        # silently excluded from the body's shape (seen: scripted PolarPattern never became Tip)
                        out["broken"].append({"name": o.Name, "beyond_tip": [f.Name for f in feats[feats.index(o.Tip) + 1:]]})
        if sketches and o.TypeId == "Sketcher::SketchObject":
            dof = o.solve()  # 0 ok; -1..-4 solver error codes
            out["sketch_dof"][o.Label] = {"solve": dof, "fully_constrained": getattr(o, "FullyConstrained", None)}
    return json.dumps(out, separators=(",", ":"))


def edges_at(shape, points, tol=0.01):
    """['EdgeN', ...] of the edges passing within `tol` of each world point."""
    import Part

    names = []
    for p in points:
        v = Part.Vertex(App.Vector(*p))
        hits = [i for i, e in enumerate(shape.Edges) if e.distToShape(v)[0] <= tol]
        if len(hits) != 1:
            raise ValueError(f"point {p}: {len(hits)} edges within {tol} mm (need exactly 1)")
        names.append(f"Edge{hits[0] + 1}")
    return names


def faces_at(shape, points, tol=0.01):
    """['FaceN', ...] of the face containing each world point."""
    import Part

    names = []
    for p in points:
        v = Part.Vertex(App.Vector(*p))
        hits = [i for i, f in enumerate(shape.Faces) if f.distToShape(v)[0] <= tol]
        if len(hits) != 1:
            raise ValueError(f"point {p}: {len(hits)} faces within {tol} mm (need exactly 1)")
        names.append(f"Face{hits[0] + 1}")
    return names


def pick(feature, points, kind="edge", tol=0.01):
    """(Re)assign a dress-up feature's Base (Fillet, Chamfer, Draft, Thickness)
    from world points on its base shape, then recompute.
    """
    base = feature.Base[0] if isinstance(feature.Base, tuple) else feature.BaseFeature
    finder = edges_at if kind == "edge" else faces_at
    feature.Base = (base, finder(base.Shape, points, tol))
    feature.Document.recompute()
    return feature.Base[1]


def set_params(values, doc_name=None, sheet="Params"):
    """values: {alias: "80 mm" | 3 | "=Length/2"}. One recompute."""
    doc = App.getDocument(doc_name) if doc_name else App.ActiveDocument
    ss = doc.getObject(sheet)
    for alias, val in values.items():
        cell = ss.getCellFromAlias(alias)
        if not cell:
            raise KeyError(f"no alias {alias!r} in {sheet}")
        txt = str(val)
        ss.set(cell, txt if txt.startswith("=") else "=" + txt)
    doc.recompute()


def get_params(doc_name=None, sheet="Params"):
    doc = App.getDocument(doc_name) if doc_name else App.ActiveDocument
    ss = doc.getObject(sheet)
    res = {}
    for row in range(1, 200):
        cell = f"B{row}"
        alias = ss.getAlias(cell)
        if alias:
            res[alias] = ss.getContents(cell)
    return res


def settle(doc_name=None, sheet="Params"):
    """Nudge the first parameter and restore it. Element names created on a
    feature's first recompute are not stable in FreeCAD 1.1; picks made before
    any driving value changed broke on the next change. Call before picking."""
    doc = App.getDocument(doc_name) if doc_name else App.ActiveDocument
    ss = doc.getObject(sheet)
    params = get_params(doc.Name, sheet)
    alias = next((a for a, c in params.items() if "mm" in c), None)
    if not alias:
        return "no length parameter to nudge"
    orig = params[alias]
    q = App.Units.Quantity(orig.lstrip("="))
    set_params({alias: f"{q.getValueAs('mm').Value * 1.01 + 0.1} mm"}, doc.Name, sheet)
    ss.set(ss.getCellFromAlias(alias), orig)
    doc.recompute()
    return f"settled via {alias}"


def check_params(trials, doc_name=None, sheet="Params"):
    """trials: list of {alias: value}. Applies each trial from the original values,
    records the report, restores. Like SolidCraft check_parameters."""
    doc = App.getDocument(doc_name) if doc_name else App.ActiveDocument
    orig = get_params(doc.Name, sheet)
    ss = doc.getObject(sheet)

    def restore():
        for alias, content in orig.items():
            ss.set(ss.getCellFromAlias(alias), content)
        doc.recompute()

    results = []
    try:
        for t in trials:
            set_params(t, doc.Name, sheet)
            r = json.loads(fc_report(doc.Name, sketches=False))
            results.append({"set": t, "broken": r["broken"], "bodies": r["bodies"]})
            restore()
    finally:
        restore()
    after = json.loads(fc_report(doc.Name, sketches=False))
    return json.dumps({"trials": results, "restored": after["bodies"], "restored_broken": after["broken"]}, separators=(",", ":"))


def hide_sketches(doc_name=None):
    """Scripted features don't hide their profiles like GUI commands do."""
    doc = App.getDocument(doc_name) if doc_name else App.ActiveDocument
    if not App.GuiUp:
        return
    for o in doc.Objects:
        if o.TypeId == "Sketcher::SketchObject" or o.TypeId.startswith("PartDesign::Plane") or o.TypeId == "Spreadsheet::Sheet":
            o.ViewObject.Visibility = False


def export(obj, path, linear=0.01, angular=0.1):
    """Export obj.Shape to .step/.stp/.stl/.3mf/.brep. Refuses a broken document.
    For meshes, returns mesh volume vs CAD volume and watertightness."""
    doc = obj.Document
    broken = json.loads(fc_report(doc.Name, sketches=False))["broken"]
    if broken:
        raise RuntimeError(f"document has broken features, shape would be stale: {broken}")
    shape = obj.Shape
    low = path.lower()
    if low.endswith((".step", ".stp")):
        shape.exportStep(path)
        return {"path": path, "volume": round(shape.Volume, 3)}
    if low.endswith(".brep"):
        shape.exportBrep(path)
        return {"path": path}
    import MeshPart

    mesh = MeshPart.meshFromShape(Shape=shape, LinearDeflection=linear, AngularDeflection=angular, Relative=False)
    mesh.write(path)
    return {
        "path": path,
        "cad_volume": round(shape.Volume, 3),
        "mesh_volume": round(mesh.Volume, 3),
        "diff_percent": round(abs(mesh.Volume - shape.Volume) / shape.Volume * 100, 4),
        "solid": mesh.isSolid(),
        "non_manifold": mesh.hasNonManifolds(),
        "facets": mesh.CountFacets,
    }


print("fc_helpers loaded: fc_report edges_at faces_at pick set_params get_params settle check_params hide_sketches export")
