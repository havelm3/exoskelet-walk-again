import bpy,bmesh,numpy as np,sys,json,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from podklad import *
from kapsa import pieces
sys.path.insert(0,str(D.parent/'0.3.0'))

OMIT=('035','036','039','040','043')
def write(o,verts,faces):
    mat=np.array(o.matrix_world);v=((verts*.001-mat[:3,3])@np.linalg.inv(mat[:3,:3]).T)
    data=bpy.data.meshes.new(o.name+' · 0.4');data.from_pydata(v.tolist(),[],[tuple(row) for row in faces]);data.update()
    bm=bmesh.new();bm.from_mesh(data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(data);bm.free();o.data=data
def merge(o,v,f,op):
    tool=bpy.data.objects.new('Přípravek',bpy.data.meshes.new('Nástroj'));bpy.context.scene.collection.objects.link(tool);write(tool,v,f)
    m=o.modifiers.new('Tvarování','BOOLEAN');m.operation=op;m.object=tool;m.solver='MANIFOLD'
    bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=m.name);bpy.data.objects.remove(tool,do_unlink=True)
def unit(v):return v/np.linalg.norm(v)
def rod(p,n,cross,N=32):
    b=unit(np.cross(n,[1.,0,0] if abs(n[0])<.9 else [0.,1,0]));c=np.cross(n,b);vv=[];ff=[]
    for q,r in cross:
        vv.extend([p+n*q+r*(b*np.cos(t)+c*np.sin(t)) for t in (np.arange(N)+.5)*math.tau/N])
    for j in range(len(cross)-1):
        for i in range(N):
            h=(i+1)%N;ff.append((j*N+i,j*N+h,(j+1)*N+h,(j+1)*N+i))
    ff.extend([tuple(reversed(range(N))),tuple(range((len(cross)-1)*N,len(cross)*N))])
    return np.array(vv),ff
def shell(rings):
    W=len(rings[0]);f=[]
    for j in range(len(rings)-1):
        for i in range(W):f.append((j*W+i,j*W+(i+1)%W,(j+1)*W+(i+1)%W,(j+1)*W+i))
    f+=[tuple(reversed(range(W))),tuple(range((len(rings)-1)*W,len(rings)*W))]
    return np.vstack(rings),f
def get(id,which,tail=''):
    return next(o for o in bpy.context.scene.objects if cat(o)==id and side(o)==which and (not tail or o.name.endswith(tail)))
def patch_soft(sg,which,stats):
    front,edge=get('027',which),get('031',which);a=axis(which);n=np.array([sg,0.,0.])
    # Six concealed headed elastomer keys go through the rear surface of the rigid front cover.
    ve,fe=geom(edge);write(edge,ve+.093*n,fe)
    for th in [3.75+60*j for j in range(6)]:
        t=np.deg2rad(th);rad=np.array([0,np.sin(t),-np.cos(t)]);p=a+59.8*rad
        bridge=rod(p+3.46*n,rad,[(-.33,.40),(1.54,.40)])
        merge(edge,*bridge,'UNION')
        key=rod(p,n,[(1.28,.94),(1.60,.94),(1.61,.53),(3.64,.53)])
        merge(edge,*key,'UNION')
        merge(front,*rod(p,n,[(1.25,.98),(1.63,.98),(1.64,.57),(3.8,.57)]),'DIFFERENCE')
    # Remove microscopic CAD gaps in the adhesive line by conforming the free face to the actual recipient.
    for i,host in [('033',get('013',which)),('041',get('REF',which)),('044',get('REF',which))]:
        for o in [o for o in bpy.context.scene.objects if cat(o)==i and side(o)==which]:
            v,f=geom(o);d=v-a;r=np.linalg.norm(d[:,1:],axis=1);u=d[:,0]*sg
            ix=np.flatnonzero(abs(u-u.max())<.005) if i=='033' else np.flatnonzero(abs(r-(r.max() if i=='041' else r.min()))<.005)
            bt=tree(*geom(host));ds=[]
            for j in ix:
                direct=n if i=='033' else unit(np.array([0,*d[j,1:]]))*(1 if i=='041' else -1)
                # Allow a small reverse offset if the faceted receiver already touches the original film.
                hit=bt.ray_cast(v[j]-.10*direct,direct,.40)[0]
                if hit is None:continue
                delta=np.array(hit)-v[j];ds.append(float(delta@direct));v[j]+=delta
            assert len(ds)==len(ix),(i,len(ds),len(ix))
            write(o,v,f);stats['film'][o.name]=[len(ds),round(min(ds),4),round(max(ds),4)]
    for o in [o for o in bpy.context.scene.objects if cat(o)=='030' and side(o)==which]:
        # Original flat head stood 0.02 mm off its plane. Move geometry only, not the driver.
        v,f=geom(o);seat=a+n*1.9;seat[1:]=(v.min(0)[1:]+v.max(0)[1:])/2
        ringlist=[];angles=np.arange(48)*math.tau/48
        def add(x,r):
            ringlist.append(seat+n*x+np.column_stack([np.zeros(48),sg*r*np.cos(angles),r*np.sin(angles)]))
        for x in np.linspace(3.2,.09,115):
            phase=(x/.45-angles/math.tau)%1;dep=np.clip((np.minimum(phase,1-phase)-.0625)*.45*math.sqrt(3),0,.276)
            add(x,np.minimum(1.25-dep*np.clip((x-.09)/.55,0,1),.974+3.2-x))
        for x,r in [(.03,1.28),(0,1.30),(0,2.14),(-.07,2.20),(-.81,2.20),(-.88,2.13)]:add(x,r)
        hexr=.85/np.cos((angles+math.pi/6)%(math.pi/3)-math.pi/6);add(-.88,hexr);add(-.41,hexr)
        write(o,*shell(ringlist));o['Závit']='Zakázkový M2,5 × 0,45, délka 3,2 mm'
    for o in [o for o in bpy.context.scene.objects if cat(o)=='017' and side(o)==which]:
        v,f=geom(o);u=v[:,1];ctr=(v[:,[0,2]].min(0)+v[:,[0,2]].max(0))/2;head=u[np.linalg.norm(v[:,[0,2]]-ctr,axis=1)>3.35];dr=1 if abs(head.min()-u.min())<abs(head.max()-u.max()) else -1
        write(o,v+[0,dr*.012,0],f)
