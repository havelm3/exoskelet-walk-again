"""Dvoudílný chránič X+, snímatelný z boku. Souřadnice v mm od středu kyčle."""

from math import cos, pi, sin, sqrt, radians

import bpy
from mathutils import Matrix, Vector


OUTER = (0.17, 0.31, 0.41, 1)
INNER = (0.24, 0.37, 0.40, 1)
CLAMP = (0.62, 0.43, 0.22, 1)
METAL = (0.52, 0.57, 0.59, 1)
MOUNTS = ((-109, "horní"), (-239, "dolní"))
BELT_RADII_MM = {"horní": (64, 66), "dolní": (48, 53)}
LOWER_EYE_INSET_MM = 27.5
FLAT_Z = (-262, -85)
FLAT_HALF_WIDTH = 30
FLAT_SLOPE = 0.337


def inner_face_x(z):
    return 5.0 + FLAT_SLOPE * (z + 109)-_upper_inset*(z+239)/130


def original_center(z):
    t = max(0, min(1, (-80 - z) / 175))
    blend = t**3 * (10 + t * (-15 + 6 * t))
    return 30 - 49.5 * blend, -28 * blend


_sagittal_profile=None
_upper_inset=0


def use_sagittal_profile(profile,upper_inset=0):
    global _sagittal_profile,_upper_inset
    _sagittal_profile=profile
    _upper_inset=upper_inset


def center(z):
    x,y=original_center(z)
    t=max(0,min(1,(z+260-169*.09)/(169*.82)))
    x-=_upper_inset*t*t*(3-2*t)
    return x,_sagittal_profile(z) if _sagittal_profile is not None else y


def radii(z):
    # Section widths in X and fore/aft Y. The hip-end contour closes above the motor.
    stations = ((-289, 13, 30), (-282, 20, 38), (-242, 22, 44),
                (-180, 24, 46), (-112, 23, 48), (-79, 22, 48),
                (-52, 24, 49), (-30, 26, 56), (0, 27, 62),
                (26, 25, 55), (48, 20, 38), (58, 12, 19), (61, 6, 8))
    def slope(i, axis):
        j, k = max(0, i - 1), min(len(stations) - 1, i + 1)
        if i not in (0, len(stations) - 1):
            left = (stations[i][axis] - stations[j][axis]) / (stations[i][0] - stations[j][0])
            right = (stations[k][axis] - stations[i][axis]) / (stations[k][0] - stations[i][0])
            return 2 * left * right / (left + right) if left * right > 0 else 0
        return (stations[k][axis] - stations[j][axis]) / (stations[k][0] - stations[j][0])

    for i, ((a, ax, ay), (b, bx, by)) in enumerate(zip(stations, stations[1:])):
        if z <= b:
            t = (z - a) / (b - a)
            mix = t * t * (3 - 2 * t)
            return tuple(v0 + (v1 - v0) * mix + (b - a) *
                         (t * (1 - t)**2 * slope(i, axis) - t**2 * (1 - t) * slope(i + 1, axis))
                         for axis, (v0, v1) in enumerate(((ax, bx), (ay, by)), start=1))
    return stations[-1][1:]


def inner_section(z, cx, cy, depth, width):
    """A single common plane between both anchor stations, with rounded side returns."""
    blend = max(0, min(1, (z+289)/(FLAT_Z[0]+289), (-66-z)/(-66-FLAT_Z[1])))
    blend = blend**2 * (3-2*blend)
    front = (cx-0.8-depth)*(1-blend) + inner_face_x(z)*blend
    half = min(FLAT_HALF_WIDTH, width-8)
    rim = []
    for wall in (0, 2.5):
        x_face = front + wall * sqrt(1+(FLAT_SLOPE-_upper_inset/130)**2)
        arc = []
        for i in range(13):
            angle = pi*i/24
            x = x_face + (cx-0.8-x_face)*(1-cos(angle))
            y = half + (width-wall-half)*sin(angle)
            arc.append((x, y))
        section = [(x, cy-y, z) for x,y in reversed(arc)]
        section += [(x, cy+y, z) for x,y in arc]
        rim.extend(section if wall == 0 else reversed(section))
    return rim


