"""Read back both sides, sample contact geometry, angular travel and local removal paths."""
from pathlib import Path
from runpy import run_path
import json,math
import bpy,bmesh,numpy as np
from mathutils.bvhtree import BVHTree
OUT=Path(__file__).resolve().parent
M=run_path(str(OUT/'model.py'));bpy.ops.wm.open_mainfile(filepath=str(M['DEST']))
s=bpy.context.scene;pctl=next(o for o in s.objects if o.name.startswith('P001 | ruční'))
def geom(o):
    m=o.data;m.calc_loop_triangles();P=np.asarray(o.parent.matrix_world @ o.matrix_basis if o.parent else o.matrix_world)
    v=np.array([v.co[:] for v in m.vertices]);f=np.array([t.vertices[:] for t in m.loop_triangles]);return (1000*(v@P[:3,:3].T+P[:3,3]),f)
def bvh(v,f):return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
def closed(o):
    bm=bmesh.new();bm.from_mesh(o.data);bad=sum(not e.is_manifold for e in bm.edges);bm.free();return bad
def rays(tree,start,d):
    v=np.array(start,dtype=float);d=np.array(d,dtype=float);out=[]
    for i in range(45):
        h=tree.ray_cast(v,d,500)[0]
        if h is None:break
        q=np.array(h);out.append(q);v=q+d*.001
    return out
def object_in(group,side,text):
    group=bpy.data.collections[group]
    return next(o for o in group.objects if text in o.name and (('X−' in o.name)==(side=='X−')))
