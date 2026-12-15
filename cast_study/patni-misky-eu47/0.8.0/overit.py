"""Read back the P001 shank geometry and compare real joint, shoe and fitting meshes."""
import math,json,hashlib
from pathlib import Path
from runpy import run_path
import bpy,bmesh,numpy as np
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
OUT=Path(__file__).resolve().parent;M=run_path(str(OUT/'model.py'));SEC=M['SEC'];bpy.ops.wm.open_mainfile(filepath=str(M['DEST']))
s=bpy.context.scene;c=s.objects[M['CTRL']];p=next(o for o in s.objects if o.name.startswith('P001 | ruční'))
def pose(v,i,q,side,hip=0,knee=0):
    c['Varianta']=v;c['Index výšky']=i
    for k,n in (('Kotník',q),('Kyčel',hip),('Koleno',knee)):p[side+' '+k+' °']=float(n)
    c.update_tag();p.update_tag();bpy.context.view_layer.update()
def wm(o):
    if o is None:return np.eye(4)
    return wm(o.parent)@np.asarray(o.matrix_parent_inverse)@np.asarray(o.matrix_basis)
cached={}
def mesh(o):
    if o.name not in cached:
        m=o.data;m.calc_loop_triangles();v=np.empty(3*len(m.vertices),np.float32);m.vertices.foreach_get('co',v)
        f=np.empty(3*len(m.loop_triangles),np.int32);m.loop_triangles.foreach_get('vertices',f)
        cached[o.name]=(v.reshape(-1,3).astype(float),f.reshape(-1,3))
    return cached[o.name]
def geo(o,P=None):
    v,f=mesh(o);a=wm(o);a=P@a if P is not None else a;return 1000*(v@a[:3,:3].T+a[:3,3]),f
def tree(v,f):return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
def rays(t,start,d):
    v=np.array(start,dtype=float);d=np.array(d,dtype=float);res=[]
    for i in range(24):
        h=t.ray_cast(v,d,900)[0]
        if h is None:break
        q=np.array(h);res.append(q);v=q+d*.001
    return res
def center(o):return 1000*wm(o)[:3,3]
def manifold(o):
    bm=bmesh.new();bm.from_mesh(o.data);count=sum(not e.is_manifold for e in bm.edges);bm.free();return count
