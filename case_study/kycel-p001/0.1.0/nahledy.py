import sys,math,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from spolecne import *
import bpy,numpy as np
from mathutils import Vector

def build():
    tmp=D/'.pracovni';tmp.mkdir(exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(MOUNT/'sestava.blend'))
    sc=bpy.context.scene
    data=bpy.data.cameras.new('Ortogonální pohled');cam=bpy.data.objects.new('Pohled',data);sc.collection.objects.link(cam);sc.camera=cam;data.type='ORTHO';data.clip_start=.0001
    sc.render.engine='BLENDER_WORKBENCH';sc.render.film_transparent=True
    sh=sc.display.shading;sh.light='STUDIO';sh.color_type='OBJECT';sh.show_cavity=True;sh.cavity_type='BOTH';sh.show_shadows=True
    sc.render.resolution_x=720;sc.render.resolution_y=555;sc.render.resolution_percentage=100
    objects=[o for o in sc.objects if o.type=='MESH'];ctrl=next(o for o in sc.objects if 'Rozpad' in o)
    original={o.name:tuple(o.color) for o in objects}
    def show(items):
        names={o.name for o in items}
        for o in objects:o.hide_render=o.name not in names
    def frame(items,direction):
        eye=Vector(direction).normalized();rot=(-eye).to_track_quat('-Z','Y')
        v=np.vstack([[o.matrix_world@Vector(b) for b in o.bound_box] for o in items])
        R=np.array(rot.to_matrix());local=v@R;center=R@((local.min(0)+local.max(0))/2)
        cam.location=Vector(center)+eye;cam.rotation_euler=rot.to_euler();data.ortho_scale=max(np.ptp(local[:,0]),np.ptp(local[:,1])*720/555)*1.13
    def render(stem):sc.render.filepath=str(tmp/(stem+'.png'));bpy.ops.render.render(write_still=True)
    right=[o for o in objects if o['Strana']=='X+']
    for stem,items,view,r in [('obe',objects,(.4,-1.7,.58),0),('vnejsi',right,(1,-.60,.26),0),('vnitrni',right,(-1,-.65,.32),0),('rozpad',right,(.48,-1.64,.52),1)]:
        ctrl['Rozpad']=float(r);ctrl.update_tag();bpy.context.view_layer.update();show(items);frame(items,view);render(stem)
    ctrl['Rozpad']=0.;ctrl.update_tag();bpy.context.view_layer.update()
    for row in json.loads((D/'dily.json').read_text(encoding='utf8')):
        n=row['i']+'-'+row['k'];side=row['side'];sg=1 if side=='X+' else -1
        sub=[o for o in objects if o['Strana']==side];selected=[o for o in sub if o['Artikl']==row['i'] and o['Varianta']==row['k']]
        for o in sub:o.color=(.9,.45,.12,1) if o in selected else (.30,.43,.45,1)
        view=(sg*(1 if row['i'] in ('045','047') else -1),-.64,.3)
        frame(sub,view);show(sub);render(n+'-celek')
        show(selected);render(n+'-pruhled')
        frame([selected[0]],view);show([selected[0]]);render(n+'-dil')
if __name__=='__main__':build()