def mount_web(which,stats):
    for band in [o for o in bpy.context.scene.objects if cat(o)=='018' and side(o)==which]:
        def nearest(i):
            return min((o for o in bpy.context.scene.objects if cat(o)==i and side(o)==which),key=lambda o:abs(geom(o)[0][:,2].mean()-geom(band)[0][:,2].mean()))
        pad=nearest('019');inner=nearest('020');outer=nearest('021');v,f=geom(band)
        rings=v.reshape(-1,22,3).copy();assert len(rings)==183
        bvi=tree(*geom(inner));bvo=tree(*geom(outer));clamp=[]
        for j,ring in enumerate(rings):
            for k in range(11):
                l=21-k;d=unit(ring[l]-ring[k]);hi=bvi.ray_cast(ring[k]+.002*d,-d,.65)[0];ho=bvo.ray_cast(ring[l]-.002*d,d,.65)[0]
                if hi is not None and ho is not None:
                    ring[k]=np.array(hi);ring[l]=np.array(ho);clamp.append(j)
        assert len(clamp)>35
        # The continuation of the last end lands on the outer face of the unmodified first end.
        ext=[];length=0.;last=None
        for ring in rings[:23]:
            rr=ring.copy(); rr[:11]=ring[:10:-1]+(ring[:10:-1]-ring[:11])*.12; rr[11:]=ring[11:]+(ring[11:]-ring[10::-1])*.94
            if last is not None:length+=np.linalg.norm(rr[5]-last)
            last=rr[5];ext.append(rr)
            if length>=35:break
        write(band,*shell([*rings,*ext]))
        # Two snap studs flex through the web and locate the liner in two directions.
        # A third short pin on the rigid grip keys the web against tangential sliding.
        pad_tree=tree(*geom(pad));nubdata=[]
        for j in (73,132):
            rr=rings[j];p=rr[5];n=unit(rr[16]-p);root=pad_tree.ray_cast(p+.5*n,-n,3.)[0];assert root is not None
            inn=float((np.array(root)-p)@n);h=float((rr[16]-p)@n)
            merge(band,*rod(p,n,[(-.9,2.25),(h+1,2.25)]),'DIFFERENCE')
            merge(pad,*rod(p,n,[(inn-1.10,1.77),(h+.12,1.77),(h+.28,3.15),(h+.68,3.05),(h+1.00,2.35)]),'UNION')
            nubdata.append([round(inn,3),round(h,3)])
        j=int(np.median(clamp));rr=rings[j];p=rr[5];n=unit(rr[16]-p);h=np.linalg.norm(rr[16]-p)
        # The pin ends inside the closed recess in the outer plate, clearing its bottom by .35.
        merge(band,*rod(p,n,[(-.6,1.75),(h+.9,1.75)]),'DIFFERENCE')
        merge(inner,*rod(p,n,[(-.8,1.5),(h+.36,1.5),(h+.45,1.38)]),'UNION')
        merge(outer,*rod(p,n,[(h-.4,1.75),(h+.80,1.75)]),'DIFFERENCE')
        jaw=nearest('014');jv,jf=geom(jaw)
        if tree(*geom(outer)).overlap(tree(jv,jf)):merge(outer,jv,jf,'DIFFERENCE')
        stats['manzeta'][band.name]=dict(prekryti_mm=round(length,3),sevrene_body=len(clamp),cep_podlozky=nubdata,pero_sevreni_mm=round(h+.45,3),volna_hloubka_mm=.35)
