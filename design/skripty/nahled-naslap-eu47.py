"""Vykreslí aktualizovaný a výchozí Blender ze shodné kamery. Výstupní adresář za --."""
from pathlib import Path
import sys
import bpy
from mathutils import Vector
DIR=Path(__file__).resolve().parent.parent
OUT=Path(sys.argv[sys.argv.index("--")+1])
OUT.mkdir(parents=True,exist_ok=True)
def render(old,idx,explosion,mode,focus,eye,span):
    bpy.ops.wm.open_mainfile(filepath=str(DIR/("hlavni-model/osazena-strana.blend" if old else "archiv/studie-naslapu-eu47.blend")))
    sc=bpy.context.scene
    h=sc.objects["Kotník X+ | osa pasivního kloubu"]
    if not old:
        ctl=sc.objects["EU47 | ovládání rozebrání"];ctl["Rozpad"]=explosion;ctl.update_tag()
    sc.objects["Sestava | ovládání obou nohou"]["Póza rámu"]=-1
    bpy.context.view_layer.update()
    dep=bpy.context.evaluated_depsgraph_get()
    stage=bpy.data.scenes.new("Vizualizace")
    stage.world=bpy.data.worlds.new("Pozadí");stage.world.color=(.15,.19,.21)
    inverse=h.matrix_world.inverted()
    for o in sc.objects:
        if o.type not in ("MESH","CURVE") or o.parent!=h:continue
        if not old and any(c.name.startswith("EU47 | původní") for c in o.users_collection):continue
        n=o.name
        if mode=="zones" and (n.startswith(("47 | tvarovaná","47 | pevná vložená","47 | snímatelné","47 | pružné sevření snímatelná"))):continue
        if mode=="hardware" and not n.startswith(("47 | pevná vložená","47 | protikus","47 | výsuvný","47 | kotva zásuvky")):continue
        if mode=="stack" and n.startswith(("47 | snímatelné","47 | šroub odlehčení","47 | pružné sevření","FPC | odpojitelný")):continue
        if old and ("reference" in n.lower() or n.startswith("Obuv | orientační")):continue
        if (n.startswith("FIT") or n.startswith("Oga") or "kontrolní" in n.lower()):continue
        ev=o.evaluated_get(dep);mesh=bpy.data.meshes.new_from_object(ev,depsgraph=dep)
        obj=bpy.data.objects.new(n+" | náhled",mesh);stage.collection.objects.link(obj)
        obj.matrix_world=inverse@ev.matrix_world;obj.color=o.color
    cam_data=bpy.data.cameras.new("Foto");cam=bpy.data.objects.new("Foto",cam_data)
    stage.collection.objects.link(cam);stage.camera=cam
    at=Vector(focus)/1000;cam.location=at+Vector(eye);cam.rotation_euler=(at-cam.location).to_track_quat("-Z","Y").to_euler()
    cam_data.type="ORTHO";cam_data.ortho_scale=span/1000;cam_data.clip_start=.001
    stage.render.engine="BLENDER_WORKBENCH";shade=stage.display.shading
    shade.light="STUDIO";shade.color_type="OBJECT";shade.show_shadows=True;shade.show_cavity=True;shade.cavity_type="WORLD"
    shade.background_type="WORLD";stage.display.render_aa="8"
    stage.render.resolution_x=850;stage.render.resolution_y=480;stage.render.resolution_percentage=100
    stage.render.filepath=str(OUT/f"naslap-{idx}.png")
    bpy.ops.render.render(write_still=True,scene=stage.name)
for i,old,ex,mode,focus,eye,width in [
 (0,True,0,"old",(-49,-97,-32),(.72,.22,.52),390),
 (1,False,0,"new",(-49,-97,-32),(.72,.22,.52),390),
 (2,False,0,"zones",(-49,-99,-35),(.55,.12,1.12),385),
 (3,False,1,"stack",(-49,-95,2),(.84,.24,.31),395),
 (4,False,.42,"hardware",(-47,51,-28),(.65,.93,.6),108),
 (5,False,0,"hardware",(-50,51,-35),(.65,.93,.6),108)]:
    if "detail" not in sys.argv or mode=="hardware":render(old,i,ex,mode,focus,eye,width)
