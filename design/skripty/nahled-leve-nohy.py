"""Dvojice ortografických pohledů přímo z uložené studie."""
from pathlib import Path
import tempfile
import bpy
from mathutils import Vector

s=bpy.context.scene
d=bpy.data.cameras.new("Kamera");cam=bpy.data.objects.new("Kamera snímku",d);s.collection.objects.link(cam);s.camera=cam
s.render.engine="BLENDER_WORKBENCH";sh=s.display.shading;sh.light="STUDIO";sh.color_type="OBJECT"
sh.show_cavity=True;sh.cavity_type="WORLD";sh.show_shadows=True
sh.background_type="WORLD";s.world.color=(.09,.12,.15)
d.type="ORTHO";s.render.resolution_x=680;s.render.resolution_y=820;s.render.resolution_percentage=100;s.display.render_aa="8"
for o in s.objects:
    if o.name.startswith("FIT |") or o.hide_get():
        o.hide_render=True
for i,frame in enumerate((1,40)):
    s.frame_set(frame)
    focus=Vector((.004,.012,.535 if i==0 else .44));cam.location=focus+Vector((-.20,-2,.12) if not i else (-1.35,-1.7,.35))
    cam.rotation_euler=(focus-cam.location).to_track_quat("-Z","Y").to_euler()
    d.ortho_scale=1.27 if not i else 1.17
    s.render.filepath=str(Path(tempfile.gettempdir())/f"leva-fit-{i}.png")
    bpy.ops.render.render(write_still=True)