def screws(which,stats):
    bosses=[]
    pads={o.name:geom(o) for o in bpy.context.scene.objects if cat(o)=='020' and side(o)==which}
    for o in [ob for ob in bpy.context.scene.objects if cat(ob)=='022' and side(ob)==which]:
        v,_=geom(o);c=v.mean(0);v-=c;n=np.linalg.eigh(v.T@v)[1][:,-1];pr=v@n
        if np.linalg.norm(v[pr>pr.max()-.01]-np.outer(pr[pr>pr.max()-.01],n),axis=1).mean()>1.4:n=-n;pr=-pr
        tip=c+n*pr.max();seat=tip-n*5.15
        nom=seat+n*.02
        # Shrink all vertices on the smooth female Ø1.98 pilot wall to Ø1.60; preserve floor, skin and bracket shape.
        p=min(pads,key=lambda k:np.linalg.norm(pads[k][0]-tip,axis=1).min());pv,_=pads[p];d=pv-seat;t=d@n;rad=d-np.outer(t,n);rr=np.linalg.norm(rad,axis=1)
        ix=(abs(rr-.99)<.025)&(t>3.1)&(t<5.55)
        assert ix.sum()>=32,(p,o.name,ix.sum())
        pv[ix]-=rad[ix]*(1-.80/rr[ix])[:,None]
        # Put a threaded collar in the space beside the web, retaining the smooth leg side.
        bosses.append((p,nom,n))
        # M2 coarse metric thread has 0.40 mm pitch; socket across flats is 1.50 mm.

        a=np.arange(48)*math.tau/48; rings=[]
        def ring(x,r):
            b=unit(np.cross(n,[0,0,1] if abs(n[2])<.8 else [1,0,0]));cc=np.cross(n,b)
            rings.append(nom+x*n+np.outer(r*np.cos(a),b)+np.outer(r*np.sin(a),cc))
        for x in np.linspace(4,.08,145):
            phase=(x/.4-a/math.tau)%1; depth=np.clip((np.minimum(phase,1-phase)-.0625)*.4*math.sqrt(3),0,.245)
            ring(x,np.minimum(1-depth*np.clip((x-.08)/.55,0,1),.756+4-x))
        for x,r in [(.04,1.035),(0,1.09),(0,1.83),(-.07,1.9),(-1.91,1.9),(-2.,1.81)]:ring(x,r)
        hx=.75/np.cos((a+math.pi/6)%(math.pi/3)-math.pi/6);ring(-2.,hx);ring(-1.,hx)
        write(o,*shell(rings));o['Závit']='M2 × 0,4 pravý, M2×4';stats['m2'][o.name]=dict(pocet_vrcholu_jadra=int(ix.sum()),pocatek_jadra_mm=round(float(t[ix].min())-.02,3),dno_mm=round(float(t[ix].max())-.02,3))
    for k,(v,f) in pads.items():write(bpy.context.scene.objects[k],v,f)
    for key,p,n in bosses:
        host=bpy.context.scene.objects[key];d=unit(np.cross(n,[0,0,1]));cc=np.cross(n,d)
        rings=[np.array([p+n*x+r*(d*np.cos(t)+cc*np.sin(t)) for t in (np.arange(32)+.5)*math.tau/32]) for x,r in [(2.50,.80),(2.50,1.56),(2.58,1.64),(3.90,1.64),(3.90,.80)]]
        v=np.vstack(rings);ff=[(j*32+i,j*32+(i+1)%32,((j+1)%5)*32+(i+1)%32,((j+1)%5)*32+i) for j in range(5) for i in range(32)]
        merge(host,v,ff,'UNION')
