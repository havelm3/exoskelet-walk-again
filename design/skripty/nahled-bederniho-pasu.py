"""Přímé pohledy na původní sken a nový nosný pás, předklon a detail kotvy."""
import bpy,tempfile
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent.parent
def picture(i,path,at,vec,width,pose,op,mode):
 if Path(bpy.data.filepath).resolve()!=path.resolve():bpy.ops.wm.open_mainfile(filepath=str(path))
 s=bpy.context.scene;c=s.objects["Sestava | ovládání obou nohou"];root=s.objects["FIT X+ | posun rámu vůči stojné noze"]
 d=bpy.data.cameras.new("Kamera");cam=bpy.data.objects.new("Kamera",d);s.collection.objects.link(cam);s.camera=cam
 s.render.engine="BLENDER_WORKBENCH";sh=s.display.shading;sh.light="STUDIO";sh.color_type="OBJECT";sh.show_cavity=True;sh.cavity_type="WORLD";sh.show_shadows=True
 sh.background_type="WORLD";s.world.color=(.105,.13,.15);d.type="ORTHO";s.render.resolution_x=720;s.render.resolution_y=635;s.render.resolution_percentage=100;s.display.render_aa="8"
 for k,v in (("Póza rámu",pose),("Póza těla",pose),("Zobrazit figurínu",mode!="front"),("Seřízení pásů pro pózu",pose),("Rozepnout bederní pás",op)):
  if k in c:c[k]=v
 c.update_tag();bpy.context.view_layer.update()
 for o in s.objects:
  if o==cam:continue
  if o.animation_data:
   for fc in o.animation_data.drivers:
    if fc.data_path=="hide_render":fc.mute=True
  if mode=="front":show=not o.hide_render
  elif mode=="detail":show=o.get("Nosný bederní pás") or ("polovina pánevní výztuhy" in o.name)
  else:show=o.name in ("Figurína | tělo 1700 mm","FIT pánev | plášť s místními výřezy") or o.get("Nosný bederní pás") or o.get("Štít torza") or "pánevní výztuh" in o.name
  orig=o.hide_get() or o.hide_viewport;o.hide_render=not show or orig
 target=root.matrix_world@Vector(at);cam.location=target+Vector(vec);cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler();d.ortho_scale=width
 s.render.filepath=str(Path(tempfile.gettempdir())/f"bederni-pas-{i}.png");bpy.ops.render.render(write_still=True)
master=D/"hlavni-model/osazena-strana.blend"
picture(0,D/"archiv/osazena-strana-pred-zvednutim-prezky.blend",(.004,.012,.895),(0,-1,.04),.68,0,0,"front")
picture(1,master,(.004,.012,.895),(0,-1,.04),.68,0,0,"front")
picture(2,master,(-.185,.060,.968),(-1,-.38,.50),.235,0,0,"detail")
picture(3,master,(.004,-.01,1.018),(.43,-1,.32),.58,2,1,"body")
