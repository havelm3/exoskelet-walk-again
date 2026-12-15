import bpy,tempfile
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene;c=s.objects["Sestava | ovládání obou nohou"];root=s.objects["FIT X+ | posun rámu vůči stojné noze"]
d=bpy.data.cameras.new("Kamera");cam=bpy.data.objects.new("Kamera",d);s.collection.objects.link(cam);s.camera=cam
s.render.engine="BLENDER_WORKBENCH";sh=s.display.shading;sh.light="STUDIO";sh.color_type="OBJECT";sh.show_cavity=True;sh.cavity_type="WORLD";sh.show_shadows=True
sh.background_type="WORLD";s.world.color=(.105,.13,.15);d.type="ORTHO";s.render.resolution_x=720;s.render.resolution_y=635;s.render.resolution_percentage=100;s.display.render_aa="8"
defaults={o:o.hide_render or o.hide_get() for o in s.objects}
views=(((-.080,.0,1.19),(-.32,-1,.49),.664,0,0,0,0),((-.035,.095,1.225),(.53,1.15,.42),.63,0,0,0,1),((-.293,-.055,1.125),(.87,-.77,1.15),.390,0,0,.92,0),((-.005,.005,1.21),(-1,.03,.13),.71,2,1,0,1))
for i,(at,vec,width,pose,op,rem,figure) in enumerate(views):
 for k,v in (("Póza rámu",pose),("Póza těla",pose),("Seřízení pásů pro pózu",pose),("Rozepnout trupové pásy",op),("Vyjmout telefon",rem),("Zobrazit figurínu",bool(figure))):c[k]=v
 c.update_tag();bpy.context.view_layer.update()
 for o,hidden in defaults.items():
  if o==cam:continue
  if o.animation_data:
   for fc in o.animation_data.drivers:
    if fc.data_path=="hide_render":fc.mute=True
  show=o.get("Štít torza") or o.get("Zádová opěrka") or o.get("Zadní modul") or o.get("Řídicí instalace") or o.name=="Figurína | tělo 1700 mm" and figure
  o.hide_render=not show or (hidden and o.name!="Figurína | tělo 1700 mm")
 target=root.matrix_world@Vector(at);cam.location=target+Vector(vec);cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler();d.ortho_scale=width
 s.render.filepath=str(Path(tempfile.gettempdir())/f"stit-torza-{i}.png");bpy.ops.render.render(write_still=True)
