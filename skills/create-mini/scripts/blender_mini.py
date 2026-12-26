"""
Blender side of measure_mini.py, prepare_mini.py, and compare_minis.py. Runs
inside Blender.

Not meant to be run directly. The scripts above find Blender, start it in
the background with this file, and pass a JSON job after "--".
"""

import json
import math
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

TILE_WIDTH = 640
TILE_HEIGHT = 720
RULER_WIDTH = 1000
RULER_HEIGHT = 1400
THICKNESS_SAMPLES = 40000
TOO_THIN_SHARE = 0.02

# Direction from the model toward the camera. The model faces -Y, so the
# character's own left is +X.
VIEWS = {
    "front": (0, -1, 0.1),
    "back": (0, 1, 0.1),
    "character's left": (1, 0, 0.1),
    "character's right": (-1, 0, 0.1),
    "three-quarter": (0.7, -0.8, 0.35),
    "underneath": (0, -0.02, -1),
}


def say(text):
    print("MINI " + text)


def load_mesh(path):
    """Import a model file and return it as one mesh object."""
    before = set(bpy.data.objects)
    suffix = path.lower().rsplit(".", 1)[-1]
    if suffix == "stl":
        bpy.ops.wm.stl_import(filepath=path)
    elif suffix in ("glb", "gltf"):
        bpy.ops.import_scene.gltf(filepath=path)
    elif suffix == "obj":
        bpy.ops.wm.obj_import(filepath=path)
    else:
        raise SystemExit(f"MINI ERROR Unsupported file type: .{suffix}")

    meshes = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
    if not meshes:
        raise SystemExit("MINI ERROR No 3D model found in the file")
    bpy.ops.object.select_all(action="DESELECT")
    for mesh in meshes:
        mesh.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active
    bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return obj


def get_points(obj):
    points = np.empty(len(obj.data.vertices) * 3)
    obj.data.vertices.foreach_get("co", points)
    return points.reshape(-1, 3)


def set_points(obj, points):
    obj.data.vertices.foreach_set("co", points.ravel())
    obj.data.update()


def weld(obj):
    """Merge points that sit in the same place, so the surface is joined up."""
    size = np.ptp(get_points(obj), axis=0).max()
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=size * 1e-7)
    bm.to_mesh(obj.data)
    bm.free()


def reduce_faces(obj, limit):
    count = len(obj.data.polygons)
    if count <= limit:
        return
    bpy.context.view_layer.objects.active = obj
    modifier = obj.modifiers.new("reduce", "DECIMATE")
    modifier.ratio = limit / count
    bpy.ops.object.modifier_apply(modifier="reduce")


def place(obj, height, turn, head_top=100):
    """Turn the model, scale it, center it, and stand it on the floor.

    height is the character's height. head_top is where the top of the head sits,
    as a percentage of the whole model's height.
    """
    points = get_points(obj)
    angle = math.radians(turn)
    cos, sin = math.cos(angle), math.sin(angle)
    x, y = points[:, 0].copy(), points[:, 1].copy()
    points[:, 0] = x * cos - y * sin
    points[:, 1] = x * sin + y * cos
    if height:
        points *= height / (np.ptp(points[:, 2]) * head_top / 100)
    low, high = points.min(0), points.max(0)
    points -= [(low[0] + high[0]) / 2, (low[1] + high[1]) / 2, low[2]]
    set_points(obj, points)


def count_pieces(obj):
    count = len(obj.data.vertices)
    edges = np.empty(len(obj.data.edges) * 2, dtype=np.int64)
    obj.data.edges.foreach_get("vertices", edges)
    a, b = edges.reshape(-1, 2).T
    label = np.arange(count)
    while True:
        lowest = np.minimum(label[a], label[b])
        new = label.copy()
        np.minimum.at(new, a, lowest)
        np.minimum.at(new, b, lowest)
        new = new[new]
        if np.array_equal(new, label):
            return len(np.unique(label))
        label = new


def describe(center, size):
    """Put a point into words: how high up, and which side of the figure."""
    across = "middle"
    if abs(center[0]) > size[0] * 0.15:
        across = "character's left" if center[0] > 0 else "character's right"
    depth = ""
    if abs(center[1]) > size[1] * 0.15:
        depth = ", back" if center[1] > 0 else ", front"
    return f"{center[2]:.0f} mm up, {across}{depth}"


