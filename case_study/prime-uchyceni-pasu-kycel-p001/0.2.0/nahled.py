"""Párový detail vodicí drážky B/C v sestavě studie. Spuštění v Pythonu s Pillow."""
import argparse
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile

OUT = Path(__file__).resolve().parent
WIDTH, HEIGHT = 665, 325


def render(directory):
    import bpy
    from mathutils import Euler, Vector

    bpy.ops.wm.open_mainfile(filepath=str(OUT / "studie.blend"))
    scene = bpy.context.scene
    camera_data = bpy.data.cameras.new("Porovnání drážek")
    camera = bpy.data.objects.new(camera_data.name, camera_data)
    scene.collection.objects.link(camera)
    scene.camera = camera
    camera_data.type = "ORTHO"
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.film_transparent = True
    scene.render.resolution_x = WIDTH
    scene.render.resolution_y = HEIGHT
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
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
    meshes = [o for o in scene.objects if o.type == "MESH"]
    for obj in meshes:
        if obj.animation_data:
            for driver in list(obj.animation_data.drivers):
                if driver.data_path in ("hide_render","hide_viewport"):
                    obj.driver_remove(driver.data_path)
        obj.hide_viewport = False
        obj.hide_set(False)
    bpy.context.view_layer.update()
    rails = {v: scene.objects[f"{v} | L | přímá kotva s vedením"] for v in ("B","C")}
    carrier = scene.objects["B | L | nosič kyčle"]
    rollers = {o for o in meshes if o.name.startswith("Bedra | nosná kladka L")}
    plates = {o for o in meshes if o.name.startswith(("Bedra | pohyblivá příložka L","Bedra | čep kladky L",
                                                      "Bedra | pevné spojení křídla s vozíkem L"))}
    screws = {o for o in meshes if o.name.startswith(("FIT X+ | M4 hlava ", "FIT X+ | M4 dřík "))}
    assert len(rollers)==2 and len(screws)==8 and len(plates)>=4
    for o in meshes:
        o.color = (.47,.52,.57,1)
    for o in rollers:
        o.color = (.96,.57,.07,1)
    for o in screws:
        o.color = (.72,.75,.80,1)
    rails["B"].color = (.15,.35,.56,1)
    rails["C"].color = (.02,.49,.40,1)
    carrier.color = (.26,.31,.36,1)
    roller_centers = [sum((o.matrix_world @ Vector(p) for p in o.bound_box), Vector())/8 for o in rollers]
    datum = sum(roller_centers,Vector())/2
    frames = {}
    for key, direction in (("bok",(1,0,0)),("shora",(0,0,1))):
        axis = Vector(direction)
        rotation = ((-axis).to_track_quat("-Z","Y") if key=="bok" else
                    Euler((0,0,math.pi/2)).to_quaternion())
        camera.rotation_euler = rotation.to_euler()
        inverse = rotation.inverted()
        fit = set(rails.values()) | rollers | screws | plates
        points = [inverse @ (o.matrix_world @ v.co) for o in fit for v in o.data.vertices]
        low, high = (Vector([f(p[i] for p in points) for i in range(3)]) for f in (min,max))
        center = (low+high)/2
        scale = max(high.x-low.x,(high.y-low.y)*WIDTH/HEIGHT)*1.12
        camera_data.ortho_scale = scale
        camera.location = rotation @ center + axis*2
        camera_data.clip_start = .001
        camera_data.clip_end = 2 + high.z-center.z + .002 if key=="shora" else 10
        frames[key] = {"mm_px":scale*1000/WIDTH, "datum_x":WIDTH*(.5+((inverse@datum).x-center.x)/scale)}
        for v, rail in rails.items():
            for stage in ("vozik","kladky"):
                visible = {rail,carrier} | screws | rollers
                if stage == "vozik":
                    visible |= plates
                for o in meshes:
                    o.hide_render = o not in visible
                bpy.context.view_layer.update()
                scene.render.filepath = str(directory / f"{key}-{v}-{stage}.png")
                bpy.ops.render.render(write_still=True)
    (directory/"kamery.json").write_text(json.dumps(frames),encoding="utf-8")


def publish(directory):
    from PIL import Image, ImageDraw, ImageFont

    def font(size, bold=False):
        for path in [Path(os.getenv("WINDIR","C:/Windows"))/"Fonts"/("segoeuib.ttf" if bold else "segoeui.ttf"),
                     "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"]:
            try:
                return ImageFont.truetype(str(path),size)
            except OSError:
                continue
        raise RuntimeError("Je vyžadováno Segoe UI nebo DejaVu Sans.")

    frames = json.loads((directory/"kamery.json").read_text())
    for key, label in (("bok","Boční pohled na vodicí drážku"),("shora","Půdorys vodicí drážky")):
        ink, muted = "#173142", "#455d6d"
        im = Image.new("RGB",(1500,1180),"white")
        draw = ImageDraw.Draw(im)
        draw.text((53,35),label,ink,font=font(43,True))
        draw.text((55,105),"Bok L (X+)   ·   obě varianty ve výchozí poloze vozíku   ·   přerušovaná čára označuje střed mezi kladkami",muted,font=font(22))
        draw.line((55,153,1445,153),fill="#cfdae0",width=2)
        for v, x, color, title in (("B",50,"#395b7e","B   /   0.1.0"),("C",785,"#00776b","C   /   0.2.0")):
            draw.text((x,179),title,color,font=font(27,True))
            draw.text((x,235),"← vpřed (−Y)",muted,font=font(19))
            draw.text((x+WIDTH,235),"vzad (+Y) →",muted,font=font(19),anchor="ra")
            for stage, y, caption in (("vozik",300,"Vozík a patka M4"),("kladky",740,"Odkryté kladky a konce vedení" if key=="bok" else "Vedení s odsazenou patkou")):
                draw.text((x,y-33),caption,ink,font=font(21,True))
                ref_x = round(x+frames[key]["datum_x"])
                for t in range(y+2,y+HEIGHT,13):
                    draw.line((ref_x,t,ref_x,min(t+6,y+HEIGHT)),fill="#8899a6",width=2)
                with Image.open(directory/f"{key}-{v}-{stage}.png") as part:
                    part=part.convert("RGBA")
                    im.paste(part,(x,y),part)
        end = 60+round(20/frames[key]["mm_px"])
        y=1120
        draw.line((60,y,end,y), fill=ink,width=4)
        for x in (60,end):
            draw.line((x,y-7,x,y+7),fill=ink,width=3)
        draw.text(((60+end)/2,y-14),"20 mm",ink,font=font(17),anchor="ms")
        draw.text((335,y),"Vedení B modře, vedení C zeleně. Zlatě jsou vyznačeny kladky.",muted,font=font(21),anchor="lm")
        im.save(OUT/(key+".png"))


if __name__=="__main__":
    if "--render-study" in sys.argv:
        render(Path(sys.argv[-1]))
    else:
        parser=argparse.ArgumentParser(description=__doc__)
        parser.add_argument("--blender",default=os.getenv("BLENDER","blender"))
        args=parser.parse_args()
        with tempfile.TemporaryDirectory(dir=OUT,prefix=".nahled-") as work:
            subprocess.run([args.blender,"-b","--python-exit-code","1","-P",str(OUT/"nahled.py"),
                            "--","--render-study",work],check=True)
            publish(Path(work))

