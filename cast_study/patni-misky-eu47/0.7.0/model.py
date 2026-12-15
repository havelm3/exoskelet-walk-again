"""P001: bearing saddle under the original double-shear ankle pin. Local dimensions in mm."""
import sys,json,hashlib,math
from pathlib import Path
from runpy import run_path
import bpy,numpy as np
from mathutils import Vector,Matrix
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[2]
sys.dont_write_bytecode=True
OLD=run_path(str(OUT.parent/'0.2.0/model.py'));W=run_path(str(OUT.parent/'0.6.0/model.py'))
C=OLD['C'];Parts=OLD['Parts'];boolean=OLD['boolean'];cut=OLD['cut']
PERSON=ROOT/'product/michal-havelec-0.1.0/sestava.blend';MAIN=ROOT/'design/hlavni-model/osazena-strana.blend'
SHOES=OUT.parent/'0.6.0/pruchod-oznacenou-stenou.blend';DEST=OUT/'sedlo-pod-cepem.blend'
CHECK={PERSON:'707D02BB94B050F2EAA226838BE7844FE03D6D70B5147871D11110CFB81172AE',MAIN:'E75333A885A45A74022A6976522A6E361B3B9F1C76CC518A3C48954F5A842DE6',SHOES:'F82DEC745462FB323A8CA4E534352C1EA0BB4154DD08FBC8DBB6C23478885A7F'}
CTRL='Studie | nosné sedlo a obuv';CUP='nosná miska se spodním sedlem';FORK='dvoulícní vidlice';WIN=(-35,20,39,77)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def group(n):
    c=bpy.data.collections.new(n);bpy.context.scene.collection.children.link(c);return c
def select(o,ctrl,key,expr):
    for prop in ('hide_viewport','hide_render'):
        d=o.driver_add(prop).driver;v=d.variables.new();v.name='a';v.targets[0].id=ctrl;v.targets[0].data_path='["'+key+'"]';d.expression=expr
def solids(p):
    blue=(.19,.39,.52,1);white=(.70,.80,.75,1);metal=(.63,.67,.68,1)
    cup=C['rigid_layer'](p)
    rings=[]
    for j in range(23):
        t=j/22;f=t*t*(3-2*t);section=[]
        for top in (0,1):
            for i in (range(33) if not top else reversed(range(33))):
                u=i/16-1;y=u*(18-5.3*f)
                edge=C['edges'](48-y)[1];z=C['inside'](48-y,edge-1.6);x=(edge-54-1.6)*(1-t)-7.5*t
                round_end=abs(u)**6
                z0=(z-2.00)*(1-t)+(-34.75+.75*round_end)*t
                z1=(z-.35)*(1-t)+(-14.6-2*round_end)*t+2.7*math.sin(math.pi*t)
                section.append((x,y,z1 if top else z0))
        rings.append(section)
    boolean(cup,p.loft('Plynulý přechod patní hrany',rings,white),'UNION')
    plan=OLD['rounded'](-8.2,7.5,-9.6,9.6,1.8)
    seat=p.loft('Rameno pod oběma lícnicemi', [[(x,y,z) for x,y in plan] for z in (-34.7,-30.5)],white)
    boolean(cup,seat,'UNION')
    # Lower yoke straddles the pivot symmetrically at the bearing; the lower flat contacts the saddle.
    profile=[(-9.8,-30.5),(9.8,-30.5),(11.3,-29),(11.,0)]+[(11*math.cos(math.pi*i/48),11*math.sin(math.pi*i/48)) for i in range(1,49)]+[(-11.3,-29)]
    fork=OLD['cheek'](p,'Tělo vidlice',profile,(-8.5,8.5),blue)
    cut(fork,p.box('Štěrbina obou lícnic',(-4,4),(-15,15),(-17,13),blue))
    cut(fork,p.axial('Obě pouzdra',(-11,11),0,0,8.2,blue))
    for lo,hi in ((-9.,-7.5),(7.5,9.)):
        cut(fork,p.box('Odsazení příčné montáže',(lo,hi),(-14,14),(-32,-13.5),blue))
    screws=[]
    for y in (-6.,6.):
        cut(cup,p.axial('Obálka závitu',(-14.2,-7),y,-24.,4.14,white))
        bore=OLD['axial_profile'](p,'Otvor a zahloubení',y,-24.,[(-8,2.18),(5.14,2.18),(7.85,4.89)],blue);cut(fork,bore)
        screw=OLD['axial_profile'](p,'Zápustný šroub',y,-24.,[(-13.5,1.75),(-13.25,2.),(5.2,2.),(7.18,3.98)],metal)
        cut(screw,OLD['axial_profile'](p,'Hlava',y,-24.,[(5.5,1.4),(7.6,1.4)],metal,6));screws.append(screw)
    return [cup,fork,*screws]
