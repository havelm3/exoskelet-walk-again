"""V Blenderu ověří opravené zahloubení a osy děr v uložené jednostranné sestavě."""

from math import cos, hypot, pi, radians, sin

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree


# Hole centres measured on the Y=-11 output face of the original assembled STEP, in mm.
STEP_XZ = (
    (19.998476, 0.246892), (9.785423, 17.442634), (-10.213053, 17.195742),
    (-19.998476, -0.246892), (-9.785423, -17.442634), (10.213053, -17.195742),
)


def verify(mount):
    adapter, = [obj for obj in mount.children if "Výstupní adaptér" in obj.name]
    blade, = [obj for obj in mount.children if "spojk" in obj.name.lower()]
    fixed_heads = [obj for obj in mount.children if "Hlava M4" in obj.name]
    heads = sorted((obj for obj in mount.children if "Hlava M5" in obj.name), key=lambda o: o.name)
    assert len(heads) == 6 and len(fixed_heads) == 8
    to_cad = mount.matrix_world.inverted()
    to_adapter = adapter.matrix_world.inverted() @ mount.matrix_world
    direction = to_adapter.to_3x3() @ Vector((0, 1, 0))

    def vertices(obj):
        transform = to_cad @ obj.matrix_world
        return [(transform @ v.co) * 1000 for v in obj.data.vertices]

    def surface_y(x, z):
        start = to_adapter @ (Vector((x, -40, z)) / 1000)
        hit, point, _, _ = adapter.ray_cast(start, direction)
        if hit:
            return (to_cad @ adapter.matrix_world @ point).y * 1000
        return None

    # Only faces crossing the projected head region can touch a screw.
    # The distal end of the smooth hip link has a deliberate lateral offset.
    blade_points = vertices(blade)
    nearby = []
    for face in blade.data.polygons:
        points = [blade_points[i] for i in face.vertices]
        if (min(v.z for v in points) <= 25 and max(v.z for v in points) >= -25
                and min(v.x for v in points) <= 25 and max(v.x for v in points) >= -25):
            nearby.extend(points)
    blade_top = max(v.y for v in nearby)
    for head, (x, z) in zip(heads, STEP_XZ):
        origin = (to_cad @ head.matrix_world.translation) * 1000
        assert hypot(origin.x - x, origin.z - z) < 0.001
        assert surface_y(x, z) is None
        assert surface_y(x + 2.7, z) is None
        for dx, dz in ((3.5, 0), (-3.5, 0), (0, 3.5), (0, -3.5)):
            assert abs(surface_y(x + dx, z + dz) + 20) < 0.001
        assert abs(surface_y(x + 4.7, z) + 26) < 0.001
        head_points = vertices(head)
        gap = min(v.y for v in head_points) - blade_top
        assert abs(gap - 1) < 0.001
        assert abs(max(v.y for v in head_points) + 20) < 0.001
        assert abs(max(hypot(v.x - x, v.z - z) for v in head_points) - 4.25) < 0.001
    print(f"{mount.name}: 6 os STEP, 6 průchozích děr, 6 sedel, vůle hlav ke spojce 1,00 mm")


def assert_connected_closed(obj):
    mesh = bmesh.new()
    mesh.from_mesh(obj.data)
    assert all(edge.is_manifold for edge in mesh.edges)
    mesh.verts.ensure_lookup_table()
    pending = [mesh.verts[0]]
    visited = set(pending)
    while pending:
        vertex = pending.pop()
        for edge in vertex.link_edges:
            neighbor = edge.other_vert(vertex)
            if neighbor not in visited:
                visited.add(neighbor)
                pending.append(neighbor)
    assert len(visited) == len(mesh.verts)
    mesh.free()


