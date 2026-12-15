"""Zadní modul, přímé zobrazení uložené geometrie před a po."""
from pathlib import Path
import tempfile
import bpy
from mathutils import Vector
s=bpy.context.scene;c=s.objects["Sestava | ovládání obou nohou"];before="pred-baterii" in bpy.data.filepath
d=bpy.data.cameras.new("Kamera");cam=bpy.data.objects.new("Kamera",d);s.collection.objects.link(cam);s.camera=cam
s.render.engine="BLENDER_WORKBENCH";sh=s.display.shading;sh.light="STUDIO";sh.color_type="OBJECT";sh.show_cavity=True;sh.cavity_type="WORLD";sh.show_shadows=True
sh.background_type="WORLD";s.world.color=(.105,.13,.15);d.type="ORTHO"
s.render.resolution_x=660;s.render.resolution_y=640;s.render.resolution_percentage=100;s.display.render_aa="5"
for o in s.objects:
    if o.hide_get():o.hide_render=True
c["Zobrazit figurínu"]=True;c.update_tag();bpy.context.view_layer.update()
for i in ([0] if before else [1,2]):
    if i==2:
        c["Zobrazit figurínu"]=False;c["Otevřít víko baterie"]=True;c["Vyjmutí baterie"]=.87;c.update_tag();bpy.context.view_layer.update()
    target=Vector((.004,.08,1.21) if i<2 else (.004,.24,1.125));cam.location=target+Vector((.70,2,.48) if i<2 else (1.55,2,.8))
    cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler();d.ortho_scale=.76 if i<2 else .53
    s.render.filepath=str(Path(tempfile.gettempdir())/f"bat-pack-{i}.png");bpy.ops.render.render(write_still=True)
