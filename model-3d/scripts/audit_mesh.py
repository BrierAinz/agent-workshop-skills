"""Check mesh topology and retained volume in Blender background mode."""

import argparse, json, math, sys
from pathlib import Path


def measure(bm):
    m = {
        "faces": len(bm.faces),
        "edges_open": sum((e.is_boundary for e in bm.edges)),
        "edges_multiple": sum((len(e.link_faces) > 2 for e in bm.edges)),
        "loose": sum((not v.link_faces for v in bm.verts)),
        "duplicates": len(
            bmesh.ops.find_doubles(bm, verts=bm.verts, dist=1e-05)["targetmap"]
        ),
        "quads_%": round(
            100 * sum((len(f.verts) == 4 for f in bm.faces)) / max(1, len(bm.faces)), 1
        ),
        "polygons_5+": sum((len(f.verts) > 4 for f in bm.faces)),
        "poles_6+": sum((len(v.link_edges) >= 6 for v in bm.verts)),
    }
    m["volume"] = bm.calc_volume(signed=True)
    m["folds"] = sum(
        (e.is_manifold and e.calc_face_angle(0) > math.radians(120) for e in bm.edges)
    )
    return m


WELD = False


def evaluated(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    ev = ob.evaluated_get(dg)
    bm = bmesh.new()
    bm.from_mesh(ev.to_mesh())
    ev.to_mesh_clear()
    if WELD:
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-05)
    return bm


def failures(m, open=False):
    f = [k for k in ("edges_multiple", "loose", "duplicates") if m[k]]
    if m["edges_open"] and (not open):
        f.append("edges_open")
    if m["quads_%"] < 90 and (not WELD):
        f.append("quads_%")
    if not m["edges_open"] and m["volume"] < 0:
        f.append("normals_pointing_inward")
    return f


def bend(ob, bone, degrees):
    arm = ob.find_armature()
    if not arm or bone not in arm.pose.bones:
        raise SystemExit(f"{ob.name}: missing bone «{bone}»")
    pb = arm.pose.bones[bone]
    before = pb.matrix_basis.copy()
    a = measure(evaluated(ob))
    pb.matrix_basis = before @ Matrix.Rotation(math.radians(degrees), 4, "X")
    bpy.context.view_layer.update()
    b = measure(evaluated(ob))
    pb.matrix_basis = before
    bpy.context.view_layer.update()
    r = {"degrees": degrees, "folds_new": b["folds"] - a["folds"]}
    if not a["edges_open"] and a["volume"]:
        r["volume_retained_%"] = round(100 * b["volume"] / a["volume"], 1)
    return r


def ring_point(radius, z, twist, i, count):
    angle = 2 * math.pi * i / count
    return (
        radius * math.cos(angle),
        radius * math.sin(angle),
        z + twist * math.sin(angle + 1),
    )


