import bpy,sys,json,numpy as np
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));sys.dont_write_bytecode=True
from katalog import *
bpy.ops.wm.open_mainfile(filepath=str(HERE/'sestava-artiklu.blend'));s=bpy.context.scene
tmp=HERE/'.nahledy-pracovni';tmp.mkdir(exist_ok=True)
parts=[o for o in s.objects if o.type=='MESH'];c=bpy.data.cameras.new('Náhled');cam=bpy.data.objects.new('Náhled',c);s.collection.objects.link(cam);s.camera=cam;c.type='ORTHO'
s.render.engine='BLENDER_WORKBENCH';s.display.shading.color_type='OBJECT';s.display.shading.light='STUDIO';s.display.shading.show_shadows=True;s.display.shading.show_cavity=True;s.display.shading.cavity_type='WORLD';s.render.film_transparent=True
s.render.resolution_x=720;s.render.resolution_y=650;s.render.resolution_percentage=100;s.render.image_settings.color_mode='RGBA';marks={}
def bounds(o):
    v=np.array([o.matrix_world@Vector(b) for b in o.bound_box]);return v.min(0),v.max(0)
for i,k in entries():
    tag='X−' if k=='leva' else 'X+';sg=-1 if k=='leva' else 1
    chosen=[o for o in parts if o.get('Artikl')==i and tag in o.name]
    o=chosen[0];mi,ma=bounds(o);p=Vector((mi+ma)*.5)
    for detail in (0,1):
        for part in parts:
            part.hide_render= part not in chosen[:1] if detail else tag not in part.name
            part.color=(.92,.47,.12,1) if part in chosen else (.49,.56,.58,1)
        if detail:eye=Vector((sg*.95,-.85,.56));tar=p;scale=float(max(ma-mi))*1.36
        else:
            inside=-1 if i in ('008','010','012') else 1;eye=Vector((sg*inside,-.40,.19));tar=Vector((p.x,-.012,.133));scale=.205
        cam.location=tar+eye;cam.rotation_euler=(-eye).to_track_quat('-Z','Y').to_euler();c.ortho_scale=scale
        bpy.context.view_layer.update()
        if not detail:
            pos=world_to_camera_view(s,cam,p);marks[i+'-'+k]=[pos.x,pos.y]
        s.render.filepath=str(tmp/(i+'-'+k+'-'+str(detail)+'.png'));bpy.ops.render.render(write_still=True)
(tmp/'body.json').write_text(json.dumps(marks),encoding='utf8')
