"""Osadí referenční pohony na značky v souboru osy-skeletu.blend."""

from math import pi
from pathlib import Path

import bpy


NAME = "Pohon | CubeMars AKE90-8 KV35"


def build():
    scene = bpy.context.scene
    axes = scene.collection.children["Mechanické osy"]
    library_path = Path(__file__).resolve().parents[1] / "dily" / "ake90-8-kv35.blend"
    parts = next((c for c in bpy.data.collections if c.name == NAME and c.library), None)
    if parts is None:
        with bpy.data.libraries.load(str(library_path), link=True) as (_, target):
            target.collections = [NAME]
        parts = target.collections[0]
    parts.library.filepath = bpy.path.relpath(str(library_path))

    name = "Pohony AKE90-8 | zástavbová kontrola"
    instances = scene.collection.children.get(name)
    if instances is None:
        instances = bpy.data.collections.new(name)
        scene.collection.children.link(instances)
    for joint in ("Kyčel", "Koleno"):
        for side, sign in (("L", -1), ("P", 1)):
            marker = axes.objects[f"Mechanické osy | {joint} {side}"]
            label = f"AKE90-8 | {joint} {side}"
            obj = instances.objects.get(label)
            if obj is None:
                obj = bpy.data.objects.new(label, None)
                instances.objects.link(obj)
            obj.instance_type = "COLLECTION"
            obj.instance_collection = parts
            obj.parent = marker
            obj.location = (0, 0, 0)
            obj.rotation_euler = (0, sign * pi / 2, 0)
    instances["Stav"] = "Pracovní orientace podle ukázkových os. Montážní adaptéry otevřené."


if __name__ == "__main__":
    build()
