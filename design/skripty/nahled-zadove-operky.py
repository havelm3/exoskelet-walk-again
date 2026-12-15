"""Čtyři detaily z aktuální hlavní sestavy. Odebrané díly platí pouze pro náhled."""
import tempfile
from pathlib import Path
import bpy
from mathutils import Vector
s=bpy.context.scene;c=s.objects["Sestava | ovládání obou nohou"];root=s.objects["FIT X+ | posun rámu vůči stojné noze"]
d=bpy.data.cameras.new("Kamera");cam=bpy.data.objects.new("Kamera",d);s.collection.objects.link(cam);s.camera=cam
s.render.engine="BLENDER_WORKBENCH";sh=s.display.shading;sh.light="STUDIO";sh.color_type="OBJECT";sh.show_cavity=True;sh.cavity_type="WORLD";sh.show_shadows=True
sh.background_type="WORLD";s.world.color=(.105,.13,.15);d.type="ORTHO"
s.render.resolution_x=720;s.render.resolution_y=635;s.render.resolution_percentage=100;s.display.render_aa="8"
original={o:o.hide_render or o.hide_get() for o in s.objects}
views=(((.004,.145,1.173),(-.31,-1,.12),.267,0,0),((.004,.105,1.17),(1,.05,.05),.405,0,0),((.004,.065,1.175),(1,.045,.02),.52,2,0),((.004,.14,1.229),(.57,-1,.20),.410,0,1))
for i,(at,vec,width,pose,rem) in enumerate(views):
 for k,v in (("Póza rámu",pose),("Póza těla",pose),("Sejmout zádové výstelky",rem),("Zobrazit figurínu",i in (1,2))):c[k]=v
 c.update_tag();bpy.context.view_layer.update()
 for o,hidden in original.items():
  if o==cam:continue
  if o.animation_data:
   for fc in o.animation_data.drivers:
    if fc.data_path=="hide_render":fc.mute=True
  if i in (0,3):show=o.get("Zádová opěrka") or o.name=="Nosič | zádová deska"
  else:show=o.get("Zádová opěrka") or o.get("Zadní modul") or o.get("Řídicí instalace") or o.name=="Figurína | tělo 1700 mm"
  o.hide_render=not show or (hidden and o.name!="Figurína | tělo 1700 mm")
 target=root.matrix_world@Vector(at);cam.location=target+Vector(vec);cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler();d.ortho_scale=width
 s.render.filepath=str(Path(tempfile.gettempdir())/f"zadova-operka-{i}.png");bpy.ops.render.render(write_still=True)
