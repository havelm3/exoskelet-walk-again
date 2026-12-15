import bpy,sys,numpy as np,math,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from podklad import *
def rayline(t,p,n):
    hits=[];p=np.array(p);base=p.copy()
    for _ in range(25):
        q=t.ray_cast(p,n,40.)[0]
        if q is None:break
        q=np.array(q);hits.append(round(float((q-base)@n),3));p=q+n*.0005
    return hits
def key(i,tag):return next(o for o in bpy.context.scene.objects if cat(o)==i and side(o)==tag)
result={}
for path in (OLD,NEW):
    bpy.ops.wm.open_mainfile(filepath=str(path))
    for sg,tag in [(1,'X+'),(-1,'X−')]:
        a=axis(tag);n=np.array([sg,0.,0.]);row={};cap=key('034',tag);tc=tree(*geom(cap))
        for deg in [-119,-101,-79,-63,-41,-27]:
            rad=np.array([0,np.sin(np.deg2rad(deg)),-np.cos(np.deg2rad(deg))]);p=a+60.98*rad
            h=rayline(tc,p,n);expect=21.5 if path==NEW else 16.6
            assert np.allclose(h,[15.1,expect],atol=.006),(path,deg,h)
            if path==OLD:
                other=rayline(tree(*geom(key('035',tag))),p,n);assert np.allclose(other,[16.35,21.5],atol=.008);row[str(deg)]=[h,other]
            else:row[str(deg)]=h
        if path==NEW:
            front=tree(*geom(key('027',tag)));pins=tree(*geom(key('031',tag)))
            for deg in [3.75+60*j for j in range(6)]:
                rad=np.array([0,np.sin(np.deg2rad(deg)),-np.cos(np.deg2rad(deg))]);p=a+59.8*rad
                solid=rayline(front,p,n);soft=rayline(pins,p,n)
                assert np.allclose(solid[:2],[1,1.25],atol=.02) and abs(soft[0]-1.28)<.01,(deg,solid,soft)
                row['kotva_'+str(deg)]=[solid,soft]
        result[path.parent.name+' '+tag]=row
(D/'koren-a-kotvy.json').write_text(json.dumps(result,ensure_ascii=False,indent=1),encoding='utf8')
