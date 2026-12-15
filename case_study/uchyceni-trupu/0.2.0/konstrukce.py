"""Capture source hosts, machine the two clamp jaws, and issue positive pin and upholstery retainers."""
from pathlib import Path
import math,sys,hashlib
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from audit import *
from mathutils import Vector
import bmesh
from dily_trupu import T,slug
from sestavit import obj,rgb,drive
PRE=D.parent/'0.1.0'
revision='0.2.0'
T['94']=('Pružná pojistka čepu bederní kladky','Bederní pás','085 a vnější bočnice 083','Radiálně nacvaknout do drážky. Otevření vyžaduje roztažení ústí, sejmutí kleštěmi nebo vytlačovací vidličkou.','konstrukční návrh pružinové oceli')
def phys(o,v,f):
    mi=np.array(o.matrix_world);v=((v/1000-mi[:3,3])@np.linalg.inv(mi[:3,:3]).T)
    mesh=bpy.data.meshes.new(o.name+' · revize');mesh.from_pydata(v.tolist(),[],[tuple(row) for row in f]);mesh.update()
    bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free();o.data=mesh
def combine_mesh(o,v,f,mode):
    tmp=bpy.data.objects.new('Nástroj',bpy.data.meshes.new('Nástroj'));bpy.context.scene.collection.objects.link(tmp);phys(tmp,v,f)
    mod=o.modifiers.new('Obrábění','BOOLEAN');mod.operation=mode;mod.solver='EXACT';mod.object=tmp
    bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(tmp,do_unlink=True)
def basis(n):
    n=unit(n);b=unit(np.cross([0,0,1.],n)) if abs(n[2])<.9 else unit(np.cross([0,1.,0],n))
    return np.vstack([n,b,np.cross(n,b)])
angles=np.arange(72)*math.tau/72
def tube(p,n,profile,cap=True):
    rows=[np.column_stack([np.full(len(angles),d),r*np.cos(angles),r*np.sin(angles)]) for d,r in profile];v=np.vstack(rows)@basis(n)+p
    m=len(angles);faces=[]
    for j in range(len(rows)-1+(not cap)):
        k=(j+1)%len(rows)
        for i in range(m):
            h=(i+1)%m;faces.append((j*m+i,j*m+h,k*m+h,k*m+i))
    if cap:faces.extend([tuple(reversed(range(m))),tuple(range((len(rows)-1)*m,len(rows)*m))])
    return v,faces
def thread(d,t,pitch=.7,r=2.):
    ph=(d/pitch-t/math.tau)%1
    return r-np.clip((np.minimum(ph,1-ph)-.0625)*pitch*math.sqrt(3),0,.613*pitch)
def m4_screw(p,n,L):
    h=1.5/np.cos((angles+math.pi/6)%(math.pi/3)-math.pi/6)
    return tube(p,n,[(-2.,h),(-4,h),(-4,3.32),(-3.82,3.5),(-.11,3.5),(0,3.38),(0,2.1),(.1,2.0)]+[(x,np.minimum(1.50+L-x,2.-(2.-thread(x,angles))*np.clip((x-.10)/.60,0,1))) for x in np.linspace(.13,L,max(70,int(L*28)))])
def bore(p,n,entry,exit):
    return tube(p,n,[(x,np.maximum.reduce([thread(x,angles)+.065,np.full(len(angles),2.13-max(0,x-entry)),np.full(len(angles),2.13-max(0,exit-x))])) for x in np.linspace(entry-.24,exit+.24,int(32*(exit-entry)))])
def nearest_disp(v,f,values,points):
    bt=tree(v,f);result=[]
    for p in points:
        hit=bt.find_nearest(p);idx=f[hit[2]];a,b,c=v[idx]
        q=np.linalg.lstsq(np.array([b-a,c-a]).T,np.array(hit[0])-a,rcond=None)[0]
        result.append(np.array([1-q.sum(),*q])@(values[idx]-v[idx]))
    return np.array(result)
