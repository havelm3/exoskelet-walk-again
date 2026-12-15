import bpy, math, sys, json
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(D.parent/'0.2.0'))
from merit import intersects, tree, MOUNT, MAIN, P001, S08, folder
from model import shape, digest, closed, look
ART=folder('026')
OLD=MOUNT/'0.2.0'/'sestava.blend'
OUT=MOUNT/'0.3.0'/'sestava.blend'
def measure():
    assert digest(OLD)=='F9FB2DEACD3923A7806992530477F9CD5CD310EB931E0349EAA72237DC9A4E47'
    bpy.ops.wm.open_mainfile(filepath=str(OLD))
    sc=bpy.context.scene
    rr=[]
    for tag,sg in [('X+',1),('X−',-1)]:
        axis=np.array(sc.objects[tag+' | řízená osa kolena'].matrix_world.translation)*1000
        parts=[o for o in sc.objects if tag in o.name]
        pair={r:next(o for o in parts if o.get('Artikl')==i) for r,i in [('nosic','REF'),('viko','025')]}
        trees={r:tree(obj) for r,obj in pair.items()}
        for obj in [o for o in parts if o.get('Artikl')=='026']:
            v,_=shape(obj);lo,hi=v.min(0),v.max(0);c=(lo+hi)/2
            rd=c-axis;rd[0]=0;pcd=2*np.linalg.norm(rd);rd/=pcd/2
            def coords(u):return np.array([axis[0]+sg*u,c[1],c[2]])
            pr={}
            for role,t in trees.items():
                pr[role]={str(r):[round(float((p[0]-axis[0])*sg),3) for p in intersects(t,coords(-2)+rd*r,[sg,0,0])] for r in [0,1.8,2.4,3.2,3.8,4.2]}
            seat=max((lo[0]-axis[0])*sg,(hi[0]-axis[0])*sg)
            diam={}
            for role,tu in [('nosic',[seat-.5,seat+.5,38.5]),('viko',[39.5,41.5,43.5])]:
                diam[role]=[]
                for u in tu:
                    p=coords(u);ds=[]
                    for a in .0137+np.arange(12)*math.tau/12:
                        hits=intersects(trees[role],p,[0,math.cos(a),math.sin(a)])
                        if hits:ds.append(np.linalg.norm(hits[0]-p)*2)
                    diam[role].append([round(float(u),3),round(float(min(ds)),3),round(float(max(ds)),3)])
            rr.append(dict(name=obj.name,source=obj['Zdroj'],axis=axis.tolist(),side=tag,seat=coords(seat).tolist(),head_range=sorted([round(float((q-axis[0])*sg),3) for q in (lo[0],hi[0])]),pcd=round(pcd,3),profiles=pr,diameters=diam))
    assert len(rr)==16
    (D/'rastr.json').write_text(json.dumps(rr,indent=1,default=float,ensure_ascii=False),encoding='utf8')
    print(rr[0])
if __name__=='__main__':measure()

