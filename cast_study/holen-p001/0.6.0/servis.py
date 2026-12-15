"""Confirm shared catalog geometry, unchanged surrounding pieces, and servicing at straight and flexed poses."""
import hashlib,sys,runpy
from pathlib import Path
D=Path(__file__).resolve().parent
globals().update({k:v for k,v in runpy.run_path(str(D/'podklad-kolene.py')).items() if not k.startswith('__')})
def signatures(path):
    bpy.ops.wm.open_mainfile(filepath=str(path));sc=bpy.context.scene
    result={}
    for o in sc.objects:
        if o.type!='MESH':continue
        v,f=geom(o);result[o.name]=[o['Artikl'],hashlib.sha256(v.tobytes()+f.tobytes()).hexdigest()]
    return result
def run():
    orig=signatures(BASE/'sestava.blend');new=signatures(TARGET/'sestava.blend')
    removed=sorted(set(orig)-set(new));delta=sorted(n for n in new if orig[n]!=new[n])
    assert len(removed)==4 and all(orig[n][0]=='029' for n in removed)
    assert sorted(new[n][0] for n in delta)==['028']*4+['REF']*2
    bpy.ops.wm.open_mainfile(filepath=str(ARTICLE));ob,=bpy.context.scene.objects;av,af=geom(ob)
    bpy.ops.wm.open_mainfile(filepath=str(TARGET/'sestava.blend'));sc=bpy.context.scene
    ctrl=next(o for o in sc.objects if 'Rozpad' in o);result=[];counts=[];errors=[]
    for q in (0,45,90):
        ctrl['Koleno °']=float(q);ctrl.update_tag();bpy.context.view_layer.update()
        for sg,side in [(1,'X+'),(-1,'X−')]:
            n=np.array([sg,0.,0.]);grp=[o for o in sc.objects if o.type=='MESH' and side in o.name and 'váleček' not in o.name]
            ge={o.name:geom(o) for o in grp};bvs={o.name:tree(*ge[o.name]) for o in grp};bounds={k:(v.min(0),v.max(0)) for k,(v,f) in ge.items()}
            for bolt in on_side(sc,'030',side):
                seat,r=seat_for(bolt,sg);pad=min(on_side(sc,'028',side),key=lambda ob:np.linalg.norm(center(ge[ob.name][0])-seat))
                v,f=ge[pad.name];err=np.max(np.abs((v-seat)@r-[5.305,0,0]-av));assert err<.0002 and np.array_equal(f,af)
                errors.append(float(err))
                for label,start,diam,dist,exclude in [('imbus 030',seat-.91*n,2.,30.,{bolt.name}),('hlavice AF6',seat+4.47*n,8.4,27.,{pad.name}|{o.name for o in grp if o['Artikl'] in ('027','030','031')})]:
                    sh,tt=cyl(start,-n,diam/2,dist);hits=[]
                    for o in grp:
                        l,h=bounds[o.name]
                        if o.name in exclude or np.any(sh.max(0)<l) or np.any(h<sh.min(0)):continue
                        if tt.overlap(bvs[o.name]) or inside(bvs[o.name],start-.05*n):hits.append(o.name)
                    counts.append([side,q,bolt.name,label,hits])
            pair=on_side(sc,'027',side)+on_side(sc,'031',side)
            for dist in [.12,.5,1,2,4,8,12,16,24,32]:
                hits=set()
                for o in pair:
                    v,f=ge[o.name];v=v-dist*n;vmin,vmax=v.min(0),v.max(0);tt=tree(v,f)
                    for other in grp:
                        if other in pair or other['Artikl']=='030':continue
                        l,h=bounds[other.name]
                        if np.any(vmax<l-.0001) or np.any(h<vmin-.0001):continue
                        if tt.overlap(bvs[other.name]) or inside(bvs[other.name],v[0]) or inside(tt,ge[other.name][0][0]):hits.add(other.name)
                result.append([side,q,dist,sorted(hits)])
    data=dict(nezmenene_site=len(new)-len(delta),zmenene=delta,odebrane=removed,sha_art028=digest(ARTICLE),max_chyba_komponenty_mm=max(errors),shodna_triangulace=True,vysun_clony=result,pristup_k_nastrojum=counts)
    dump(D/'servis.json',data)
    print('PRUNIKY',[(r[:3],r[-1]) for r in result if r[-1]],[(r[:3],r[-1]) for r in counts if r[-1]],flush=True)
    assert all(not row[-1] for row in result+counts if row[1]==0)
if __name__=='__main__':run()
