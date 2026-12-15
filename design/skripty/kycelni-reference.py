"""Katalogové referenční obálky pro Blender v měřítku 1:1."""

import bpy


BECKER = "Kyčel | Becker 2020-A6SP | rozměrová reference"
FOKUS = "Kyčel | Fokus 1-D ex-groß | katalogová obálka"


def build():
    scene = bpy.context.window.scene
    scene.name = "Kyčelní klouby – rozměrové reference"
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.length_unit = "MILLIMETERS"
    for obj in list(scene.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

    def collection(name, preview_x, source):
        parts = bpy.data.collections.new(name)
        parts["Zdroj kót"] = source
        parts["Účel"] = "Pracovní obálka. Geometrie ani únosnost nejsou ověřeny pro výrobu."
        scene.collection.children.link(parts)
        instance = bpy.data.objects.new(name, None)
        instance.instance_type = "COLLECTION"
        instance.instance_collection = parts
        instance.location.x = preview_x / 1000
        scene.collection.objects.link(instance)
        # Kolekce zůstane odkazovatelná ze souboru, scéna ukáže jen její instanci.
        parts.use_fake_user = True
        scene.collection.children.unlink(parts)
        return parts

    def box(parts, label, size, z):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, z / 1000))
        obj = bpy.context.object
        obj.name = label
        obj.dimensions = [component / 1000 for component in size]
        old = list(obj.users_collection)
        parts.objects.link(obj)
        for parent in old:
            parent.objects.unlink(obj)

    becker = collection(BECKER, -45,
                        "https://freyortho.ch/wp-content/uploads/2024/04/"
                        "Becker_Hip-And-Aluminum-Thrust-Bearing-Joints-Catalog.pdf")
    becker["Osa"] = "Z=0 dle KC v katalogu, směr osy lokální Y"
    becker["Středový díl [mm]"] = 2.375 * 25.4
    for label, inches, sign in (("Horní dlaha", 10.25, 1), ("Dolní dlaha", 10, -1)):
        length = inches * 25.4
        box(becker, label, (0.75 * 25.4, 0.1875 * 25.4, length), sign * length / 2)

    fokus = collection(FOKUS, 45, "https://ortho-systems-bewegt.eu/en/download/Products_10.0.pdf#page=14")
    fokus["Osa"] = "Střed obálky je pracovní, skutečná poloha osy chybí."
    box(fokus, "Obálka 45 × 36 × 151 mm", (45, 36, 151), 0)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_distance = 0.9


if __name__ == "__main__":
    build()
