"""Workbench geometry views, including neutral and exploded review positions."""
from pathlib import Path
import bpy,sys,json,numpy as np
from mathutils import Vector
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D));sys.dont_write_bytecode=True
from katalog import *
bpy.ops.wm.open_mainfile(filepath=str(MOUNT/'sestava.blend'));s=bpy.context.scene
info=json.loads((D/'data.json').read_text(encoding='utf8'));parts=[o for o in s.objects if o.type=='MESH']
master=next(o for o in s.objects if 'Rozpad' in o)
out=D/'.pracovni';out.mkdir(exist_ok=True)
camdata=bpy.data.cameras.new('Pohled');cam=bpy.data.objects.new('Pohled',camdata);s.collection.objects.link(cam);s.camera=cam;camdata.type='ORTHO'
s.render.engine='BLENDER_WORKBENCH';s.display.shading.light='STUDIO';s.display.shading.color_type='OBJECT';s.display.shading.show_shadows=True
s.display.shading.show_cavity=True;s.display.shading.cavity_type='WORLD';s.render.film_transparent=True
s.render.resolution_x=720;s.render.resolution_y=720;s.render.resolution_percentage=100;s.render.image_settings.color_mode='RGBA'
orig={o.name:tuple(o.color) for o in parts}
def render(file,visible,target,eye,span,select=None):
    target=Vector(target);eye=Vector(eye).normalized()
    for o in parts:
        o.hide_render=o not in visible
        o.color=((.84,.39,.09,1) if o in select else (.36,.43,.45,1)) if select is not None else orig[o.name]
    cam.location=target+eye;cam.rotation_euler=(-eye).to_track_quat('-Z','Y').to_euler();camdata.ortho_scale=span
    s.render.filepath=str(out/file);bpy.ops.render.render(write_still=True)
def box(group):
    pts=np.array([o.matrix_world@Vector(v) for o in group for v in o.bound_box]);return pts.min(0),pts.max(0)
right={o for o in parts if 'X+' in o.name};left=set(parts)-right
def explosion(u):
    master['Rozpad']=u;master.update_tag();bpy.context.view_layer.update()
for key,ang,pose,group,center,extent in [
    ('slozeno',(.91,-1.7,.32),0,right,(.20,0,.37),.50),
    ('rozpad',(.62,-1.8,.40),1,right,(.19,0,.37),.53),
    ('koleno',(.58,-1.5,.4),1,{o for o in right if o.get('Artikl') not in ('013','005') and (o.get('Artikl')=='REF' or int(o['Artikl'])>=23)},(.22,0,.515),.37),
    ('uchyty',(.58,-1.5,.42),1,{o for o in right if o.get('Artikl') not in ('005','REF') and int(o['Artikl'])<=22},(.16,0,.337),.30)]:
    explosion(pose);render(key+'.png',group,center,ang,extent)
explosion(0)
for a in info['article']:
    i=a['i'];k=a['k'];ex=a['example'];sel={o for o in parts if o.get('Zdroj')==ex and o.get('Artikl')==i}
    tag='X−' if ('X−' in ex or ex.startswith('Koleno L ')) else 'X+';side=right if tag=='X+' else left;sg=1 if tag=='X+' else -1
    if i=='023':sel={o for o in side if o.get('Artikl')==i}
    assert sel,(i,k,ex)
    mi,ma=box(sel);center=(mi+ma)*.5;size=ma-mi
    eye=(sg*.83,-1.05,.48);key=i+'-'+k
    # Draw full installed view and an overlay of just this component with the same camera;
    # overlaid target remains identifiable through surrounding occluding geometry.
    zoom=max(float(max(size))*1.65,.115) if i!='013' else .43
    render(key+'-okolí.png',side,center,eye,zoom,sel);render(key+'-cíl.png',sel,center,eye,zoom,sel)
    v=np.vstack([np.asarray([(o.matrix_world@v.co)[:] for v in o.data.vertices]) for o in sel])
    p=np.linalg.svd(v-v.mean(0),full_matrices=False)[2];d=p[2]+p[1]*.32+p[0]*.18
    if i in ('013','014','015','020','021','023','025','027'):d=np.array([sg*.92,-.80,.43])
    if i in ('018','019'):d=np.array([sg*.32,-.55,.98])
    render(key+'-díl.png',sel,center,d,max(float(np.linalg.norm(size))*1.10,.002),sel)
