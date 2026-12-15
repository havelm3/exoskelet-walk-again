"""Vytvoří samostatnou scénu pohonu CubeMars AKE90-8 KV35."""

from math import cos, radians, sin

import bpy
from mathutils import Euler


SCENE_NAME = "CubeMars AKE90-8 KV35"
COLLECTION_NAME = "Pohon | CubeMars AKE90-8 KV35"


def build():
    if SCENE_NAME in bpy.data.scenes:
        bpy.context.window.scene = bpy.data.scenes[SCENE_NAME]
        return

    scene = bpy.data.scenes.new(SCENE_NAME)
    bpy.context.window.scene = scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.length_unit = "MILLIMETERS"
    scene["Zdroj"] = "https://www.cubemars.com/product/ake90-8-kv35-quasi-direct-drive-actuator.html"
    scene["Model"] = "Přiložený kótovaný výkres. Závity nahrazeny hladkými otvory."

    def material(name, color, metallic):
        mat = bpy.data.materials.new(name)
        mat.diffuse_color = (*color, 1)
        mat.use_nodes = True
        shader = mat.node_tree.nodes.get("Principled BSDF")
        shader.inputs["Base Color"].default_value = (*color, 1)
        shader.inputs["Metallic"].default_value = metallic
        return mat

    graphite = material("AKE | grafit", (0.09, 0.11, 0.14), 0.65)
    steel = material("AKE | příruba", (0.44, 0.49, 0.55), 0.85)

    def cylinder(name, diameter, bottom, top, mat=None, x=0, y=0, vertices=128):
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=vertices, radius=diameter / 2000, depth=(top - bottom) / 1000,
            location=(x / 1000, y / 1000, (top + bottom) / 2000),
        )
        obj = bpy.context.object
        obj.name = name
        if mat:
            obj.data.materials.append(mat)
        return obj

    def bore(part, diameter, bottom, top, x=0, y=0):
        tool = cylinder("Nástroj", diameter, bottom, top, x=x, y=y, vertices=48)
        bpy.context.view_layer.objects.active = part
        cut = part.modifiers.new("Otvor", "BOOLEAN")
        cut.object = tool
        bpy.ops.object.modifier_apply(modifier=cut.name)
        bpy.data.objects.remove(tool, do_unlink=True)

    def pattern(part, count, pcd, diameter, depth, face, phase=0):
        radius = pcd / 2
        for i in range(count):
            angle = radians(phase + 360 * i / count)
            bore(part, diameter, face - depth, face + 0.2,
                 radius * cos(angle), radius * sin(angle))

    # Kótované průměry a celková délka. Mezilehlé stupně jsou odměřené
    # orientačně z bočního pohledu, protože nemají vlastní podélnou kótu.
    body = cylinder("Tělo Ø107,5", 107.5, 0, 34.5, graphite)
    bore(body, 8, -0.2, 2)
    for i in range(8):
        angle = radians(45 * i)
        bore(body, 4, -0.2, 8, 36.75 * cos(angle), 36.75 * sin(angle))
    cylinder("Výstupní příruba Ø82", 82, 34.5, 42.55, graphite)
    pilot = cylinder("Středicí osazení Ø53", 53, 42.5, 43.5, steel)
    # Výstupní příruba s osazením tvoří jeden díl, aby otvory měly celou hloubku.
    flange = bpy.data.objects["Výstupní příruba Ø82"]
    bpy.context.view_layer.objects.active = flange
    union = flange.modifiers.new("Osazení", "BOOLEAN")
    union.operation = "UNION"
    union.object = pilot
    bpy.ops.object.modifier_apply(modifier=union.name)
    bpy.data.objects.remove(pilot, do_unlink=True)
    # PCD Ø40 je kótován pro M5. Stejnou kružnici pro Ø4 odvozujeme z pohledu.
    pattern(body, 6, 40, 5, 8, 8, phase=0)
    pattern(body, 3, 40, 4, 5, 5, phase=90)
    bore(flange, 6, 41.5, 43.7)
    scene["Rastry"] = "8×M4 / Ø73,5; 6×M5 / Ø40; 3×Ø4 / odvozeno Ø40"
    scene["Kóty"] = "Ø107,5 × 43,5 mm, příruba Ø82, osazení Ø53"
    parts = bpy.data.collections.new(COLLECTION_NAME)
    scene.collection.children.link(parts)
    for obj in list(scene.objects):
        previous_collections = list(obj.users_collection)
        parts.objects.link(obj)
        for collection in previous_collections:
            collection.objects.unlink(obj)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                space = area.spaces.active
                space.region_3d.view_distance = 0.24
                space.region_3d.view_location = (0, 0, 0.02)
                space.region_3d.view_rotation = Euler((radians(24), radians(-25), 0)).to_quaternion()
                space.shading.color_type = "MATERIAL"
                space.overlay.show_floor = False


if __name__ == "__main__":
    build()
