"""Check seats, usable stack and interference on both sides of the actual saved study."""
from pathlib import Path
import sys,json,collections,numpy as np,bpy
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D));sys.dont_write_bytecode=True
from merit import ART,NEW,MOUNT,TYPES,S08,MAIN,P001
from srouby import OUT,OLD
from model import closed,shape,digest
def tree(v,f):return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
def inside(t,p):
    d=np.array([.419,.763,.492]);d/=np.linalg.norm(d);n=0;p=np.asarray(p)
    for _ in range(60):
        q=t.ray_cast(p,d,2000)[0]
        if q is None:break
        n+=1;p=np.asarray(q)+.0004*d
    return n%2==1
def nearbox(a,b,c,d):return np.all(b>=c-.001) and np.all(d>=a-.001)
def ctl(o,k,v):
    o[k]=v;o.update_tag();bpy.context.view_layer.update()
def cage(v,f,axis,side,L):
    # Circumscribed cone-cylinder envelope contains all saved fastener vertices, including underhead radius.
    a=np.linspace(0,2*np.pi,33)[:-1];cr=1/np.cos(np.pi/32)
    cage=np.vstack([np.column_stack((np.full(32,x),r*cr*np.cos(a),r*cr*np.sin(a))) for x,r in [(-5,4.251),(0,4.251),(0,2.701),(.21,2.701),(.21,2.501),(L,2.501)]])
    fs=[]
    for j in range(5):
        for i in range(32):
            k=(i+1)%32;fs.extend([(j*32+i,(j+1)*32+i,j*32+k),(j*32+k,(j+1)*32+i,(j+1)*32+k)])
    for i in range(1,31):fs.extend([(0,i,i+1),(160,160+i+1,160+i)])
    return axis+cage*[side,side,1],np.asarray(fs)
rows=json.loads((D/'rastry.json').read_text(encoding='utf8'));hardware={}
for r,(k,L) in TYPES.items():
    bpy.ops.wm.open_mainfile(filepath=str(ART/'varianty'/k/'model.blend'));o,=bpy.context.scene.objects;assert o['Artikl']=='024' and o['Revize']==NEW and closed(o)==(0,1)
    v,f=shape(o);assert np.allclose(v.min(0),[-5,-4.25,-4.25],atol=.0002) and np.allclose(v.max(0),[L,4.25,4.25],atol=.0002)
    assert np.min(np.abs(v[:,0]+2.5))<.001;hardware[k]={'pocet_vrcholu':len(v),'pod_hlavou_mm':L,'imbus_mm':4,'stoupani_mm':.8}
bpy.ops.wm.open_mainfile(filepath=str(OUT));s=bpy.context.scene;ctrl=next(o for o in s.objects if 'Rozpad' in o);parts=[o for o in s.objects if o.type=='MESH'];new=[o for o in parts if o.get('Artikl')=='024'];assert len(new)==32
tbl={r['name']:r for r in rows};assert set(tbl)=={o['Zdroj'] for o in new}
data={};mat={}
for o in parts:
    m=o.data;m.calc_loop_triangles()
    v=np.empty(len(m.vertices)*3,np.float32);f=np.empty(len(m.loop_triangles)*3,np.int32);m.vertices.foreach_get('co',v);m.loop_triangles.foreach_get('vertices',f)
    data[o.name]=(v.reshape(-1,3).astype(float),f.reshape(-1,3))
