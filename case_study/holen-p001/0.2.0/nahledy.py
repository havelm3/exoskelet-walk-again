import bpy,sys,json,numpy as np
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D));sys.dont_write_bytecode=True
from merit import ART,TYPES
from srouby import OUT
from model import shape
bpy.ops.wm.open_mainfile(filepath=str(OUT));s=bpy.context.scene
parts=[o for o in s.objects if o.type=='MESH'];rows=json.loads((D/'rastry.json').read_text(encoding='utf8'));tmp=D/'.pracovni';tmp.mkdir(exist_ok=True)
camdata=bpy.data.cameras.new('Náhled');cam=bpy.data.objects.new('Náhled',camdata);s.collection.objects.link(cam);s.camera=cam;camdata.type='ORTHO'
s.render.engine='BLENDER_WORKBENCH';s.display.shading.light='STUDIO';s.display.shading.color_type='OBJECT';s.display.shading.show_shadows=True;s.display.shading.show_cavity=True;s.display.shading.cavity_type='WORLD';s.render.film_transparent=True
s.render.resolution_x=850;s.render.resolution_y=550;s.render.resolution_percentage=100;s.render.image_settings.color_mode='RGBA'
def shot(fn,group,selected,center,dir,span):
    for o in parts:
        o.hide_render=o not in group
        o.color=((.9,.48,.12,1) if o in selected else (.33,.47,.49,1))
    u=Vector(dir).normalized();cam.location=Vector(center)+u;cam.rotation_euler=(-u).to_track_quat('-Z','Y').to_euler();camdata.ortho_scale=span
    s.render.filepath=str(tmp/(fn+'.png'));bpy.ops.render.render(write_still=True)
geo={}
for r,(k,L) in TYPES.items():
    rs=[row for row in rows if row['side']=='X+' and row['raster']==r];row=rs[0];seat=np.array(row['seat']);axis=np.array(row['axis']);nm=row['name'];sel={o for o in parts if o.get('Zdroj')==nm};o,=sel
    v,f=shape(o);center=(v.min(0)+v.max(0))/2000
    shot(k+'-sroub',sel,sel,center,(-.58,-1,.58),(L+5)*.00146)
    selected={o for o in parts if o.get('Zdroj') in [a['name'] for a in rs]}
    host={o for o in parts if 'X+' in o.name and (o.get('Artikl')=='013' if r=='65' else o.get('Artikl')=='023' and 'vnější' in o.name)}
    group=host|selected
    shot(k+'-rastr',group,selected,(axis+np.array([12,0,0]))*.001,(-1,-.28,.19),.206)
    nut={o for o in parts if 'X+' in o.name and (o.get('Artikl')=='023' and 'vnitřní' in o.name if r=='65' else o.get('Artikl')=='REF')}
    for role,objs in [('bolt',sel),('host',host),('nut',nut)]:
        obj,=objs;v,f=shape(obj);t=(v-seat)[f];d=.011;mask=(t[:,:,2].min(1)<d)&(t[:,:,2].max(1)>d)
        segs=[]
        for pp in t[mask]:
            q=[]
            for a,b in [(0,1),(1,2),(2,0)]:
                if (pp[a,2]-d)*(pp[b,2]-d)<0:q.append(pp[a]+(pp[b]-pp[a])*(d-pp[a,2])/(pp[b,2]-pp[a,2]))
            if len(q)==2:segs.append(np.array(q)[:,:2])
        geo[r+'-'+role]=np.asarray(segs)
np.savez_compressed(D/'skutecne-rezy.npz',**geo)
