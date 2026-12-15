"""Reopen the released hips, check fastener positions, rigid motion, contacts and the section of the one-piece pocket."""
import sys,math,json,itertools
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from spolecne import *
import bpy,numpy as np
from mathutils.bvhtree import BVHTree
from model import closed,shape,digest

def bvh(v,f):
    return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)

def trace(tree,p,d):
    result=[];p=np.array(p,dtype=float);d=np.array(d,dtype=float)
    for _ in range(24):
        x=tree.ray_cast(p,d,400.)[0]
        if x is None:break
        x=np.array(x);result.append(x);p=x+d*.0004
    return result

def validate():
    issued=json.loads((D/'dily.json').read_text(encoding='utf8'))
    physical=json.loads((D/'soupis.json').read_text(encoding='utf8'))
    raster={r['name']:r for r in json.loads((D/'rastry.json').read_text(encoding='utf8'))}
    for r in issued:
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/r['file']))
        o,=bpy.context.scene.objects
        assert closed(o)==(0,1) and o['Artikl']==r['i'] and o['Varianta']==r['k']
        assert np.allclose(np.ptp(shape(o)[0],axis=0),r['size'],atol=.0002)
    for r in physical:assert (ROOT/r['path']).is_file()
    bpy.ops.wm.open_mainfile(filepath=str(MOUNT/'sestava.blend'));sc=bpy.context.scene
    control=next(o for o in sc.objects if 'Rozpad' in o)
    assert control['Rozpad']==control['Kyčel °']==0 and len(physical)==104
    objects=[o for o in sc.objects if o.type=='MESH']
    assert len(objects)==104+66+4
    axes={s:np.array(sc.objects[s+' | osa Kyčel'].location,dtype=float)*1000 for s in ('X+','X−')}
    sides={s:[o for o in objects if o['Strana']==s] for s in axes}
    base={o.name:shape(o)[0][0] for o in objects}
    checks=0;near=0;contacts=[];roots=[];fixed_spacing=[];interface=[]
    for deg in range(0,61,5):
        control['Kyčel °']=float(deg);control.update_tag();bpy.context.view_layer.update()
        co={o.name:shape(o) for o in objects};bounds={n:(v.min(0),v.max(0)) for n,(v,f) in co.items()};cached={}
        def tree(o):
            if o.name not in cached:cached[o.name]=bvh(*co[o.name])
            return cached[o.name]
        fixed_spacing.append(round(float(min(bounds[o.name][0][0] for o in sides['X+'])-max(bounds[o.name][1][0] for o in sides['X−'])),3))
        for side,parts in sides.items():
            axis=axes[side];sg=1 if side=='X+' else -1
            a=math.radians(-deg);c,s=math.cos(a),math.sin(a);rot=np.array([[1,0,0],[0,c,-s],[0,s,c]])
            for o in parts:
                v=co[o.name][0];target=axis+rot@(base[o.name]-axis) if o['Pohyblivý'] else base[o.name]
                assert np.linalg.norm(v[0]-target)<.0003,(deg,o.name)
                if deg==0 and o.name in raster:
                    row=raster[o.name];u=(v[:,0]-row['seat'][0])*sg
                    assert math.isclose(max(u),row['length'],abs_tol=.001)
                    assert math.isclose(min(u),-4. if row['pitcheddiameter']==73.5 else -5.,abs_tol=.001)
            if deg==0:
                p=next(o for o in parts if o['Artikl']=='034')
                assert closed(p)==(0,1)
                for angle in (30,39,50,62,73,86):
                    a=math.radians(angle);ray=axis+[0,60.98*math.sin(a),-60.98*math.cos(a)]
                    hits=[round(float((v[0]-axis[0])*sg),3) for v in trace(tree(p),ray,[sg,0,0])]
                    assert hits==[15.1,21.5],(side,angle,hits);roots.append([side,angle,hits])
                for bolt in [o for o in parts if o['Artikl'] in ('030','047')]:
                    v=co[bolt.name][0];lo,hi=v.min(0),v.max(0);cy,cz=(lo[1:]+hi[1:])/2
                    if bolt['Artikl']=='030':
                        holes=[o for o in parts if o['Artikl']=='028']
                        host=min(holes,key=lambda o:np.linalg.norm((np.mean(bounds[o.name],axis=0)[1:]-[cy,cz])))
                        pitchaxis=sg;outside=axis[0];seat_u=1.90;tip_u=5.10;label='patka 028'
                    else:
                        host=next(o for o in parts if o['Artikl']=='046')
                        pitchaxis=-sg;outside=axis[0]+sg*35;seat_u=17.;tip_u=32.5;label='příložka 046'
                    p0=np.array([outside,cy,cz]);u=lambda p:(p[0]-outside)*pitchaxis
                    radial=1.18 if bolt['Artikl']=='030' else 2.45
                    edge=[u(q) for q in trace(tree(host),p0+[0,radial,0],[pitchaxis,0,0])]
                    centerline=[u(q) for q in trace(tree(host),p0,[pitchaxis,0,0])]
                    assert len(edge)==2,(bolt.name,edge,centerline)
                    tip=max((v[:,0]-outside)*pitchaxis)
                    assert abs(tip-tip_u)<.003,(bolt.name,tip,edge)
                    reserve=(centerline[0] if centerline else edge[1])-tip
                    engagement=tip-edge[0]
                    interface.append(dict(sroub=bolt.name,protikus=label,zasunuti_mm=round(float(engagement),3),rezerva_do_dna_nebo_vystupu_mm=round(float(reserve),3)))
                    if bolt['Artikl']=='030': assert abs(engagement-2.1)<.01 and abs(reserve-.8)<.015
                    else:assert abs(engagement-3.5)<.01 and abs(reserve)<.01
            # Inspect only rigid members with relative movement. Rollers are a purchased internal representation.
            rigid=[o for o in parts if 'váleček' not in o.name]
            for o,p in itertools.combinations(rigid,2):
                if o['Pohyblivý']==p['Pohyblivý']:continue
                if o['Artikl']==p['Artikl']=='023':continue
                checks+=1
                lo,hi=bounds[o.name];lp,hp=bounds[p.name]
                if np.any(hi<lp-.0001) or np.any(hp<lo-.0001):continue
                near+=1
                if tree(o).overlap(tree(p)):contacts.append([side,deg,o.name,p.name])
    control['Rozpad']=1.;control.update_tag();bpy.context.view_layer.update()
    changed=sum(abs(o.location.x)>.03 for o in objects if o['Artikl']=='026')
    assert changed==16 and digest(SRC)==SRC_SHA and digest(MAIN)==MAIN_SHA
    assert len(contacts)==4 and all(q in (0,60) and 'pánevní výztuhu' in a and 'stehenní nosník' in b for _,q,a,b in contacts)
    results=dict(physical_total=len(physical),meshes=len(objects),nove_varianty=len(issued),polohy=list(range(0,61,5)),porovnane_dvojice=checks,blizke_dvojice=near,kontakty=contacts,mezera_stran_x_min_mm=min(fixed_spacing),rezy_lemem=roots,pomocne_spoje=interface,p001_sha256=SRC_SHA,hlavni_sha256=MAIN_SHA,sestava_sha256=digest(MOUNT/'sestava.blend'))
    dump(D/'overeni.json',results)
    print('TEST',checks,near,'CONTACTS',contacts,'mm mezi stranami',min(fixed_spacing),flush=True)
if __name__=='__main__':validate()