gtables={};unexpected=[];pairs=0;states=0
for q in range(0,91,5):
    ctl(ctrl,'Koleno °',float(q));scenege={};trees={}
    for o in parts:
        v,f=data[o.name];P=np.asarray(o.matrix_world);vw=1000*(v@P[:3,:3].T+P[:3,3]);scenege[o.name]=(vw,f,vw.min(0),vw.max(0))
    def tr(o):
        if o.name not in trees:trees[o.name]=tree(*scenege[o.name][:2])
        return trees[o.name]
    for o in new:
        row=tbl[o['Zdroj']];r=row['raster'];k,L=TYPES[r];tag=row['side'];sg=1 if tag=='X+' else -1
        v,f,lo,hi=scenege[o.name];c=(lo+hi)*.5
        seat=c-np.array([sg*(L-5)*.5,0,0]);cx,cy,cz=seat
        if q==0:
            assert np.linalg.norm(seat-row['seat'])<.002,(o.name,seat,row['seat']);u=round(row['u_seat'],3);end=u+L
            a=row['axial_material_mm'];bore=row['diameters'];idx=0 if r=='65' else 1
            if r=='65':
                assert a['moving']['3.55']==[11.2,14.] and a['inner']['2.34']==[14.,29.] and a['inner']['0.0']==[]
                first,back,bottom=14.,29.,False
            else:
                assert a['outer']['3.55']==[19.4,29.] and a['fixed']['0.0']==[38.,39.] and a['fixed']['2.34']==[29.,39.]
                first,back,bottom=29.,38.,True
            assert np.isclose(row['pcd_mm'],float(r),atol=.002)
            assert all(b[1]>t-.04 and b[2]<t+.005 for b,t in zip(bore,[5.5,4.2,9 if r=='65' else 9.5])),(r,bore)
            radial_head=(bore[2][1]-8.5)/2;radial_shaft=(bore[0][1]-5)/2
            gtables[o['Zdroj']]=dict(rastr=r,strana=tag,hlava_se_kryje_se_sedlem_mm=round(float(np.linalg.norm(seat-row['seat'])),6),sevreny_usek_mm=round(first-u,3),zasunuti_do_zavitu_mm=round(end-first,3),rezerva_k_dnu_nebo_vystupu_mm=round(back-end,3),zahloubeni_radialni_mez_mm=round(radial_head,4),pruchod_radialni_mez_mm=round(radial_shaft,4))
        box,ff=cage(v,f,seat,sg,L);cc=tree(box,ff);cl,ch=box.min(0),box.max(0);states+=1
        for b in parts:
            if b==o or tag not in b.name:continue
            if (r=='65' and (b['Artikl']=='013' or b['Artikl']=='023' and 'vnitřní' in b.name)) or (r=='105' and (b['Artikl']=='REF' or b['Artikl']=='023' and 'vnější' in b.name)):continue
            bv,bf,bl,bh=scenege[b.name]
            if not nearbox(cl,ch,bl,bh):continue
            pairs+=1;bt=tr(b)
            if not cc.overlap(bt) and not inside(bt,box[0]) and not inside(cc,bv[0]):continue
            ot=tr(o)
            if ot.overlap(bt) or inside(bt,v[0]) or inside(ot,bv[0]):unexpected.append((q,o['Zdroj'],b.name))
assert not unexpected,unexpected[:7]
ctl(ctrl,'Koleno °',0.);base={o.name:shape(o)[0].mean(0) for o in new};ctl(ctrl,'Rozpad',1.)
delta={k:round(float(np.linalg.norm(shape(s.objects[k])[0].mean(0)-x)),2) for k,x in base.items()};assert min(delta.values())>=33.9
hashes={str(p.relative_to(D.parents[2])):digest(p) for p in (MAIN,P001,S08,OLD)}
assert list(hashes.values())==['FC02590C1718942B1A1F0EDF4CA1B76BDFC56373FD4B540E9644AA4B32F0CF92','707D02BB94B050F2EAA226838BE7844FE03D6D70B5147871D11110CFB81172AE','020FF3E2837A8B06E59D93DA7D275E117E60AC356AD4EE3D242389673412C685','CB5CD8E0A215EEAFD080AED43ACA8BAC1441D2FA5AE7109E68AFE0C97EBC6FCD']
out=dict(modely=hardware,mereni_vsech_pozic=gtables,polohy_sroubu=states,kandidati_pruniku=pairs,necekane_pruniky=unexpected,rozpad_mm=sorted(set(delta.values())),puvodni_sha256=hashes)
(D/'overeni.json').write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding='utf8');print('Ověřeno',states,'poloh, kandidátních průniků',pairs,'neočekávaných',len(unexpected))
