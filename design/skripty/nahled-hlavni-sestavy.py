"""Náhled výchozí hlavní sestavy. Dva pohledy na skutečnou uloženou geometrii."""
from pathlib import Path
import tempfile
import bpy
from mathutils import Vector
s=bpy.context.scene;d=bpy.data.cameras.new("Kamera");cam=bpy.data.objects.new("Kamera",d);s.collection.objects.link(cam);s.camera=cam
s.render.engine="BLENDER_WORKBENCH";sh=s.display.shading;sh.light="STUDIO";sh.color_type="OBJECT";sh.show_cavity=True;sh.cavity_type="WORLD";sh.show_shadows=True
sh.background_type="WORLD";s.world.color=(.105,.13,.15);d.type="ORTHO"
s.render.resolution_x=720;s.render.resolution_y=835;s.render.resolution_percentage=100;s.display.render_aa="8"
for o in s.objects:
    if o.hide_get():o.hide_render=True
for i in range(2):
    target=Vector((.004,.052,.72));cam.location=target+Vector((-.9,-2.5,.4) if not i else (.9,2.1,.4))
    cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler();d.ortho_scale=1.63
    s.render.filepath=str(Path(tempfile.gettempdir())/f"hlavni-nohy-{i}.png");bpy.ops.render.render(write_still=True)
