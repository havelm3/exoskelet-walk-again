"""Doplní pracovní obálky do existující oboustranné zástavby pohonů."""

from pathlib import Path

import bpy


def collection(scene, name):
    result = bpy.data.collections.new(name)
    scene.collection.children.link(result)
    return result


def box(group, name, center_mm, size_mm, color, bevel_mm):
    bpy.ops.mesh.primitive_cube_add(size=1, location=[v / 1000 for v in center_mm])
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = [v / 1000 for v in size_mm]
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bevel = obj.modifiers.new("Zaoblení obálky", "BEVEL")
    bevel.width = bevel_mm / 1000
    bevel.segments = 3
    obj.modifiers.new("Normály", "WEIGHTED_NORMAL")
    obj.color = color
    for previous in list(obj.users_collection):
        previous.objects.unlink(obj)
    group.objects.link(obj)
    return obj


def build():
    scene = bpy.context.scene
    scene.name = "Oboustranný exoskelet | pracovní obálky"
    scene["Stav"] = "Pracovní geometrie podle reference. Rozměry vyžadují zaměření."
    axes = scene.collection.children["Mechanické osy"]
    frame = collection(scene, "Pánev a elektronika")
    cuffs = collection(scene, "Manžety")
    feet = collection(scene, "Kotníky a chodidla")
    metal = (0.13, 0.18, 0.24, 1)
    padding = (0.28, 0.33, 0.38, 1)
    box(frame, "Zádový pánevní rám", (0, -85, 1000), (350, 28, 185), metal, 12)
    box(frame, "Přední obálka pánevního pásu", (0, 85, 1000), (335, 24, 65), padding, 10)
    box(frame, "Obálka baterie a elektroniky", (0, -129, 1000), (185, 56, 130), padding, 8)

    for side in ("L", "P"):
        x, y, hip = [v * 1000 for v in axes.objects[f"Mechanické osy | Kyčel {side}"].location]
        knee = axes.objects[f"Mechanické osy | Koleno {side}"].location.z * 1000
        ankle = axes.objects[f"Mechanické osy | Kotník {side}"].location.z * 1000
        sign = -1 if x < 0 else 1
        rails = collection(scene, f"Boční skelet | {side}")
        box(frame, f"Bočnice pánve {side}", (x, y - 45, hip + 66), (24, 108, 146), metal, 6)
        for label, top, bottom in (("Stehno", hip, knee), ("Holeň", knee, ankle)):
            z = (top + bottom) / 2
            box(rails, f"{label} | profil {side}", (x, y, z), (30, 55, top - bottom - 100), metal, 7)
            box(cuffs, f"{label} | obálka manžety {side}", (x - sign * 73, y + 27, z),
                (126, 48, 65), padding, 12)
        box(feet, f"Pracovní obálka kotníku {side}", (x, y, ankle), (24, 46, 90), metal, 6)
        box(feet, f"Obálka stupátka {side}", (x - sign * 50, y + 55, 22),
            (122, 245, 16), padding, 7)

    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                space = area.spaces.active
                space.shading.color_type = "OBJECT"
                space.region_3d.view_location = (0, 0, 0.55)
                space.region_3d.view_distance = 1.85

    bpy.ops.wm.save_as_mainfile(filepath=str(Path(__file__).resolve().parents[1] / "archiv/cilova-sestava.blend"))


if __name__ == "__main__":
    build()
