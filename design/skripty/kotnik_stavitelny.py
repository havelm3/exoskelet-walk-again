"""Stavitelný kotník X+ pro studii v Blenderu. Návrhové rozměry jsou v mm."""

from math import cos, pi, sin, sqrt

import bmesh
import bpy
from mathutils import Vector


FRAME = (0.18, 0.30, 0.40, 1)
SLIDER = (0.93, 0.58, 0.20, 1)
HARDWARE = (0.46, 0.50, 0.54, 1)
HEEL = (0.30, 0.40, 0.47, 1)
SOLE = (0.18, 0.23, 0.28, 1)
SHOE = (0.47, 0.51, 0.54, 1)
AXIS_Z = 73
PIN_Z = 117
PITCH = 8
SOLE_BOTTOM = -52  # relative to the pivot


def boolean(part, tool, operation, keep=False, solver="EXACT"):
    modifier = part.modifiers.new("Opracování", "BOOLEAN")
    modifier.operation = operation
    modifier.solver = solver
    modifier.object = tool
    bpy.context.view_layer.objects.active = part
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    if not keep:
        bpy.data.objects.remove(tool, do_unlink=True)


def cut(part, tool, keep=False, solver="EXACT"):
    boolean(part, tool, "DIFFERENCE", keep, solver)


