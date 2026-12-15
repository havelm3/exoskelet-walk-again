from pathlib import Path
import math,sys
D=Path(__file__).resolve().parent
R=D.parents[2]
sys.path.insert(0,str(R/'cast_study/kycel-p001/0.3.0'))
from patka import *
D=Path(__file__).resolve().parent
ASSEMBLY=R/'completation/sestava-002-holen-s08'
BASE=ASSEMBLY/'0.5.0'
TARGET=ASSEMBLY/'0.6.0'
HIP=R/'completation/sestava-005-kycel-s08/0.3.0'
ARTICLE=next((R/'completation').glob('028_*'))/'varianty/kycel-svornik-m4/revize/0.2.0/model.blend'
def on_side(sc,i,s):return [o for o in sc.objects if o.type=='MESH' and o.get('Artikl')==i and s in o.name]
def survey():
    bpy.ops.wm.open_mainfile(filepath=str(BASE/'sestava.blend'));sc=bpy.context.scene
    result=[]
    for side,sg in [('X+',1),('X−',-1)]:
        obj=on_side(sc,'REF',side)[0];bt=tree(*geom(obj));axis=np.array(sc.objects[side+' | řízená osa kolena'].matrix_world.translation)*1000
        for bolt in on_side(sc,'030',side):
            seat,m=seat_for(bolt,sg);n=m[:,0]
            rays=[]
            for rad in (0.,1.45,2.,2.15,3.0):
                for a in ((0.,) if rad==0 else .015+np.arange(24)*math.tau/24):
                    p=seat+m@np.array([0,rad*math.cos(a),rad*math.sin(a)])
                    distances=intersections(bt,p,n,75)
                    rays.append([rad,round(a,4),[round(x,4) for x in distances]])
            # The closest on-axis existing bolt for each drilled raster, measured on the issued CAD.
            existing=[]
            for ident in ('024','026'):
                for ob in on_side(sc,ident,side):
                    v,_=geom(ob);c=center(v);d=float(np.linalg.norm(seat[1:]-c[1:]))
                    existing.append((d,ob.name,ident))
            typ={'vnejsi_m5':lambda t:t[2]=='024' and 'vnější' in t[1],'vnitrni_m5':lambda t:t[2]=='024' and 'unášeč' in t[1],'viko_m4':lambda t:t[2]=='026'}
            nearest={j:sorted(rr for rr in existing if fn(rr))[:1] for j,fn in typ.items()}
            row=dict(side=side,bolt=bolt.name,host=obj.name,source=obj['Zdroj'],center_yz_mm=seat[1:].tolist(),axis=axis.tolist(),rays=rays,neighbor_centers=nearest)
            result.append(row)
            print(side,bolt.name,rays[0],{k:v for k,v in nearest.items()},flush=True)
    dump(D/'podklad.json',dict(sha256=digest(BASE/'sestava.blend'),sha_art028=digest(ARTICLE),positions=result))
if __name__=='__main__':survey()

