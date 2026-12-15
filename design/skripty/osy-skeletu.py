"""Vytvoří šablonu os pro skelet. Souřadnice jsou ukázkové v milimetrech."""

import bpy


HEIGHTS_MM = {"Kyčel": 900, "Koleno": 500, "Kotník": 80}
ANATOMICAL_SPACING_MM = 320
MECHANICAL_SPACING_MM = 400


def build():
    scene = bpy.data.scenes.new("Osy skeletu | ukázkové hodnoty")
    bpy.context.window.scene = scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.length_unit = "MILLIMETERS"
    scene["Souřadnice"] = "X do stran, Y předozadně, Z vzhůru od podlahy."
    scene["Stav"] = "Ukázkové hodnoty, nahradit zaměřením a geometrií rámu."

    for label, spacing, shape in (
        ("Anatomické orientační body", ANATOMICAL_SPACING_MM, "SPHERE"),
        ("Mechanické osy", MECHANICAL_SPACING_MM, "ARROWS"),
    ):
        collection = bpy.data.collections.new(label)
        scene.collection.children.link(collection)
        for side, sign in (("L", -1), ("P", 1)):
            for joint, height in HEIGHTS_MM.items():
                marker = bpy.data.objects.new(f"{label} | {joint} {side}", None)
                marker.empty_display_type = shape
                marker.empty_display_size = 0.045
                marker.location = (sign * spacing / 2000, 0, height / 1000)
                marker.show_name = True
                collection.objects.link(marker)

    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                region = area.spaces.active.region_3d
                region.view_location = (0, 0, 0.5)
                region.view_distance = 1.8


if __name__ == "__main__":
    build()