class Parts:
    """Create related solids in millimetres in one component coordinate system."""

    def __init__(self, collection, parent):
        self.collection = collection
        self.parent = parent

    def mesh(self, name, verts, faces, color):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata([Vector(p) / 1000 for p in verts], [], faces)
        mesh.update()
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(name, mesh)
        self.collection.objects.link(obj)
        obj.parent = self.parent
        obj.color = color
        return obj

    def loft(self, name, rings, color):
        n = len(rings[0])
        faces = [tuple(reversed(range(n)))]
        for i in range(len(rings) - 1):
            for j in range(n):
                a = i * n + j
                b = i * n + (j + 1) % n
                faces.append((a, b, b + n, a + n))
        end = (len(rings) - 1) * n
        faces.append(tuple(range(end, end + n)))
        return self.mesh(name, [p for ring in rings for p in ring], faces, color)

    def box(self, name, x_range, y_range, z_range, color):
        x0, x1 = x_range
        y0, y1 = y_range
        return self.loft(name, [[(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
                                for z in z_range], color)

    def axial(self, name, x_range, y, z, diameter, color, sides=64):
        return self.loft(name, [[(x, y + diameter / 2 * cos(2 * pi * j / sides),
                                   z + diameter / 2 * sin(2 * pi * j / sides)) for j in range(sides)]
                                for x in x_range], color)

    def vertical(self, name, x, y, levels, color, sides=48):
        return self.loft(name, [[(x + radius * cos(2 * pi * j / sides),
                                   y + radius * sin(2 * pi * j / sides), z) for j in range(sides)]
                                for z, radius in levels], color)

    def head(self, name, x, y, z, diameter, height, key):
        head = self.axial(name, (x, x + height), y, z, diameter, HARDWARE)
        socket = self.axial("Nástroj | šestihran", (x + height * 0.45, x + height + 1),
                            y, z, 2 * key / sqrt(3), HARDWARE, 6)
        cut(head, socket)
        return head


def soften(part, radius_mm):
    bevel = part.modifiers.new("Zaoblení hran", "BEVEL")
    bevel.width = radius_mm / 1000
    bevel.segments = 3
    bevel.limit_method = "ANGLE"
    part.modifiers.new("Normály", "WEIGHTED_NORMAL")


def receiver(parts, shin):
    # The upper split jaw seats against the already modelled distal shin.
    rings = []
    for z, half_x, front, rear in ((106, 8, -14, 14), (148, 8, -14, 14),
                                   (174, 9.5, -17, 25), (186, 9.5, -17, 25)):
        r = 2
        outline = [(-half_x + r, front), (half_x - r, front), (half_x, front + r),
                   (half_x, rear - r), (half_x - r, rear), (-half_x + r, rear),
                   (-half_x, rear - r), (-half_x, front + r)]
        rings.append([(x, y, z) for x, y in outline])
    housing = parts.loft("Pouzdro | vedení lišty a objímka holeně", rings, FRAME)
    cut(housing, shin, keep=True)
    cut(housing, parts.box("Nástroj | vodicí dutina", (-3.75, 3.75), (-10.3, 10.3), (104, 160), FRAME))
    cut(housing, parts.box("Nástroj | svěrná spára", (-0.8, 0.8), (5, 27), (170, 190), FRAME))
    cut(housing, parts.axial("Nástroj | otvor aretace", (-11, 11), 0, PIN_Z, 5.2, FRAME))
    cut(housing, parts.axial("Nástroj | otvor objímky", (-12, 12), 20, 179, 4.3, FRAME))
    window = [(4 * cos(pi * j / 24), 139 + 4 * sin(pi * j / 24)) for j in range(25)]
    window += [(-4 * cos(pi * j / 24), 128 - 4 * sin(pi * j / 24)) for j in range(25)]
    cut(housing, parts.loft("Nástroj | kontrolní okno",
                            [[(x, y, z) for y, z in window] for x in (3.4, 10)], FRAME))

    # The fixed attachment, the removable indexing bolt and the pivot are distinct.
    for name, y, z, half_x, d, head_d, h, key in (
        ("Objímka", 20, 179, 9.5, 4, 7, 4, 3),
        ("Aretace výšky", 0, PIN_Z, 8, 5, 9, 4, 4),
    ):
        parts.axial(name + " | čep", (-half_x - 4.5, half_x), y, z, d, HARDWARE)
        parts.head(name + " | hlava", half_x, y, z, head_d, h, key)
        nut = parts.axial(name + " | zajišťovací matice", (-half_x - 4, -half_x),
                          y, z, (8 if d == 5 else 7) * 2 / sqrt(3), HARDWARE, 6)
        cut(nut, parts.axial("Nástroj | otvor matice", (-half_x - 5, -half_x + 1),
                             y, z, d, HARDWARE))


def sliding_rail(parts):
    # Slide and its pivot eye are cut from one solid.
    outline = [(-10, 142), (10, 142), (10, 88), (12, AXIS_Z)]
    outline.extend((12 * cos(pi * j / 32), AXIS_Z - 12 * sin(pi * j / 32))
                   for j in range(1, 33))
    outline.append((-10, 88))
    rail = parts.loft("Výsuvná lišta | 5 děr a oko kotníku",
                      [[(x, y, z) for y, z in outline] for x in (-3.5, 3.5)], SLIDER)
    for i in range(5):
        cut(rail, parts.axial("Nástroj | nastavení výšky", (-5, 5), 0, PIN_Z + (i - 2) * PITCH, 5.2, SLIDER),
            solver="MANIFOLD")
    cut(rail, parts.axial("Nástroj | čep kotníku", (-5, 5), 0, AXIS_Z, 8.2, SLIDER), solver="MANIFOLD")
    parts.axial("Kotník | průběžný čep Ø8", (-10, 8.5), 0, AXIS_Z, 8, HARDWARE)
    parts.head("Kotník | hlava čepu", 8.5, 0, AXIS_Z, 14, 4, 5)
    parts.axial("Kotník | opěrná hlava na vnitřní straně", (-12, -8.5), 0, AXIS_Z, 13, HARDWARE)


def heel_stirrup(parts):
    # Fork ears flank the sliding rail, and carry the foot on its pivot.
    outline = [(-12, -27), (12, -27), (11, 0)]
    outline.extend((11 * cos(pi * j / 32), 11 * sin(pi * j / 32)) for j in range(1, 33))
    fork = parts.loft("Kotníková vidlice | dvojstřižné uložení",
                      [[(x, y, z) for y, z in outline] for x in (-8.5, 8.5)], HEEL)
    cut(fork, parts.box("Nástroj | mezera mezi rameny", (-4, 4), (-14, 14), (-17, 13), HEEL))
    cut(fork, parts.axial("Nástroj | otvor čepu", (-10, 10), 0, 0, 8.2, HEEL))

    # Bent heel stirrup, 5 mm nominal thickness and 24 mm width.
    outline = [(2.5, -25.5), (2.5, -45)]
    outline.extend((-9.5 + 12 * cos(t * pi / 24), -45 - 12 * sin(t * pi / 24))
                   for t in range(1, 13))
    outline.extend([(-88, -57), (-88, SOLE_BOTTOM), (-9.5, SOLE_BOTTOM)])
    outline.extend((-9.5 + 7 * cos(t * pi / 24), -45 - 7 * sin(t * pi / 24))
                   for t in reversed(range(12)))
    outline.append((-2.5, -25.5))
    arm = parts.loft("Patní třmen | ohnuté rameno pod patou",
                     [[(x, y, z) for x, z in outline] for y in (-11.8, 11.8)], HEEL)
    boolean(fork, arm, "UNION")
    fork.name = "Patní třmen | vidlice a ohnuté rameno"
    return fork


# Width of a provisional shoe carrier from rear to toe. The foot points towards −Y.
FOOTPRINT = ((60, 12), (57, 46), (48, 65), (30, 74), (12, 78), (-20, 74), (-50, 72),
             (-78, 77), (-111, 94), (-139, 98), (-159, 91), (-175, 74), (-185, 45), (-190, 10))
FOOT_X = -54


def toe_rise(y):
    return 8 * (max(0, -y - 130) / 60) ** 2


def footwear(parts, stirrup):
    rings = []
    for y, width in FOOTPRINT:
        low = SOLE_BOTTOM + toe_rise(y)
        rings.append([(FOOT_X - width / 2, y, low), (FOOT_X + width / 2, y, low),
                      (FOOT_X + width / 2, y, low + 5), (FOOT_X - width / 2, y, low + 5)])
    plate = parts.loft("Opora obuvi | pracovní deska 250 × 98", rings, SOLE)
    for x in (-34, -74):
        top = SOLE_BOTTOM + 5
        cut(stirrup, parts.vertical("Nástroj | jádro uchycení opory", x, 0,
                                    [(-58, 1.65), (-51, 1.65)], SOLE))
        cut(plate, parts.vertical("Nástroj | zahloubení opory", x, 0,
                                  [(SOLE_BOTTOM - 1, 2.25), (top - 2, 2.25), (top + 1, 5.25)], SOLE))
        head = parts.vertical("Uchycení paty | zapuštěná hlava", x, 0,
                              [(top - 2, 2), (top - 0.1, 3.9)], HARDWARE)
        cut(head, parts.vertical("Nástroj | šestihran", x, 0,
                                 [(top - 1.25, 2.5 / sqrt(3)), (top + 1, 2.5 / sqrt(3))], HARDWARE, 6))
    soften(plate, 1)

    # Short rear U-wall follows the footprint, with its height falling towards each side.
    rear = list(FOOTPRINT[:5])
    path = [(FOOT_X - w / 2, y) for y, w in reversed(rear)]
    path += [(FOOT_X + w / 2, y) for y, w in rear]
    rings = []
    for x, y in path:
        inward = Vector((FOOT_X - x, 20 - y)).normalized() * 2.5
        high = SOLE_BOTTOM + 5 + 13 + 13 * (y - 12) / 48
        low = SOLE_BOTTOM + 5
        rings.append([(x, y, low), (x + inward.x, y + inward.y, low),
                      (x + inward.x, y + inward.y, high), (x, y, high)])
    cup = parts.loft("Patní miska | boční vedení obuvi", rings, HEEL)
    soften(cup, 0.7)

    shoe_stations = ((55, 22, 38), (47, 48, 54), (32, 58, 62), (12, 62, 58),
                     (-15, 61, 58), (-48, 60, 50), (-78, 65, 43), (-109, 80, 36),
                     (-137, 85, 32), (-156, 80, 29), (-173, 62, 23), (-184, 28, 16))
    rings = []
    for y, width, height in shoe_stations:
        floor = SOLE_BOTTOM + 5 + toe_rise(y)
        section = [(FOOT_X + width / 2, y, floor)]
        section += [(FOOT_X + width / 2 * cos(pi * j / 16),
                     y, floor + 5 + (height - 5) * sin(pi * j / 16)) for j in range(17)]
        section.append((FOOT_X - width / 2, y, floor))
        rings.append(section)
    shoe = parts.loft("Obuv | orientační obálka", rings, SHOE)
    for face in list(shoe.data.polygons)[1:-1]:
        face.use_smooth = True
    shoe["Stav"] = "Pracovní obálka. Tvar a rozměry je nutné nahradit skutečnou obuví."


def build_ankle(scene, shin, ankle_reference, foot_reference):
    # The shin was created earlier in this same pass. Evaluate its parent transform first.
    bpy.context.view_layer.update()
    collection = bpy.data.collections.new("X+ | stavitelný kotník a pata")
    scene.collection.children.link(collection)

    def control(name, parent=None):
        obj = bpy.data.objects.new(name, None)
        collection.objects.link(obj)
        obj.parent = parent
        obj.empty_display_size = 0.014
        return obj

    anchor = ankle_reference.matrix_world.translation
    frame = control("Kotník X+ | nastavení délky", shin)
    frame.matrix_parent_inverse = shin.matrix_world.inverted()
    frame.location = (anchor.x + 0.027, anchor.y, 0)
    frame["Poloha"] = 2
    frame.id_properties_ui("Poloha").update(min=0, max=4, soft_min=0, soft_max=4,
                                          description="0 krátká, 2 střední, 4 dlouhá. Krok 8 mm.")
    carriage = control("Kotník X+ | výsuv", frame)
    driver = carriage.driver_add("location", 2).driver
    var = driver.variables.new()
    var.name = "poloha"
    var.targets[0].id = frame
    var.targets[0].data_path = '["Poloha"]'
    driver.expression = f"(2 - poloha) * {PITCH / 1000}"
    hinge = control("Kotník X+ | osa pasivního kloubu", carriage)
    hinge.location.z = AXIS_Z / 1000
    hinge.empty_display_type = "ARROWS"
    hinge.lock_location = (True, True, True)
    hinge.lock_rotation = (False, True, True)
    bpy.context.view_layer.update()

    receiver(Parts(collection, frame), shin)
    sliding_rail(Parts(collection, carriage))
    foot_parts = Parts(collection, hinge)
    stirrup = heel_stirrup(foot_parts)
    footwear(foot_parts, stirrup)
    for reference in (ankle_reference, foot_reference):
        reference.hide_set(True)
        reference.hide_render = True
    return frame
