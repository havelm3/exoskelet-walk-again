import bpy, json, sys, hashlib, math
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D));sys.dont_write_bytecode=True
from mereni import ART,OLD,OUT,MAIN,P001,S08,digest,shape,closed
def tree(v,f):return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
def ctl(o,k,v):
    o[k]=v;o.update_tag();bpy.context.view_layer.update()
def inside(t,p):
    d=np.array([.419,.763,.492]);d/=np.linalg.norm(d);p=np.asarray(p);n=0
    for _ in range(60):
        q=t.ray_cast(p,d,2000)[0]
        if q is None:break
        n+=1;p=np.asarray(q)+.0004*d
    return n%2==1
def baseline():
    snap={}
    for o in bpy.context.scene.objects:
        if o.type=='MESH' and o.get('Artikl')!='026':
            v,f=shape(o);h=hashlib.sha256(v.tobytes()+f.tobytes());snap[o.name]=h.hexdigest()
    return snap
bpy.ops.wm.open_mainfile(filepath=str(OLD)); previous=baseline()
bpy.ops.wm.open_mainfile(filepath=str(ART/'model.blend')); hardware,=bpy.context.scene.objects
v,f=shape(hardware); assert closed(hardware)==(0,1) and np.allclose(v.max(0),[8,3.5,3.5],atol=.0002) and np.allclose(v.min(0),[-4,-3.5,-3.5],atol=.0002)
socket=v[np.abs(v[:,0]+2)<.00001]; assert len(socket)==48 and abs(np.ptp(socket[:,1])-3)<.001
bpy.ops.wm.open_mainfile(filepath=str(OUT)); s=bpy.context.scene
assert previous==baseline()
ctrl=next(o for o in s.objects if 'Rozpad' in o)
rows={r['source']:r for r in json.loads((D/'rastr.json').read_text(encoding='utf8'))}
new=[o for o in s.objects if o.get('Artikl')=='026']; assert len(new)==16 and len([o for o in s.objects if o.get('Artikl')=='024'])==32
allparts=[o for o in s.objects if o.type=='MESH']
unexpected=[]; nn=0; nnposes=0; access={}; nearest={}
for q in range(0,91,5):
    ctl(ctrl,'Koleno °',float(q)); geo={};treecache={}
    for o in allparts:
        a,faces=shape(o);geo[o.name]=(a,faces,a.min(0),a.max(0))
    def bvh(o):
        if o.name not in treecache:treecache[o.name]=tree(*geo[o.name][:2])
        return treecache[o.name]
    for o in new:
        row=rows[o['Zdroj']];sg=1 if row['side']=='X+' else -1
        a,faces,lo,hi=geo[o.name];seat=(lo+hi)*.5-[sg*2,0,0]
        assert np.linalg.norm(seat-row['seat'])<.002
        assert row['pcd']==73.5 and row['head_range']==[31.5,35.5]
        for k,r,expected in [('nosic','0',[]),('nosic','2.4',[35.5,39.]),('nosic','3.8',[33.,39.]),('viko','0',[]),('viko','1.8',[39.,44.])]:assert row['profiles'][k][r]==expected
        assert all(abs(diam-nom)<.04 for k,listing in [('nosic',[7.5,4.5,4.5]),('viko',[3.3]*3)] for triple,nom in zip(row['diameters'][k],listing) for diam in triple[1:])
        nnposes+=1
        for other in allparts:
            if other==o or other.get('Artikl') in ('REF','025'):continue
            av,bf,bl,bh=geo[other.name]
            if np.any(hi<bl-.0001) or np.any(bh<lo-.0001): continue
            nn+=1; t,b=bvh(o),bvh(other)
            if t.overlap(b) or inside(b,a[0]) or inside(t,av[0]):unexpected.append((q,o.name,other.name))
        if q==0:
            # Ray from socket mouth back toward torso. Only centreline is checked.
            p=seat-np.array([sg*4.002,0,0]);hits=[]
            for other in allparts:
                if other==o:continue
                h=bvh(other).ray_cast(p,[-sg,0,0],120)[0]
                if h is not None:hits.append((float(np.linalg.norm(np.asarray(h)-p))+.002,other.name))
            access[o.name]=min(hits) if hits else None
        # Axial separation to actual bearing face over every point of the head footprint,
        # independently conservatively bounded by axial extremum of the whole bearing assembly.
        rings=[part for part in allparts if row['side'] in part.name and part.get('Artikl')=='023']
        umax=max(np.max((geo[part.name][0][:,0]-row['axis'][0])*sg) for part in rings)
        nearest[o.name]=min(nearest.get(o.name,100),float(31.5-umax))
assert not unexpected,unexpected[:5]
ctl(ctrl,'Koleno °',0.);c0={o.name:shape(o)[0].mean(0,dtype=np.float64) for o in new};ctl(ctrl,'Rozpad',1.)
delta={o.name:round(float(np.linalg.norm(shape(o)[0].mean(0,dtype=np.float64)-c0[o.name])),3) for o in new};assert all(abs(d-153)<.002 for d in delta.values()),delta
for o in new: assert (shape(o)[0].mean(0,dtype=np.float64)[0]-c0[o.name][0])*(1 if 'X+' in o.name else -1)<-152.99
hashes={str(p.relative_to(D.parents[2])):digest(p) for p in (MAIN,P001,S08,OLD)}
assert list(hashes.values())==['FC02590C1718942B1A1F0EDF4CA1B76BDFC56373FD4B540E9644AA4B32F0CF92','707D02BB94B050F2EAA226838BE7844FE03D6D70B5147871D11110CFB81172AE','020FF3E2837A8B06E59D93DA7D275E117E60AC356AD4EE3D242389673412C685','F9FB2DEACD3923A7806992530477F9CD5CD310EB931E0349EAA72237DC9A4E47']
res=dict(pocet_poloh=nnposes,pocet_dvojic=nn,pruniky=unexpected,nezmenene_site=len(previous),pristup_v_ose=access,osova_mez_k_lozisku_mm=nearest,rozpad_mm=153,sha256_vstupu=hashes)
(D/'overeni.json').write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding='utf8')
print(res)