def verify_bridge(scene):
    bridge = scene.objects["Stehenní spojka X+ | plynulý most a příruba kolene"]
    assert_connected_closed(bridge)
    hip = scene.objects["Počátek CAD a osa kyčle X+"]
    knee = scene.objects["Počátek CAD a osa kolene X+"]

    def trace(mount, x, y, z, sign):
        to_bridge = bridge.matrix_world.inverted() @ mount.matrix_world
        start = to_bridge @ (Vector((x, y, z)) / 1000)
        direction = to_bridge.to_3x3() @ Vector((0, sign, 0))
        hit, point, _, _ = bridge.ray_cast(start, direction)
        if hit:
            return (to_bridge.inverted() @ point).y * 1000
        return None

    for z in (-5, -40, -75):
        assert abs(trace(hip, 0, 0, z, -1) + 26) < 0.001
        assert abs(trace(hip, 0, -50, z, 1) + 34) < 0.001
    for index in range(8):
        angle = pi * index / 4
        x, z = 36.75 * cos(angle), 36.75 * sin(angle)
        assert trace(knee, x, -40, z, 1) is None
        assert trace(knee, x + 2.2, -40, z, 1) is None
        assert abs(trace(knee, x + 2.4, -40, z, 1) + 15) < 0.001
        assert abs(trace(knee, x + 2.4, 0, z, -1) + 10) < 0.001
    for x in (0, 27, -27):
        assert trace(knee, x, -40, 0, 1) is None
    print("Most: jedna spojitá uzavřená síť, dosednutí na kyčli a 8 průchozích děr v kolenní přírubě")


def verify_shin(scene):
    shin = scene.objects["Holenní spojka X+ | koleno ke kotníku"]
    assert_connected_closed(shin)
    ankle = scene.objects["Kotníkový díl | X+"]
    to_ankle = ankle.matrix_world.inverted() @ shin.matrix_world
    down = to_ankle.to_3x3() @ Vector((0, 0, -1))
    end_faces = [f for f in shin.data.polygons if f.normal.z < -0.75 and f.center.z < -0.25]
    assert len(end_faces) == 20
    offsets = []
    for face in end_faces:
        corners = [shin.data.vertices[i].co for i in face.vertices]
        samples = [*corners, face.center]
        samples.extend((point + corners[i - 1]) / 2 for i, point in enumerate(corners))
        for sample in samples:
            start = Vector((sample.x, sample.y, 0))
            hit, surface, _, _ = ankle.ray_cast(to_ankle @ start, down)
            assert hit
            offsets.append(1000 * (sample.z - (to_ankle.inverted() @ surface).z))
    print(f"Holenní spojka: 1 uzavřená síť, odchylka na vzorcích konce {min(offsets):.3f} až {max(offsets):.3f} mm")
    assert max(map(abs, offsets)) < 0.1


