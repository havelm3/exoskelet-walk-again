"""Publikační náhledy studie. Spuštění v běžném Pythonu s Pillow, cestu k Blenderu lze zadat přes --blender."""
import argparse
import json
import math
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
VARIANTS = "ABCD"
COLORS = {"A": "#485a72", "B": "#007d75", "C": "#bd5d17", "D": "#74499b"}
INK, MUTED, GRID = "#192f3e", "#475d6b", "#d9e3e7"


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8-sig"))


def selected_variant():
    return read("vysledky.json")["doporuceni"]["varianta"] if (HERE / "vysledky.json").exists() else "D"


def render_scene(directory, bc_only=False):
    import bpy
    from mathutils import Vector

    bpy.ops.wm.open_mainfile(filepath=str(HERE / "studie.blend"))
    scene = bpy.context.scene
    camera_data = bpy.data.cameras.new("Ortografický pohled studie")
    camera = bpy.data.objects.new(camera_data.name, camera_data)
    scene.collection.objects.link(camera)
    scene.camera = camera
    camera_data.type = "ORTHO"
    camera_data.clip_start = 0.001
    camera_data.clip_end = 10
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.resolution_percentage = 100
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "OBJECT"
    scene.display.shading.show_cavity = True
    scene.display.shading.cavity_type = "WORLD"
    scene.view_settings.view_transform = "Standard"
    # Workbench needs collection visibility even for objects isolated in a hidden comparison branch.
    for collection in bpy.data.collections:
        collection.hide_render = False
        collection.hide_viewport = False

    def enable(layer):
        layer.exclude = False
        layer.hide_viewport = False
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
    variants = {v: [o for o in meshes if o.get("Studie varianta") == v and
                    o.get("Studie strana") == "X+"] for v in VARIANTS}
    for v, beams in variants.items():
        if len(beams) != 2:
            raise ValueError(f"{v}: očekávány dva nosníky X+, nalezeno {len(beams)}")
    bpy.context.view_layer.update()

    def frame(objects, direction, width, height, margin=1.09):
        axis = Vector(direction).normalized()
        rotation = (-axis).to_track_quat("-Z", "Y")
        points = [rotation.inverted() @ (o.matrix_world @ Vector(vertex))
                  for o in objects for vertex in o.bound_box]
        low, high = (Vector([func(p[i] for p in points) for i in range(3)])
                     for func in (min, max))
        center = (low + high) / 2
        scale = max((high.x-low.x)*max(1, height/width),
                    (high.y-low.y)*max(1, width/height))*margin
        scene.render.resolution_x, scene.render.resolution_y = width, height
        camera_data.ortho_scale = scale
        camera.location = rotation @ center + axis*2
        camera.rotation_euler = rotation.to_euler()
        return scale * 1000 / max(width, height)

    def save(name, visible, beam_color=(.02, .44, .40, 1)):
        visible = set(visible)
        for obj in meshes:
            obj.hide_render = obj not in visible
            if obj in visible:
                obj.hide_set(False)
                obj.hide_viewport = False
                role = obj.get("Role C")
                if obj.get("Studie varianta"):
                    obj.color = beam_color
                elif role == "kazeta":
                    obj.color = (.025, .48, .43, 1)
                elif role in ("vidlice", "celist"):
                    obj.color = (.16, .26, .41, 1)
                elif role:
                    obj.color = (.70, .73, .78, 1)
                else:
                    obj.color = (.60, .65, .67, 1)
        bpy.context.view_layer.update()
        scene.render.filepath = str(directory / (name + ".png"))
        bpy.ops.render.render(write_still=True)

    upgraded = [o for o in meshes if o.get("Úchyt C") and o["Strana C"] == "X+"]
    original_names = {o["Původní protikus"] for o in upgraded}
    roles = {"vidlice", "celist", "kazeta", "predni_pripoj", "zadni_pripoj",
             "predni_sverny", "zadni_sverny"}
    for station in ("horní", "dolní", "podkolenní", "lýtková"):
        members = [o for o in upgraded if o["Stanice C"] == station]
        assert len(members) == len(roles) and {o["Role C"] for o in members} == roles, station
    plus = [o for o in meshes if not o.get("Studie varianta") and not o.get("Úchyt C") and
            sum((o.matrix_world @ Vector(p)).x for p in o.bound_box) / 8 > 0]
    assert len(original_names) == len(upgraded) and original_names <= {o.name for o in plus}

    def assembly(variant, context):
        fixed = [o for o in context if variant != "C" or o.name not in original_names]
        return fixed + (upgraded if variant == "C" else []) + variants[variant]
    # Omit the pelvis and joint covers from this view to expose both rail ends.
    hardware_groups = {"Chodidlo", "Kloubové uložení", "Kotevní lišta a čep", "Kotvy manžet",
                       "MANZETA_ODSTRANENA_DOCASNE | tuhé nosné součástky"}
    hardware = [o for o in plus if any(c.name in hardware_groups for c in o.users_collection)]
    assert sum(o.users_collection[0].name == "Kotvy manžet" for o in hardware) == 24
    bounds = assembly("B", hardware) + assembly("C", hardware)
    scales = {}
    for label, direction, width in (("bok",(1,0,0),360),("celo",(0,-1,0),235)):
        scales[label] = frame(bounds,direction,width,850)
        for variant, color in (("B",(.025,.43,.38,1)),("C",(.88,.31,.045,1))):
            save(f"{label}-{variant}",assembly(variant,hardware),color)
    # Crop the real two rail assemblies with one fixed front camera, looking along +Y.
    camera.location = (.252,-1,.592)
    camera.rotation_euler = Vector((0,1,0)).to_track_quat("-Z","Y").to_euler()
    camera_data.ortho_scale = .167
    scene.render.resolution_x,scene.render.resolution_y = 500,650
    for variant,color in (("B",(.025,.43,.38,1)),("C",(.88,.31,.045,1))):
        save("koleno-"+variant,assembly(variant,hardware),color)
    orange = (.88, .31, .045, 1)
    local = [o for o in upgraded if o["Stanice C"] == "horní"]
    cassette = [o for o in local if o["Role C"] == "kazeta"]
    beam = [o for o in variants["C"] if o["Studie segment"] == "stehno"]
    for name, direction in (("uchyt-celo",(0,-1,0)),("uchyt-bok",(1,0,0)),
                            ("uchyt-shora",(0,0,1)),("uchyt-detail",(-.72,-.83,1.3))):
        scales[name] = frame(local, direction, 630, 405, margin=1.20)
        # Clip only the portion of the rail above this station in the plan view.
        if name == "uchyt-shora":
            heights = [(o.matrix_world @ Vector(corner)).z for o in local for corner in o.bound_box]
            camera_data.clip_start = camera.location.z - max(heights) - .002
            camera_data.clip_end = camera.location.z - min(heights) + .002
        save(name, local + beam, orange)
        camera_data.clip_start = .001
        camera_data.clip_end = 10
    for name, direction in (("kazeta",(0,0,1)), ("kazeta-sterbiny",(-1,0,0))):
        scales[name] = frame(cassette, direction, 420, 470, margin=1.14)
        save(name, cassette)
    scales["kazeta-sevreni"] = frame(local, (-.72,-.83,1.3), 450, 470, margin=1.14)
    save("kazeta-sevreni", local + beam, orange)
    if bc_only:
        (directory / "scales.json").write_text(json.dumps(scales))
        return
    scales["side"] = frame(sum(variants.values(), []), (1, 0, 0), 300, 850)
    for v, beams in variants.items():
        save(v, beams)
    whole = assembly(selected_variant(), plus)
    for name, direction in [("profile", (1, 0, 0)), ("assembly", (.63, -1.35, .18))]:
        scales[name] = frame(whole, direction, 560, 850)
        save(name, whole)
    (directory / "scales.json").write_text(json.dumps(scales))