def make_shell(parts, side):
    first, last = -289, 61 if side > 0 else -66
    z_values = sorted({first, last, *range(first, last, 3)})
    if side < 0:
        z_values = sorted({*z_values, *FLAT_Z})
    rings = []
    for z in z_values:
        cx, cy = center(z)
        depth, width = radii(z)
        if side < 0:
            rings.append(inner_section(z, cx, cy, depth, width))
            continue
        rim = []
        for wall, order in ((0, range(33)), (2.5, reversed(range(33)))):
            for j in order:
                angle = pi * (j / 32 - 0.5)
                x = cx + side * (0.8 + (depth - wall) * max(0, cos(angle)) ** 0.80)
                y = cy + (width - wall) * sin(angle)
                rim.append((x, y, z))
        rings.append(rim)
    name = "Plášť X+ | boční víko" if side > 0 else "Plášť X+ | vnitřní díl s okny"
    shell = parts.loft(name, rings, OUTER if side > 0 else INNER)
    for face in shell.data.polygons:
        is_flat_field = side < 0 and face.normal.x < -0.90 and abs(face.normal.y) < 0.001
        face.use_smooth = len(face.vertices) == 4 and not is_flat_field
    return shell


def jaw(parts, side, z, tag, beam, cut):
    rings = []
    for dz, width in ((-15, 23), (-12, 27), (12, 27), (15, 23)):
        cx, cy = center(z + dz)
        # Flat bearing faces and a centre gap; the bore reproduces the beam shape.
        a, b = sorted((cx + side * 0.6, cx + side * 11))
        rings.append([(a, cy - width, z + dz), (b, cy - width, z + dz),
                      (b, cy + width, z + dz), (a, cy + width, z + dz)])
    label = "vnější" if side > 0 else "vnitřní"
    obj = parts.loft(f"Objímka stehna | {tag} {label}", rings, CLAMP)
    cut(obj, beam, keep=True)
    return obj


def shaped_eye(parts, z, cx, cy, tag):
    # The long window runs vertically, the web enters and leaves along fore/aft Y.
    corners = [(-10, -13), (-17, -13), (-22, -21), (-31, -21), (-34, -18),
               (-34, 18), (-31, 21), (-22, 21), (-17, 13), (-10, 13)]
    return parts.loft("Oko na popruh | " + tag,
                      [[(cx + x + (27.5 - LOWER_EYE_INSET_MM if x < -17 else 0), y, z + dz)
                        for x, dz in corners] for y in (cy - 4, cy + 4)],
                      CLAMP)


def belt(parts, z, eye_x, eye_y, tag):
    """Closed webbing with a vertical width at the outboard tangent through the slot."""
    rx, ry = BELT_RADII_MM[tag]
    verts, faces = [], []
    for i in range(120):
        a = i * 2 * pi / 120
        for thickness, dz in ((0.8, -12.5), (0.8, 12.5), (-0.8, 12.5), (-0.8, -12.5)):
            verts.append((eye_x - rx + (rx + thickness) * cos(a),
                          eye_y + (ry + thickness) * sin(a), z + dz))
    for i in range(120):
        for j in range(4):
            faces.append((4*i+j, 4*i+(j+1)%4, 4*((i+1)%120)+(j+1)%4, 4*((i+1)%120)+j))
    return parts.mesh("Stehenní pás 25 mm | " + tag, verts, faces, (0.16, 0.21, 0.22, 1))


def belt_pad(parts, z, ex, ey, tag,radii=None):
    """Provisional removable liner around the medial side, tapered at both ends."""
    rx, ry = radii or BELT_RADII_MM[tag]
    rings = []
    for i in range(65):
        u = i/64
        angle = pi * (0.55 + 0.90*u)
        end = min(u, 1-u, 0.12)/0.12
        blend = end**2 * (3 - 2*end)
        h = 11 + 5*blend
        thickness = 1.8 + 2.2*blend
        # A rounded trapezoid leaves clearance to the belt edge and a wider contact face.
        outline = ((0.85, -h+1), (1.45, -h), (thickness, -h+1),
                   (thickness, h-1), (1.45, h), (0.85, h-1))
        rings.append([(ex-rx+(rx-d)*cos(angle), ey+(ry-d)*sin(angle), z+dz)
                      for d, dz in outline])
    return parts.loft("Polstrování pásu | " + tag, rings, (0.27, 0.36, 0.36, 1))


def belt_eye_positions(hip, knee):
    """Place both centres on a line parallel to the joint centres, based at the lower cuff."""
    upper_z, lower_z = [z for z, tag in MOUNTS]
    # The cuff axis uses the original fit landmarks, independently of the
    # current structural/cover centreline.
    lower_x, lower_y = original_center(lower_z)
    lower_x -= LOWER_EYE_INSET_MM
    axis = hip.matrix_world.translation - knee.matrix_world.translation
    rise = upper_z - lower_z
    upper_x = lower_x + BELT_RADII_MM["horní"][0] - BELT_RADII_MM["dolní"][0] + rise * axis.x / axis.z
    upper_y = lower_y + rise * axis.y / axis.z
    return {"horní": (upper_x, upper_y), "dolní": (lower_x, lower_y)}