def verify_ankle(scene):
    frame = scene.objects["Kotník X+ | nastavení délky"]
    rail = scene.objects["Výsuvná lišta | 5 děr a oko kotníku"]
    sleeve = scene.objects["Pouzdro | vedení lišty a objímka holeně"]
    stirrup = scene.objects["Patní třmen | vidlice a ohnuté rameno"]
    hinge = scene.objects["Kotník X+ | osa pasivního kloubu"]
    for obj in (sleeve, rail, stirrup, scene.objects["Opora obuvi | pracovní deska 250 × 98"]):
        assert_connected_closed(obj)
    assert (frame.matrix_world.translation - Vector((0.177, 0.020817, 0))).length < 0.00001
    axis = Vector((1, 0, 0))

    def trace_x(obj, z, y=0, start=-20):
        world_origin = frame.matrix_world @ (Vector((start, y, z)) / 1000)
        local = obj.matrix_world.inverted()
        return obj.ray_cast(local @ world_origin, local.to_3x3() @ axis)[0]

    def tree(obj):
        return BVHTree.FromPolygons([obj.matrix_world @ v.co for v in obj.data.vertices],
                                    [tuple(face.vertices) for face in obj.data.polygons])

    original = frame["Poloha"]
    original_angle = hinge.rotation_euler.x
    sleeve_tree = tree(sleeve)
    for index in range(5):
        frame["Poloha"] = index
        frame.update_tag()
        bpy.context.view_layer.update()
        offset = (2 - index) * 8
        height = hinge.matrix_world.translation.z * 1000
        assert abs(height - (73 + offset)) < 0.001
        assert abs(hinge.matrix_world.translation.x - frame.matrix_world.translation.x) < 1e-6
        assert abs(hinge.matrix_world.translation.y - frame.matrix_world.translation.y) < 1e-6
        assert not trace_x(sleeve, 117, 2.55) and trace_x(sleeve, 117, 2.7)
        assert not trace_x(rail, 117, 2.55) and trace_x(rail, 117, 2.7)
        assert not trace_x(rail, height, 4.05) and trace_x(rail, height, 4.2)
        assert not trace_x(stirrup, height, 4.05) and trace_x(stirrup, height, 4.2)
        rail_top = max((rail.matrix_world @ p.co).z * 1000 for p in rail.data.vertices)
        sleeve_base = min((sleeve.matrix_world @ p.co).z * 1000 for p in sleeve.data.vertices)
        assert abs(rail_top - sleeve_base - (36 + offset)) < 0.001
        fork_top = max((stirrup.matrix_world @ p.co).z * 1000 for p in stirrup.data.vertices)
        assert sleeve_base - fork_top >= 5.99
        rail_tree = tree(rail)
        assert not sleeve_tree.overlap(rail_tree)
        for angle in (-10, 0, 10):
            hinge.rotation_euler.x = radians(angle)
            bpy.context.view_layer.update()
            fork_tree = tree(stirrup)
            assert not fork_tree.overlap(rail_tree) and not fork_tree.overlap(sleeve_tree)
        hinge.rotation_euler.x = 0
        bpy.context.view_layer.update()
        print(f"Poloha {index}: Z čepu {height:.1f} mm, zasunutí {rail_top - sleeve_base:.1f} mm")
    frame["Poloha"] = original
    frame.update_tag()
    hinge.rotation_euler.x = original_angle
    bpy.context.view_layer.update()


def verify_flat_face(collection):
    cover = collection.objects["Plášť X+ | vnitřní díl s okny"]
    expected_x = lambda z: 5.0 + 0.337 * (z + 109)
    normal_scale = hypot(1, 0.337)

    def center_y(z):
        t = min(1, max(0, (-80 - z)/175))
        return -28*t**3*(10 + t*(-15 + 6*t))

    def sample(y, z, direction=1):
        start = Vector(((-100 if direction > 0 else 120)/1000, y/1000, z/1000))
        hit, p, _, _ = cover.ray_cast(start, Vector((direction, 0, 0)))
        return 1000*p.x if hit else None

    errors = []
    for z in (-261.9, *range(-260,-85,2), -85.1):
        for offset in (-29.9, -23, -15, 0, 15, 23, 29.9):
            y = center_y(z) + offset
            if any(abs(y-center_y(h)) < 6.1 and abs(z-h) < 23.1 for h in (-109, -239)):
                continue
            if any(hypot(y-center_y(h)-18,z-h-7) < 3.3 for h in (-109, -239)):
                continue
            x = sample(y,z)
            assert x is not None
            errors.append(abs(x-expected_x(z))/normal_scale)
    assert max(errors) < 0.005
    for h in (-109, -239):
        for dz in (-22.8, 0, 22.8):
            for dy in (-5.8, 0, 5.8):
                assert sample(center_y(h)+dy, h+dz) is None
        # Away from bores/bosses, 2.5 mm normal wall thickness.
        y = center_y(h) - 20
        assert abs((sample(y,h,-1)-sample(y,h))/normal_scale - 2.5) < 0.005
    recesses = []
    for tag in ("horní", "dolní"):
        screw = collection.objects[f"Šroub víka M3 | {tag} -1"]
        recess = min((v.co.x*1000 - expected_x(v.co.z*1000))/normal_scale for v in screw.data.vertices)
        assert recess > 0.4
        recesses.append(recess)
    print(f"Rovná plocha: {len(errors)} bodů, odchylka max. {max(errors):.5f} mm, "
          f"nejmenší zapuštění hlavy M3 {min(recesses):.2f} mm.")


