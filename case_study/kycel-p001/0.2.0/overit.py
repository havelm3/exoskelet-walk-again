"""Reopen the released assembly; test actual mating surfaces, service envelopes and motion."""
import sys,math,itertools
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from upravit import HERE,OUT,OLD,BASE,SRC,MAIN,MAIN_SHA,SRC_SHA,KMODEL,geom,tree,closed,digest,read,members,center,dump,rod
import bpy,numpy as np

def intersections(t,p,n,length=50):
    p=np.asarray(p,dtype=float);start=p.copy();n=np.array(n,dtype=float);hits=[]
    for j in range(72):
        pp=t.ray_cast(p,n,length)[0]
        if pp is None:break
        h=np.array(pp);u=float((h-start)@n)
        if u>length:break
        hits.append(u);p=h+n*.00045
    return hits
def bvh(v,f):
    from mathutils.bvhtree import BVHTree
    return BVHTree.FromPolygons(v.tolist(),[tuple(map(int,face)) for face in f],all_triangles=False)
def nearest_pair(a,b):
    v,f,t=a;w,g,u=b
    def dist(p,tr):
        q=tr.find_nearest(p);return q[3] if q[0] is not None else float('inf')
    return min(min(dist(p,u) for p in v[::max(1,len(v)//180)]),min(dist(p,t) for p in w[::max(1,len(w)//180)]))
def inside(t,p):
    d=np.array([.397,.825,.400]);d/=np.linalg.norm(d)
    return len(intersections(t,p,d,1600))%2==1
def cyl(p,n,r,L):
    # Circumscribed tool envelope includes a half-millimetre start offset beyond the head.
    v,f=rod(np.array(p),np.array(n),[(0,r),(L,r)],48)
    return v,bvh(v,f)
def test():
    new=read(HERE/'dily.json')
    for r in new:
        bpy.ops.wm.open_mainfile(filepath=str(MAIN.parents[1]/r['file']));o,=bpy.context.scene.objects
        assert closed(o)==(0,1) and o['Revize']=='0.2.0' and np.allclose(np.ptp(geom(o)[0],axis=0),r['size'],atol=.0002)
    bpy.ops.wm.open_mainfile(filepath=str(OUT/'sestava.blend'));sc=bpy.context.scene
    objs=[o for o in sc.objects if o.type=='MESH'];ctl=next(o for o in sc.objects if 'Rozpad' in o)
    assert len(objs)==174 and ctl['Rozpad']==ctl['Kyčel °']==0
    parts={side:[o for o in objs if o['Strana']==side] for side in ('X+','X−')}
    seeds={o.name:geom(o)[0][0] for o in objs};axes={s:np.array(sc.objects[s+' | osa Kyčel'].location,dtype=float)*1000 for s in parts}
    checks=near=0;contacts=[];mounts=[];tools=[];anchors=[];films=[];pair_gaps=[];key_sections=[];thread_gaps=[]
    raw=read(HERE/'soupis.json');profiles=read(BASE/'rastry.json')
    raster={r['name']:r for r in profiles}
    for q in range(0,61,5):
        ctl['Kyčel °']=float(q);ctl.update_tag();bpy.context.view_layer.update()
        positions={o.name:geom(o) for o in objs}
        bounds={n:(v.min(0),v.max(0)) for n,(v,f) in positions.items()}
        btrees={}
        def tr(o):
            if o.name not in btrees:btrees[o.name]=tree(*positions[o.name])
            return btrees[o.name]
        pair_gaps.append(min(bounds[o.name][0][0] for o in parts['X+'])-max(bounds[o.name][1][0] for o in parts['X−']))
        for side,group in parts.items():
            sg=1 if side=='X+' else -1;n=np.array([sg,0.,0.]);a=axes[side]
            angle=math.radians(-q);co,si=math.cos(angle),math.sin(angle);rot=np.array([[1,0,0],[0,co,-si],[0,si,co]])
            for o in group:
                pred=a+rot@(seeds[o.name]-a) if o['Pohyblivý'] else seeds[o.name]
                assert np.linalg.norm(pred-positions[o.name][0][0])<.0004
            testgroup=[o for o in group if 'váleček' not in o.name]
            for o,p in itertools.combinations(testgroup,2):
                if o['Pohyblivý']==p['Pohyblivý'] or o['Artikl']==p['Artikl']=='023':continue
                checks+=1;lo,hi=bounds[o.name];l,h=bounds[p.name]
                if np.any(hi<l-.0001) or np.any(h<lo-.0001):continue
                near+=1
                if tr(o).overlap(tr(p)):contacts.append((side,q,o.name,p.name))
            if q:continue
            one=lambda i:members(sc,i,side)[0]
            a34=one('034');front=one('048');edge=one('031')
            for theta in 3.75+60*np.arange(6):
                rad=np.array([0,math.sin(math.radians(theta)),-math.cos(math.radians(theta))])
                p=a+59.8*rad
                cf=intersections(tr(front),p,n);ed=intersections(tr(edge),p,n)
                assert np.allclose(cf[:2],[1,1.25],atol=.012) and abs(ed[0]-1.28)<.012
                # Sample the head shoulder and its roof/neck at a radial offset outside the neck.
                shoulder=p+.75*rad
                hf=intersections(tr(front),shoulder,n);he=intersections(tr(edge),shoulder,n)
                assert len(hf)>=4 and len(he)>=2,(theta,hf,he)
                anchors.append([side,round(theta,2),np.round(cf,3).tolist(),np.round(ed,3).tolist(),np.round(hf,3).tolist(),np.round(he,3).tolist()])
            for item in [o for o in group if o['Artikl'] in ('037','038','042')]:
                end='A' if item.name.endswith(' A') else 'B';sdir=-1 if end=='A' else 1;alpha=28 if end=='A' else 88
                i=item['Artikl'];u,r0,delta={'037':(8.22,40.58,6.1),'038':(15.43,64.02,3.38),'042':(8.16,41.27,6.36)}[i]
                t=math.radians(alpha+sdir*delta);r=np.array([0,math.sin(t),-math.cos(t)])
                p=a+n*u+r*r0
                assert inside(tr(item),p) and not inside(tr(a34),p),(i,side,end,'klíč')
                # Outside the stem but behind the head: a direct pull encounters host material.
                if i=='037':p2=a+n*u+r*40.12
                elif i=='038':
                    tt=math.radians(alpha+sdir*3.82);p2=a+n*u+r0*np.array([0,math.sin(tt),-math.cos(tt)])
                else:
                    tt=math.radians(alpha+sdir*6.79);p2=a+n*u+r0*np.array([0,math.sin(tt),-math.cos(tt)])
                assert inside(tr(a34),p2) and not inside(tr(item),p2),(i,side,end,'rameno')
                key_sections.append([item.name,np.round(p,3).tolist(),np.round(p2,3).tolist()])
            plate=one('046')
            for o in [ob for ob in group if ob['Artikl']=='047']:
                v=positions[o.name][0];seat=center(v);seat[0]=a[0]+sg*18;basis=np.diag([-sg,-sg,1]);ax=basis[:,0]
                # A cross-section along each azimuth compares the actual triangles of the female/male helix.
                gaps=[]
                for x in np.linspace(12.38,15.75,11):
                    for angle in .043+np.arange(12)*math.tau/12:
                        d=basis@np.array([0,math.cos(angle),math.sin(angle)]);p=seat+x*ax
                        male=intersections(tr(o),p,d,4)[0];female=intersections(tr(plate),p,d,4)[0];gaps.append(female-male)
                assert min(gaps)>.025 and max(gaps)<.35,(o.name,min(gaps),max(gaps))
                # Follow the same lead during withdrawal, with a proper rotation, until the tip clears the plate.
                for pull in (.175,.35,.525,.7,1.4,2.1,2.8,3.5):
                    remaining=4.-pull
                    for x in (12.+remaining*.35,12.+remaining*.67):
                        for t in (.037,.773,2.021,4.613):
                            def ray_for(xx,th,obj):
                                direct=basis@np.array([0,math.cos(th),math.sin(th)]);hits=intersections(tr(obj),seat+xx*ax,direct,4)
                                assert hits,(obj.name,xx,th,seat,ax)
                                return hits[0]
                            g=ray_for(x,t,plate)-ray_for(x+pull,t+pull/.7*math.tau,o)
                            assert g>.018,(o.name,'vyšroubování',pull,g)
                thread_gaps.append([o.name,round(min(gaps),4),round(max(gaps),4)])
                for target in [one('045'),one('REF-PANEV'),plate]:
                    distances=intersections(tr(target),seat+2.55*basis[:,1]-.12*ax,ax,23.)
                    centerline=intersections(tr(target),seat-.12*ax,ax,23.)
                    mounts.append([o.name,target.name,np.round(np.array(distances)-.12,3).tolist(),np.round(np.array(centerline)-.12,3).tolist()])
                    if target==plate:assert np.allclose(np.array(distances)-.12,[12,17.5],atol=.003) and not centerline
                assert not tr(o).overlap(tr(plate)),o.name
            # Accessible tool shaft in staged service, including containment of a tool inside an obstacle.
            coverids={'048','031','030','028','029','032','033','034','037','038','041','042','044'}
            for o in [ob for ob in group if ob['Artikl'] in ('024','026','030','047')]:
                i=o['Artikl'];v=positions[o.name][0];dr=n if i=='047' else -n
                p=center(v);p[0]=max(v[:,0]*dr[0])*dr[0]
                r={'024':2.34,'026':1.76,'030':1.0,'047':1.76}[i];L=30
                swept,bt=cyl(p+dr*.08,dr,r,L);lo,hi=swept.min(0),swept.max(0)
                excluded=set()
                if i in ('024','026'):excluded.update(coverids)
                if i=='026':excluded.update(('023','024','REF-STEHNO'))
                if i=='024' and 'vnější kroužek M5' in o.name:excluded.add('REF-STEHNO');excluded.add('024')
                obstacles=[]
                for other in group:
                    if other==o or other['Artikl'] in excluded:continue
                    l,h=bounds[other.name]
                    if np.any(hi<l) or np.any(h<lo):continue
                    if bt.overlap(tr(other)) or inside(tr(other),p+dr*.2):obstacles.append(other.name)
                tools.append([o.name,round(2*r,2),L,sorted(excluded),obstacles])
            # Three complete film-to-part interfaces, both ends of each film in the neutral assembly.
            for o in [ob for ob in group if ob['Artikl'] in ('029','033','041','044')]:
                ident=o['Artikl'];v=positions[o.name][0];d=v-a;rad=np.linalg.norm(d[:,1:],axis=1);u=d[:,0]*sg
                if ident=='029':
                    pad=min(members(sc,'028',side),key=lambda ob:np.linalg.norm(center(positions[ob.name][0])-center(v)))
                    # Check orientation by measuring the better of the two assignments of pad/host faces.
                    candidates=[(pad,one('045')),(one('045'),pad)]
                    ix=[np.flatnonzero(abs(u-u.min())<.003),np.flatnonzero(abs(u-u.max())<.003)]
                elif ident=='033':
                    candidates=[(one('032'),one('REF-STEHNO'))];ix=[np.flatnonzero(abs(u-u.min())<.003),np.flatnonzero(abs(u-u.max())<.003)]
                else:
                    candidates=[(a34,one('045'))] if ident=='041' else [(one('045'),a34)]
                    # Outer films only overlap the host on their designated boss land.
                    ix=[np.flatnonzero(abs(rad-rad.min())<.04),np.flatnonzero(abs(rad-rad.max())<.04)]
                best=None
                for hosts in candidates:
                    ds=[[tr(h).find_nearest(v[j])[3] for j in jj] for h,jj in zip(hosts,ix)]
                    z=(max(max(y) for y in ds),hosts,ds)
                    if best is None or z[0]<best[0]:best=z
                _,hosts,ds=best
                films.append(dict(film=o.name,faces=[dict(host=h.name,samples=len(y),min_mm=round(min(y),4),max_mm=round(max(y),4),near_005=sum(x<=.05 for x in y)) for h,y in zip(hosts,ds)]))
    assert len(contacts)==4 and all(q in (0,60) and 'pánevní výztuhu' in x and 'stehenní nosník' in y for side,q,x,y in contacts),contacts
    assert len(anchors)==12 and len(key_sections)==10 and len(thread_gaps)==8 and all(not r[-1] for r in tools)
    ctl['Rozpad']=1.;ctl.update_tag();bpy.context.view_layer.update()
    assert all(abs(o.location.x)>.03 for o in objs if o.get('Artikl')=='026')
    assert digest(SRC)==SRC_SHA and digest(MAIN)==MAIN_SHA
    data=dict(positions=104,meshes=len(objs),checks=checks,near=near,contacts=contacts,angles=list(range(0,61,5)),cross_side_min_mm=min(pair_gaps),screw_thread_radial_gaps=thread_gaps,plate_sections=mounts,tools=tools,keys=anchors,soft_roots=key_sections,adhesive=films,old_sha=digest(OLD/'sestava.blend'),new_sha=digest(OUT/'sestava.blend'),main_sha=MAIN_SHA,personal_sha=SRC_SHA)
    dump(HERE/'overeni.json',data)
    print('HITY',contacts,'NEPRISTUPNE',[(r[0],r[-1]) for r in tools if r[-1]],'FILMY',[(g['film'],[f['max_mm'] for f in g['faces']]) for g in films],flush=True)
if __name__=='__main__':test()
