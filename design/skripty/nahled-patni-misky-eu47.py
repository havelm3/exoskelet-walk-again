"""Spustit v Blenderu pro čtyři panely a pak v Pythonu s Pillow pro sazbu."""
from pathlib import Path
import tempfile
import os
D=Path(__file__).resolve().parent.parent
OUT=Path(os.environ.get("EXO_NAHLED_TMP",tempfile.gettempdir()))/"exoskelet-c47-nahled"
OUT.mkdir(exist_ok=True)
try:
    import bpy
except ImportError:
    from PIL import Image,ImageDraw,ImageFont
    labels=["Sestavená chodidla zepředu","Pohled zezadu po vyjmutí stélek",
            "X+   ·   boční spoj po uvolnění","X−   ·   hladká plocha pod chodidlem"]
    img=Image.new("RGB",(1440,1010),"#eef1f0");draw=ImageDraw.Draw(img)
    def font(n,bold=False):return ImageFont.truetype("C:/Windows/Fonts/"+("segoeuib.ttf" if bold else "segoeui.ttf"),n)
    draw.text((34,15),"Oboustranné patní misky EU 47",font=font(38,True),fill="#203c45")
    draw.text((35,69),"Studie C   /   bílá – nosná skořepina     zelená – stélka     modrá – kotníková vidlice",font=font(23),fill="#315965")
    for i,caption in enumerate(labels):
        x=24+(i%2)*704;y=119+(i//2)*437
        img.paste(Image.open(OUT/f"{i}.png").convert("RGB").resize((686,375)),(x,y))
        draw.text((x+4,y+379),caption,font=font(22,True),fill="#203c45")
    img.save(D/"nahledy/studie-patni-misky-eu47.png")
else:
    from mathutils import Vector
    bpy.ops.wm.open_mainfile(filepath=str(D/"studie/studie-patni-misky-eu47.blend"))
    s=bpy.context.scene;ctrl=s.objects["EU47 | ovládání rozebrání"]
    for i,(eye,width,pos) in enumerate([((.26,-1,.78),.56,0),((-.18,1,.62),.56,0),
                                        ((.8,.57,.45),.21,1),((-.25,-.14,-1),.395,0)]):
        ctrl["Rozpad"]=float(pos);ctrl.update_tag();bpy.context.view_layer.update()
        stage=bpy.data.scenes.new("Patní detail");stage.world=bpy.data.worlds.new("Podklad");stage.world.color=(.32,.37,.38)
        dep=bpy.context.evaluated_depsgraph_get();printed=[]
        for o in s.objects:
            if not (o.name.startswith("C47 X") or "Výsuvná lišta | 5 děr" in o.name or "Kotník | průběžný čep" in o.name):continue
            if o.type!="MESH" or "límec" in o.name or "podlahou" in o.name:continue
            if i>=1 and "stélka" in o.name:continue
            if i==2 and ("X−" in o.name or "lišta" in o.name):continue
            if i==3 and ("X−" not in o.name or "lišta" in o.name):continue
            ev=o.evaluated_get(dep);mesh=bpy.data.meshes.new_from_object(ev,depsgraph=dep)
            v=bpy.data.objects.new(o.name+" detail",mesh);stage.collection.objects.link(v)
            v.matrix_world=ev.matrix_world;v.color=o.color
            if i<2 or i==3:printed.extend(v.matrix_world@a.co for a in v.data.vertices)
        # Centre the projected bounds. Crop the long shank sliders above the hinge in overview.
        center=Vector((.004,-.08,.06))
        if i==2:center=Vector((.15,.011,.068))
        if i==3:center=Vector((-.107,-.080,.03))
        camera=bpy.data.cameras.new("Oko");cam=bpy.data.objects.new("Oko",camera);stage.collection.objects.link(cam);stage.camera=cam
        cam.location=center+Vector(eye);cam.rotation_euler=(center-cam.location).to_track_quat("-Z","Y").to_euler()
        camera.type="ORTHO";camera.ortho_scale=width;camera.clip_start=.001
        stage.render.engine="BLENDER_WORKBENCH";shade=stage.display.shading
        shade.color_type="OBJECT";shade.light="STUDIO";shade.show_shadows=True;shade.show_cavity=True;shade.cavity_type="WORLD"
        shade.background_type="VIEWPORT";shade.background_color=(.062,.085,.099);stage.display.render_aa="8"
        stage.view_settings.view_transform="Standard"
        stage.render.resolution_x=850;stage.render.resolution_y=465;stage.render.resolution_percentage=100
        stage.render.filepath=str(OUT/f"{i}.png");bpy.ops.render.render(write_still=True,scene=stage.name)
