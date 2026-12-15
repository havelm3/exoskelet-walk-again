"""Read drilling profiles from the actual P001/S08 meshes. Units mm, +u away from wearer."""
from pathlib import Path
import bpy,numpy as np,sys,json,math
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent;ROOT=D.parents[2];V01=D.parent/'0.1.0';sys.path.insert(0,str(V01));sys.dont_write_bytecode=True
from katalog import S08,P001,MAIN,MOUNT,folder
from model import shape,digest
ART=folder('024');NEW='0.2.0'
TYPES={'65':('vnitrni-m5x12',12.),'105':('vnejsi-m5x16',16.)}
def intersects(b,v,d):
    v=np.asarray(v,dtype=float);d=np.asarray(d,dtype=float);hits=[]
    for i in range(32):
        h=b.ray_cast(v,d,110.)[0]
        if h is None:break
        p=np.asarray(h);hits.append(p);v=p+d*.0005
    return hits
def tree(o):
    v,f=shape(o);return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
def source():
    bpy.ops.wm.open_mainfile(filepath=str(S08));s=bpy.context.scene
    rr=[]
    for tag,sg in [('X+',1),('X−',-1)]:
        axis=np.array(s.objects[tag+' | osa Koleno'].matrix_world.translation)*1000
        objs={};dd={}
        for o in s.objects:
            if o.type!='MESH' or o.hide_render:continue
            n=o.name
            if (tag=='X−')!=('X−' in n):continue
            if 'stehenní nosník' in n:objs['fixed']=o
            if 'nosná holenní kost' in n:objs['moving']=o
            if 'Koleno IKO | IKO otočný' in n:objs['inner']=o
            if 'Koleno IKO | IKO pevný' in n:objs['outer']=o
        trees={k:tree(v) for k,v in objs.items()}
        for o in s.objects:
            n=o.name
            if ('Koleno IKO |' not in n or 'M5 ' not in n or o.hide_render or (tag=='X−')!=('X−' in n)):continue
            key='65' if 'unášeč' in n else '105';v,_=shape(o);lo,hi=v.min(0),v.max(0);seat=hi[0] if sg==1 else lo[0];cy,cz=(lo[1:]+hi[1:])/2
            coord=(seat-axis[0])*sg;pcd=2*math.hypot(cy-axis[1],cz-axis[2]);rd=np.array([0,(cy-axis[1])*2/pcd,(cz-axis[2])*2/pcd])
            def trace(which,offset):
                P=np.array([axis[0]-sg*8,cy,cz])+offset*rd;return [round(float((v[0]-axis[0])*sg),4) for v in intersects(trees[which],P,[sg,0,0])]
            # Material just outside a hole wall and at hole centre give the true seat and bottom.
            comp=('moving','inner') if key=='65' else ('outer','fixed')
            profiles={k:{str(r):trace(k,r) for r in (0.,2.34,3.55,5.25)} for k in comp}
            # Cast radially in 12 directions at three axial stations to measure the bore envelope.
            probe=[(comp[0],coord+.5),(comp[1],14.5 if key=='65' else 29.5),(comp[0],coord-.5)]
            diam=[]
            for obj,u in probe:
                p=np.array([axis[0]+sg*u,cy,cz]);ds=[]
                for th in np.arange(12)*math.tau/12+.0193:
                    hits=intersects(trees[obj],p,[0,math.cos(th),math.sin(th)])
                    if hits:ds.append(float(np.linalg.norm(hits[0]-p))*2)
                diam.append([u,round(min(ds),4),round(max(ds),4)])
            rr.append(dict(name=n,side=tag,raster=key,axis=axis.tolist(),seat=[float(seat),float(cy),float(cz)],u_seat=float(coord),pcd_mm=float(pcd),axial_material_mm=profiles,diameters=diam))
    assert len(rr)==32;return rr
if __name__=='__main__':
    rows=source();(D/'rastry.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1,default=float),encoding='utf8')
    for key in TYPES:
        r=next(r for r in rows if r['raster']==key);print(r)


