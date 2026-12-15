from pathlib import Path
import tempfile
import bpy
from mathutils import Vector

s=bpy.context.scene;c=s.objects["FIT X+ | ovládání studie"]
s.objects["Figurína | tělo 1700 mm"].hide_render=True
d=bpy.data.cameras.new("Kamera");cam=bpy.data.objects.new("Kamera",d);s.collection.objects.link(cam);s.camera=cam
s.render.engine="BLENDER_WORKBENCH";sh=s.display.shading;sh.light="STUDIO";sh.color_type="OBJECT"
sh.show_cavity=True;sh.cavity_type="WORLD";sh.show_shadows=True
sh.background_type="WORLD";s.world.color=(.12,.15,.17)
d.type="ORTHO";s.render.resolution_x=660;s.render.resolution_y=640;s.render.resolution_percentage=100;s.display.render_aa="8"
for o in s.objects:
    if o.name.startswith("FIT |") or o.hide_get():o.hide_render=True
for i in range(3):
    s.frame_set(1 if i<2 else 40)
    c["Pánev před úpravou"]=i==0;c["Silové vedení bez vík"]=i==2;c.update_tag();bpy.context.view_layer.update()
    focus=Vector((.004,.089,.915) if i<2 else (.0,.06,.65))
    cam.location=focus+Vector((.75,2,.75) if i<2 else (1.3,1.2,.25));cam.rotation_euler=(focus-cam.location).to_track_quat("-Z","Y").to_euler()
    d.ortho_scale=.78 if i<2 else 1.17
    s.render.filepath=str(Path(tempfile.gettempdir())/f"panev-rozhrani-{i}.png");bpy.ops.render.render(write_still=True)
