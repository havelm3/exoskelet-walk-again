"""Service corridors and envelope changes on actual saved meshes. Intermediate ring deformation is a test proxy."""
from pathlib import Path
import math,sys,hashlib
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from konstrukce import *
def signature(o):
    v,f=geom(o);h=hashlib.sha256(v.tobytes());h.update(f.tobytes());return h.hexdigest()
def run():
    rows=read(PRE/'pozice.json');bpy.ops.wm.open_mainfile(filepath=str(BASE/'sestava.blend'));sc=bpy.context.scene
    orig={v['Pozice']:signature(v) for v in sc.objects if 'Pozice' in v}
    oldbound={v['Pozice']:np.ptp(geom(v)[0],axis=0) for v in sc.objects if 'Pozice' in v}
    bpy.ops.wm.open_mainfile(filepath=str(A/'sestava.blend'));sc=bpy.context.scene
    o={v['Pozice']:v for v in sc.objects if 'Pozice' in v};ctl=sc.objects['006 | ovládání montáže']
    revisions=read(D/'artikly.json')
    for key,r in revisions.items():
        sample=geom(o[r['position']])[0];assert np.linalg.norm(np.ptp(sample,axis=0)-r['dimensions'])<.003
    for v in o.values():
        k=v['Pozice'];av=v['Artikl'];revision=v['Revize']
        if revision=='0.1.0':assert orig[k]==signature(v),(k,av)
        if av in ('075','065','066','076','073','061','053'):
            wh=np.ptp(geom(v)[0],axis=0);assert np.all(wh+1.5>=oldbound[k]),(av,k,oldbound[k],wh)
    gg={k:geom(v) for k,v in o.items()}
    bbox={k:[v.min(0),v.max(0)] for k,(v,f) in gg.items()};bvs={k:tree(*g) for k,g in gg.items()}
    def hits(v,ff,skip):
        l,h=v.min(0),v.max(0);tb=tree(v,ff);res=[]
        for k in o:
            l2,h2=bbox[k]
            if k in skip or np.any(h<l2-.004) or np.any(l>h2+.004):continue
            if tb.overlap(bvs[k]):res.append(k)
        return res
    report=[];anchor=[];exits=[]
    for rec in read(D/'spoje.json'):
        ids=rec['pins'];kind=rec['kind']
        if kind=='kotva-pasu':
            k=ids[0];allowed={k,53,54,55,k+4}
            if k not in [r[0] for r in anchor]:anchor.append([k,hits(*gg[k],allowed)])
        if kind!='kladka':continue
        pin,clipi,roll,c1,c2=ids;p=np.array(rec['p']);n=unit(rec['n']);M=basis(n)
        vc,fc=gg[clipi];vp,fp=gg[pin];v=(vc-p)@M.T
        for expand,slide in [(0,0),(.3,0),(.65,0),(1,0)]+[(1,u) for u in [.13,.35,.55,.8,1,1.3,1.6,2.,2.5,3,4,5,8,12]]:
            vv=v.copy();vv[:,2]*=1+expand*.65;vv[:,1]-=slide*rec['clip_sign']
            hh=hits(p+vv@M,fc,{clipi})
            report.append(dict(kind='pojistka',pin=pin,expand=expand,slide_mm=slide,hits=hh))
        for d in [.1,.5,1,2.5,4,6,8,12,16,19,24]:
            hh=hits(vp-n*d,fp,{pin,clipi});report.append(dict(kind='cep',pin=pin,slide_mm=d,hits=hh))
        # Once the tip has cleared the outer cheek, turn along the carriage.
        candidates=[]
        for dy,dz in [(0,1),(0,-1),(-1,0),(1,0),(-.707,.707),(.707,.707)]:
            vec=np.array([0.,dy,dz]);contacts={}
            for step in np.arange(0.,42.1,.5):
                hh=hits(vp-n*16+vec*step,fp,{pin,clipi})
                if hh:contacts[str(step)]=hh
            candidates.append(dict(dy=dy,dz=dz,contacts=contacts))
        exits.append(dict(pin=pin,clear_axial_mm=16,lateral_mm=42,free_directions=[r for r in candidates if not r['contacts']]))
    dumps=dict(pozice_puvodni=len(orig),stejne_pozice=sum(v.get('Revize')=='0.1.0' for v in o.values()),nove_soucasti=4,zmenene_pozice=len(orig)-sum(v.get('Revize')=='0.1.0' for v in o.values()),kotvy_mimo_urcene_protikusy=anchor,servis_kladky=report,bocni_vyjmuti=exits)
    for r in revisions.values():
        bpy.ops.wm.open_mainfile(filepath=str(R/r['model']));ss=bpy.context.scene;ob,=[v for v in ss.objects if v.type=='MESH'];v,f=geom(ob)
        assert np.allclose(np.ptp(v,axis=0),r['dimensions'],atol=.001) and ob['Revize']=='0.2.0'
        bm=bmesh.new();bm.from_mesh(ob.data);bad=sum(not e.is_manifold for e in bm.edges);bm.free()
        if bad:dumps.setdefault('otevrene_hrany',[]).append([r['id'],r['variant'],bad])
    dump(D/'servis-kladek.json',dumps)
    print('KOLIZE KOTEV',anchor,'KLADKY',[(r['pin'],r['kind'],r['slide_mm'],r['hits']) for r in report if r['hits']],'HRANY',dumps.get('otevrene_hrany'),flush=True)
if __name__=='__main__':run()
