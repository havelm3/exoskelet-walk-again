from pathlib import Path
import runpy,sys
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from konstrukce import *
def render():
    global D
    vals=runpy.run_path(str(PRE/'nahled.py'));fn=vals['run'];fn.__globals__.update(D=D,A=A);fn()
    bpy.ops.wm.open_mainfile(filepath=str(A/'sestava.blend'));sc=bpy.context.scene
    objs={o['Pozice']:o for o in sc.objects if 'Pozice' in o}
    rows=read(PRE/'pozice.json');meta=read(D/'artikly.json')
    for k in range(146,150):
        ob=objs[k];v,f=geom(ob);rows.append(dict(position=k,id='094',name=T['94'][0],source=[ob['Zdroj']],strana='X+' if center(v)[0]>4 else 'X−',object=ob.name))
    alltris={}
    for row in rows:
        ob=objs[row['position']];vv,ff=geom(ob);row.update(variant=ob['Varianta'],version=ob['Revize'],center_mm=center(vv).tolist(),size_mm=np.ptp(vv,axis=0).tolist());alltris[str(row['position'])]=vv[ff].astype(np.float32)
    dump(D/'pozice.json',rows)
    # A lightweight silhouette index is sufficient for placement cards; keep the
    # dense helical surfaces for the detailed drawings and checked CAD sources.
    np.savez_compressed(D/'.pracovni/pozice.npz',**{k:v[::max(1,len(v)//7000)] for k,v in alltris.items()})
    result={}
    for rec in read(D/'spoje.json'):
        typ=rec['kind']
        if typ in result or typ not in ('M4','kladka','predni','bok'):continue
        pos=rec['pins'];ts=[tree(*geom(objs[k])) for k in pos];n=unit(rec['n']);p=np.array(rec['p']);a=basis(n)[1]
        if typ=='kladka':a=-a
        ranges={'M4':(-5,25,-5,5),'kladka':(-2,16,-4.5,4.5),'predni':(-3,6,-5,5),'bok':(-4,8,-4.7,4.7)}
        lo,hi,top,bot=ranges[typ];r=[]
        for y in np.linspace(top+.001,bot-.001,330):
            parts=[]
            for idx,tt in enumerate(ts):
                # Immediately left of the detail may already be inside soft foil.
                hit=np.array(ray(tt,p-70*n+y*a+.002*basis(n)[2],n))-70
                if len(hit)%2:hit=np.r_[-70,hit]
                parts.append([[max(lo,l),min(hi,h)] for l,h in zip(hit[::2],hit[1::2]) if h>lo and l<hi])
            r.append([y,parts])
        result[typ]=dict(window=ranges[typ],positions=pos,rows=r)
    dump(D/'.pracovni/rezy.json',result)
if __name__=='__main__':render()
