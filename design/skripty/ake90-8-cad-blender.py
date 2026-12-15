"""Uloží originální geometrii CubeMars jako odkazovatelnou referenční kolekci."""

from pathlib import Path
import sys

import bpy
from mathutils import Euler


ROOT = Path(__file__).resolve().parent.parent / "dily"


def build(with_fixture=False):
    scene = bpy.context.window.scene
    scene.name = "AKE90-8 | originální CAD"
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.length_unit = "MILLIMETERS"
    for obj in list(scene.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

    parts = bpy.data.collections.new("Pohon | AKE90-8 | CAD CubeMars")
    scene.collection.children.link(parts)
    parts["Souřadnice"] = "Původní CAD, osa Y, záporné Y na straně obou montážních rastrů."
    parts["Geometrie"] = "Síť z originálního STEP s deflexí 0,02 mm. Součásti jsou sloučené."
    bpy.ops.wm.stl_import(filepath=str(ROOT / "ake90-8-cad.stl"), global_scale=0.001)
    obj = bpy.context.selected_objects[0]
    obj.name = "AKE90-8 KV35 | síť z originálu"
    old = list(obj.users_collection)
    parts.objects.link(obj)
    for collection in old:
        collection.objects.unlink(obj)

    if with_fixture:
        fixture = bpy.data.collections.new("Držák | zkušební CubeMars | CAD")
        scene.collection.children.link(fixture)
        fixture["Rozhraní"] = "Průchozí otvor Ø60, osm otvorů Ø4,5 na Ø73,5, rovina Y = −10 mm."
        bpy.ops.wm.stl_import(filepath=str(ROOT / "ake90-8-drzak-teleso-cad.stl"), global_scale=0.001)
        shell = bpy.context.selected_objects[0]
        shell.name = "Originální zkušební skříň | těleso 1"
        previous = list(shell.users_collection)
        fixture.objects.link(shell)
        for collection in previous:
            collection.objects.unlink(shell)
        rear = bpy.data.collections.new("Držák | zadní část CubeMars | CAD")
        scene.collection.children.link(rear)
        bpy.ops.wm.stl_import(filepath=str(ROOT / "ake90-8-drzak-zadni-cad.stl"), global_scale=0.001)
        back = bpy.context.selected_objects[0]
        back.name = "Originální zkušební skříň | těleso 2"
        previous = list(back.users_collection)
        rear.objects.link(back)
        for collection in previous:
            collection.objects.unlink(back)

    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                region = area.spaces.active.region_3d
                region.view_distance = 0.23
                region.view_location = (0, 0.01, 0)
                region.view_rotation = Euler((1.1, 0.15, 0.35)).to_quaternion()


if __name__ == "__main__":
    with_fixture = "--fixture" in sys.argv
    build(with_fixture)
    bpy.context.preferences.filepaths.save_version = 0
    filename = "ake90-8-kv35-drzak-cad.blend" if with_fixture else "ake90-8-kv35-cad.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / filename))
