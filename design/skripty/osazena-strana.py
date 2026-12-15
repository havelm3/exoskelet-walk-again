"""Doplní koleno a plynulé stehenní a holenní spojky na stranu X+."""

from math import cos, pi, sin
from pathlib import Path
from runpy import run_path

import bpy
from mathutils import Euler, Vector


KNEE_CENTER = (0.185, 0.004, 0.469)


def rounded_bridge(name, mount, collection, stations, color, ankle_surface=None):
    """Sweep rounded cross sections in the joint's aligned local CAD frame, in mm."""
    vertices = []
    faces = []
    for index, (center, z, half_width, half_thickness) in enumerate(stations):
        corner_radius = 1.5
        for quadrant, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            for step in range(5):
                angle = (quadrant + step / 4) * pi / 2
                x = center.x + sx * (half_width - corner_radius) + corner_radius * cos(angle)
                y = center.y + sy * (half_thickness - corner_radius) + corner_radius * sin(angle)
                height = ankle_surface(x, y) if ankle_surface and index == len(stations) - 1 else z
                vertices.append((x / 1000, y / 1000, height / 1000))

    ring = 20
    faces.append(tuple(range(ring)))
    for section in range(len(stations) - 1):
        for j in range(ring):
            a = section * ring + j
            b = section * ring + (j + 1) % ring
            faces.append((a, a + ring, b + ring, b))
    side_face_end = len(faces)
    if ankle_surface:
        # Sample the centre too so the ankle end is made of defined planar triangles.
        center = stations[-1][0]
        apex = len(vertices)
        vertices.append((center.x / 1000, center.y / 1000, ankle_surface(center.x, center.y) / 1000))
        for i in range(ring):
            faces.append((apex, apex - ring + (i + 1) % ring, apex - ring + i))
    else:
        faces.append(tuple(reversed(range(len(vertices) - ring, len(vertices)))))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    for face in list(mesh.polygons)[1:side_face_end]:
        face.use_smooth = True
    bridge = bpy.data.objects.new(name, mesh)
    collection.objects.link(bridge)
    bridge.parent = mount
    bridge.color = color
    return bridge


def build_thigh_bridge(hip, knee, knee_flange, collection):
    top = Vector((0, -30, 0))
    knee_to_hip = hip.matrix_world.inverted() @ knee.matrix_world
    bottom = (knee_to_hip @ Vector((0, -0.0125, 0.042))) * 1000
    curve_start = top.z - 80
    curve_end = bottom.z + 58  # 100 mm above the knee axis
    if curve_start <= curve_end:
        raise ValueError("Mezi koncovými úseky stehna nezbývá prostor pro přechod.")
    sections = [(top.z, 0.0)]
    for i in range(65):
        t = i / 64
        blend = t**3 * (10 + t * (-15 + 6 * t))
        sections.append((curve_start + t * (curve_end - curve_start), blend))
    sections.append((bottom.z, 1.0))
    stations = []
    for z, blend in sections:
        center = top.lerp(bottom, blend)
        half_width = (32 - 2 * blend) / 2
        center_reinforcement = 5.6 * 4 * blend * (1 - blend)
        half_thickness = (8 - 3.2 * blend + center_reinforcement) / 2
        stations.append((center, z, half_width, half_thickness))

    bridge = rounded_bridge("Stehenní spojka X+ | plynulý most a příruba kolene",
                            hip, collection, stations, (0.94, 0.53, 0.18, 1))

    join = bridge.modifiers.new("Sloučit most a pevnou přírubu kolene", "BOOLEAN")
    join.operation = "UNION"
    join.solver = "EXACT"
    join.object = knee_flange
    bpy.context.view_layer.objects.active = bridge
    bpy.ops.object.modifier_apply(modifier=join.name)
    bpy.data.objects.remove(knee_flange, do_unlink=True)


def build_shin_bridge(knee, ankle, collection):
    """Tvar podle náčrtu, zakončený na vnějším povrchu samostatné reference."""
    to_ankle = ankle.matrix_world.inverted() @ knee.matrix_world
    to_knee = to_ankle.inverted()
    down = to_ankle.to_3x3() @ Vector((0, 0, -1))

    def ankle_surface(x, y):
        origin = to_ankle @ Vector((x / 1000, y / 1000, 0))
        hit, point, _, _ = ankle.ray_cast(origin, down)
        if not hit:
            raise ValueError(f"Chybí povrch kotníku pod bodem ({x:.2f}, {y:.2f}) mm.")
        return (to_knee @ point).z * 1000

    top = Vector((0, -30, 0))
    target_xy = ankle.matrix_world.translation + Vector((0.027, 0, 0))
    bottom = (knee.matrix_world.inverted() @ target_xy) * 1000
    bottom.z = ankle_surface(bottom.x, bottom.y)
    upper_pad, lower_pad = 60, 8
    ease_in, ease_out = 72, 34
    span = top.z - upper_pad - (bottom.z + lower_pad)
    if span <= ease_in + ease_out:
        raise ValueError("Mezi úchyty holeně nezbývá prostor pro šikmý úsek.")

    def ramp_distance(d, length):
        u = d / length
        return length * (u**3 - u**4 / 2)

    travel = span - (ease_in + ease_out) / 2
    sections = [(top.z, 0.0)]
    for i in range(65):
        distance = span * i / 64
        if distance < ease_in:
            offset = ramp_distance(distance, ease_in)
        elif distance > span - ease_out:
            offset = travel - ramp_distance(span - distance, ease_out)
        else:
            offset = distance - ease_in / 2
        sections.append((top.z - upper_pad - distance, offset / travel))
    sections.append((bottom.z, 1.0))
    stations = []
    for z, blend in sections:
        center = top.lerp(bottom, blend)
        width = 32 - 6 * blend
        thickness = 8 + blend + 3.5 * 4 * blend * (1 - blend)
        stations.append((center, z, width / 2, thickness / 2))
    rounded_bridge("Holenní spojka X+ | koleno ke kotníku", knee, collection,
                   stations, (0.92, 0.67, 0.26, 1), ankle_surface)


