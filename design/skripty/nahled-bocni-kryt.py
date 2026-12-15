"""Přístup ze strany kolene a rozpad geometrie vstupní komory."""
from pathlib import Path
import tempfile
import bpy
from mathutils import Vector
s=bpy.context.scene;c=s.objects["Sestava | ovládání obou nohou"];d=bpy.data.cameras.new("Kamera");cam=bpy.data.objects.new("Kamera",d);s.collection.objects.link(cam);s.camera=cam
s.render.engine="BLENDER_WORKBENCH";sh=s.display.shading;sh.light="STUDIO";sh.color_type="OBJECT";sh.show_cavity=True;sh.cavity_type="WORLD";sh.show_shadows=True
sh.background_type="WORLD";s.world.color=(.10,.14,.16);d.type="ORTHO";s.render.resolution_x=580;s.render.resolution_y=550;s.render.resolution_percentage=100;s.display.render_aa="8"
is_old=not any("rotující překryv" in o.name for o in s.objects)
def hide(o):
 if o.animation_data:
  for curve in o.animation_data.drivers:
   if curve.data_path=="hide_render":curve.mute=True
 o.hide_render=True
for o in s.objects:
 if o.hide_get() or (not o.name.startswith(("Koleno IKO | IKO","Koleno IKO | vnější kroužek","Koleno IKO | unášeč","A | stehenní nosník mezi oběma klouby","Holenní spojka X+ | koleno ke kotníku","Koleno P |"))):hide(o)
c["Koleno ručně °"]=52.;c.update_tag();bpy.context.view_layer.update()
for i in ([0] if is_old else [1,2]):
 if i==2:
  for o in s.objects:
   if not o.name.startswith("Koleno P |"):hide(o)
   elif "vnitřní clona" in o.name or "měkký lem čelní" in o.name or "hlava" in o.name or "dřík" in o.name:
    o.location.x-=.081
   elif "rotující" in o.name or "sedlo překryvu" in o.name:o.location.x-=.039
  bpy.context.view_layer.update()
 target=s.objects["Koleno IKO | pevná osa"].matrix_world.translation.copy()
 if i==2:target.x-=.025
 cam.location=target+Vector((.12,-.38,.14) if i<2 else (-.21,-.37,.19));cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler()
 d.ortho_scale=.20 if i<2 else .21;d.clip_start=.29 if i<2 else .27;d.clip_end=.63
 s.render.filepath=str(Path(tempfile.gettempdir())/f"bat-bok-{i}.png");bpy.ops.render.render(write_still=True)
