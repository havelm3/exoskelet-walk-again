"""Test translational removal of service modules in stated order on the reopened file."""
import math,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from upravit import OUT,HERE,dump,geom,tree,members,read
sys.path.insert(0,str(HERE))
from overit import inside,intersections
import bpy,numpy as np

def run():
    bpy.ops.wm.open_mainfile(filepath=str(OUT/'sestava.blend'));sc=bpy.context.scene
    result=[];ret=[];screws=[];bearing=[]
    for sg,side in [(1,'X+'),(-1,'X−')]:
        grp=[o for o in sc.objects if o.type=='MESH' and o['Strana']==side and 'váleček' not in o.name]
        geomap={o.name:geom(o) for o in grp}
        cache={};bd={o.name:np.array([geomap[o.name][0].min(0),geomap[o.name][0].max(0)]) for o in grp}
        def fixed(o):
            if o.name not in cache:cache[o.name]=tree(*geomap[o.name])
            return cache[o.name]
        n=np.array([sg,0.,0.]);rad=np.array([0,math.sin(math.radians(58)),-math.cos(math.radians(58))])
        def sweep(label,ids,already,dirs,steps):
            moving=[x for x in grp if x['Artikl'] in ids];others=[x for x in grp if x not in moving and x['Artikl'] not in already]
            failures=[]
            for vec in dirs:
                vec=np.asarray(vec);vec=vec/np.linalg.norm(vec);hit=None
                for dis in steps:
                    off=vec*dis
                    for o in moving:
                        lo,hi=bd[o.name]+off;v,f=geomap[o.name];b=None
                        for p in others:
                            l,h=bd[p.name]
                            if np.any(hi<l-.0001) or np.any(h<lo-.0001):continue
                            if b is None:b=tree(v+off,f)
                            if b.overlap(fixed(p)) or inside(fixed(p),v[0]+off):
                                hit=[float(dis),o.name,p.name];break
                        if hit:break
                    if hit:break
                if not hit:return dict(side=side,stage=label,odstranene_predem=sorted(already),modul=sorted(ids),smer=vec.round(4).tolist(),vzorky_mm=list(map(float,steps)),bez_pruniku=True)
                failures.append(hit)
            return dict(side=side,stage=label,odstranene_predem=sorted(already),modul=sorted(ids),bez_pruniku=False,prvni_strety=failures)
        steps=[.12,.5,1,2,4,8,12,16,24,32]
        result.append(sweep('Příložka dovnitř po vyjmutí čtyř M4',{'046'},{'047'},[-n],steps))
        result.append(sweep('Čelní clona společně s pružným lemem',{'048','031'},{'030'},[-n],steps))
        removed={'048','031','030','032','033','REF-STEHNO','024','023','029','028','041','044'}
        result.append(sweep('Odloučená zadní komora s poddajnými částmi na odstrojeném nosiči',{'034','037','038','042'},removed,[rad,-n,n,rad-n,rad+n],steps))
        # A plain unthreaded pull must run into the internal flanks at half a pitch.
        plate=members(sc,'046',side)[0];axis=np.array(sc.objects[side+' | osa Kyčel'].location,dtype=float)*1000
        pelvic=members(sc,'REF-PANEV',side)[0];holder=members(sc,'045',side)[0]
        for o in members(sc,'047',side):
            p=bd[o.name].mean(0);p[0]=axis[0]+sg*18;basis=np.diag([-sg,-sg,1]);ax=basis[:,0]
            clear=[];locked=[]
            for t in (0.117,1.63,3.3,4.97):
                direct=basis@np.array([0,math.cos(t),math.sin(t)])
                for u in np.linspace(13,13.7,23):
                    female=intersections(fixed(plate),p+ax*u,direct,3.)[0]
                    male=intersections(fixed(o),p+ax*u,direct,3.)[0]
                    shifted=intersections(fixed(o),p+ax*(u+.35),direct,3.)[0]
                    clear.append(female-male);locked.append(female-shifted)
            assert min(locked)<-.19 and min(clear)>.025
            ret.append([o.name,round(min(locked),4),round(min(clear),4)])
            for host,u in [(pelvic,3),(holder,9)]:
                ds=[]
                for t in .052+np.arange(12)*math.tau/12:
                    direct=basis@np.array([0,math.cos(t),math.sin(t)])
                    ds.append(2*intersections(fixed(host),p+u*ax,direct,8.)[0])
                assert min(ds)>4.4
                screws.append([o.name,host.name,round(min(ds),3),round(max(ds),3)])
        # At four points beside each thread the newly thickened back face stays properly supported.
        for o in members(sc,'047',side):
            p=bd[o.name].mean(0);p[0]=axis[0]+sg*18.;w=[]
            for dy,dz in [(2.8,0),(-2.8,0),(0,2.8),(0,-2.8)]:
                start=p+[0,dy,dz]+.25*n
                seq=[np.array(intersections(fixed(x),start,-n,24.))-.25 for x in [pelvic,holder,plate]]
                assert np.allclose(seq[0],[0,6],atol=.005) and np.allclose(seq[1],[6,12],atol=.005) and np.allclose(seq[2],[12,17.5],atol=.005)
                w.append([r.round(4).tolist() for r in seq])
            bearing.append([o.name,w])
    dump(HERE/'servis.json',dict(demontaz=result,blokace_primeho_vysunuti=ret,pruchody=screws,dosed_panev_nosic_prilozka=bearing))
    print(result,flush=True)
    assert all(r['bez_pruniku'] for r in result)
if __name__=='__main__':run()
