"""Surat City 3D: one-click .glb export for Blender 4.2 or newer.

1. Select the finished objects of ONE asset. Your originals are not changed.
2. Fill in the five settings below, then press Run Script in the Scripting tab.
3. Upload the exports folder next to the game page. The game reads exports/manifest.json by itself.
"""
import bpy, json, os
from mathutils import Matrix, Vector

NAME = "surat_railway_station"      # file name without .glb
FOLDER = "landmarks"                # landmarks, vehicles, transit or characters
AT = None                           # game position [x, y, z]; None = export only, do not place it in the city
TURN = 0.0                          # turn about the vertical axis, in radians
OUT = ""                            # empty = an "exports" folder beside your .blend file

LIMIT = {  # folder: (max MB, max triangles, max texture pixels)
    "landmarks": (2.0, 15000, 1024), "transit": (2.0, 15000, 1024),
    "vehicles": (0.5, 6000, 512), "characters": (0.5, 3000, 512)}
KEEP = ("wheel_", "inox_screen", "home_tv_screen", "arm_", "leg_", "head", "torso", "hip")   # parts the game moves or plays video on


def only(objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]


def triangles(objs):
    return sum(len(p.vertices) - 2 for o in objs for p in o.data.polygons)


def shrink_textures(objs, limit):
    """Give the export small copies of large images; returns what to put back afterwards."""
    swapped, small = [], {}
    for mat in {s.material for o in objs for s in o.material_slots if s.material and s.material.node_tree}:
        for n in mat.node_tree.nodes:
            img = getattr(n, "image", None) if n.type == "TEX_IMAGE" else None
            if not img or max(img.size) <= limit or min(img.size) == 0:
                continue
            if img not in small:
                k = limit / max(img.size)
                c = img.copy()
                c.scale(max(1, round(img.size[0] * k)), max(1, round(img.size[1] * k)))
                c.pack()
                small[img] = c
            swapped.append((n, img))
            n.image = small[img]
    return swapped, small


def export(name, folder, at=None, turn=0.0, out=""):
    max_mb, max_tri, max_tex = LIMIT[folder]
    src = [o for o in bpy.context.selected_objects if o.type == "MESH"]
    if not src:
        raise RuntimeError("Select the asset's mesh objects first")
    if bpy.context.object and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    out = out or os.path.join(os.path.dirname(bpy.data.filepath) or os.path.expanduser("~"), "exports")
    os.makedirs(os.path.join(out, folder), exist_ok=True)
    path, notes = os.path.join(out, folder, name + ".glb"), []

    # work on evaluated copies: modifiers applied, no parents
    deps, work = bpy.context.evaluated_depsgraph_get(), []
    for o in src:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(deps), preserve_all_data_layers=True, depsgraph=deps)
        c = bpy.data.objects.new(o.name + "__x", me)
        c.matrix_world = o.matrix_world.copy()
        c["part"] = o.name
        bpy.context.scene.collection.objects.link(c)
        work.append(c)
    swapped, small = [], {}
    try:
        # bottom centre of the whole asset becomes 0, 0, 0
        pts = [o.matrix_world @ Vector(b) for o in work for b in o.bound_box]
        lo = [min(p[i] for p in pts) for i in range(3)]
        hi = [max(p[i] for p in pts) for i in range(3)]
        move = Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]))
        for o in work:
            m = move @ o.matrix_world
            if o["part"].lower().startswith(KEEP):       # keep its own pivot, apply only turn and size
                pivot = m.to_translation()
                o.data.transform(Matrix.Translation(-pivot) @ m)
                o.matrix_world = Matrix.Translation(pivot)
            else:
                o.data.transform(m)
                o.matrix_world = Matrix.Identity(4)
            if m.determinant() < 0:
                o.data.flip_normals()
        # everything that never moves becomes one object = one draw call per material
        fixed = [o for o in work if not o["part"].lower().startswith(KEEP)]
        if len(fixed) > 1:
            only(fixed)
            bpy.ops.object.join()
            joined = bpy.context.object
            work = [joined] + [o for o in work if o not in fixed]
            joined["part"] = name
        elif fixed:
            fixed[0]["part"] = name
        renamed = []
        for o in work:                                   # borrow the clean names while exporting
            old = bpy.data.objects.get(o["part"])
            if old and old is not o:
                renamed.append((old, old.name))
                old.name += "__src"
            o.name = o["part"]
            o.data.validate()
        swapped, small = shrink_textures(work, max_tex)
        only(work)
        args = dict(filepath=path, export_format="GLB", use_selection=True, export_yup=True, export_apply=True,
                    export_animations=False, export_cameras=False, export_lights=False, export_image_format="AUTO", export_image_quality=82)
        try:
            bpy.ops.export_scene.gltf(export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6,
                                      export_draco_position_quantization=14, export_draco_normal_quantization=10, export_draco_texcoord_quantization=12, **args)
        except Exception as e:                           # a Blender build without the Draco library
            bpy.ops.export_scene.gltf(**args)
            notes.append("exported WITHOUT Draco (%s)" % str(e).strip().splitlines()[-1])
        mb, tri = os.path.getsize(path) / 1048576, triangles(work)
        calls = sum(len({p.material_index for p in o.data.polygons}) or 1 for o in work)
        with open(path, "rb") as f:
            draco = b"KHR_draco_mesh_compression" in f.read(200000)
        if not draco and not notes:
            notes.append("exported WITHOUT Draco: this Blender build has no Draco library")
        if mb > max_mb: notes.append("file is over %.1f MB" % max_mb)
        if tri > max_tri: notes.append("over %d triangles: add a Decimate modifier" % max_tri)
        if calls > 8: notes.append("%d draw calls: share materials between parts" % calls)
        size = [round(hi[i] - lo[i], 2) for i in range(3)]
        print("%s  %.2f MB  %d triangles  %d draw calls  %s m  Draco %s" % (path, mb, tri, calls, " x ".join(map(str, size)), "yes" if draco else "no"))
    finally:
        for n, img in swapped: n.image = img
        for c in small.values(): bpy.data.images.remove(c)
        for o in [o for o in bpy.data.objects if "part" in o]:
            me = o.data
            bpy.data.objects.remove(o)
            if me.users == 0: bpy.data.meshes.remove(me)
        for old, n in locals().get("renamed", []): old.name = n
        only(src)
    if at is not None:                                   # tell the game where it stands
        mf = os.path.join(out, "manifest.json")
        data = json.load(open(mf, encoding="utf-8")) if os.path.exists(mf) else {"assets": []}
        data["assets"] = [a for a in data["assets"] if a["id"] != name]
        data["assets"].append({"id": name, "name": name.replace("_", " ").title(), "file": folder + "/" + name + ".glb",
                               "at": list(at), "turn": turn, "priority": 5, "near": 900})
        json.dump(data, open(mf, "w", encoding="utf-8"), indent=2)
    for n in notes: print("  WARNING:", n)
    return path, notes


if __name__ == "__main__":
    export(NAME, FOLDER, AT, TURN, OUT)
