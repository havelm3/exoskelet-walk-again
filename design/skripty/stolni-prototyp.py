"""V Blenderu otevři tento skript v editoru Text a zvol Run Script."""

from math import cos, radians, sin

import bpy
from mathutils import Vector


THIGH_MM = 120
SHIN_MM = 100
HIP_HEIGHT_MM = 265
HIP_ANGLE_DEG = 25
KNEE_ANGLE_DEG = -45


def build():
    name = "Stolni prototyp - koncepcni model"
    scene = bpy.data.scenes.new(name)
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.length_unit = "MILLIMETERS"
    bpy.context.window.scene = scene

    def material(label, color):
        mat = bpy.data.materials.new(label)
        mat.diffuse_color = (*color, 1)
        return mat

    frame = material("Stojan", (0.18, 0.21, 0.25))
    link = material("Ramena", (0.1, 0.46, 0.68))
    motor = material("Obalky serv", (0.85, 0.33, 0.08))
    metal = material("Hlinik a spojovaci material", (0.66, 0.7, 0.75))
    pcb = material("Napajeci deska", (0.06, 0.43, 0.24))
    cable = material("Kontrolni trasa kabelu", (0.88, 0.15, 0.6))

    def box(label, center, size, mat):
        bpy.ops.mesh.primitive_cube_add(size=1, location=center / 1000)
        obj = bpy.context.object
        obj.name = label
        obj.dimensions = Vector(size) / 1000
        obj.data.materials.append(mat)
        return obj

    def cylinder(label, center, diameter, depth, mat):
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=48, radius=diameter / 2000, depth=depth / 1000,
            location=center / 1000, rotation=(radians(90), 0, 0),
        )
        obj = bpy.context.object
        obj.name = label
        obj.data.materials.append(mat)
        return obj

    def servo(label, pivot, body_angle):
        angle = radians(body_angle)
        down = Vector((sin(angle), 0, -cos(angle)))
        # Working axis offset from housing end. Verify against the exact CAD revision.
        center = pivot + down * (46.5 / 2 - 12.5)
        housing = box(label + " | XL430 28.5 x 34 x 46.5", center,
                      (28.5, 28.4, 46.5), motor)
        housing.rotation_euler.y = -angle
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        bevel = housing.modifiers.new("Zaobleni telesa", "BEVEL")
        bevel.width = 0.0014
        bevel.segments = 4
        cylinder(label + " | vystup HN11-N101 D20.5", pivot + Vector((0, -15.6, 0)),
                 20.5, 2.8, motor)
        cylinder(label + " | protilehla opera HN11-I101 (obalka)",
                 pivot + Vector((0, 16, 0)), 20.5, 3.6, metal)
        for index in range(4):
            phase = radians(90 * index + body_angle)
            screw = Vector((8 * cos(phase), -17.25, 8 * sin(phase)))
            cylinder(f"{label} | M2 na PCD16 #{index + 1}", pivot + screw,
                     3.4, 0.5, metal)

    def segment(label, start, end, offset):
        direction = end - start
        side = Vector((0, offset, 0))
        obj = box(label, (start + end) / 2 + side, (15, 2, direction.length), link)
        obj.rotation_euler = direction.to_track_quat("Z", "Y").to_euler()

    def endpoint(start, length, angle_deg):
        angle = radians(angle_deg)
        return start + Vector((length * sin(angle), 0, -length * cos(angle)))

    hip = Vector((0, 0, HIP_HEIGHT_MM))
    knee = endpoint(hip, THIGH_MM, HIP_ANGLE_DEG)
    tip = endpoint(knee, SHIN_MM, HIP_ANGLE_DEG + KNEE_ANGLE_DEG)
    box("Zakladna", Vector((0, 0, 5)), (290, 200, 10), frame)
    box("Sloupek", Vector((0, 45, 136)), (30, 25, 252), frame)
    box("Drzak kycelniho serva - obalka", Vector((0, 27, 249)), (35, 40, 8), frame)
    # PCB thickness, clearances and bracket geometry are provisional.
    box("Nosna deska elektroniky | 65 x 58 x 3", Vector((0, 62, 190)),
        (65, 3, 58), metal)
    box("Power Hub Board | 57 x 48", Vector((0, 70, 190)), (57, 1.6, 48), pcb)
    box("U2D2 | 48 x 18 x 14.9", Vector((0, 83, 190)), (48, 14.9, 18), frame)
    for x in (-22, 22):
        for z in (173, 207):
            cylinder("Distancni sloupek | obalka", Vector((x, 66.35, z)), 5, 5.7, metal)
    servo("Kycel", hip, -90)
    servo("Koleno", knee, HIP_ANGLE_DEG + 180)
    for sign, side in ((-1, "L"), (1, "P")):
        thigh_start = endpoint(hip, 27, HIP_ANGLE_DEG)
        shin_angle = HIP_ANGLE_DEG + KNEE_ANGLE_DEG
        shin_start = endpoint(knee, 27, shin_angle)
        segment("Kycelni vidlice FR11-H101K | obalka " + side, hip, thigh_start, sign * 19)
        segment("Kolenni vidlice FR11-H101K | obalka " + side, knee, shin_start, sign * 19)
        segment("Stehenni pasek 15x2 " + side, thigh_start, knee, sign * 19)
        segment("Holenni pasek 15x2 " + side, shin_start, tip, sign * 19)

    # Provisional connector and guide points, in the same coordinates as the frame.
    hip_exit = hip + Vector((20, -15, 0))
    fixed_guide = hip + Vector((20, -25, 0))
    thigh_guide = endpoint(hip, 30, HIP_ANGLE_DEG) + Vector((0, -25, 0))
    knee_guide = endpoint(hip, THIGH_MM - 19, HIP_ANGLE_DEG) + Vector((0, -25, 0))
    knee_exit = knee_guide + Vector((0, 10, 0))
    routing = bpy.data.collections.new("Kabelaz | pracovni voditka")
    scene.collection.children.link(routing)
    for label, point in (
        ("Pevne voditko na stojanu", fixed_guide),
        ("Pohyblive voditko u kycele", thigh_guide),
        ("Pohyblive voditko u kolena", knee_guide),
    ):
        marker = bpy.data.objects.new(label, None)
        marker.empty_display_type = "SPHERE"
        marker.empty_display_size = 0.004
        marker.location = point / 1000
        routing.objects.link(marker)

    points = (hip_exit, fixed_guide, thigh_guide, knee_guide, knee_exit)
    curve = bpy.data.curves.new("Lomena kontrolni trasa X3P", "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = 0.001
    curve.materials.append(cable)
    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for control, point in zip(spline.points, points):
        control.co = (*(point / 1000), 1)
    route = bpy.data.objects.new("X3P | kycel - koleno (pracovni trasa)", curve)
    route["Delka lomenice [mm]"] = round(sum((b - a).length for a, b in zip(points, points[1:])), 2)
    routing.objects.link(route)

    guard = bpy.data.collections.new("Kryt | pracovni obalky")
    scene.collection.children.link(guard)
    for label, center, size in (
        ("Vnitrni prostor krytu", (-25, 20, 155), (330, 180, 290)),
        ("Varianta prodlouzene zakladny", (-25, 20, 5), (360, 240, 10)),
        ("USB | rezerva pro konektor a kabel", (51, 80, 190), (30, 60, 32)),
        ("Napajeni | rezerva pro konektor a kabel", (-51, 85, 190), (30, 50, 32)),
        ("Rucni odpojeni | pracovni obalka", (115, -45, 220), (50, 40, 40)),
    ):
        envelope = bpy.data.objects.new(label, None)
        envelope.empty_display_type = "CUBE"
        envelope.empty_display_size = 1
        envelope.location = Vector(center) / 1000
        envelope.scale = Vector(size) / 2000
        guard.objects.link(envelope)

    for x, inward in ((-195, 1), (145, -1)):
        for y in (-75, 115):
            for name, center, size in (
                ("sloupek", (x, y, 156.5), (10, 10, 287)),
                ("patka", (x + 7 * inward, y, 11.5), (28, 28, 3)),
            ):
                obj = box(f"Kryt | {name} ({x}, {y})", Vector(center), size, frame)
                for previous in list(obj.users_collection):
                    previous.objects.unlink(obj)
                guard.objects.link(obj)
            for hole_y in (y - 8, y + 8):
                marker = bpy.data.objects.new("Kryt | stred otvoru patky", None)
                marker.empty_display_type = "CIRCLE"
                marker.empty_display_size = 0.00225
                marker.location = Vector((x + 14 * inward, hole_y, 13.1)) / 1000
                marker.rotation_euler.x = radians(90)
                guard.objects.link(marker)


if __name__ == "__main__":
    build()