def verify_guard(scene):
    collection = bpy.data.collections["X+ | dělený chránič stehna"]
    root = collection.objects["Chránič stehna X+ | rozložení"]
    covers = [obj for obj in collection.objects if obj.name.startswith("Plášť X+")]
    jaws = [obj for obj in collection.objects if obj.name.startswith("Objímka stehna |")]
    for obj in collection.objects:
        if obj.type == "MESH":
            assert_connected_closed(obj)

    def tree(obj, transform=None):
        obj.data.calc_loop_triangles()
        matrix = obj.matrix_world if transform is None else transform
        return BVHTree.FromPolygons([matrix @ v.co for v in obj.data.vertices],
                                    [triangle.vertices[:] for triangle in obj.data.loop_triangles],
                                    all_triangles=True)

    fixed = {}
    for joint in ("kyčle", "kolene"):
        mount = scene.objects[f"Počátek CAD a osa {joint} X+"]
        for obj in mount.children:
            if obj.instance_type == "COLLECTION":
                for part in obj.instance_collection.all_objects:
                    if part.type == "MESH":
                        fixed[joint + part.name] = tree(part, obj.matrix_world @ part.matrix_world)
            if obj.type == "MESH" and "Osa kyčle" not in obj.name:
                fixed[obj.name] = tree(obj)
    for obj in collection.objects:
        if obj.name.startswith("Svěrný šroub M4"):
            fixed[obj.name] = tree(obj)
    jaw_trees = {obj.name: tree(obj) for obj in jaws}
    original = root["Rozložení"]
    straps = [obj for obj in collection.objects if obj.name.startswith("Stehenní pás 25 mm")]
    spacer = collection.objects["Horní pás | odnímatelná distanční konzola s okem"]
    screws = [obj for obj in collection.objects if obj.name.startswith("Šroub konzoly M4")]
    assert len(screws) == 2
    stages = (0, 0.05, 0.10, 0.12, 0.17, 0.24, 0.31, 0.38)
    for level in (*stages, *(0.38 + 0.62*mm/85 for mm in (1, 2, 5, 10, 20, 35, 55, 85))):
        mm = 85 * max(0, (level - 0.38) / 0.62)
        root["Rozložení"] = level
        root.update_tag()
        bpy.context.view_layer.update()
        trees = [tree(obj) for obj in covers]
        spacer_tree = tree(spacer)
        bracket_screws = [tree(obj) for obj in screws]
        spacer_offset = max(0, min(1, (level-0.10)/0.28)) * 72
        assert abs((root.matrix_world.translation.y-spacer.matrix_world.translation.y)*1000 - spacer_offset) < 0.001
        assert all(not spacer_tree.overlap(shell) for shell in trees)
        assert all(not screw.overlap(shell) for screw in bracket_screws for shell in trees)
        if spacer_offset > 0.01:
            assert all(not spacer_tree.overlap(jaw) for jaw in jaw_trees.values())
        assert not trees[0].overlap(trees[1])
        for obj, moving in zip(covers, trees):
            assert abs(abs(obj.matrix_world.translation.x - root.matrix_world.translation.x)*1000 - mm) < 0.001
            targets = fixed if mm == 0 else fixed | jaw_trees
            for name, other in targets.items():
                assert not moving.overlap(other), f"{mm:g} mm: {obj.name} × {name}"
        if level == 0:
            for strap in straps:
                strap_tree = tree(strap)
                tag = strap.name.rsplit(" | ", 1)[1]
                pad = tree(collection.objects["Polstrování pásu | " + tag])
                assert not pad.overlap(strap_tree)
                assert not any(strap_tree.overlap(solid) for solid in
                               (*trees, *jaw_trees.values(), spacer_tree, *bracket_screws))
    root["Rozložení"] = original
    root.update_tag()
    bpy.context.view_layer.update()
    verify_flat_face(collection)
    # Check that the spacer lies against the tongue and both eyes align with the pilots.
    tab = collection.objects["Objímka stehna | horní vnitřní s jazýčkem"]
    for screw in screws:
        local_origin = root.matrix_world.inverted() @ screw.matrix_world.translation
        for geometry, radius in ((spacer, 2.25), (tab, 1.65)):
            for dx, expected in ((radius-0.10, False), (radius+0.10, True)):
                origin = local_origin + Vector((dx/1000, -0.025, 0))
                assert bool(geometry.ray_cast(origin, Vector((0,1,0)))[0]) == expected
        for geometry, direction in ((spacer, -1), (tab, 1)):
            origin = local_origin + Vector((0, 0.006 - direction*0.0002, 0.003))
            hit, surface, _, _ = geometry.ray_cast(origin, Vector((0,direction,0)))
            assert hit and abs(surface.y - local_origin.y - 0.006) < 1e-6
    # Validate that the key can reach each M3 head along its axis from the exposed face.
    for screw in collection.objects:
        if not screw.name.startswith("Šroub víka M3"):
            continue
        side = 1 if screw.name.endswith("+1") else -1
        vertices = [screw.matrix_world @ p.co for p in screw.data.vertices]
        peak = max(p.x * side for p in vertices)
        end = [p for p in vertices if abs(p.x * side - peak) < 1e-6]
        tip = Vector((side * peak, (min(p.y for p in end) + max(p.y for p in end))/2,
                      (min(p.z for p in end) + max(p.z for p in end))/2))
        direction = Vector((-side, 0, 0))
        for dy, dz in ((0, 0), (1.4, 0), (-1.4, 0), (0, 1.4), (0, -1.4)):
            origin = tip - 0.040 * direction + Vector((0, dy/1000, dz/1000))
            for cover in covers:
                assert not tree(cover).ray_cast(origin, direction, 0.040)[0]
    centres = {}
    for tag in ("horní", "dolní"):
        belt = collection.objects[f"Stehenní pás 25 mm | {tag}"]
        xyz = [1000*(belt.matrix_world @ p.co) for p in belt.data.vertices]
        lower = Vector([min(p[k] for p in xyz) for k in range(3)])
        upper = Vector([max(p[k] for p in xyz) for k in range(3)])
        centres[tag] = (upper + lower)/2
        eye_x, eye_y, z = (Vector((upper.x-0.8, centres[tag].y, centres[tag].z))
                           - root.matrix_world.translation*1000)
        eye = spacer if tag == "horní" else collection.objects["Objímka stehna | dolní vnitřní a oko"]
        for dz in (-13.9, 0, 13.9):
            for dx in (-2.9, 0, 2.9):
                origin = Vector(((eye_x + dx)/1000, (eye_y - 6)/1000, (z + dz)/1000))
                assert not eye.ray_cast(origin, Vector((0, 1, 0)))[0]
        for dz in (-15, 15):
            origin = Vector((eye_x/1000, (eye_y - 6)/1000, (z + dz)/1000))
            assert eye.ray_cast(origin, Vector((0, 1, 0)))[0]
    delta = centres["horní"] - centres["dolní"]
    axis = (scene.objects["Počátek CAD a osa kyčle X+"].matrix_world.translation -
            scene.objects["Počátek CAD a osa kolene X+"].matrix_world.translation)
    assert (delta - axis * (delta.z / axis.z)).length < 0.001
    print("Středy pásů nahoře/dole [mm]:", [tuple(round(c,3) for c in p) for p in centres.values()])
    print("Chránič stehna: 16 poloh postupného sejmutí šroubů, konzoly a vík.")


if __name__ == "__main__":
    scene = bpy.context.scene
    scene.frame_set(1)
    for joint in ("kyčle", "kolene"):
        verify(scene.objects[f"Počátek CAD a osa {joint} X+"])
    verify_bridge(scene)
    verify_shin(scene)
    verify_ankle(scene)
    verify_guard(scene)
