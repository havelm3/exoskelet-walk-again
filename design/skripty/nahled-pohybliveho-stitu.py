"""Čtyři pohledy na skutečnou uloženou studii, včetně řezu zadní mechanikou."""
from pathlib import Path
import tempfile,bpy
from mathutils import Vector
s=bpy.context.scene;c=s.objects["Sestava | ovládání obou nohou"];root=s.objects["FIT X+ | posun rámu vůči stojné noze"]
d=bpy.data.cameras.new("Kamera");cam=bpy.data.objects.new("Kamera",d);s.collection.objects.link(cam);s.camera=cam
s.render.engine="BLENDER_WORKBENCH";sh=s.display.shading;sh.light="STUDIO";sh.color_type="OBJECT";sh.show_cavity=True;sh.cavity_type="WORLD";sh.show_shadows=True
sh.background_type="WORLD";s.world.color=(.10,.13,.15);d.type="ORTHO";s.render.resolution_x=720;s.render.resolution_y=635;s.render.resolution_percentage=100;s.display.render_aa="8"
defaults={o:o.hide_render or o.hide_get() for o in s.objects}
views=(((.004,.088,1.083),(1,.27,.12),1.01,0,"body"),((.004,.088,1.083),(1,.27,.12),1.01,23,"body"),((.004,.20,1.020),(-.8,1.0,.38),.91,12,"mech"),((.00,.30,.876),(1,.35,.30),.58,23,"drive"))
for i,(at,vec,width,angle,mode) in enumerate(views):
 for k,v in (("Póza rámu",0),("Póza těla",0),("Řízený předklon štítu °",float(angle)),("Zobrazit figurínu",True),("Inspekce sevření brzdy",True)):c[k]=v
 c.update_tag();bpy.context.view_layer.update()
 for o,hidden in defaults.items():
  if o==cam:continue
  if o.animation_data:
   for fc in o.animation_data.drivers:
    if fc.data_path=="hide_render":fc.mute=True
  if mode=="body":show=o.get("Studie pohyblivého štítu") or o.get("Zádová opěrka") or o.get("Štít torza") or o.get("Zadní modul") or o.get("Nosný bederní pás") or o.name in ("Figurína | tělo 1700 mm","Nosič | zádová deska") or "polovina pánevní výztuhy" in o.name
  else:show=o.get("Studie pohyblivého štítu") or o.name.startswith(("Trup | pevný zadní štít","Opěrka | tvarovaná","Nosič | stojina oblouku","Trup | nosná stojina")) or "polovina pánevní výztuhy" in o.name
  o.hide_render=not show or (hidden and o.name!="Figurína | tělo 1700 mm")
 target=root.matrix_world@Vector(at);cam.location=target+Vector(vec);cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler();d.ortho_scale=width
 s.render.filepath=str(Path(tempfile.gettempdir())/f"pohyblivy-stit-{i}.png");bpy.ops.render.render(write_still=True)