def measure(obj, min_thickness):
    points = get_points(obj)
    size = np.ptp(points, axis=0)
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.normal_update()
    bm.faces.ensure_lookup_table()
    open_edges = sum(len(edge.link_faces) != 2 for edge in bm.edges)
    tree = BVHTree.FromBMesh(bm)

    areas = np.array([face.calc_area() for face in bm.faces])
    picks = np.random.default_rng(1).choice(
        len(areas), THICKNESS_SAMPLES, p=areas / areas.sum()
    )
    nudge = size[2] * 2e-4
    thickness, centers = [], []
    for index in picks:
        face = bm.faces[int(index)]
        center = face.calc_center_median()
        hit, normal, _, distance = tree.ray_cast(
            center - face.normal * nudge, -face.normal
        )
        # Only count walls: the far side has to face roughly the other way.
        if hit and normal.dot(face.normal) < -0.8:
            thickness.append(distance + nudge)
            centers.append(center[:])
    thickness, centers = np.array(thickness), np.array(centers)
    thin = thickness < min_thickness

    spots = []
    if thin.any():
        cell = size[2] / 10
        cells, counts = np.unique(
            np.round(centers[thin] / cell).astype(int), axis=0, return_counts=True
        )
        for index in np.argsort(-counts):
            words = describe(cells[index] * cell, size)
            if words not in spots:
                spots.append(words)
            if len(spots) == 5:
                break

    floor = points[points[:, 2] < size[2] * 0.01]
    result = {
        "size": size,
        "faces": len(obj.data.polygons),
        "volume": bm.calc_volume(),
        "open_edges": open_edges,
        "pieces": count_pieces(obj),
        "thinnest": float(np.percentile(thickness, 1)) if len(thickness) else 0.0,
        "thin_share": float(thin.mean()) if len(thickness) else 0.0,
        "thin_spots": spots,
        "floor_width": float(np.ptp(floor[:, 0])),
        "floor_depth": float(np.ptp(floor[:, 1])),
    }
    bm.free()
    return result


def report(name, result, min_thickness):
    size = result["size"]
    say(f"{name}")
    say(f"  Size: {size[0]:.1f} wide x {size[1]:.1f} deep x {size[2]:.1f} tall (mm)")
    say(f"  Faces: {result['faces']:,}   Volume: {result['volume']:.0f} cubic mm")
    say(
        f"  Touches the floor across {result['floor_width']:.1f} x "
        f"{result['floor_depth']:.1f} mm"
    )
    say(
        f"  Thinnest 1%: {result['thinnest']:.2f} mm   Under {min_thickness} mm: "
        f"{result['thin_share'] * 100:.0f}% of the surface"
    )
    for spot in result["thin_spots"]:
        say(f"    thin near: {spot}")


def problems(result):
    found = []
    if result["open_edges"]:
        found.append(
            f"The surface has holes or bad joins ({result['open_edges']} edges)"
        )
    if result["pieces"] != 1:
        found.append(
            f"The model is {result['pieces']} separate pieces or has sealed "
            "hollows inside, instead of one solid piece"
        )
    return found


def setup_camera():
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    shading = scene.display.shading
    shading.light = "STUDIO"
    shading.color_type = "SINGLE"
    shading.single_color = (0.62, 0.64, 0.67)
    shading.show_cavity = True
    shading.cavity_type = "BOTH"
    world = bpy.data.worlds.new("backdrop")
    world.color = (0.03, 0.03, 0.03)
    scene.world = world
    shading.background_type = "WORLD"
    scene.render.resolution_x = TILE_WIDTH
    scene.render.resolution_y = TILE_HEIGHT
    camera = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    camera.data.type = "ORTHO"
    camera.data.clip_end = 10000
    scene.collection.objects.link(camera)
    scene.camera = camera
    return camera


def render_view(camera, size, view, temp_path):
    direction = Vector(VIEWS[view]).normalized()
    camera.data.ortho_scale = float(max(size)) * 1.15
    return render_from(camera, direction, size, temp_path)


def render_from(camera, direction, size, temp_path):
    largest = float(max(size))
    camera.location = Vector((0, 0, size[2] / 2)) + direction * largest * 4
    camera.rotation_euler = (-direction).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.render.filepath = temp_path
    bpy.ops.render.render(write_still=True)
    image = bpy.data.images.load(temp_path, check_existing=False)
    pixels = np.array(image.pixels[:]).reshape(image.size[1], image.size[0], 4)
    bpy.data.images.remove(image)
    return pixels


def save_sheet(rows, path):
    """Save rows of tiles as one picture. Blender stores images bottom row first."""
    sheet = np.concatenate([np.concatenate(row, axis=1) for row in rows[::-1]], axis=0)
    height, width = sheet.shape[:2]
    image = bpy.data.images.new("sheet", width, height)
    image.pixels = sheet.ravel()
    image.filepath_raw = path
    image.file_format = "PNG"
    image.save()


