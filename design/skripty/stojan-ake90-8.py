"""Zástavbová studie stojanu pro jeden AKE90-8 v měřítku 1:1."""

import sys
from math import pi
from pathlib import Path

import bpy


ROOT = Path(__file__).resolve().parent.parent
DRIVE_COLLECTION = "Pohon | CubeMars AKE90-8 KV35"


def build(with_vendor_fixture=False):
    scene = bpy.context.window.scene
    scene.name = "Stojan AKE90-8 | zástavbová studie"
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.length_unit = "MILLIMETERS"
    scene["Stav"] = "Pracovní obálky. Spoje, kotvení a ochranný kryt vyžadují návrh."
    for obj in list(scene.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

    def box(name, pos, size):
        bpy.ops.mesh.primitive_cube_add(size=1, location=[v / 1000 for v in pos])
        obj = bpy.context.object
        obj.name = name
        obj.dimensions = [v / 1000 for v in size]
        return obj

    for side, sign in (("L", -1), ("P", 1)):
        box("Základový profil " + side, (sign * 172.5, 0, 22.5), (90, 500, 45))
        box("Svislý profil " + side, (sign * 172.5, 115, 270), (45, 90, 450))
    box("Příčník 300", (0, 115, 375), (300, 45, 90))
    if with_vendor_fixture:
        filename = "ake90-8-kv35-drzak-cad.blend"
        names = ["Pohon | AKE90-8 | CAD CubeMars", "Držák | zkušební CubeMars | CAD",
                 "Držák | zadní část CubeMars | CAD"]
        location, rotation = (0, 0.035, 0.370), 0
    else:
        box("Kotevní rozhraní motoru | obálka", (0, 85, 370), (160, 15, 135))
        filename, names = "ake90-8-kv35.blend", [DRIVE_COLLECTION]
        location, rotation = (0, 0.0775, 0.370), pi / 2
    with bpy.data.libraries.load(str(ROOT / "dily" / filename), link=True) as (_, target):
        target.collections = names
    for parts in target.collections:
        instance = bpy.data.objects.new(parts.name, None)
        instance.instance_type = "COLLECTION"
        instance.instance_collection = parts
        parts.library.filepath = f"//../dily/{filename}"
        instance.location = location
        instance.rotation_euler.x = rotation
        scene.collection.objects.link(instance)
    test = bpy.data.collections.new("Měření statického momentu | pracovní obálky")
    scene.collection.children.link(test)

    def test_box(name, pos, size):
        obj = box(name, pos, size)
        test.objects.link(obj)
        for collection in list(obj.users_collection):
            if collection != test:
                collection.objects.unlink(obj)

    # Arm centerline runs from z=370 to z=120. Force line is horizontal.
    test_box("Rameno měření | páka 250 mm", (0, 25, 245), (30, 10, 250))
    test_box("Zemic H3 | obálka včetně bočního vývodu", (75, 25, 120), (76.2, 22.4, 50.8))
    for label, x in (("Čep na rameni", 0), ("Čep na rámu", 150)):
        marker = bpy.data.objects.new(label + " | pracovní osa", None)
        marker.empty_display_type = "CIRCLE"
        marker.empty_display_size = 0.015
        marker.rotation_euler.x = pi / 2
        marker.location = (x / 1000, 0.025, 0.120)
        marker.show_name = True
        test.objects.link(marker)
    test["Rozhraní"] = "Pracovní rozteč čepů 150 mm. Hloubky závitů a vidlice ověřit."
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                region = area.spaces.active.region_3d
                region.view_location = (0, 0, 0.25)
                region.view_distance = 1.1


if __name__ == "__main__":
    with_vendor_fixture = "--vendor-fixture" in sys.argv
    build(with_vendor_fixture)
    bpy.context.preferences.filepaths.save_version = 0
    filename = "studie/stojan-ake90-8-cad.blend" if with_vendor_fixture else "studie/stojan-ake90-8.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / filename), relative_remap=False)
