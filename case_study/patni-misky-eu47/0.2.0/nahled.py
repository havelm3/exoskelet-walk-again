"""V Blenderu vykreslí čtyři pohledy, v Pythonu s Pillow složí srovnávací list."""
from pathlib import Path
import os,tempfile
OUT=Path(__file__).resolve().parent
TMP=Path(os.environ.get("EXO_NAHLED_TMP",tempfile.gettempdir()))/"exo-misky-020"
TMP.mkdir(exist_ok=True)
try:
    import bpy
except ImportError:
    from PIL import Image,ImageDraw,ImageFont
    page=Image.new("RGB",(1420,974),"#edf2f2");d=ImageDraw.Draw(page)
    def font(n,b=False):return ImageFont.truetype("C:/Windows/Fonts/"+("segoeuib.ttf" if b else "segoeui.ttf"),n)
    d.text((24,10),"Boční uchycení patní misky",font=font(39,True),fill="#193d48")
    d.text((26,67),"EU 47   /   obě nohy   /   revize 0.2.0",font=font(23),fill="#305966")
    for i,desc in enumerate(("Původní spoj   ·   vystouplé hlavy a schod pod přírubou","0.2.0   ·   zapuštěné hlavy a plynulá nosná stojina",
                             "Rozpojení   ·   bota se odděluje do strany","Vnitřní plocha vidlice   ·   smykový klíč pod otvory")):
        x=22+700*(i%2);y=113+422*(i//2)
        page.paste(Image.open(TMP/f"{i}.png").convert("RGB").resize((675,365)),(x,y))
        d.text((x+4,y+369),desc,font=font(19,True),fill="#193d48")
    page.save(OUT/"uchyceni-pred-po.png")
else:
    from mathutils import Vector
    for i in range(4):
        src=(OUT.parents[2]/"design"/"studie/studie-patni-misky-eu47.blend") if i==0 else OUT/"patni-misky-eu47.blend"
        bpy.ops.wm.open_mainfile(filepath=str(src));s=bpy.context.scene
        ctrl=s.objects["EU47 | ovládání rozebrání"];ctrl["Rozpad"]=.91 if i==2 else 0.;ctrl.update_tag();bpy.context.view_layer.update()
        h=s.objects["Kotník X+ | osa pasivního kloubu"]
        tmp=bpy.data.scenes.new("Detail spoje");tmp.world=bpy.data.worlds.new("Podklad")
        for obj in s.objects:
            if not (obj.name.startswith("C47 X+ |") or obj.name.startswith(("Výsuvná lišta |","Kotník | průběžný čep","Kotník | hlava čepu"))):continue
            if any(k in obj.name for k in ("podlahou","límec")) or (i==3 and "vidlice" not in obj.name):continue
            if i>=2 and "stélka" in obj.name:continue
            dep=bpy.context.evaluated_depsgraph_get();ev=obj.evaluated_get(dep)
            mesh=bpy.data.meshes.new_from_object(ev,depsgraph=dep);dupe=bpy.data.objects.new(obj.name+" detail",mesh)
            tmp.collection.objects.link(dupe);dupe.matrix_world=h.matrix_world.inverted()@ev.matrix_world;dupe.color=obj.color
        eye=(1.,-.39,.19) if i<2 else ((.83,-.76,.58) if i==2 else (-.94,-.32,.37))
        target=Vector((-.006,-.019,-.012)) if i<2 else (Vector((-.006,-.021,-.012)) if i==2 else Vector((-.005,-.014,-.006)))
        data=bpy.data.cameras.new("Oko");cam=bpy.data.objects.new("Oko",data);tmp.collection.objects.link(cam);tmp.camera=cam
        cam.location=target+Vector(eye);cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler()
        data.type="ORTHO";data.clip_start=.001;data.ortho_scale=.112 if i<2 else (.132 if i==2 else .090)
        tmp.render.engine="BLENDER_WORKBENCH";shade=tmp.display.shading;shade.color_type="OBJECT";shade.light="STUDIO"
        shade.background_type="VIEWPORT";shade.background_color=(.055,.083,.101);shade.show_shadows=False
        shade.show_cavity=True;shade.cavity_type="BOTH";tmp.display.render_aa="8";tmp.view_settings.view_transform="Standard"
        tmp.render.resolution_x=850;tmp.render.resolution_y=460;tmp.render.resolution_percentage=100
        tmp.render.filepath=str(TMP/f"{i}.png");bpy.ops.render.render(write_still=True,scene=tmp.name)
