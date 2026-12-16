"""Párové ortografické pohledy na obě kotvy pásu. Python s Pillow spouští Blender."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

OUT = Path(__file__).resolve().parent
VIEWS = [
    ("celo", "Čelní pohled", (0, -1, 0), (690, 510)),
    ("bok", "Boční pohled", (1, 0, 0), (690, 510)),
    ("shora", "Pohled shora", (0, 0, 1), (690, 510)),
    ("silova-cesta", "Napojení pásu na kyčelní bok", (1.24, .78, .68), (690, 600)),
]


def render(directory):
    import bpy
    from mathutils import Vector

    bpy.ops.wm.open_mainfile(filepath=str(OUT / "studie.blend"))
    scene = bpy.context.scene
    camera_data = bpy.data.cameras.new("Ortografické srovnání")
    camera = bpy.data.objects.new(camera_data.name, camera_data)
    scene.collection.objects.link(camera)
    scene.camera = camera
    camera_data.type = "ORTHO"
    camera_data.clip_start = .001
    camera_data.clip_end = 10
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.resolution_percentage = 100
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "OBJECT"
    scene.display.shading.show_cavity = True
    scene.display.shading.cavity_type = "BOTH"
    scene.view_settings.view_transform = "Standard"
    for coll in bpy.data.collections:
        coll.hide_render = coll.hide_viewport = False

    def enable(layer):
        layer.exclude = layer.hide_viewport = False
        for child in layer.children:
            enable(child)

    enable(bpy.context.view_layer.layer_collection)
    meshes = [obj for obj in scene.objects if obj.type == "MESH"]
    for obj in meshes:
        if obj.animation_data:
            for driver in list(obj.animation_data.drivers):
                if driver.data_path in ("hide_render", "hide_viewport"):
                    obj.driver_remove(driver.data_path)
        obj.hide_viewport = False
        obj.hide_set(False)
    bpy.context.view_layer.update()
    corners = {o: [o.matrix_world @ Vector(p) for p in o.bound_box] for o in meshes}
    centers = {o: sum(points, Vector()) / len(points) for o, points in corners.items()}
    options = {v: {o for o in meshes if o.get("Varianta kotvy") == v} for v in ("A", "B")}
    assert all(options.values())
    common = {o for o in meshes if not o.get("Varianta kotvy") and centers[o].z >= .90}
    for obj in meshes:
        variant = obj.get("Varianta kotvy")
        if variant == "A":
            obj.color = (.78, .32, .055, 1)
        elif variant == "B":
            obj.color = (.025, .48, .42, 1)
        elif obj.name.startswith("Bedra |"):
            obj.color = (.34, .42, .51, 1)
        else:
            obj.color = (.66, .70, .72, 1)

    scales = {}
    for key, _, direction, (width, height) in VIEWS:
        local = key == "silova-cesta"
        groups = {}
        for variant in options:
            group = options[variant] | common
            if local:
                # Isolate the same load-bearing interfaces on the X+ (L) side.
                group = {o for o in group if centers[o].x > .04 and
                         (o in options[variant] or "nosná kladka" in o.name or
                          "čep kladky" in o.name or " | M4 " in o.name)}
            groups[variant] = group
        bounds = set.union(*groups.values())
        direction = Vector(direction).normalized()
        rotation = (-direction).to_track_quat("-Z","Y")
        camera.rotation_euler = rotation.to_euler()
        inverse = rotation.inverted()
        points = [inverse @ (o.matrix_world @ vertex.co) for o in bounds for vertex in o.data.vertices]
        low, high = (Vector([f(p[i] for p in points) for i in range(3)]) for f in (min, max))
        camera.location = rotation @ ((high + low)/2) + direction * 2
        scale = max((high.x-low.x)*max(1,height/width), (high.y-low.y)*max(1,width/height))*1.12
        camera_data.ortho_scale = scale
        scales[key] = scale*1000/max(width,height)
        scene.render.resolution_x, scene.render.resolution_y = width, height
        for variant, group in groups.items():
            for o in meshes:
                o.hide_render = o not in group
            bpy.context.view_layer.update()
            scene.render.filepath = str(directory / f"{key}-{variant}.png")
            bpy.ops.render.render(write_still=True)
    (directory / "scales.json").write_text(json.dumps(scales), encoding="utf-8")


def publish(directory):
    from PIL import Image, ImageDraw, ImageFont

    def font(size, bold=False):
        for path in [Path(os.getenv("WINDIR","C:/Windows")) / "Fonts" / ("segoeuib.ttf" if bold else "segoeui.ttf"),
                     "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"]:
            try:
                return ImageFont.truetype(str(path), size)
            except OSError:
                continue
        raise RuntimeError("Je vyžadováno Segoe UI nebo DejaVu Sans.")

    scales = json.loads((directory / "scales.json").read_text())
    for key, title, _, (_, h) in VIEWS:
        local = key == "silova-cesta"
        im = Image.new("RGB",(1500,h+330),"white")
        draw = ImageDraw.Draw(im)
        ink, muted = "#173142", "#455d6d"
        draw.text((53,35),title,ink,font=font(43,True))
        subtitle = {"celo":"Směr pohledu z −Y", "bok":"Směr pohledu z +X", "shora":"Směr pohledu z +Z",
                    "silova-cesta":"Detail boku X+ zezadu a shora"}[key]
        draw.text((55,105),subtitle+"   ·   stejná kamera a měřítko pro A i B",muted,font=font(22))
        draw.line((55,157,1445,157), fill="#cfdae0",width=2)
        for v, label, x, color in [("A","A   Původní kotva",45,"#a75010"),("B","B   Přímý bok",765,"#00776b")]:
            draw.text((x+15,180),label,color,font=font(28,True))
            with Image.open(directory / f"{key}-{v}.png") as result:
                rgba = result.convert("RGBA")
                im.paste(rgba,(x,235),rgba)
        y = h+289
        end = 65+round(50/scales[key])
        draw.line((65,y,end,y), fill=ink,width=4)
        for x in (65,end):
            draw.line((x,y-6,x,y+6),fill=ink,width=3)
        draw.text(((65+end)/2,y-14),"50 mm",ink,font=font(16),anchor="ms")
        note = ("A · dělená sedla a zadní výběh     /     B · kotva vedená od čtyř M4 ke kladkám" if local else
                "Barevně jsou vyznačeny díly varianty. Společný pás a rám jsou šedé.")
        draw.text((320,y),note,muted,font=font(20),anchor="lm")
        im.save(OUT / (key+".png"))


if __name__ == "__main__":
    if "--render-study" in sys.argv:
        render(Path(sys.argv[-1]))
    else:
        parser = argparse.ArgumentParser(description=__doc__)
        parser.add_argument("--blender",default=os.getenv("BLENDER","blender"))
        args = parser.parse_args()
        with tempfile.TemporaryDirectory(dir=OUT,prefix=".nahled-") as directory:
            subprocess.run([args.blender,"-b","--python-exit-code","1","-P",str(OUT/"nahled.py"),
                            "--","--render-study",directory],check=True)
            publish(Path(directory))

