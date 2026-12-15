"""Rozdělí dodanou referenční síť podle viditelných oblastí v čelním pohledu."""

from collections import defaultdict
from pathlib import Path

import bpy
from mathutils import Quaternion, Vector


ROOT = Path(__file__).resolve().parents[2]
SCALE = 0.60


def region(point):
    # Coordinates of the orthographic review image, before reference scaling.
    x = abs(point.x) * (650 / 2.2)
    row = 325 - (point.z - 0.95) * (650 / 2.2)
    if row < 172 or (row < 228 and x < 82):
        return "Pánev"
    if row < 225:
        return "Kyčel"
    if row < 350:
        if x < 88 and 235 < row < 358:
            return "Stehenní manžety"
        return "Stehenní kryt"
    if row < 403:
        return "Koleno"
    if row < 520:
        if x < 86 and row < 460:
            return "Přední opěra a holenní manžeta"
        return "Holenní kryt"
    if row < 580:
        return "Kotníkový díl"
    return "Opora chodidla"


def build():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    bpy.ops.import_scene.gltf(filepath=str(ROOT / "model/reference-detail-shaded.glb"))
    source, = [obj for obj in bpy.context.selected_objects if obj.type == "MESH"]
    mesh = source.data
    points = [source.matrix_world @ vertex.co for vertex in mesh.vertices]
    regions = defaultdict(list)
    for face in mesh.polygons:
        a, b, c = face.vertices
        center = (points[a] + points[b] + points[c]) / 3
        label = region(center)
        side = 0 if label == "Pánev" else (1 if center.x > 0 else -1)
        regions[label, side].append(face)

    scene = bpy.context.scene
    groups = {}
    for side, name in ((0, "Pánev"), (-1, "Strana X−"), (1, "Strana X+")):
        groups[side] = bpy.data.collections.new(name)
        scene.collection.children.link(groups[side])

    for (label, side), faces in sorted(regions.items()):
        indices = sorted({index for face in faces for index in face.vertices})
        local_index = {index: i for i, index in enumerate(indices)}
        coords = [points[index] * SCALE for index in indices]
        pivot = sum(coords, Vector()) / len(coords)
        part = bpy.data.meshes.new(label)
        part.from_pydata(
            [point - pivot for point in coords], [],
            [[local_index[index] for index in face.vertices] for face in faces],
        )
        for material in mesh.materials:
            part.materials.append(material)
        for target_face, source_face in zip(part.polygons, faces):
            target_face.use_smooth = source_face.use_smooth
            target_face.material_index = source_face.material_index
        for source_layer in mesh.uv_layers:
            target_layer = part.uv_layers.new(name=source_layer.name, do_init=False)
            for target_face, source_face in zip(part.polygons, faces):
                for target_loop, source_loop in zip(target_face.loop_indices, source_face.loop_indices):
                    target_layer.uv[target_loop].vector = source_layer.uv[source_loop].vector
        obj = bpy.data.objects.new(label if not side else f"{label} | X{'+' if side > 0 else '−'}", part)
        groups[side].objects.link(obj)
        obj.location = pivot
        obj.keyframe_insert(data_path="location", frame=1)
        # Spread the vertical stack while pulling cuffs inward from the outer shells.
        inward = "manžet" in label
        obj.location += Vector((side * (0.015 if inward else 0.15), 0, (pivot.z - 0.55) * 0.50))
        obj.keyframe_insert(data_path="location", frame=40)

    assert sum(len(obj.data.polygons) for group in groups.values() for obj in group.objects) == len(mesh.polygons)
    print("Ověřeno:", sum(len(group.objects) for group in groups.values()), "objektů,", len(mesh.polygons), "trojúhelníků")
    bpy.data.objects.remove(source, do_unlink=True)
    bpy.data.meshes.remove(mesh)
    scene.name = "Rozpad dodané reference"
    scene.unit_settings.system = "METRIC"
    scene.frame_start = 1
    scene.frame_end = 40
    scene.frame_set(40)
    scene.timeline_markers.new("Složeno", frame=1)
    scene.timeline_markers.new("Rozpad", frame=40)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                view = area.spaces.active.region_3d
                view.view_location = (0, 0, 0.57)
                view.view_rotation = Quaternion((0.707107, 0.707107, 0, 0))
                view.view_distance = 2.4
                view.view_perspective = "ORTHO"
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "design/archiv/rozpad-reference.blend"))


if __name__ == "__main__":
    build()
