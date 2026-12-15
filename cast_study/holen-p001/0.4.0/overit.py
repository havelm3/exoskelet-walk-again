import bpy,sys,numpy as np,math,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from podklad import *
from merit import HOST,audit
HOST.update({'005':['013','011','012'],'011':['005','012'],'012':['011','005'],'018':['019','020','021'],'019':['018'],'034':['041','044','037','038','042'],'037':['034'],'038':['034'],'042':['034'],'041':['034','REF'],'044':['034','REF']})
audit(NEW,'po.json')
def inside(t,p):
    d=np.array([.419,.763,.492]);d/=np.linalg.norm(d);p=np.asarray(p);n=0
    for _ in range(60):
        q=t.ray_cast(p,d,2000)[0]
        if q is None:break
        n+=1;p=np.asarray(q)+.0004*d
    return n%2==1
def check(path,only=None):
    bpy.ops.wm.open_mainfile(filepath=str(path));s=bpy.context.scene;c=next(o for o in s.objects if 'Rozpad' in o)
    objs=[o for o in s.objects if o.type=='MESH' and 'váleček' not in o.name]
    candidates=[];hits=[];positions=0
    for q in range(0,91,5):
        c['Koleno °']=float(q);c.update_tag();bpy.context.view_layer.update()
        data={};trees={}
        for o in objs:
            v,f=geom(o);data[o.name]=(v,f,v.min(0),v.max(0))
        def bvh(o):
            if o.name not in trees:trees[o.name]=tree(*data[o.name][:2])
            return trees[o.name]
        opts=only.get(q,[]) if only is not None else [(a.name,b.name) for a in objs if a.parent for b in objs if not b.parent and side(a)==side(b) and not(cat(a)=='023' and cat(b)=='023')]
        for an,bn in opts:
            if an not in data or bn not in data:continue
            a,b=s.objects[an],s.objects[bn];v,_,al,ah=data[an];w,_,bl,bh=data[bn];positions+=1
            if np.any(ah<bl-.0001) or np.any(bh<al-.0001):continue
            candidates.append((q,an,bn));ta,tb=bvh(a),bvh(b)
            if ta.overlap(tb) or inside(ta,w[0]) or inside(tb,v[0]):hits.append((q,an,bn))
    return positions,candidates,hits
positions,cand,hits=check(NEW);stud={q:[] for q in range(0,91,5)}
for q,a,b in hits:stud[q].append((a,b))
_,_,older=check(OLD,stud);new=[p for p in hits if p not in older]
bpy.ops.wm.open_mainfile(filepath=str(NEW));s=bpy.context.scene;changed=[o for o in s.objects if o.type=='MESH' and o.get('Revize')=='0.2.0']
assert all(closed(o)==(0,1) for o in changed)
c=next(o for o in s.objects if 'Rozpad' in o);p0={o.name:geom(o)[0][0] for o in changed};c['Rozpad']=1.;c.update_tag();bpy.context.view_layer.update()
delta={o.name:round(float(np.linalg.norm(geom(o)[0][0]-p0[o.name])),3) for o in changed};assert min(delta.values())>1
hashes={str(p.relative_to(ROOT)):digest(p) for p in (MAIN,P001,S08,OLD,MOUNT/'0.2.0'/'sestava.blend')}
res=dict(pocet_poloh_dvojic=positions,kandidati=len(cand),pruniky_a_dotyky=hits,shodne_s_predchozim=len(older),nove=new,rozpad=delta,sha256=hashes)
(D/'overeni.json').write_text(json.dumps(res,ensure_ascii=False,indent=1),encoding='utf8')
print('pairs',positions,'bbox',len(cand),'hits',len(hits),'new',new[:12])