def arm_test(name, heights, twist=0.0, n=12, hole=False):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    an = []
    for z in heights:
        r = 0.17 + 0.03 * math.cos(z * 3)
        s = twist * (1 - abs(z)) if abs(z) < 1 else 0
        an.append([bm.verts.new(ring_point(r, z, s, i, n)) for i in range(n)])
    for a, b in zip(an, an[1:]):
        for i in range(n):
            if not (hole and a is an[2] and (i < 2)):
                bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    for ring, inv in ((an[0], True), (an[-1], False)):
        v = ring[::-1] if inv else ring
        for i in range(n // 2 - 1):
            bm.faces.new((v[i], v[i + 1], v[n - 2 - i], v[n - 1 - i]))
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ad = bpy.data.armatures.new(name + "_h")
    ar = bpy.data.objects.new(name + "_h", ad)
    bpy.context.collection.objects.link(ar)
    bpy.context.view_layer.objects.active = ar
    bpy.ops.object.mode_set(mode="EDIT")
    a = ad.edit_bones.new("arm_test")
    a.head, a.tail = ((0, 0, -1), (0, 0, 0))
    b = ad.edit_bones.new("elbow")
    b.head, b.tail, b.parent = ((0, 0, 0), (0, 0, 1), a)
    bpy.ops.object.mode_set(mode="OBJECT")
    ga, gb = (ob.vertex_groups.new(name="arm_test"), ob.vertex_groups.new(name="elbow"))
    for v in me.vertices:
        t = min(1, max(0, (v.co.z + 0.16) / 0.32))
        t = t * t * (3 - 2 * t)
        ga.add([v.index], 1 - t, "REPLACE")
        gb.add([v.index], t, "REPLACE")
    mod = ob.modifiers.new("skeleton", "ARMATURE")
    mod.object = ar
    return ob


def selftest():
    base = [-1, -0.75, -0.5, -0.3]
    sim = lambda c: base + c + [-z for z in base[::-1]]
    cases = {
        "with_rings": arm_test("with_rings", sim([-0.16, -0.08, 0, 0.08, 0.16])),
        "without_rings": arm_test("without_rings", [-1, -0.6, -0.2, 0.2, 0.6, 1]),
        "in_spiral": arm_test(
            "in_spiral", sim([-0.16, -0.08, 0, 0.08, 0.16]), twist=0.2
        ),
        "with_hole": arm_test(
            "with_hole", sim([-0.16, -0.08, 0, 0.08, 0.16]), hole=True
        ),
    }
    r = {}
    for n, ob in cases.items():
        m = measure(evaluated(ob))
        r[n] = {
            "failures": failures(m),
            "open": m["edges_open"],
            **bend(ob, "elbow", 110),
        }
    print(json.dumps(r, ensure_ascii=False, indent=1))
    v = lambda n: r[n]["volume_retained_%"]
    assert (
        not r["with_rings"]["failures"] and "edges_open" in r["with_hole"]["failures"]
    )
    assert v("with_rings") > v("without_rings"), (
        "extra elbow rings must retain more volume"
    )
    print("SELFTEST OK")


def main():
    global bmesh, bpy, Matrix
    a = argparse.ArgumentParser()
    a.add_argument("model", nargs="?", type=Path)
    a.add_argument("--bend", action="append", default=[], metavar="BONE=DEGREES")
    a.add_argument(
        "--open",
        action="append",
        default=[],
        help="allow boundary edges on this object",
    )
    a.add_argument(
        "--minimum", type=float, default=85, help="minimum retained volume percentage"
    )
    a.add_argument("--selftest", action="store_true")
    o = a.parse_args(
        sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]
    )
    try:
        import bpy, bmesh
        from mathutils import Matrix
    except ImportError:
        a.error("Run inside Blender with arguments following --")
    if o.selftest:
        return selftest()
    if not o.model or not o.model.is_file():
        raise SystemExit("Model file required")
    global WELD
    bpy.ops.wm.read_factory_settings(use_empty=True)
    f, ext = (str(o.model), o.model.suffix.lower())
    WELD = ext in (".glb", ".gltf", ".fbx")
    if WELD:
        print("Check quads in the source blend file")
    if ext == ".blend":
        bpy.ops.wm.open_mainfile(filepath=f, use_scripts=False)
    elif ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=f)
    elif ext == ".obj":
        bpy.ops.wm.obj_import(filepath=f)
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=f)
    else:
        raise SystemExit(f"Unsupported format: {ext}")
    shapes = {
        b.custom_shape
        for a in bpy.data.objects
        if a.type == "ARMATURE"
        for b in a.pose.bones
    }
    meshes = [
        x for x in bpy.context.scene.objects if x.type == "MESH" and x not in shapes
    ]
    if not meshes:
        raise SystemExit("No meshes found")
    failed = False
    for ob in meshes:
        m = measure(evaluated(ob))
        r = {"object": ob.name, **m, "failures": failures(m, ob.name in o.open)}
        for d in o.bend:
            h, g = d.rsplit("=", 1)
            arm = ob.find_armature()
            if arm and h in arm.pose.bones and (h in ob.vertex_groups):
                r[f"bend_{h}"] = x = bend(ob, h, float(g))
                if x.get("volume_retained_%", 100) < o.minimum:
                    r["failures"].append(f"bend_{h}")
        failed |= bool(r["failures"])
        print(json.dumps(r, ensure_ascii=False))
    print("FAIL" if failed else "PASS")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