def run():
    assert digest(OLD)=='1A2B58EC7C63C2F4F7075B2F2D4CDC241F9C70868E999926E899A1B5B6662719'
    ankle=REG/'sestava-001-kotnik-s08/0.1.0/sestava-artiklu.blend';bpy.ops.wm.open_mainfile(filepath=str(ankle));ref=[]
    for o in bpy.context.scene.objects:
        if o.name.startswith(('011 ','012 ','005 ')):ref.append((o.name,*geom(o)))
    assert len(ref)==6
    bpy.ops.wm.open_mainfile(filepath=str(OLD));s=bpy.context.scene;bpy.context.preferences.filepaths.save_version=0
    for name,v,f in ref:
        i=name[:3];tag='X+' if 'X+' in name else 'X−';sg=1 if tag=='X+' else -1
        if i=='005':
            vv,_=geom(get('005',tag));assert np.allclose(v.min(0),vv.min(0),atol=.003) and np.allclose(v.max(0),vv.max(0),atol=.003);continue
        host=get('005',tag);c=(v.min(0)+v.max(0))/2; ob=make(host.users_collection[0],'ART'+name,v-c,f,(.48,.57,.60));ob.parent=host.parent;ob.location=(c-axis(tag))*.001;ob['Artikl']=i;ob['Varianta']='spolecna';ob['Zdroj']=name;ob['Evidence']='reference sestavy 001, v kusovníku 002 nepřičítat'
        for a,dx in [(0,sg*(34 if i=='011' else -28)),(2,-36)]:
            p=ob.location[a];dr=ob.driver_add('location',a).driver;var=dr.variables.new();var.name='u';var.targets[0].id=next(o for o in s.objects if 'Rozpad' in o);var.targets[0].data_path='["Rozpad"]';dr.expression=f'{p:.10f}+min(1,max(0,u))*{dx*.001:.9f}'
    bpy.context.view_layer.update()
    stats={'film':{},'manzeta':{},'m2':{}}
    for sg,tag in [(1,'X+'),(-1,'X−')]:
        cage=pieces(tag)
        for key,(v,f) in cage.items():
            o=get(key[:3],tag,key[3:]);write(o,v,f);assert closed(o)==(0,1),(key,closed(o))
        for o in list(s.objects):
            if side(o)==tag and cat(o) in OMIT:bpy.data.objects.remove(o,do_unlink=True)
        patch_soft(sg,tag,stats);mount_web(tag,stats);screws(tag,stats)
    changed='018 019 020 021 022 027 030 031 033 034 037 038 041 042 044'.split()
    for o in s.objects:
        if cat(o)=='021' and closed(o)==(0,2):
            bm=bmesh.new();bm.from_mesh(o.data);rest=set(bm.verts);islands=[]
            while rest:
                run=[rest.pop()];members=[]
                while run:
                    v=run.pop();members.append(v)
                    for e in v.link_edges:
                        other=e.other_vert(v)
                        if other in rest:rest.remove(other);run.append(other)
                islands.append(members)
            speck=min(islands,key=len);assert len(speck)==4 and np.ptp(np.array([v.co[:] for v in speck]),axis=0).max()<.00015
            bmesh.ops.delete(bm,geom=speck,context='VERTS');bm.to_mesh(o.data);bm.free()
        if cat(o) in changed:
            assert closed(o)==(0,1),(o.name,closed(o))
            o['Revize']='0.2.0'
            if cat(o) in ('034','042'):o['Varianta']='prava' if side(o)=='X+' else 'leva'
            if cat(o) in ('037','038','041','044'):o['Varianta']='konec-'+o.name[-1].lower()+'-'+('prava' if side(o)=='X+' else 'leva')
        if cat(o)=='034':o['Integrální prvky']='035, 036 A/B, 039 A/B, 040 A/B, 043 A/B'
    s['Studie']='0.4.0';s.name='Pasivní holeň | kontrola uchycení'
    NEW.parent.mkdir(exist_ok=True);bpy.ops.wm.save_as_mainfile(filepath=str(NEW),compress=True)
    (D/'zmeny.json').write_text(json.dumps(stats,ensure_ascii=False,indent=1),encoding='utf8')
if __name__=='__main__':run()