def record(tag,sg):
    ankle=s.objects[tag+' | osa Kotník'];pin=object_in('Kotevní lišta a čep',tag,'průběžný čep');rail=object_in('Kotevní lišta a čep',tag,'Výsuvná lišta');guide=object_in('Kotevní lišta a čep',tag,'Pouzdro')
    names=s.objects
    n=[names['S07 '+tag+' | '+n] for n in (M['CUP'],M['FORK'],'šroub M4 přední','šroub M4 zadní')]
    old=[names['C47 '+tag+' | '+n] for n in M['W']['NAMES']]
    liner=names['C47 '+tag+' | vyjímatelná měkká stélka']
    wall=[names['Obuv '+tag+' | '+n] for n in ('panel původní 0.6','panel nového sedla')]
    def pose(q):
        pctl[tag+' Kotník °']=float(q);pctl.update_tag();bpy.context.view_layer.update()
    pose(0)
    center=1000*np.asarray(ankle.matrix_world.translation)
    def loc(o):
        v,f=geom(o);v-=center;v[:,0]*=sg;return v,f
    def local_tree(o):return bvh(*loc(o))
    trees=[local_tree(o) for o in n];ot=[local_tree(o) for o in old];panels=[local_tree(o) for o in wall]
    def islands(o):
        mesh=o.data;adj=[[] for _ in mesh.vertices]
        for e in mesh.edges:
            i,j=e.vertices[:];adj[i].append(j);adj[j].append(i)
        remaining=set(range(len(adj)));sizes=[]
        while remaining:
            stack=[remaining.pop()];count=0
            while stack:
                i=stack.pop();count+=1
                for j in adj[i]:
                    if j in remaining:remaining.remove(j);stack.append(j)
            sizes.append(count)
        return sizes
    report={'nonmanifold':{o.name:closed(o) for o in n},'souvisle_soucasti':{o.name:islands(o) for o in n}}
    assert all(v==0 for v in report['nonmanifold'].values()) and all(len(v)==1 for v in report['souvisle_soucasti'].values())
    def rounded_hits(tree,start,d,axis):return [round(float(h[axis]),3) for h in rays(tree,start,d)]
    report['x_at_y0_z6']={o.name:rounded_hits(local_tree(o),(-30,0,6),(1,0,0),0) for o in (old[1],n[1],rail)}
    report['x_at_y0_z3']={pin.name:rounded_hits(local_tree(pin),(-30,0,3),(1,0,0),0)}
    report['radiove_rezy_y_pri_z0']={n[1].name:rounded_hits(trees[1],(6,-25,0),(0,1,0),1),rail.name:rounded_hits(local_tree(rail),(0,-25,0),(0,1,0),1),pin.name:rounded_hits(local_tree(pin),(6,-25,0),(0,1,0),1)}
    # Vertical rays across the nominal load-carrying faces on the fork and cup.
    # In the old keyed design allow its 0.2 mm geometric play, excluding the planar side face.
    def interface(cup,fork,xys,target,clearance):
        pts=[];gaps=[]
        for x,y in xys:
            h1=cup.ray_cast((x,y,target+1),(0,0,-1),2)[0]
            h2=fork.ray_cast((x,y,target-1),(0,0,1),2)[0]
            if h1 and h2 and abs(h2.z-target)<.01 and -.002<=(h2.z-h1.z)<=clearance:
                pts.append([x,y,h2.z]);gaps.append(h2.z-h1.z)
        assert pts
        return np.array(pts).mean(0),len(pts),float(np.mean(gaps))
    step=.2
    pts,nn,g=interface(ot[0],ot[1],((x,y) for x in np.arange(-8.6,-6.49,step) for y in np.arange(-29.6,-22.3,step)),-3.15,.202)
    newer,nm,h=interface(trees[0],trees[1],((x,y) for x in np.arange(-7.4,7.5,step) for y in np.arange(-9.5,9.6,step)),-30.5,.002)
    row={}
    for title,point,count,gap in (('P001',pts,nn,g),('sedlo',newer,nm,h)):
        e=[]
        for q in (-10,0,10):
            a=math.radians(q);yy=point[1]*math.cos(a)-point[2]*math.sin(a);rr=math.hypot(point[0],yy)
            e.append({'uhel':q,'stranove_x':round(point[0],3),'podelne_y':round(yy,3),'e_mm':round(rr,3),'Nm_na_1kN':round(rr,3)})
        row[title]={'teziste_dosedu_mm':np.round(point,4).tolist(),'plocha_vzorky_mm2':round(count*step*step,2),'pracovni_vule_prumer':round(gap,4),'ramena':e}
    for title,point in (('P001',pts),('sedlo',newer)):
        edge=M['C']['edges'](48-point[1])[1]-54
        row[title]['okraj_misky_x_mm']=round(edge,3)
        row[title]['odskok_vysazeni_nad_okraj_misky_x_mm']=round(float(abs(point[0]-edge)),3)
    report['efektivni_opora']=row
    report['bore_x']=[rounded_hits(trees[0],(-35,y,-24),(1,0,0),0) for y in (-6,6)]
    report['web_x_y0_z-28']=rounded_hits(trees[0],(-50,0,-28),(1,0,0),0)
    # Both rigid parts and the referencing shoe move with the foot. The shank and pin remain fixed.
    report['panel_v_neutralu']=[[bool(t.overlap(p)) for p in panels] for t in trees]
    ref=names['Obuv '+tag+' | vnější STL'];full=names['Obuv '+tag+' | panel plný']
    sv,sf=loc(ref);shoe_tree=bvh(sv,sf)
    m=np.asarray(json.loads(full['Registrace boty']));inv=np.linalg.inv(m)
    to_native=lambda v:v@inv[:3,:3].T+inv[:3,3]
    nat_shoe=to_native(sv);pv,pf=loc(full);native=to_native(pv)
    wt=bvh(pv,pf);ranges=[]
    def bounds(tree,verts,faces,other):
        pairs=tree.overlap(other)
        if not pairs:return None
        xyz=verts[faces[np.unique([a for a,b in pairs])]].reshape(-1,3)
        return np.round([xyz.min(0),xyz.max(0)],2).tolist()
    # Extent of the wall cells actually cut by each part and the heel root on inboard extraction.
    for o in n:
        v,f=loc(o)
        # Native vertical placement sensitivity translates along actual shoe-frame Z.
        for dz in (-4,0,4):
            for d in (range(0,29,2) if o==n[0] else (0,)):
                moved=bvh(v+[-d,0,0]+dz*m[:3,2],f)
                bound=bounds(wt,native,pf,moved)
                if bound:ranges.append(bound)
    if ranges:
        arr=np.array(ranges)
        report['obalky_zasahu_plneho_panelu_v_souradnicich_obuvi_mm']=np.round([arr[:,0].min(0),arr[:,1].max(0)],2).tolist()
    report['citlivost_okna']={}
    for dz in (-4,0,4):
        fail=[]
        for o in n:
            v,f=loc(o)
            for d in (range(0,29,2) if o==n[0] else (0,)):
                if bvh(v+[-d,0,0]+dz*m[:3,2],f).overlap(panels[1]):fail.append([o.name,d])
        report['citlivost_okna'][str(dz)]=fail
    motions=[]
    for q in range(-10,11):
        pose(q);contra=[bvh(*geom(o)) for o in (rail,guide)]
        foot=[bvh(*geom(o)) for o in n]
        newp=bvh(*geom(wall[1]))
        hit=[[bool(t.overlap(r)) for r in contra] for t in foot]
        co=math.cos(math.radians(q));si=math.sin(math.radians(q));rot=np.array([[1,0,0],[0,co,-si],[0,si,co]])
        crossing=[]
        for o in (rail,guide):
            v,f=loc(o);moving=bvh(v@rot,f)
            crossing.append(bounds(shoe_tree,nat_shoe,sf,moving))
        motions.append({'deg':q,'plny_neorezany_STL_vs_lista_a_pouzdro':crossing,'dily_vs_lista_a_pouzdro':hit,'panel_vs_lista_a_pouzdro':[bool(newp.overlap(r)) for r in contra]})
    report['pohyb']=motions;pose(0)
    report['liner_prunik_nova_opora']=bool(trees[0].overlap(local_tree(liner)))
    vl,fl=loc(liner)
    report['styk_vystelky']={'puvodni':bool(ot[0].overlap(bvh(vl,fl))),'po_zvednuti_0_2':bool(trees[0].overlap(bvh(vl+[0,0,.2],fl)))}
    separation={}
    for o in [n[1],rail,guide]:
        v,f=loc(o);bad=[]
        route=[(lift,lift) for lift in (.25,.5,1)]+[(d,1) for d in range(2,29)]
        for d,lift in route:
            t=bvh(v+[d,0,lift],f)
            if t.overlap(trees[0]) or t.overlap(panels[1]):bad.append([d,lift])
        separation[o.name]=bad
    report['odlehceni_1_pak_ven_28_prunik']=separation
    # Slacken screws and pull normally to the side, then withdraw shoe+cups inboard vs removable fork and panel.
    svc={}
    for k,i in (('sroub_predni_ven',2),('sroub_zadni_ven',3),('vidlice_ven',1),('miska_dovnitr',0)):
        v,f=loc(n[i]);sgn=-1 if i==0 else 1
        seq=[]
        other=trees[0] if i>0 else trees[1]
        for d in range(1,29):
            t=bvh(v+[sgn*d,0,0],f)
            seq.append([d,bool(t.overlap(panels[0])),bool(t.overlap(panels[1])),bool(t.overlap(other))])
        svc[k]=seq
    report['servis']=svc
    # Heads and bolts passing the drilled spaces. Entrance contact and load-support fit are assessed separately.
    report['srouby_vs_vidlice']=[bool(t.overlap(trees[1])) for t in trees[2:]]
    return report