def build(integrated=True, save=True, low_profile=True, output_path=None,thigh_y=None, upper_inset=0,upper_strap_angle=0):
    scene = bpy.context.scene
    scene.frame_set(1)
    scene.name = "Exoskelet | mechanismus X+ a reference X−"
    hip = scene.objects["Počátek CAD a osa kyčle X+"]
    knee = hip.copy()
    knee.name = "Počátek CAD a osa kolene X+"
    knee.location = KNEE_CENTER
    scene.collection.children["AKE90-8 | pohon a osa"].objects.link(knee)

    knee_parts = {}
    for source in list(hip.children):
        obj = source.copy()
        obj.name = f"Koleno X+ | {source.name}"
        obj.parent = knee
        source.users_collection[0].objects.link(obj)
        knee_parts[source.name] = obj
    # Remove the two obsolete rectangular end pieces only after cloning the knee.
    bpy.data.objects.remove(knee_parts["Obálka nosné konzoly k tuhému rámu pánve"], do_unlink=True)
    bpy.data.objects.remove(scene.objects["Obálka spojky adaptéru ke stehennímu profilu"], do_unlink=True)
    knee_flange = knee_parts["Pevná příruba Ø94 / Ø60 | 8 × Ø4,5 na Ø73,5"]
    bpy.data.objects.remove(knee_parts["Obálka spojky adaptéru ke stehennímu profilu"], do_unlink=True)

    for label in ("Koleno", "Holenní kryt"):
        scene.objects[f"{label} | X+"].hide_set(True)
    bpy.context.view_layer.update()

    links = bpy.data.collections.new("X+ | odkryté spojení rámu")
    scene.collection.children.link(links)

    ankle_reference = scene.objects["Kotníkový díl | X+"]
    if integrated:
        integration = run_path(str(Path(__file__).with_name("integrace_iko.py")))
        system = integration["mechanism"](scene, hip, knee, links,low_profile,thigh_y=thigh_y,upper_inset=upper_inset)
        thigh, shin = system["links"][:2]
    else:
        build_thigh_bridge(hip, knee, knee_flange, links)
        build_shin_bridge(knee, ankle_reference, links)
        thigh = scene.objects["Stehenní spojka X+ | plynulý most a příruba kolene"]
        shin = scene.objects["Holenní spojka X+ | koleno ke kotníku"]
    ankle_module = run_path(str(Path(__file__).with_name("kotnik_stavitelny.py")))
    ankle_module["build_ankle"](scene, shin,
                                ankle_reference, scene.objects["Opora chodidla | X+"])
    guard = run_path(str(Path(__file__).with_name("stehno_chranic.py")))
    if thigh_y is not None:
        centre=hip.matrix_world.translation.copy()*1000
        guard["use_sagittal_profile"](lambda z:thigh_y(z+centre.z)-centre.y,upper_inset)
    belt_module=(run_path(str(Path(__file__).with_name("pasove_upinky.py")))
                 if integrated and (output_path is None or thigh_y is not None) else None)
    guard["build_guard"](scene, hip, thigh,ankle_module,belt_module,upper_strap_angle)
    sensors = run_path(str(Path(__file__).with_name("senzory_vlozka.py")))
    if integrated:
        integration["finish"](scene, system, ankle_module, guard, sensors)
        if belt_module:
            for below_knee in (False,True):
                belt_module["shank_strap"](scene,shin,system["joints"][1]["move"],ankle_module,
                                           guard,integration["attach"],below_knee)
            bpy.data.objects.remove(scene.objects["Přední opěra a holenní manžeta | X+"],do_unlink=True)
        if low_profile and (output_path is None or thigh_y is not None):
            run_path(str(Path(__file__).with_name("dorazy_iko.py")))["install"](scene,integration)
            scene.name = "Exoskelet | přímé nosiče X+ a reference X−"
            if thigh_y is not None:
                scene.name="Studie | čelní esíčko a přímý boční průběh"
                scene["Přímý boční průběh stehna X+"]=True
                if upper_inset:
                    scene.name="Studie | kratší horní stehenní konzola"
                    scene["Přiblížení horního sedla [mm]"]=upper_inset
    else:
        sensors["build_sensor_system"](scene, ankle_module, guard)

    bpy.ops.object.select_all(action="DESELECT")
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                view = area.spaces.active.region_3d
                view.view_location = (0, 0, 0.57)
                view.view_rotation = Euler((1.36, 0, 0.28)).to_quaternion()
                view.view_distance = 1.65
                view.view_perspective = "ORTHO"
    bpy.context.preferences.filepaths.save_version = 0
    if save:
        out=output_path if output_path is not None else Path(__file__).resolve().parents[1] / "hlavni-model" / (Path(__file__).stem + ".blend")
        bpy.ops.wm.save_as_mainfile(filepath=str(out))


if __name__ == "__main__":
    run_path(str(Path(__file__).with_name("hlavni_oboustranna.py")))["build"]()
