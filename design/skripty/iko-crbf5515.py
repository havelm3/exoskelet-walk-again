"""Vytvoří odkazovatelnou obálku ložiska IKO CRBF5515ATUU, jednotky metr."""

from math import cos, sin, tau
from pathlib import Path

import bpy


def build():
    scene = bpy.context.scene
    scene.name = "IKO CRBF5515ATUU – obálka"
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.length_unit = "MILLIMETERS"
    for obj in list(scene.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

    segments = 128
    vertices = [
        (radius * cos(tau * i / segments), radius * sin(tau * i / segments), z)
        for z in (0, 0.015)
        for radius in (0.060, 0.0275)
        for i in range(segments)
    ]
    faces = []
    for i in range(segments):
        j = (i + 1) % segments
        a, b, c, d = (i + ring * segments for ring in range(4))
        e, f, g, h = (j + ring * segments for ring in range(4))
        faces.extend(((a, e, g, c), (f, b, d, h), (e, a, b, f), (c, g, h, d)))
    mesh = bpy.data.meshes.new("Ø55 × Ø120 × 15 mm")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new("Ložisko | katalogová obálka", mesh)
    parts = bpy.data.collections.new("Opěra kloubu | IKO CRBF5515ATUU")
    scene.collection.children.link(parts)
    parts.objects.link(obj)
    parts["Zdroj"] = "https://www.ikont.eu/files/Documents/Catalogues/CAT-57151UKv3_IKO_CRB.pdf#page=15"
    parts["Stav"] = "Katalogová obálka. Montážní otvory a dělení kroužků nejsou modelovány."
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_distance = 0.24


if __name__ == "__main__":
    build()
    output = Path(__file__).resolve().parent.parent / "dily" / "iko-crbf5515.blend"
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(output))