def add_ruler(size, reach):
    """Draw a line behind the model at every 1% of its height, labeled every 5%."""
    objects = bpy.context.scene.collection.objects
    for percent in range(0, 101):
        z = size[2] * percent / 100
        major = percent % 5 == 0
        half = size[2] * (0.0012 if major else 0.0004)
        depth = float(max(size))
        for turned in (False, True):
            corners = [(-reach, depth, z - half), (reach, depth, z - half),
                       (reach, depth, z + half), (-reach, depth, z + half)]
            if turned:
                corners = [(-y, x, height) for x, y, height in corners]
            mesh = bpy.data.meshes.new("line")
            mesh.from_pydata(corners, [], [(0, 1, 2, 3)])
            line = bpy.data.objects.new("line", mesh)
            objects.link(line)
            if major:
                text = bpy.data.curves.new("label", "FONT")
                text.body = str(percent)
                text.size = size[2] * 0.03
                label = bpy.data.objects.new("label", text)
                label.location = (-reach * 0.98, depth * 0.99, z + half * 2)
                label.rotation_euler = (math.pi / 2, 0, 0)
                if turned:
                    label.location = (-depth * 0.99, -reach * 0.98, z + half * 2)
                    label.rotation_euler = (math.pi / 2, 0, math.pi / 2)
                objects.link(label)


def ruler(job):
    obj = load_mesh(job["model"])
    place(obj, 100, job["turn"])
    size = np.ptp(get_points(obj), axis=0)

    camera = setup_camera()
    render = bpy.context.scene.render
    render.resolution_x, render.resolution_y = RULER_WIDTH, RULER_HEIGHT
    # Fit the taller of the model's height and its width at the tile's shape.
    span = float(max(size[2], max(size[0], size[1]) * RULER_HEIGHT / RULER_WIDTH))
    camera.data.ortho_scale = span * 1.15
    add_ruler(size, camera.data.ortho_scale * RULER_WIDTH / RULER_HEIGHT / 2)
    tiles = []
    # Level views, so a line behind the model matches the height in front of it.
    for direction in (Vector((0, -1, 0)), Vector((1, 0, 0))):
        tiles.append(render_from(camera, direction, size, job["temp"]))
    save_sheet([tiles], job["output"])
    say(f"Picture: {job['output']}")
    say("  left: front   right: character's left side")
    say("  lines: every 1% of the model's full height, labeled every 5%")
    say("DONE")


def prepare(job):
    obj = load_mesh(job["model"])
    weld(obj)
    reduce_faces(obj, job["faces"])
    place(obj, job["height"], job["turn"], job["head_top"])
    result = measure(obj, job["min_thickness"])

    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.wm.stl_export(filepath=job["output"], export_selected_objects=True)

    camera = setup_camera()
    tiles = [render_view(camera, result["size"], v, job["temp"]) for v in VIEWS]
    save_sheet([tiles[:3], tiles[3:]], job["views"])

    report(job["output"], result, job["min_thickness"])
    say(f"  Character height: {job['height']:.1f} mm to the top of the head")
    say(f"  Views: {job['views']}")
    say("    top row: front, back, character's left")
    say("    bottom row: character's right, three-quarter, underneath")
    for problem in problems(result):
        say(f"PROBLEM {problem}")
    if result["thin_share"] > TOO_THIN_SHARE:
        say(f"NOTE Some parts are under {job['min_thickness']} mm and may not print well")
    say("DONE")


def compare(job):
    models = []
    for path in (job["first"], job["second"]):
        obj = load_mesh(path)
        weld(obj)
        place(obj, None, 0)
        models.append((path, obj, measure(obj, job["min_thickness"])))

    camera = setup_camera()
    size = np.maximum(models[0][2]["size"], models[1][2]["size"])
    rows = []
    for view in ("front", "back", "character's left", "character's right"):
        row = []
        for _, shown, _ in models:
            for _, other, _ in models:
                other.hide_render = other is not shown
            row.append(render_view(camera, size, view, job["temp"]))
        rows.append(row)
    save_sheet(rows, job["output"])

    for path, _, result in models:
        report(path, result, job["min_thickness"])
        for problem in problems(result):
            say(f"  PROBLEM {problem}")
    say(f"Picture: {job['output']}")
    say("  left column: the first model   right column: the second model")
    say("  rows: front, back, character's left, character's right")
    say("DONE")


job = json.loads(sys.argv[sys.argv.index("--") + 1])
bpy.ops.wm.read_factory_settings(use_empty=True)
{"ruler": ruler, "prepare": prepare, "compare": compare}[job["action"]](job)