def ref_geometry():
    bpy.ops.wm.open_mainfile(filepath=str(SHOES));out={}
    for tag in ('X+','X−'):
        root,tree,parts=W['geometry'](tag);outer=W['supported_wall'](W['skin'](tree))
        tf=np.array(root.matrix_basis);tf[:3,3]*=1000
        # The old left ankle hierarchy uses a reflected local coordinate system on both shoe and C47.
        v,f=W['raw'](bpy.context.scene.objects['Bota '+tag+' | původní STL'])
        ww,ff=W['patch'](outer,WIN);ow,of=W['patch'](outer,(-47,8,46,99))
        out[tag]=(tf,[(v,f),(ww,ff),(ow,of),W["patch"](outer)])
    return out
def run():
    assert all(digest(k)==v for k,v in CHECK.items())
    shoes=ref_geometry();bpy.ops.wm.open_mainfile(filepath=str(PERSON));s=bpy.context.scene
    control=bpy.data.objects.new(CTRL,None);s.collection.objects.link(control);control.empty_display_size=.002
    control['Varianta']=1;control.id_properties_ui('Varianta').update(min=0,max=1,description='0 P001, 1 nové sedlo')
    control['Obuv']=1;control.id_properties_ui('Obuv').update(min=0,max=4,description='0 vypnuto, 1 nový místní panel, 2 staré okno, 3 vnější STL, 4 plný místní panel')
    new=group('0.7.0 | nosné díly');shoe_col=group('0.7.0 | obuv a servisní okna')
    rh=s.objects['X+ | osa Kotník'];built=solids(Parts(new,rh))
    for tag,sg in (('X+ ',1),('X− ',-1)):
        side=tag.strip();h=s.objects[side+' | osa Kotník'];transform,shoe=shoes[side]
        for o,title in zip(built,(CUP,FORK,'šroub M4 přední','šroub M4 zadní')):
            if sg<0:
                o=o.copy();o.data=o.data.copy();new.objects.link(o);o.data.transform(Matrix.Diagonal((-1.,1.,1.,1.)));o.data.flip_normals()
            o.name='S07 '+side+' | '+title;o.parent=h
            if sg==1:select(o,control,'Varianta','a!=1')
        for o in [o for o in s.objects if o.name.startswith('C47 '+side+' |') and 'stélka' not in o.name]:
            select(o,control,'Varianta','a!=0')
        for mode,(verts,faces),title in zip((3,1,2,4),shoe,('vnější STL','panel nového sedla','panel původní 0.6','panel plný')):
            vv=verts@transform[:3,:3].T+transform[:3,3];vv[:,0]*=sg
            if np.linalg.det(transform[:3,:3])*sg<0:faces=faces[:,::-1]
            ob=W['makeobj'](shoe_col,h,'Obuv '+side+' | '+title,vv,faces,(.46,.60,.66,1))
            ob['Registrace boty']=json.dumps(transform.tolist());select(ob,control,'Obuv',f'a!={mode}')
    bpy.ops.object.select_all(action='DESELECT');control.select_set(True);bpy.context.view_layer.objects.active=control
    bpy.context.view_layer.update()
    for scr in bpy.data.screens:
        for a in scr.areas:
            if a.type=='VIEW_3D':
                sp=a.spaces.active;sp.region_3d.view_location=(.19,.014,.076);sp.region_3d.view_distance=.51;sp.region_3d.view_rotation=Vector((-1,.90,-.35)).to_track_quat('-Z','Y');sp.shading.color_type='OBJECT';sp.overlay.show_extras=False
    bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(DEST),compress=True)
if __name__=='__main__':run()