def checks(tag,sg):
    obj=s.objects;new=lambda n: obj['S08 '+tag+' | '+n]
    pfoot=new('poloha původního nášlapu');hinge=obj[tag+' | osa Kotník'];tib=hinge.parent
    cup=obj['C47 '+tag+' | pevná patní miska s boční stojinou'];lin=obj['C47 '+tag+' | vyjímatelná měkká stélka']
    bolts=[obj['C47 '+tag+' | zápustný šroub M4 '+n] for n in ('přední','zadní')]
    orig=obj['C47 '+tag+' | kotníková vidlice'];fork=new('krátká vidlice ART002');beam=new('nosná holenní kost');oldbeam=M['member']('Nosníky',tag,'Holenní spojka');rail=new('Výsuvná lišta | 5 děr a oko kotníku');guide=new('Pouzdro | vedení lišty a objímka holeně')
    pin=new('Kotník | průběžný čep Ø8');lock=new('Aretace výšky | čep');ankleNut=new('Kotník | opěrná hlava na vnitřní straně');shoe=new('vnější STL');panel=new('místní panel 0.6')
    calf=[o for o in obj if M['source_side'](o,tag) and o.type=='MESH' and 'textilní nosný pás' in o.name and 'bérec' in o.name]
    src={};r={}
    for mode in (0,1):
        pose(mode,2,0,tag);out={}
        for o in [cup,lin,*bolts,*calf]:out[o.name]=geo(o)[0]
        src[mode]=out
    r['stoj_max_posun_002_stelky_M4_manzet_mm']={n:round(float(np.linalg.norm(v-src[0][n],axis=1).max()),5) for n,v in src[1].items()}
    assert max(r['stoj_max_posun_002_stelky_M4_manzet_mm'].values())<.003
    art=M['M']['ROOT']/'completation/002_pevny-naslap/varianty'/('47-prava' if sg==1 else '47-leva')/'model.blend'
    with bpy.data.libraries.load(str(art),link=False) as (available,load):load.objects=[n for n in available.objects if n.startswith('002 |') and 'pevný nášlap' in n]
    a=mesh(load.objects[0])[0]*1000;b=geo(cup,np.linalg.inv(wm(pfoot)))[0]
    def directed(u,v):
        t=KDTree(len(v))
        for i,k in enumerate(v):t.insert(k,i)
        t.balance();return max(t.find(k)[2] for k in u)
    r['max_odchylka_od_vrcholu_ART002_mm']=round(max(directed(a,b),directed(b,a)),6)
    assert r['max_odchylka_od_vrcholu_ART002_mm']<.001
    r['novy_nosnik_a_vidlice_nemanifold_hrany']=[manifold(o) for o in (beam,fork)]
    stable=np.linalg.inv(wm(pfoot));original_axis=center(pfoot);new_axis=center(hinge);raw,faces=geo(shoe,stable);pv,pf=geo(panel,stable)
    sc=tree(raw,faces);wp=tree(pv,pf);cgeo=geo(cup,stable);cuptr=tree(*cgeo);vf,ff=geo(fork,stable);ft=tree(vf,ff)
    r['os_puvodni_a_nova']=np.round([original_axis,new_axis],4).tolist()
    # Native shoe outermost triangles conservatively bound its lateral extent in each hardware Y/Z box.
    shoe_xmax=(sg*raw[faces,0]).max(1);sylo=raw[faces,1].min(1);syhi=raw[faces,1].max(1);szlo=raw[faces,2].min(1);szhi=raw[faces,2].max(1)
    def bound_x(v):
        lo,hi=v.min(0),v.max(0);mask=(syhi>=lo[1])&(sylo<=hi[1])&(szhi>=lo[2])&(szlo<=hi[2])
        return round(float((sg*v[:,0]).min()-shoe_xmax[mask].max()),4) if mask.any() else None
    def bounds_on_scan(g):
        pairs=sc.overlap(g)
        if not pairs:return None
        vv=raw[faces[np.unique([a for a,b in pairs])]].reshape(-1,3)
        vv[:,0]*=sg
        return np.round([vv.min(0),vv.max(0)],3).tolist()
    r['neorezane_STL_vs_nozni_dily_obalky_v_puvodnich_osach']={o.name:bounds_on_scan(tree(*geo(o,stable))) for o in (cup,orig,fork,*bolts)}
    r['prunik_nove_vidlice_s_panelem']=bool(ft.overlap(wp))
    r['zapus_004_vs_vidlice']=[bool(ft.overlap(tree(*geo(o,stable)))) for o in bolts]
    r['nosnik_rezy_stred_y']=[];vb,fb=geo(beam);vo,fo=geo(oldbeam)
    for z in range(200,406,5):
        e=SEC['section'](vb,fb,z);o=SEC['section'](vo,fo,z)
        if not (e and o):continue
        ey=e[2][1];oy=o[2][1];target=original_axis[1]+M['DY']+(z-new_axis[2])*(-math.tan(M['TILT']))
        r['nosnik_rezy_stred_y'].append([z,round(oy,3),round(ey,3),round(target,3)])
    # Equivalent vertical load through the original 002 tenon lower face. Same input in both variants.
    e={}
    for mode in (0,1):
        arms=[]
        for q in (-10,0,10):
            pose(mode,2,q,tag)
            key=wm(pfoot)@np.array([-.0076*sg,-.026,-.00315,1]);d=1000*key[:3]-center(hinge)
            arms.append([q,*np.round([sg*d[0],d[1],math.hypot(*d[:2])],3)])
        e[mode]=arms
    r['ramena_Fz_X_Y_e_mm']=e
    diff=[]
    for q in (-10,0,10):
        pose(0,2,q,tag);before=geo(cup)[0]
        pose(1,2,q,tag);after=geo(cup)[0]
        diff.append([q,round(float(np.linalg.norm(before-after,axis=1).max()),4)])
    r['rozdil_drahy_stejneho_chodidla_vuci_P001_mm']=diff
    pose(1,2,0,tag);ai=np.linalg.inv(wm(hinge))
    def ring(o):
        v,f=geo(o,ai);v[:,0]*=sg
        return [round(x[0],3) for x in rays(tree(v,f),[-35,0,6],[1,0,0])]
    r['licnice_a_oko_urez_X']=[ring(o) for o in (fork,rail)]
    res=[];stations=[];bore_r=[];min_x={};pin_hits=[];railFit=[]
    for index in range(5):
        pose(1,index,0,tag);stations.append(np.round(center(hinge),3).tolist())
        # Test that the eye, inner cheek and selected height hole are on the pin axis.
        a=np.linalg.inv(wm(rail));vc,fc=geo(rail,a);t=tree(vc,fc)
        lp=geo(lock,a)[0];axis=(lp.min(0)+lp.max(0))/2;axis0=axis.copy()
        # Dřík without head/matice. Direction through the rail should clear its circular bore.
        axis0[0]-=30;rh=t.ray_cast(axis0,(1,0,0),75)[0]
        axes=axis.copy();axes[0]=(vc[:,0].min()+vc[:,0].max())*.5
        sides=[t.ray_cast(axes,k*M['rot'][:,1],6)[3] for k in (-1,1)]
        assert all(z is not None and abs(z-2.6)<.014 for z in sides),(tag,index,sides)
        bore_r.append([round(float(z),4) for z in sides])
        assert rh is None,(tag,index,'aretace',axis)
        track=tree(*geo(guide));railW=tree(*geo(rail))
        axis_up=M['rot'][:,2];top=center(hinge)+axis_up*69
        h=track.ray_cast(top+.01*axis_up,axis_up,100)[0]
        railFit.append({'index':index,'prunik_listy_s_pouzdrem':bool(track.overlap(railW)),'rezerva_ke_stropu_z_refernci_69_mm':round(float(np.linalg.norm(np.asarray(h)-top)),3) if h is not None else None})
        for q in range(-10,11):
            pose(1,index,q,tag)
            fw=np.linalg.inv(wm(pfoot));test=[tree(*geo(o,fw)) for o in (rail,guide,beam,ankleNut)]
            # Crossings with original shoe, then with adapted panel, fork, cup, and two mounted heads.
            hits=[[bool(g.overlap(t)) for g in (sc,wp,ft,cuptr)] for t in test]
            pin_v,pin_f=geo(pin,fw);pin_hits.append(bool(tree(pin_v,pin_f).overlap(sc)))
            for o in (rail,guide,ankleNut,pin):
                vv,fi=geo(o,fw);bound=bound_x(vv)
                if bound is not None:min_x[o.name]=min(bound,min_x.get(o.name,1000))
            vv,fi=geo(ankleNut,fw);free_cap=tree(vv+[-sg*.05,0,0],fi)
            assert not free_cap.overlap(ft),(tag,q,index,'dosednutí hlavy vs další překážka')
            res.append(dict(index=index,q=q,hits=hits))
    r['vedeni_listy']=railFit;r['otvor_indexu_polomery_v_ose']=bore_r;r['odstup_od_vnejsiho_plaste_konzervativni_x_mm']=min_x;r['cep_vs_puvodni_obuv_pruniku']=sum(pin_hits);r['polohy_osy_index']=stations;r['pohyb']=res
    pose(1,2,0,tag);stable=np.linalg.inv(wm(pfoot));xdir=np.array([sg,0,0])
    serv={}
    for o in [*bolts,fork,cup]:
        v,f=geo(o,stable);states=[]
        for d in range(37):
            step=(-1 if o==cup else 1)*d*xdir;tt=tree(v+step,f)
            states.append([d,bool(tt.overlap(wp)),bool(tt.overlap(cuptr if o!=cup else ft)),bool(tt.overlap(ft)) if o in bolts else False])
        serv[o.name]=states
    r['servisni_posun_d_panel_protikus_vidlice']=serv
    # Deep socket allows a 2.5 mm hex key to reach the original M4 heads from the lateral side.
    for o in bolts:
        v,f=geo(o,stable);y,z=((v.min(0)+v.max(0))/2)[1:];probe=[]
        for a in range(0,360,15):
            yy=y+1.5*math.cos(math.radians(a));zz=z+1.5*math.sin(math.radians(a))
            probe.append(ft.ray_cast((sg*26,yy,zz),(-sg,0,0),26.9)[0] is not None)
        assert not any(probe),(tag,o.name)
    # Three proximal poses with the original mechanical knee stop, both body-side cuffs, and the moved clamp.
    C0,M0=[],[]
    corp=[o for o in s.objects if o.type=='MESH' and M['source_side'](o,tag) and 'bérec' in o.name and any(w in o.name for w in ('výstelka','textilní nosný pás','hladká přítlačná destička'))]
    fixed_thigh=M['member']('Nosníky',tag,'stehenní nosník')
    for hip,knee in ((0,0),(30,45),(60,90)):
        pose(1,2,0,tag,hip,knee);B=tree(*geo(beam));C0.append([hip,knee,[o.name for o in corp if B.overlap(tree(*geo(o)))]])
        a=np.linalg.inv(wm(tib));v0,f0=geo(oldbeam,a);v1,f1=geo(beam,a);mask=v0[:,2]>-.09*1000
        M0.append(round(float(np.linalg.norm(v0[mask]-v1[mask],axis=1).max()),5))
    r['kontrola_povideni_manzet']=C0;r['max_zmena_kolenniho_konce_nad_Z420_mm']=M0
    pose(1,2,0,tag)
    return r
res={tag:checks(tag,sg) for tag,sg in [('X+',1),('X−',-1)]}
for tag in ('X+','X−'):
    rr=res[tag]
    assert not rr['prunik_nove_vidlice_s_panelem'] and not rr['cep_vs_puvodni_obuv_pruniku']
    assert all(not any(h for j,row in enumerate(q['hits']) for k,h in enumerate(row) if (j,k)!=(3,2)) for q in rr['pohyb'])
    assert all(not any(row[1:]) for seq in rr['servisni_posun_d_panel_protikus_vidlice'].values() for row in seq if row[0]>0)
    assert rr['novy_nosnik_a_vidlice_nemanifold_hrany']==[0,0]
res['sha']={str(k.relative_to(M['M']['ROOT'])):v for k,v in M['M']['CHECK'].items()}
(OUT/'mereni.json').write_text(json.dumps(res,ensure_ascii=False,indent=1,default=float),encoding='utf8')
for tag in ('X+','X−'):
    r=res[tag]
    print(tag,{k:v for k,v in r.items() if k not in ('nosnik_rezy_stred_y','pohyb','servisni_posun_d_panel_protikus_vidlice')})
    print('HITY',np.array([q['hits'] for q in r['pohyb']]).sum(0).tolist(),flush=True)



