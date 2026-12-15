import bpy,sys,numpy as np,json
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D));sys.dont_write_bytecode=True
from mereni import ART,OUT,shape
bpy.ops.wm.open_mainfile(filepath=str(OUT));s=bpy.context.scene
parts=[o for o in s.objects if o.type=='MESH'];tmp=D/'.pracovni';tmp.mkdir(exist_ok=True)
camdata=bpy.data.cameras.new('Náhled');cam=bpy.data.objects.new('Náhled',camdata);s.collection.objects.link(cam);s.camera=cam;camdata.type='ORTHO'
s.render.engine='BLENDER_WORKBENCH';s.display.shading.light='STUDIO';s.display.shading.color_type='OBJECT';s.display.shading.show_shadows=True;s.display.shading.show_cavity=True;s.display.shading.cavity_type='WORLD';s.render.film_transparent=True
s.render.resolution_x=850;s.render.resolution_y=550;s.render.resolution_percentage=100;s.render.image_settings.color_mode='RGBA'
def shot(fn,group,center,dir,span):
    for o in parts:
        o.hide_render=o not in group
        o.color=((.9,.45,.09,1) if o.get('Artikl')=='026' else (.27,.52,.56,1) if o.get('Artikl')=='025' else (.34,.39,.42,1))
    u=Vector(dir).normalized();cam.location=Vector(center)+u;cam.rotation_euler=(-u).to_track_quat('-Z','Y').to_euler();camdata.ortho_scale=span
    s.render.filepath=str(tmp/(fn+'.png'));bpy.ops.render.render(write_still=True)
right=[o for o in parts if 'X+' in o.name];group=[o for o in right if o.get('Artikl') in ('026','REF','025')]
row=json.loads((D/'rastr.json').read_text(encoding='utf8'))[0];axis=np.array(row['axis']);seat=np.array(row['seat'])
selected=next(o for o in right if o.get('Zdroj')==row['source'])
shot('kus',[selected],(seat+[2,0,0])*.001,(-.58,-1,.52),.019)
shot('rastr',group,(axis+[30,0,8])*.001,(-1,-.28,.19),.19)
geo={}
for i,o in [('sroub',selected),('nosic',next(o for o in right if o.get('Artikl')=='REF')),('viko',next(o for o in right if o.get('Artikl')=='025'))]:
    v,f=shape(o);tri=(v-seat)[f];d=.011;mask=(tri[:,:,2].min(1)<d)&(tri[:,:,2].max(1)>d);seg=[]
    for t in tri[mask]:
        q=[]
        for a,b in [(0,1),(1,2),(2,0)]:
            if (t[a,2]-d)*(t[b,2]-d)<0:q.append(t[a]+(t[b]-t[a])*(d-t[a,2])/(t[b,2]-t[a,2]))
        if len(q)==2:seg.append(np.array(q)[:,:2])
    geo[i]=np.asarray(seg)
np.savez_compressed(D/'skutecny-rez.npz',**geo)
# Separate solely for this illustration. Heads must withdraw medially, at a different stage than the existing global exploded-view driver.
for o in group:
    v,f=shape(o)
    dx={'026':-32,'025':28,'REF':0}[o['Artikl']]
    # Meshes with location drivers are temporarily freed only inside the unsaved preview session.
    o.animation_data_clear();o.location.x+=dx*.001
bpy.context.view_layer.update()
shot('rozklad',group,(axis+[38,0,13])*.001,(-.42,-1,.37),.215)
