"""Pohled do hlavní sestavy a k servisním místům nové řídicí instalace."""
from pathlib import Path
import tempfile,bpy
from mathutils import Vector
s=bpy.context.scene;c=s.objects["Sestava | ovládání obou nohou"];d=bpy.data.cameras.new("Kamera");cam=bpy.data.objects.new("Kamera",d);s.collection.objects.link(cam);s.camera=cam
s.render.engine="BLENDER_WORKBENCH";sh=s.display.shading;sh.light="STUDIO";sh.color_type="OBJECT";sh.show_cavity=True;sh.cavity_type="WORLD";sh.show_shadows=True
sh.background_type="WORLD";s.world.color=(.105,.13,.15);d.type="ORTHO"
s.render.resolution_x=660;s.render.resolution_y=635;s.render.resolution_percentage=100;s.display.render_aa="8"
for o in s.objects:
 if o.hide_get():o.hide_render=True
views=[((.004,-.055,1.235),(.25,-1,.31),.44,12,0,False,True),((.004,-.115,1.195),(1,-1,.7),.37,65,1,False,True),((.01,.162,1.275),(.28,1,.20),.36,12,0,True,False),((.05,.05,1.03),(.9,.95,.43),.91,12,0,False,False)]
for i,(at,side,width,tilt,remove,see,figure) in enumerate(views):
 for k,v in (("Vyklopení displeje °",tilt),("Vyjmout telefon",remove),("Zobrazit elektroniku pod víky",see),("Zobrazit figurínu",figure)):c[k]=v
 c.update_tag();bpy.context.view_layer.update()
 target=Vector(at);cam.location=target+Vector(side);cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler();d.ortho_scale=width
 s.render.filepath=str(Path(tempfile.gettempdir())/f"android-rizeni-{i}.png");bpy.ops.render.render(write_still=True)
