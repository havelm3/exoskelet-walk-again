"""Předklon v poháněných kyčlích a sledování předních textilních opor."""
from pathlib import Path
import tempfile
import bpy
from mathutils import Vector

s=bpy.context.scene
c=s.objects["Sestava | ovládání obou nohou"]
d=bpy.data.cameras.new("Kamera");cam=bpy.data.objects.new("Kamera",d);s.collection.objects.link(cam);s.camera=cam
s.render.engine="BLENDER_WORKBENCH";sh=s.display.shading;sh.light="STUDIO";sh.color_type="OBJECT";sh.show_cavity=True;sh.cavity_type="WORLD";sh.show_shadows=True
sh.background_type="WORLD";s.world.color=(.105,.13,.15);d.type="ORTHO"
s.render.resolution_x=720;s.render.resolution_y=635;s.render.resolution_percentage=100;s.display.render_aa="8"
views=(((.004,-.027,.850),(.98,-.25,.12),2.10,0,0,True),
       ((.004,-.027,.850),(.98,-.25,.12),2.10,23,0,True),
       ((.004,-.035,1.176),(.38,-1,.18),.56,0,0,True),
       ((.004,-.035,1.176),(.38,-1,.18),.56,0,1,False))
for i,(at,vec,width,angle,opened,figure) in enumerate(views):
 for k,v in (("Póza rámu",3),("Kyčel ručně °",float(angle)),("Rozepnout trupové pásy",float(opened)),("Zobrazit figurínu",figure)):c[k]=v
 c.update_tag();bpy.context.view_layer.update()
 target=Vector(at);cam.location=target+Vector(vec);cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler();d.ortho_scale=width
 s.render.filepath=str(Path(tempfile.gettempdir())/f"pevny-trup-{i}.png");bpy.ops.render.render(write_still=True)