assert all(M['digest'](k)==v for k,v in M['CHECK'].items())
result={tag:record(tag,sg) for tag,sg in [('X+',1),('X−',-1)]}
ctrl=s.objects[M['CTRL']]
for variant in (0,1):
    ctrl['Varianta']=variant;ctrl.update_tag();bpy.context.view_layer.update()
    for tag in ('X+','X−'):
        assert s.objects['S07 '+tag+' | '+M['FORK']].visible_get()==bool(variant)
        assert s.objects['C47 '+tag+' | kotníková vidlice'].visible_get()==(variant==0)
for tag in ('X+','X−'):
    r=result[tag]
    assert all(not any(any(x) for x in q['dily_vs_lista_a_pouzdro']) and not any(q['panel_vs_lista_a_pouzdro']) for q in r['pohyb'])
    assert not any(r['odlehceni_1_pak_ven_28_prunik'].values()) and not any(r['citlivost_okna'].values())
    assert r['panel_v_neutralu'][0]==[True,False]
    assert not r['styk_vystelky']['po_zvednuti_0_2']
    assert r['efektivni_opora']['sedlo']['ramena'][1]['e_mm']<.1
    assert all(not any(row[2] for row in states) for states in r['servis'].values())
result['sha']={str(k.relative_to(M['ROOT'])):v for k,v in M['CHECK'].items()}
(OUT/'mereni.json').write_text(json.dumps(result,ensure_ascii=False,indent=1),encoding='utf8')
for tag in ('X+','X−'):
    r=result[tag]
    print(tag,{k:v for k,v in r.items() if k not in ('servis','pohyb')},flush=True)
    print('MOTION FAIL',[(q['deg'],q['dily_vs_lista_a_pouzdro'],q['panel_vs_lista_a_pouzdro']) for q in r['pohyb'] if any(any(y) for y in q['dily_vs_lista_a_pouzdro']) or any(q['panel_vs_lista_a_pouzdro'])])
    print('SERVICE',[(k,[sum(1 for row in seq if row[i]) for i in (1,2,3)]) for k,seq in r['servis'].items()])