def upper_spacer(parts, clamp, z, cx, cy, ex, ey, cut, boolean):
    # Integral tongue emerges through the same shell window. A separate dogleg sits
    # on its front face with two screws and can slide forward before removing the shell.
    tab = parts.box("Jazýček horní objímky", (cx - 38, cx - 9),
                    (cy - 4, cy + 4), (z - 14, z + 14), CLAMP)
    boolean(clamp, tab, "UNION")
    clamp.name += " s jazýčkem"
    bolt_x = cx - 33.4
    base_y = cy - 7
    if ex + 6 >= cx - 38:
        raise ValueError("Pro novou velikost pásu je zapotřebí změnit tvar distančního dílu.")
    rings = []
    for x, y, half_y, h in (
        (cx - 29, base_y, 3, 12.5), (cx - 38, base_y, 3, 14),
        (ex + 6, ey, 4, 17), (ex + 4.5, ey, 4, 20.5),
        (ex - 4.5, ey, 4, 20.5), (ex - 6, ey, 4, 18)
    ):
        rings.append([(x, y + dy, z + dz) for dy, dz in
                      ((-half_y, -h), (half_y, -h), (half_y, h), (-half_y, h))])
    spacer = parts.loft("Horní pás | odnímatelná distanční konzola s okem", rings, (0.32, 0.53, 0.56, 1))
    cut(spacer, parts.box("Nástroj | horní průvlak", (ex - 3, ex + 3),
                          (ey - 7, ey + 7), (z - 14, z + 14), CLAMP))
    # Build transverse bores and example screw envelopes along Y.
    def cylinder_y(name, y1, y2, x, height, radius):
        return parts.loft(name, [[(x + radius*cos(j*pi/32), y, height + radius*sin(j*pi/32))
                                 for j in range(64)] for y in (y1, y2)], METAL)

    hardware = []
    for dz in (-8, 8):
        cut(clamp, cylinder_y("Nástroj | jádro M4", cy - 5, cy + 5, bolt_x, z + dz, 1.65))
        cut(spacer, cylinder_y("Nástroj | vůle M4", cy - 12, cy - 3, bolt_x, z + dz, 2.25))
        # Rotate a local X-axis screw about Z so that the head faces towards −Y.
        screw = socket_screw(parts, cut, f"Šroub konzoly M4 | {dz:+}", -13, 0, 1, 0, 0, 4)
        screw.rotation_euler.z = -pi/2
        screw.location = Vector((bolt_x, cy - 10, z + dz)) / 1000
        hardware.append(screw)
    return spacer, hardware


def socket_screw(parts, cut, name, x0, x1, side, y, z, diameter):
    """Axis points outward from x0 (tip) to x1 (under-head plane)."""
    d = diameter
    body = parts.loft(name, [
        [(x, y + r * cos(i * pi / 24), z + r * sin(i * pi / 24)) for i in range(48)]
        for x, r in ((x0, d / 2), (x1, d / 2), (x1, d * 0.87), (x1 + side * d, d * 0.87))
    ], METAL)
    start, end = sorted((x1 + side * d * 0.40, x1 + side * (d + 0.5)))
    cut(body, parts.axial("Nástroj | imbus", (start, end), y, z, d * 1.5 / sqrt(3), METAL, 6))
    return body


