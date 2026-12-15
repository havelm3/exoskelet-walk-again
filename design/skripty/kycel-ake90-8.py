"""Osadí originální CAD pohonu a pracovní adaptéry na kyčel X+."""

from math import cos, pi, radians, sin, sqrt
from pathlib import Path

import bpy
from mathutils import Euler, Vector


ROOT = Path(__file__).resolve().parent.parent
CAD_COLLECTION = "Pohon | AKE90-8 | CAD CubeMars"
HIP_CENTER = (0.217, 0.032, 0.824)
FIXED = (0.16, 0.52, 0.86, 1)
MOVING = (0.96, 0.36, 0.10, 1)
AXIS = (0.82, 0.15, 0.70, 1)
STEEL = (0.28, 0.31, 0.34, 1)
# Phase of the six output bores on Y=-11 in the assembled CubeMars STEP.
OUTPUT_PHASE = radians(0.707311571)


def build():
    scene = bpy.context.scene
    scene.frame_set(1)
    scene.name = "Kyčel X+ | CAD AKE90-8 a adaptéry"
    scene["Stav"] = "Pracovní zástavba. Poloha osy a adaptéry vyžadují zaměření a ověření únosnosti."
    for label in ("Kyčel", "Stehenní kryt"):
        scene.objects[f"{label} | X+"].hide_set(True)

    def group(name):
        collection = bpy.data.collections.new(name)
        scene.collection.children.link(collection)
        return collection

    motor_group = group("AKE90-8 | pohon a osa")
    fixed_group = group("Pevné | příruba a uchycení k pánvi")
    moving_group = group("Pohyblivé | adaptér a stehenní rameno")

    mount = bpy.data.objects.new("Počátek CAD a osa kyčle X+", None)
    motor_group.objects.link(mount)
    mount.location = HIP_CENTER
    # Local CAD +Y points inward, so both negative-Y mounting faces face out.
    mount.rotation_euler.z = pi / 2
    mount.empty_display_type = "ARROWS"
    mount.empty_display_size = 0.045

    library = ROOT / "dily/ake90-8-kv35-cad.blend"
    with bpy.data.libraries.load(str(library), link=True) as (_, target):
        target.collections = [CAD_COLLECTION]
    cad = bpy.data.objects.new("AKE90-8 KV35 | originální STEP geometrie", None)
    cad.instance_type = "COLLECTION"
    cad.instance_collection = target.collections[0]
    cad.instance_collection.library.filepath = str(ROOT / "dily/ake90-8-kv35-cad.blend")
    motor_group.objects.link(cad)
    cad.parent = mount
    cad.empty_display_size = 0.008

    def place(obj, name, collection, color):
        for previous in list(obj.users_collection):
            previous.objects.unlink(obj)
        collection.objects.link(obj)
        obj.name = name
        obj.color = color
        obj.parent = mount
        return obj

    def cylinder(x, y, z, diameter, depth, vertices=96):
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=vertices, radius=diameter / 2000, depth=depth / 1000,
            location=(x / 1000, y / 1000, z / 1000), rotation=(pi / 2, 0, 0),
        )
        return bpy.context.object

    def box(name, center, size, collection, color):
        bpy.ops.mesh.primitive_cube_add(size=1, location=Vector(center) / 1000)
        obj = bpy.context.object
        obj.scale = Vector(size) / 1000
        return place(obj, name, collection, color)

    def bore(part, x, y, z, diameter, depth, vertices=96):
        cutter = cylinder(x, y, z, diameter, depth, vertices)
        modifier = part.modifiers.new("Úběr materiálu", "BOOLEAN")
        modifier.object = cutter
        modifier.operation = "DIFFERENCE"
        bpy.context.view_layer.objects.active = part
        bpy.ops.object.modifier_apply(modifier=modifier.name)
        bpy.data.objects.remove(cutter, do_unlink=True)

    def socket_head(name, x, seat_y, z, diameter, height, key, key_depth, collection):
        # Model only the head: shaft length and thread engagement are undetermined.
        top = seat_y - height
        head = cylinder(x, seat_y - height / 2, z, diameter, height)
        bore(head, x, top + (key_depth - 1) / 2, z, 2 * key / sqrt(3), key_depth + 1, 6)
        place(head, name, collection, STEEL)

    fixed = cylinder(0, -12.5, 0, 94, 5)
    bore(fixed, 0, -12.5, 0, 60, 10)
    for index in range(8):
        angle = index * pi / 4
        x, z = 36.75 * cos(angle), 36.75 * sin(angle)
        bore(fixed, x, -12.5, z, 4.5, 10)
        socket_head(f"Hlava M4 | pevná {index + 1}", x, -15, z, 7, 4, 3, 2, fixed_group)
    place(fixed, "Pevná příruba Ø94 / Ø60 | 8 × Ø4,5 na Ø73,5", fixed_group, FIXED)
    box("Obálka nosné konzoly k tuhému rámu pánve", (0, -12.5, 84), (30, 5, 82), fixed_group, FIXED)

    moving = cylinder(0, -18.5, 0, 54, 15)
    for index in range(6):
        angle = OUTPUT_PHASE + index * pi / 3
        x, z = 20 * cos(angle), 20 * sin(angle)
        bore(moving, x, -18.5, z, 5.5, 20)
        # Counterbore from the outer face Y=-26 to its flat seat at Y=-20.
        bore(moving, x, -23.5, z, 9, 7)
        socket_head(f"Hlava M5 | výstup {index + 1}", x, -20, z, 8.5, 5, 4, 2.5, moving_group)
    place(moving, "Výstupní adaptér Ø54 | 6 × Ø5,5 na Ø40", moving_group, MOVING)
    box("Obálka spojky adaptéru ke stehennímu profilu", (0, -30, -72),
        (32, 8, 144), moving_group, MOVING)

    axis = cylinder(0, -10, 0, 2.5, 168)
    place(axis, "Osa kyčle | CAD Y → světová X", motor_group, AXIS)
    axis.show_in_front = True
    axis.hide_render = True
    bpy.ops.object.select_all(action="DESELECT")
    for name in ("Pánev", "Strana X−", "Strana X+"):
        for obj in scene.collection.children[name].objects:
            obj.color = (0.38, 0.39, 0.40, 1)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                space = area.spaces.active
                space.shading.color_type = "OBJECT"
                region = space.region_3d
                region.view_location = HIP_CENTER
                region.view_rotation = Euler((1.24, 0, 0.93)).to_quaternion()
                region.view_distance = 0.68
                region.view_perspective = "ORTHO"

    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "archiv/kycel-ake90-8.blend"))


if __name__ == "__main__":
    build()
