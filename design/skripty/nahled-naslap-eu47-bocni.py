"""Vykreslení paty, bočního spoje a rozebraných vrstev. Výstupní adresář za --."""
from pathlib import Path
import sys
import bpy
from mathutils import Vector
DIR=Path(__file__).resolve().parent.parent
OUT=Path(sys.argv[sys.argv.index("--")+1]);OUT.mkdir(exist_ok=True,parents=True)
def render(idx,old,explosion,mode,focus,eye,width):
    p=DIR/("archiv/studie-naslapu-eu47.blend" if old else "archiv/studie-naslapu-eu47-bocni.blend")
    bpy.ops.wm.open_mainfile(filepath=str(p));s=bpy.context.scene;h=s.objects["Kotník X+ | osa pasivního kloubu"]
    ctrl=s.objects["EU47 | ovládání rozebrání"];ctrl["Rozpad"]=float(explosion);ctrl.update_tag();bpy.context.view_layer.update()
    stage=bpy.data.scenes.new("Detail");stage.world=bpy.data.worlds.new("Pozadí");stage.world.color=(.15,.18,.20)
    inverse=h.matrix_world.inverted();dep=bpy.context.evaluated_depsgraph_get()
    for o in s.objects:
        if o.parent!=h or o.type not in ("MESH","CURVE") or any(c.name.startswith("EU47 | původní") for c in o.users_collection):continue
        n=o.name
        if not old and mode in ("layers","exploded","joint") and n.startswith(("B47 | řez podlahou","B47 | límec")):continue
        if mode=="layers" and n.startswith(("B47 | měkká","B47 | servisní víko")):continue
        if mode=="joint" and not n.startswith(("B47 | vnitřní pevná","B47 | kotníková","B47 | ramenní šroub")):continue
        if mode=="flex" and n.startswith(("B47 | měkká","B47 | límec vnitřní","B47 | servisní víko")):continue
        ev=o.evaluated_get(dep);mesh=bpy.data.meshes.new_from_object(ev,depsgraph=dep)
        obj=bpy.data.objects.new(n+" | detail",mesh);stage.collection.objects.link(obj)
        obj.matrix_world=inverse@ev.matrix_world;obj.color=o.color
    data=bpy.data.cameras.new("Oko");cam=bpy.data.objects.new("Oko",data);stage.collection.objects.link(cam);stage.camera=cam
    at=Vector(focus)/1000;cam.location=at+Vector(eye);cam.rotation_euler=(at-cam.location).to_track_quat("-Z","Y").to_euler()
    data.type="ORTHO";data.ortho_scale=width/1000;data.clip_start=.001
    stage.render.engine="BLENDER_WORKBENCH";shade=stage.display.shading
    shade.light="STUDIO";shade.color_type="OBJECT";shade.show_shadows=True;shade.show_cavity=True;shade.cavity_type="WORLD";shade.background_type="WORLD"
    stage.display.render_aa="8";stage.render.resolution_x=850;stage.render.resolution_y=480;stage.render.resolution_percentage=100
    stage.render.filepath=str(OUT/f"bok-{idx}.png");bpy.ops.render.render(write_still=True,scene=stage.name)
for args in [(0,True,0,"old",(-47,-95,-22),(.7,.19,.59),390),
             (1,False,0,"new",(-47,-95,-22),(.7,.19,.59),390),
             (2,False,0,"layers",(-47,-96,-19),(.5,.12,1),390),
             (3,False,1,"exploded",(-47,-95,5),(.84,.24,.31),395),
             (4,False,0,"joint",(-18,-28,-8),(.55,.65,.38),115),
             (5,False,.98,"joint",(-20,-28,-11),(.60,-.65,.42),135),
             (6,False,0,"flex",(-19,31,-15),(.35,.8,.39),97)]:
    render(*args)