def build_guard(scene, hip, beam, helpers, belt_module=None,upper_strap_angle=0):
    Parts, cut, boolean = (helpers[key] for key in ("Parts", "cut", "boolean"))
    collection = bpy.data.collections.new("X+ | dělený chránič stehna")
    scene.collection.children.link(collection)
    root = bpy.data.objects.new("Chránič stehna X+ | rozložení", None)
    collection.objects.link(root)
    root.parent = hip
    root.matrix_world = Matrix.Translation(hip.matrix_world.translation)
    root.empty_display_size = 0.015
    root["Rozložení"] = 0.0
    root.id_properties_ui("Rozložení").update(min=0, max=1, description="0 sestaveno, 1 oba díly odsunuty do stran")
    scene.objects["Stehenní kryt | X+"].hide_render = True
    # The scanned cuff crosses the new medial wall; retain it as a hidden reference.
    old_cuff = scene.objects["Stehenní manžety | X+"]
    old_cuff.hide_set(True)
    old_cuff.hide_render = True
    parts = Parts(collection, root)
    eye_positions = belt_eye_positions(hip, scene.objects["Počátek CAD a osa kolene X+"])
    shells = {side: make_shell(parts, side) for side in (-1, 1)}
    moving = {side: [shells[side]] for side in (-1, 1)}
    for z, tag in MOUNTS:
        cx, cy = center(z)
        ex, ey = eye_positions[tag]
        modern = belt_module is not None
        pack_tag="Stehenní upínka" if tag=="horní" else "Dolní stehenní upínka"
        if modern:
            ex-=belt_module["SPACER_EXTENSION_MM"][pack_tag]
        tilt=None
        strap_radii=BELT_RADII_MM[tag]
        if tag=="horní" and upper_strap_angle:
            # Keep the smooth top edge near its former fit station. Turning
            # about the centre of the plate would drive it into the thigh.
            point=Vector((ex+.2,ey,z+23.5))/1000
            tilt=Matrix.Translation(point+Vector((0,0,-.008)))@Matrix.Rotation(radians(-upper_strap_angle),4,"Y")@Matrix.Translation(-point)
            strap_radii=(80.,66.)
            scene["Sklon horního pásu [°]"]=upper_strap_angle
        straps = (belt_module["harness"](parts,pack_tag,ex,ey,z,*strap_radii)
                  if modern else [belt(parts, z, ex, ey, tag)])
        lining = belt_pad(parts, z, ex, ey, tag,strap_radii)
        for soft_part in (*straps, lining):
            for visibility in ("hide_viewport", "hide_render"):
                driver = soft_part.driver_add(visibility).driver
                variable = driver.variables.new()
                variable.name, variable.type = "poloha", "SINGLE_PROP"
                variable.targets[0].id, variable.targets[0].data_path = root, '["Rozložení"]'
                driver.expression = "poloha > 0.0"
        jaws = {side: jaw(parts, side, z, tag, beam, cut) for side in (-1, 1)}
        if tag == "horní":
            if modern:
                pack,screws=belt_module["removable_end"](parts,"Stehenní upínka",jaws[-1],
                                       z,cx,cy,ex,ey,helpers,globals(),tilt)
            else:
                spacer,screws=upper_spacer(parts,jaws[-1],z,cx,cy,ex,ey,cut,boolean)
                pack=[spacer]
            for name, items, expression in (
                ("Vyjmutí | horní konzola", pack, "-0.072 * max(0, min(1, (poloha-0.1)/0.28))"),
                ("Vyjmutí | dva šrouby konzoly", screws,
                 ("-0.045" if tilt is not None else "-0.020")+" * min(1, poloha/0.1) - 0.072 * max(0, min(1, (poloha-0.1)/0.28))"),
            ):
                motion = bpy.data.objects.new(name, None)
                collection.objects.link(motion)
                motion.parent, motion.empty_display_size = root, 0.010
                drive_motion(motion, 1, root, expression)
                for item in items:
                    item.parent = motion
                if tilt is not None and items is pack:
                    orient=bpy.data.objects.new("Sklon horní stehenní upínky",None)
                    collection.objects.link(orient)
                    orient.parent=motion;orient.matrix_basis=tilt;orient.empty_display_size=.009
                    for item in [*pack,*straps,lining]:
                        item.parent=orient
            if modern:
                belt_module["open_pack"](pack,root,globals())
        elif modern:
            pack,screws=belt_module["lower_end"](parts,pack_tag,jaws[-1],shells[-1],z,ex,ey,helpers,globals())
            for name,items,dx,dy in (
                ("Vyjmutí | dolní upínka",pack,"-.026*max(0,min(1,(poloha-.10)/.11))",
                 "-.072*max(0,min(1,(poloha-.21)/.17))"),
                ("Vyjmutí | dolní přípojné M4",screws,None,
                 "-.022*min(1,poloha/.1)-.072*max(0,min(1,(poloha-.21)/.17))")):
                motion=bpy.data.objects.new(name,None)
                collection.objects.link(motion)
                motion.parent,motion.empty_display_size=root,.007
                if dx:
                    drive_motion(motion,0,root,dx)
                drive_motion(motion,1,root,dy)
                for item in items:item.parent=motion
            belt_module["open_pack"](pack,root,globals())
        else:
            eye = shaped_eye(parts, z, cx, cy, tag)
            cut(eye, parts.box("Nástroj | průvlak", (ex - 3, ex + 3),
                               (ey - 5, ey + 5), (z - 14, z + 14), CLAMP))
            boolean(jaws[-1], eye, "UNION")
            jaws[-1].name += " a oko"
        window=12.8 if modern and tag=="dolní" else 6
        cut(shells[-1], parts.box("Nástroj | okno pro upínku", (cx - 55, cx - 5),
                                  (cy - window, cy + window), (z - 23, z + 23), INNER))
        if modern and tag=="dolní":
            # Only the lower half of the flexible exits approaches the sloping
            # shell. Keep material around the screw boss above this opening.
            yz=[]
            for i,(sy,sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
                for k in range(9):
                    a=(i+k/8)*pi/2
                    yz.append((ey+sy*23+1.5*cos(a),z-6.25+sz*6.55+1.5*sin(a)))
            cut(shells[-1],parts.loft("Nástroj | boční výběhy pásku",
                [[(x,y,h) for y,h in yz] for x in (cx-55,cx-5)],INNER))
        # Two transverse screws clamp the jaws outside the fore/aft edges of the beam.
        for sign in (-1, 1):
            y, hz = cy + sign * 21, z - 6
            for side in (-1, 1):
                cut(jaws[side], parts.axial("Nástroj | M4", (cx - 22, cx + 22), y, hz,
                                            3.3 if side < 0 else 4.5, METAL))
            # Use a flat underhead land perpendicular to the screw at the curved jaw.
            seat = cx + 10
            cut(jaws[1], parts.axial("Nástroj | dosednutí", (seat, cx + 17), y, hz, 7.3, METAL))
            socket_screw(parts, cut, f"Svěrný šroub M4 | {tag} {sign:+}", cx - 8, seat, 1, y, hz, 4)
        for side in (-1, 1):
            y, hz = cy + 18, z + 7
            shell = shells[side]
            depth, width = radii(hz)
            sx, sy = center(hz)
            # Boss spans the curved wall and terminates against the flat jaw land.
            stand = sx + side * 12.5
            seat = sx + side * (depth + 1.6)
            cylinder = lambda name, a, b, d: parts.axial(name, tuple(sorted((a, b))), y, hz, d, METAL)
            if side < 0:
                # The bearing and M3 head sit behind the broad face. The boss follows
                # its slope on the front and seats on the clamp in a transverse plane.
                seat = inner_face_x(hz) + 4.35
                stand = max(stand, seat + 2.7)
                circle = [(y + 5*cos(i*pi/32), hz + 5*sin(i*pi/32)) for i in range(64)]
                boss = parts.loft("Nálitek za rovnou plochou", [
                    [(inner_face_x(pz)+0.4, py, pz) for py,pz in circle],
                    [(stand, py, pz) for py,pz in circle]], INNER)
                boolean(shell, boss, "UNION")
                cut(shell, cylinder("Nástroj | zahloubení hlavy M3", seat-9, seat, 6.4))
                cut(shell, cylinder("Nástroj | otvor víka", seat-1, stand+1, 3.4))
            else:
                boolean(shell, cylinder("Nálitek víka", stand, seat, 10), "UNION")
                cut(shell, cylinder("Nástroj | otvor víka", stand - side, seat + side, 3.4))
            # Give the jaw a flat face for the stand-off, threaded pilot and removable screw.
            boolean(jaws[side], cylinder("Dosednutí na objímce", sx + side * 7.5, stand, 9.5), "UNION")
            if side < 0 and stand > sx - 12.5 + 0.01:
                cut(jaws[side], cylinder("Nástroj | dosedací plocha nálitku", stand-8, stand, 10.4))
            cut(jaws[side], cylinder("Nástroj | jádro M3", sx + side * 3, stand + side, 2.5))
            screw = socket_screw(parts, cut, f"Šroub víka M3 | {tag} {side:+}",
                                 stand - side * 6, seat, side, y, hz, 3)
            moving[side].append(screw)

    for side in (-1, 1):
        slide = bpy.data.objects.new("Vysunutí víka | " + ("vně" if side == 1 else "dovnitř"), None)
        collection.objects.link(slide)
        slide.parent, slide.empty_display_size = root, 0.012
        drive_motion(slide, 0, root, f"{side * 0.085} * max(0, (poloha-0.38)/0.62)")
        for item in moving[side]:
            item.parent = slide


def drive_motion(obj, index, root, expression):
    driver = obj.driver_add("location", index).driver
    variable = driver.variables.new()
    variable.name, variable.type = "poloha", "SINGLE_PROP"
    variable.targets[0].id, variable.targets[0].data_path = root, '["Rozložení"]'
    driver.expression = expression