def publish(directory, bc_only=False):
    from PIL import Image, ImageDraw, ImageFont

    rows = read("geometrie.json")["nosniky"]
    scales = json.loads((directory / "scales.json").read_text())
    fonts = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"

    def font(size, bold=False):
        for path in [fonts / ("segoeuib.ttf" if bold else "segoeui.ttf"),
                     "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"]:
            try:
                return ImageFont.truetype(str(path), size)
            except OSError:
                continue
        raise RuntimeError("Je vyžadováno Segoe UI nebo DejaVu Sans")

    def page(title, subtitle, height=1120):
        image = Image.new("RGB", (1480, height), "white")
        draw = ImageDraw.Draw(image)
        draw.text((56, 32), title, INK, font=font(43, True))
        draw.text((58, 103), subtitle, MUTED, font=font(23))
        draw.line((58, 151, 1422, 151), fill=GRID, width=2)
        return image, draw

    def tile(image, name, xy):
        with Image.open(directory / (name + ".png")) as part:
            part = part.convert("RGBA")
            image.paste(part, xy, part)

    def scale_bar(draw, x, y, mm_per_px, length=100):
        end = x + round(length/mm_per_px)
        draw.line((x,y,end,y), fill=INK, width=4)
        for pos in (x,end):
            draw.line((pos,y-6,pos,y+6), fill=INK,width=3)
        draw.text(((x+end)/2,y-14),f"{length} mm",INK,font=font(17),anchor="ms")

    image, draw = page("B a C v sestavě pravé nohy",
                       "Pravá noha X+   ·   B s původními úchyty   ·   C s přemístěnými objímkami a kazetami ve čtyřech stanicích",1190)
    draw.line((740,172,740,1138),fill=GRID,width=2)
    for x,variant,title in ((55,"B","Přímá trasa"),(790,"C","Mělký oblouk")):
        draw.text((x+15,175),f"{variant}   {title}",COLORS[variant],font=font(33,True))
        draw.text((x+180,238),"Z boku",INK,font=font(22),anchor="mt")
        draw.text((x+518,238),"Čelně",INK,font=font(22),anchor="mt")
        tile(image,"bok-"+variant,(x,285))
        tile(image,"celo-"+variant,(x+401,285))
        scale_bar(draw,x+30,1155,scales["bok"])
    image.save(HERE / "porovnani-b-c-bok.png")
    image, draw = page("Přechod stehna nad kolenem",
                       "Pohled zepředu na pravé koleno. V B i C vychází nosník ze stejného sedla a plynule stoupá k dolnímu úchytu.",925)
    for x,variant in ((125,"B"),(850,"C")):
        draw.text((x+250,185),"Varianta "+variant,COLORS[variant],font=font(29,True),anchor="mt")
        tile(image,"koleno-"+variant,(x,223))
    scale_bar(draw,75,895,167/650,25)
    image.save(HERE / "detail-koleno-b-c.png")
    image, draw = page("Horní stehenní úchyt varianty C",
                       "Pravá noha X+   ·   nosník oranžově, kazeta zeleně, objímka tmavě modře a šrouby světle šedě", 1300)
    for i, (name, title) in enumerate((
            ("uchyt-celo","Zepředu  ·  z −Y"), ("uchyt-bok","Z boku  ·  z +X"),
            ("uchyt-shora","Shora  ·  místní řez nosníkem"), ("uchyt-detail","Šikmo  ·  složená stanice"))):
        x, y = 55+(i%2)*721, 176+(i//2)*550
        draw.text((x+315,y),title,INK,font=font(25,True),anchor="mt")
        tile(image,name,(x,y+65))
        scale_bar(draw,x+30,y+505,scales[name],20)
    image.save(HERE / "uchyt-c-pohledy.png")

    image, draw = page("Kazeta a sevření nosníku",
                       "Varianta C   ·   horní stehenní stanice X+   ·   samostatná kazeta a její poloha v sestavě", 850)
    for name, title, x in (("kazeta","Dvě přípojná oka M4",50),
                           ("kazeta-sterbiny","Dvě páskové štěrbiny",525),
                           ("kazeta-sevreni","Objímka na nosníku",1000)):
        draw.text((x+210,190),title,INK,font=font(24,True),anchor="mt")
        tile(image,name,(x,245))
        scale_bar(draw,x+25,790,scales[name],20)
    image.save(HERE / "kazeta-c-detail.png")
    if bc_only:
        return

    image, draw = page("Nosníky z boku", "Pravá noha X+   ·   ortografický pohled z +X   ·   výška Z nahoru, +Y doprava   ·   společné měřítko")
    for idx, variant in enumerate(VARIANTS):
        x = 70 + idx*351
        draw.text((x+150,181),f"Varianta {variant}",COLORS[variant],font=font(28,True),anchor="mt")
        tile(image, variant, (x,221))
    scale_bar(draw,72,1088,scales["side"])
    image.save(HERE / "porovnani-bok.png")

    image, draw = page("Celá pravá noha v sestavě", f"Varianta {selected_variant()}   ·   oba nosníky jsou vyznačeny zeleně   ·   ortografické pohledy")
    for idx, (name, label) in enumerate([("profile","Z boku  ·  z +X"),("assembly","Šikmo zepředu")]):
        x = 85 + idx*701
        draw.text((x+280,178),label,INK,font=font(26,True),anchor="mt")
        tile(image,name,(x,210))
        scale_bar(draw,x+30,1080,scales[name])
    image.save(HERE / "cela-noha.png")

    image, draw = page("Překryv střednic", "Pravá noha X+   ·   souřadnice sestavy v mm   ·   vodorovná osa je zvětšena pro odečtení odchylek", 1080)
    for i, variant in enumerate(VARIANTS):
        x = 460 + i*155
        draw.line((x,191,x+39,191),fill=COLORS[variant],width=5)
        draw.text((x+49,190),variant,INK,font=font(23,True),anchor="lm")
    for idx, seg in enumerate(["stehno","holen"]):
        selected = [r for r in rows if r["segment"]==seg and r["strana"]=="X+"]
        for j, (component, axis) in enumerate([(0,"X"),(1,"Y")]):
            left, top = 140 + j*695, 280 + idx*397
            width,height=550,260
            pts=[p for r in selected for p in r["strednice_mm"]]
            def bounds(k, interval):
                a=min(p[k] for p in pts); b=max(p[k] for p in pts)
                return math.floor((a-1)/interval)*interval, math.ceil((b+1)/interval)*interval
            lo,hi=bounds(component,10); bot,up=bounds(2,50)
            def xy(p):
                return left+(p[component]-lo)/(hi-lo)*width, top+height-(p[2]-bot)/(up-bot)*height
            draw.text((left,top-50),("Stehno" if idx==0 else "Holeň")+"   /   "+("čelně" if j==0 else "z boku"),INK,font=font(23,True))
            for val in range(bot,up+1, 100 if up-bot>450 else 50):
                y=top+height-(val-bot)/(up-bot)*height
                draw.line((left,y,left+width,y),fill=GRID,width=2)
                draw.text((left-12,y),str(val),MUTED,font=font(18),anchor="rm")
            for val in range(lo,hi+1,10 if hi-lo<110 else 20):
                x=left+(val-lo)/(hi-lo)*width
                draw.line((x,top,x,top+height),fill=GRID,width=1)
                draw.text((x,top+height+6),str(val),MUTED,font=font(17),anchor="mt")
            draw.text((left-75,top-25),"Z",INK,font=font(19,True))
            draw.text((left+width+13,top+height),axis,INK,font=font(19,True),anchor="lm")
            for r in sorted(selected,key=lambda item:item["varianta"]):
                draw.line([xy(p) for p in r["strednice_mm"]],fill=COLORS[r["varianta"]],width=3)
    image.save(HERE / "prekryv-strednic.png")

    image, draw = page("Vzdálenost nosníku od středu ok", "Vodorovný řez v rovině stanice   ·   středy dvou ok M4 určují referenční bod   ·   vzdálenosti v mm", 880)
    positions = {}
    for r in rows:
        for st in r["stanice"]:
            positions.setdefault(st["nazev"],{})[r["varianta"],r["strana"]] = st["vzdalenost_mm"]
    group_x = [380 + i*281 for i in range(4)]
    draw.text((65,263),"Stanice",MUTED,font=font(22,True))
    for variant,x in zip(VARIANTS,group_x):
        draw.text((x+100,200),"Varianta "+variant,COLORS[variant],font=font(27,True),anchor="mt")
        for i,side in enumerate(("X+","X−")):
            draw.text((x+40+i*120,265),side,MUTED,font=font(21),anchor="mt")
    for idx,(station,values) in enumerate(positions.items()):
        y=330+idx*91
        draw.rectangle((55,y-9,1415,y+62), fill="#f3f7f8" if idx%2==0 else "white")
        draw.text((65,y+21),station.capitalize(),INK,font=font(25,True),anchor="lm")
        for variant,x in zip(VARIANTS,group_x):
            for i,side in enumerate(("X+","X−")):
                val=values[variant,side]
                draw.text((x+40+i*120,y+20),f"{val:.2f}".replace(".",","),INK,font=font(24),anchor="mm")
    draw.text((60,780),"Tolerance vzdálenosti není stanovena. Tabulka uvádí digitální měření.",MUTED,font=font(22))
    image.save(HERE / "stanice.png")


if __name__ == "__main__":
    if "--render-study" in sys.argv:
        render_scene(Path(sys.argv[-1]),"--bc" in sys.argv)
    else:
        parser=argparse.ArgumentParser(description=__doc__)
        parser.add_argument("--blender", default=os.environ.get("BLENDER", "blender"))
        parser.add_argument("--bc", action="store_true", help="Vykreslit jen pohled B a C s úchyty.")
        args=parser.parse_args()
        with tempfile.TemporaryDirectory(dir=HERE, prefix=".nahled-") as working:
            subprocess.run([args.blender,"-b","--python-exit-code","1","--python",str(Path(__file__).resolve()),
                            "--","--render-study",*(["--bc"] if args.bc else []),working],check=True)
            publish(Path(working),args.bc)