def get_rest(o,ctl):
    v,f=geom(o);pose={}
    for prop in DEFAULTS:
        if not o.data.shape_keys or prop not in o.data.shape_keys.key_blocks:continue
        move(ctl,prop,1);pose[prop]=geom(o)[0];move(ctl,prop,0)
    if o.data.shape_keys:o.shape_key_clear()
    return v,f,pose
def keys(o,v,maps,ctl):
    if not maps:return
    o.shape_key_add(name='Složeno')
    m=np.array(o.matrix_world);inv=np.linalg.inv(m[:3,:3])
    for key,delta in maps.items():
        blend=o.shape_key_add(name=key)
        blend.data.foreach_set('co',(((v+delta)/1000-m[:3,3])@inv.T).astype(np.float32).ravel())
        drive(blend,'value',ctl,key)
def clip(p,n,d):
    # Open spring washer section; mouth gap is narrower than its retaining groove.
    theta=np.linspace(math.radians(53),math.radians(307),91)
    vv=[]
    for x,r in [(d,1.56),(d,3.10),(d+.60,3.10),(d+.60,1.56)]:
        vv.extend(np.column_stack([np.full(len(theta),x),r*np.cos(theta),r*np.sin(theta)]))
    m=len(theta);ff=[]
    for j in range(4):
        for i in range(m-1):ff.append((j*m+i,j*m+i+1,((j+1)%4)*m+i+1,((j+1)%4)*m+i))
    ff.extend([(0,m,2*m,3*m),(m-1,2*m-1,3*m-1,4*m-1)])
    return np.array(vv)@basis(n)+p,ff
def version(o,k):
    o['Varianta']=k;o['Revize']=revision
def build():
    A.mkdir(exist_ok=True,parents=True);(D/'.pracovni').mkdir(exist_ok=True,parents=True)
    survey=read(D/'podklad.json');basecheck=read(PRE/'overeni.json')
    assert hashlib.sha256((BASE/'sestava.blend').read_bytes()).hexdigest().upper()==basecheck['sha256']
    bpy.ops.wm.open_mainfile(filepath=str(BASE/'sestava.blend'));sc=bpy.context.scene
    o={v['Pozice']:v for v in sc.objects if 'Pozice' in v};ctl=sc.objects['006 | ovládání montáže']
    ctl['Uvolnit přední výstelky']=0.;ctl.id_properties_ui('Uvolnit přední výstelky').update(min=0.,max=1.,description='Mimo tělo po rozepnutí. Nejprve stlačení hlav, potom odlepení po vlastních osách.')
    idx=[];register={}
    for j,row in enumerate(survey['clamps']):
        p=np.array(row['p']);n=np.array([0.,-1.,0.]);jaw=o[row['front']]
        combine_mesh(jaw,*tube(p,n,[(11.40,2.32),(22.,2.32)]),'UNION')
        combine_mesh(jaw,*bore(p,n,11.4,22.),'DIFFERENCE')
        version(jaw,'celist-m4');bolt=o[16+j];phys(bolt,*m4_screw(p,n,20.));version(bolt,'m4x20')
        idx.append(dict(kind='M4',pins=[16+j,row['rear'],row['front']],p=p.tolist(),n=n.tolist()))
    # Previously schematic, explicitly model all 18 remaining load-path screw/nut pairs.
    def fastener(p,n,L,diam):
        if diam==4:return m4_screw(p,n,L)
        pitch=.8
        h=2./np.cos((angles+math.pi/6)%(math.pi/3)-math.pi/6)
        prof=[(-2.5,h),(-5,h),(-5,4.0),(-4.75,4.25),(-.15,4.25),(0,4.12),(0,2.60),(.10,2.50)]
        return tube(p,n,prof+[(x,np.minimum(1.95+L-x,2.5-(2.5-thread(x,angles,pitch,2.5))*np.clip((x-.1)/.7,0,1))) for x in np.linspace(.13,L,int(L*25))])
    def nut(p,n,offset,thick,diam):
        pitch=.7 if diam==4 else .8;af=7 if diam==4 else 8
        outer=(af/2)/np.cos((angles+math.pi/6)%(math.pi/3)-math.pi/6)
        prof=[(offset,outer-.16),(offset+.17,outer),(offset+thick-.17,outer),(offset+thick,outer-.16)]
        for x in np.linspace(offset+thick,offset,math.ceil(thick*30)):
            prof.append((x,np.maximum.reduce([thread(x,angles,pitch,diam/2)+.066,np.full(len(angles),diam/2+.12-(x-offset)),np.full(len(angles),diam/2+.12-(offset+thick-x))])))
        return tube(p,n,prof,False)
    for k in list(range(4,8))+list(range(100,104)):
        m5=k<8;bolt=o[k];nt=o[k+4];v,_=geom(bolt);p=center(v);n=np.array([0.,-1.,0.]) if m5 else np.array([0.,0.,-1.])
        p[1 if m5 else 2]=202 if m5 else 997
        Dnom=5 if m5 else 4;stack=17 if m5 else 26;L=22 if m5 else 32;thick=4.
        phys(bolt,*fastener(p,n,L,Dnom));phys(nt,*nut(p,n,stack,thick,Dnom))
        version(bolt,'m'+str(Dnom)+'x'+str(L));version(nt,'m'+str(Dnom)+'-pruchozi')
        idx.append(dict(kind='matice',pins=[k,k+4],p=p.tolist(),n=n.tolist(),size=Dnom,stack=stack,thickness=thick,length=L))
    # The former two lower tapped feet included cable cut-outs beside the M4
    # roots. The electronics-free pelvis permits full-width replacement blanks.
    for k,x in [(35,-5.5),(36,13.5)]:
        v=np.array([[x+dx,y,z] for z in [1111,1143] for dx,y in [(-4.3,168),(4.3,168),(4.3,175),(-4.3,175)]])
        phys(o[k],v,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    for k in list(range(41,47))+list(range(74,78)):
        low=k<47;bolt=o[k];v,_=geom(bolt);p=center(v);p[1]=165. if low else 161.;n=np.array([0.,1.,0.])
        host=(33,34,35,35,36,36)[k-41] if low else k-4
        entry=3. if low else 8.;floor=9. if low else 13.;L=8. if low else 12.
        # Original blind pilot reaches 174 mm. Cut defined helical flanks from
        # the pilot, retain floor and a separate runout beyond the screw tip.
        cutter=[(x,np.maximum(thread(x,angles)+.065,2.12-max(0,x-entry))) for x in np.linspace(entry-.24,floor-.50,200)]
        cutter+=[(floor-.12,1.66),(floor,1.64)]
        combine_mesh(o[host],*tube(p,n,cutter),'DIFFERENCE');phys(bolt,*m4_screw(p,n,L))
        version(bolt,'m4x'+str(int(L)));version(o[host],'zavit-'+str(host))
        idx.append(dict(kind='patka-m4',pins=[k,host],p=p.tolist(),n=n.tolist(),entry=entry,floor=floor,length=L))
    for j,row in enumerate(survey['rollers']):
        sg=row['sg'];pin=o[row['pin']];n=np.array([-float(sg),0,0]);p=np.array(row['center'])
        p[0]=(213.2 if sg>0 else -205.2)
        # 12.40 between outside cheeks, 0.20 total axial tolerance before retained ring.
        prof=[(-1.35,3.14),(-1.22,3.30),(-.06,3.30),(0,3.23),(0,1.95),(12.48,1.95),(12.53,1.54),(13.26,1.54),(13.31,1.95),(13.96,1.95),(14.16,1.72)]
        phys(pin,*tube(p,n,prof));version(pin,'hlava-drazka-4')
        cid=146+j;v,ff=clip(p,n,12.59)
        flip_clip=bool(-n[0]*np.sign(p[1]-32)<0)
        if flip_clip:v=(v-p)@np.diag([1.,-1.,-1.])+p
        co=pin.users_collection[0];pos=center(v);ob=obj(f'ART094 / {cid} / Pružná pojistka kladky',v-pos,np.array(ff),co,(.76,.46,.20,1));ob.location=Vector(pos)/1000
        node=bpy.data.objects.new('Radiální vysunutí pojistky '+str(cid),None);sc.collection.objects.link(node);node.parent=pin.parent;drive(node,'location',ctl,'Rozpad',-sg*.023,1)
        ob.parent=node;ob['Artikl']='094';ob['Pozice']=cid;ob['Zdroj']='Nová radiálně nasouvaná pojistka čepu';version(ob,'drazka-308');o[cid]=ob
        if sg<0:
            # Mirror station around main axis while retaining identical spring ring shape.
            pass
        idx.append(dict(kind='kladka',pins=[row['pin'],cid,row['roller'],*row['cheeks']],p=p.tolist(),n=n.tolist(),clip_sign=-1 if flip_clip else 1))
    restores={};anchors={}
    for r in survey['pads']:
        pad,foam,web=[o[r[k]] for k in ('pad','foam','web')]
        for ob in (pad,foam):
            if ob.name not in restores:restores[ob.name]=get_rest(ob,ctl)
        n0=unit(r['n']);p0=np.array(r['p'])+n0*r['old'][1][0]
        fv,ff,pose=restores[foam.name];bt=tree(fv,ff);n=-np.array(bt.find_nearest(p0)[1])
        if n@n0<0:n=-n
        n=unit(n);p=np.array(bt.find_nearest(p0)[0])
        ph=ray(tree(*restores[pad.name][:2]),p-7*n,n);fh=ray(bt,p-7*n,n)
        assert len(ph)==len(fh)==2,(ph,fh)
        # A local reinforced hard-wearing elastomer zone is co-moulded with the foam,
        # with a blind snap socket; no hard fastener touches skin or the moving belt tail.
        chamber=[(-4,2.14),(.16,2.14),(.27,1.95),(1.39,1.95),(1.65,3.26),(2.76,3.26),(3.10,3.04),(3.18,2.80)]
        stud=[(ph[1]-7-1.42,1.81),(.30,1.60),(1.61,1.60),(1.82,2.76),(2.08,2.93),(2.35,2.87),(2.68,2.38),(2.79,1.84)]
        combine_mesh(foam,*tube(p,n,chamber),'DIFFERENCE')
        combine_mesh(pad,*tube(p,n,stud),'UNION')
        version(foam,'sedlo-'+str(r['foam']));version(pad,'knoflik-'+('x-plus' if r['sg']>0 else 'x-minus'))
        local_motion=nearest_disp(fv,ff,pose[DEFAULTS[0]],np.array([p]))[0]
        anchors.setdefault(pad.name,[]).append((p,n,local_motion))
        anchors.setdefault(foam.name,[]).append((p,n,local_motion))
        idx.append(dict(kind='predni',pins=[r['pad'],r['foam'],r['web']],p=p.tolist(),n=n.tolist(),material=fh,depth_profile=chamber,stud=stud))
    # Replace the four smooth lateral pad locators with flexible double-ended snap rivets.
    for j in range(4):
        k=56+j;pin=o[k];sg=1 if j<2 else -1;pad=o[54 if sg>0 else 55];shield=o[53]
        v,f=geom(pin);origin=center(v);n=unit([sg*np.sin(np.radians(59)),np.cos(np.radians(59)),0])
        start=origin-20*n;rf=ray(tree(*geom(pad)),start,n);rs=ray(tree(*geom(shield)),start,n)
        p=start+n*rf[-1];tt=tree(*geom(pad));normal=np.array(tt.find_nearest(p)[1]);n=unit(normal if normal@n>0 else -normal)
        start=p-20*n;rf=ray(tt,start,n);rs=ray(tree(*geom(shield)),start,n)
        p=start+n*rf[-1];dist=rs[-1]-rf[-1];gap=rs[0]-rf[-1]
        # Distal flared head locks outside the hard shell. The buried inner flange
        # fits in the foam undercut, stopping short of its body-side surface.
        combine_mesh(pad,*tube(p,n,[(-3.1,2.75),(-2.87,3.45),(-1.72,3.45),(-1.35,2.05),(1.1,2.05)]),'DIFFERENCE')
        combine_mesh(shield,*tube(p,n,[(gap-1.,2.2),(dist+1.,2.2)]),'DIFFERENCE')
        phys(pin,*tube(p,n,[(-2.82,2.63),(-2.57,3.15),(-1.89,3.15),(-1.56,1.82),(dist+.18,1.82),(dist+.35,3.21),(dist+.68,3.21),(dist+1.24,2.30),(dist+1.33,1.94)]))
        version(pin,'nyt-'+str(k));version(shield,'ctyri-pruchody');version(pad,'podrez-'+str(pad['Pozice']))
        idx.append(dict(kind='bok',pins=[k,pad['Pozice'],53],p=p.tolist(),n=n.tolist(),shell_outer=dist,body_distance=rf[-1]-rf[0]))
    # Anchor the previously smooth 074 locators. A single formed external cleat
    # spans the shell edge. Two integral rivet studs are swaged from inside,
    # one through the shell, one through the fixed start of the actual web.
    for j in range(4):
        k=80+j;pin=o[k];web=o[k+4];shield=o[53];sg=1 if j%2==0 else -1
        z=1144 if j<2 else 1205
        w0=get_rest(web,ctl);restores[web.name]=w0
        points=[]
        for ang,host,head,tail in [(64.,shield,3.8,2.1),(76.,web,4.7,2.1)]:
            nr=unit([sg*np.sin(np.radians(ang)),np.cos(np.radians(ang)),0]);start=np.array([4.,22.,z-(11 if j<2 and ang==64. else 0)])
            tt=tree(*geom(host));hit=ray(tt,start,nr);assert len(hit)==2,(k,ang,hit)
            outer=start+nr*hit[-1];nor=np.array(tt.find_nearest(outer)[1]);n=unit(nor if nor@nr>0 else -nor)
            origin=outer-14*n;ax=ray(tt,origin,n);assert len(ax)==2,(k,ang,ax)
            p=origin+n*ax[-1];thick=ax[-1]-ax[0]
            # The head sits in a small clearance to the skin-side surface; the
            # external shoulder presses through a shaped elastomer/textile contact.
            combine_mesh(host,*tube(p,n,[(-thick-1.6,2.2),(1.6,2.2)]),'DIFFERENCE')
            points.append((p,n,thick,head))
            if ang==64.:
                foam=o[54 if sg>0 else 55]
                combine_mesh(foam,*tube(p,n,[(-thick-1.65,head+.48),(.18,head+.48)]),'DIFFERENCE')
        # In the as-formed state, the two functional shoulders are opposite
        # their swaged heads with 0.30 nominal axial room on the centerline.
        for end,(p,n,thick,head) in enumerate(points):
            profile=[(-thick-1.15,head-.7),(-thick-.78,head),(-thick-.25,head),(-thick-.15,1.98),(.15,1.98),(.22,head+.10),(.95,head+.10),(1.12,2.30),(8.2,2.30)]
            v,f=tube(p,n,profile)
            if end==0:phys(pin,v,f)
            else:combine_mesh(pin,v,f,'UNION')
        pa,na,_,_=points[0];pb,nb,_,_=points[1];pa=pa+na*7.75;pb=pb+nb*7.75
        delta=pb-pa;combine_mesh(pin,*tube(pa,unit(delta),[(-.35,2.20),(np.linalg.norm(delta)+.35,2.20)]),'UNION')
        version(pin,'spona-se-dvema-nyty-'+str(k));version(web,'prichozi-oko-'+str(k+4))
        for end,(p,n,thick,head) in enumerate(points):
            idx.append(dict(kind='kotva-pasu',pins=[k,53 if end==0 else k+4],p=p.tolist(),n=n.tolist(),thickness=thick,head_r=head))
    for name,(v,f,poses) in restores.items():
        ob=sc.objects[name];out,_=geom(ob);maps={}
        for prop,s in poses.items():
            ds=nearest_disp(v,f,s,out)
            if name in anchors and prop==DEFAULTS[0]:
                for p,n,dm in anchors[name]:
                    d=np.linalg.norm(out-p,axis=1);w=np.clip((12-d)/6.,0,1);w=w*w*(3-2*w)
                    ds+=w[:,None]*(dm-ds)
            maps[prop]=ds
        keys(ob,out,maps,ctl)
        if name in anchors and ob['Artikl']=='073':
            # Flex crowns collapse radially first. The subsequent pull bends the
            # soft pad locally along each button axis and then clears both sockets.
            shift=[];squeeze=np.zeros_like(out);params=anchors[name]
            distances=np.array([np.linalg.norm(out-pt,axis=1) for pt,n,dm in params]);ww=1/np.maximum(distances,1.)**4;ww/=ww.sum(0)
            for i,(pt,n,dm) in enumerate(params):
                rel=out-pt;a=rel@n;rad=rel-np.outer(a,n);rho=np.linalg.norm(rad,axis=1)
                w=np.clip((a-1.60)/.18,0,1)*(rho<3.12)*(a<2.86)
                squeeze-=rad*w[:,None]*.42
            for k,delta,expression in [('Stlačit obě hlavy',squeeze,'min(1,p/0.28)'),('Vytáhnout výstelku',-18*np.array([n for _,n,_ in params]).T.dot(ww).T,'max(0,(p-0.28)/0.72)')]:
                sk=ob.shape_key_add(name=k);m=np.array(ob.matrix_world);sk.data.foreach_set('co',(((out+delta)/1000-m[:3,3])@np.linalg.inv(m[:3,:3]).T).astype(np.float32).ravel())
                drv=sk.driver_add('value').driver;var=drv.variables.new();var.name='p';var.targets[0].id=ctl;var.targets[0].data_path='["Uvolnit přední výstelky"]';drv.expression=expression
    sc['Revize']='0.2.0';sc.name='006 | jištěná uchycení'
    bpy.context.preferences.filepaths.save_version=0;bpy.data.orphans_purge(do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(A/'sestava.blend'),compress=True)
    dump(D/'spoje.json',idx)
    # Issue changed article variants; exactly congruent hardware is rotated via
    # a proper rotation, so a single right-handed screw/clip variant is sufficient.
    report={};tri={};cache={}
    for row in o.values():
        if row.get('Revize')!=revision:continue
        i=row['Artikl'];k=row['Varianta'];tag=i+'-'+k;v,f=geom(row);mid=center(v)
        if tag in report:continue
        folder=(R/'completation'/(i+'_'+slug(T[str(int(i))][0])));path=folder/'varianty'/k/'revize'/revision/'model.blend'
        path.parent.mkdir(exist_ok=True,parents=True);cache[tag]=(path,v-mid,f)
        tri[tag]=(v-mid)[f].astype(np.float32)
        report[tag]=dict(id=i,variant=k,version=revision,model=path.relative_to(R).as_posix(),dimensions=np.ptp(v,axis=0).tolist(),example=row.name,position=row['Pozice'])
    dump(D/'artikly.json',report);np.savez_compressed(D/'vykresy.npz',**tri)
    for tag,(path,v,f) in cache.items():
        bpy.ops.wm.read_factory_settings(use_empty=True);ss=bpy.context.scene;ss.unit_settings.system='METRIC';ss.unit_settings.length_unit='MILLIMETERS'
        ob=obj(tag,v,f,ss.collection,(.22,.49,.5,1));ob['Artikl']=report[tag]['id'];version(ob,report[tag]['variant'])
        for a in bpy.context.screen.areas:
            if a.type=='VIEW_3D':a.spaces.active.region_3d.view_distance=max(.012,np.ptp(v,axis=0).max()*.0022);a.spaces.active.clip_start=.00005;a.spaces.active.overlay.show_overlays=False
        bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
    print('VYDANO',len(report),'novych variant',flush=True)
if __name__=='__main__':build()
