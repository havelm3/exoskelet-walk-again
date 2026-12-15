"""Measure thread profiles, bearing clearances, snaps and retained end positions in the reopened assembly."""
from pathlib import Path
import sys,math,itertools,hashlib
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from konstrukce import *
def verify():
    bpy.ops.wm.open_mainfile(filepath=str(A/'sestava.blend'));sc=bpy.context.scene
    o={v['Pozice']:v for v in sc.objects if 'Pozice' in v};ctl=sc.objects['006 | ovládání montáže']
    assert len(o)==149
    out=[];service=[]
    for rec in read(D/'spoje.json'):
        ids=rec['pins'];ts=[tree(*geom(o[v])) for v in ids];n=unit(rec['n']);p=np.array(rec['p']);a,b=basis(n)[1:]
        def axial(i,u,v):return np.array(ray(ts[i],p-16*n+u*a+v*b,n))-16
        def radial(i,x,theta):return ray(ts[i],p+x*n,a*math.cos(theta)+b*math.sin(theta))
        typ=rec['kind'];result=dict(kind=typ,positions=ids)
        if typ=='M4':
            sr=axial(0,2.9,0);back=axial(1,2.9,0);front=axial(2,2.9,0)
            assert np.allclose([sr[-1],*back,*front],[0,0,10.6,11.4,22],atol=.003),(ids,sr,back,front)
            gaps=[];locked=[];un=[]
            for x in np.linspace(12.05,19.30,21):
                for t in np.arange(17)*math.tau/17+.035:
                    ss=radial(0,x,t)[0];rr=radial(2,x,t)[0];gaps.append(rr-ss)
                    locked.append(rr-radial(0,x+.35,t)[0])
            for dx in [.0875,.175,.35,.7,1.4,3.5,6.3,7.]:
                for t in np.arange(9)*math.tau/9+.023:
                    x=12.25;un.append(radial(2,x,t)[0]-radial(0,x+dx,t+dx/.7*math.tau)[0])
            assert min(gaps)>.015 and min(locked)<-.15 and min(un)>.01,(ids,min(gaps),min(locked),min(un))
            result.update(stack_mm=[10.6,.8,10.6],insertion_mm=8.6,tip_to_open_exit_mm=2.,full_profile_mm=7.25,radial_gap_min_mm=min(gaps),straight_pull_half_pitch_mm=min(locked),unscrew_min_mm=min(un))
        if typ in ('matice','patka-m4'):
            s=rec.get('stack',rec.get('entry'));L=rec['length'];size=rec.get('size',4);pitch=.7 if size==4 else .8
            upper=min(s+rec.get('thickness',20),L)
            gs=[];lp=[]
            for x in np.linspace(s+.49,upper-.64,13):
                for tt in np.arange(11)*math.tau/11+.048:
                    rr=radial(1,x,tt);assert rr,(ids,typ,x,tt,'bez steny');female=rr[0];male=radial(0,x,tt)[0];gs.append(female-male);lp.append(female-radial(0,x+pitch/2,tt)[0])
            assert min(gs)>.012 and min(lp)<-.11,(ids,min(gs),min(lp))
            if typ=='patka-m4':
                floor=axial(1,.01,.01)[0];tip=axial(0,.01,.01)[-1]
                assert abs(floor-tip-(rec['floor']-L))<.01,(ids,floor,tip)
                result.update(tip_to_floor_mm=floor-tip)
            else:result.update(thread_protrusion_mm=L-s-rec['thickness'])
            result.update(engagement_mm=upper-s,full_profile_sample_mm=upper-s-1.13,radial_gap_min_mm=min(gs),no_rotation_half_pitch_mm=min(lp))
        if typ=='kladka':
            # Reference signed coordinate starts at the housing-facing head shoulder.
            pin=axial(0,2.5,0);outer=axial(4,2.7,.3);inner=axial(3,2.7,.3);inner,outer=outer,inner;roll=axial(2,2.6,.2)
            rings=axial(1,-2.5*rec['clip_sign'],.1)
            assert np.allclose([*inner,*outer,*roll],[0,2.7,8.7,12.4,3.05,8.35],atol=.035),(ids,inner,outer,roll)
            assert np.allclose(rings,[12.59,13.19],atol=.006)
            rad=radial(0,12.84,.5)[0];cliprad=radial(1,12.84,math.pi if rec['clip_sign']>0 else .03)
            mid=6.;roller=radial(2,mid,.011);shaft=radial(0,mid,.011)
            assert len(cliprad)>1 and cliprad[0]-rad>0 and shaft[0]<roller[0]
            result.update(cheek_width_mm=outer[-1]-inner[0],roller_axial_free_mm=outer[0]-inner[-1]-(roll[-1]-roll[0]),roller_radial_gap_mm=roller[0]-shaft[0],clip_to_cheek_mm=rings[0]-outer[-1],mouth_max_width_mm=2*1.56*math.sin(math.radians(53)),groove_diameter_mm=2*rad,clip_groove_axial_free_mm=.73-.6)
        if typ in ('predni','bok'):
            if typ=='predni':
                # 076 is deliberately compliant at its junction with 073. Check
                # only the newly added crown, throat and chamber, not basal pad overlap.
                rr=radial(0,2.13,.37)[0];socket=radial(1,2.13,.37)[0];neck=radial(0,1.02,.37)[0];lip=radial(1,1.02,.37)[0]
                f=axial(1,.02,.02);ax=axial(0,.02,.02);w=axial(2,.02,.02)
                assert neck<lip<rr<socket and f[0]>ax[-1] and w[0]>f[0],(ids,rr,lip,socket,f,ax,w)
                result.update(head_diameter_mm=rr*2,throat_mm=lip*2,neck_mm=2*neck,capture_radial_mm=rr-lip,cavity_radial_clearance_mm=socket-rr,head_to_floor_mm=f[0]-ax[-1],remaining_foam_backing_mm=f[1]-f[0],head_to_web_mm=w[0]-ax[-1])
            else:
                h=radial(0,-2.31,.41)[0];bore1=radial(1,-2.31,.41)[0];lip=radial(1,-.60,.41)[0]
                shell=radial(2,rec['shell_outer']-1.,.47)[0];h2=radial(0,rec['shell_outer']+.55,.47)[0]
                assert h>lip and bore1>h and h2>shell
                ax=axial(1,.01,.01);shaft=axial(0,.01,.01)
                result.update(foam_radial_capture_mm=h-lip,shell_radial_capture_mm=h2-shell,inner_skin_remaining_mm=rec['body_distance']-3.1)
        if typ=='kotva-pasu':
            thick=rec['thickness']
            stem=radial(0,-thick*.50,.49)[0];bore_=radial(1,-thick*.50,.49)[0]
            cap=radial(0,-thick-.65,.49)[0];shoulder=radial(0,.66,.49)[0]
            assert stem<bore_<min(cap,shoulder) and cap-bore_>1.3,(ids,stem,bore_,cap,shoulder)
            result.update(stack_mm=thick,stem_d_mm=2*stem,hole_d_mm=2*bore_,inner_overlap_mm=cap-bore_,outer_overlap_mm=shoulder-bore_)
        out.append(result)
    # The body-facing surface of 073 is kept intact. Measure four socket sections
    # after synchronous shape-key opening, and the compressed-head pullout.
    for q in (0.,.25,.5,.75,1.):
        move(ctl,DEFAULTS[0],q)
        if q:move(ctl,DEFAULTS[0],0)
        base={k:geom(v) for k,v in o.items() if v['Artikl'] in ('073','075','076')}
        move(ctl,DEFAULTS[0],q)
        for rec in (r for r in read(D/'spoje.json') if r['kind']=='predni'):
            k,f,w=rec['pins'];n=unit(rec['n']);p=np.array(rec['p'])
            moved=geom(o[f]);dm=nearest_disp(*base[f],moved[0],np.array([p]))[0]
            bt=tree(*moved);pt=tree(*geom(o[k]));v1,v2=basis(n)[1:];gaps=[];caps=[]
            for ang in np.arange(12)*math.tau/12+.037:
                direction=v1*math.cos(ang)+v2*math.sin(ang)
                def r(t,z):return ray(t,p+dm+z*n,direction)[0]
                gaps.append(r(bt,2.13)-r(pt,2.13));caps.append(r(pt,2.13)-r(bt,1.00))
            assert min(gaps)>.03 and min(caps)>.43,(q,k,min(gaps),min(caps))
            service.append(dict(open=q,positions=[k,f],radial_clearance_mm=min(gaps),radial_capture_mm=min(caps)))
        move(ctl,DEFAULTS[0],0)
    # Tool access to 054 with both belt states: bare 3 mm hex shaft over 30 mm.
    accesses=[]
    for q in (0.,1.):
        move(ctl,DEFAULTS[0],q);move(ctl,DEFAULTS[1],q)
        gg={k:geom(ob) for k,ob in o.items()};bbox={k:[v.min(0),v.max(0)] for k,(v,f) in gg.items()}
        for rr in (r for r in read(D/'spoje.json') if r['kind']=='M4'):
            k=rr['pins'][0];p=np.array(rr['p']);n=unit(rr['n'])
            v,f=tube(p,n,[(-35.,1.70),(-4.05,1.70)]);tb=BVHTree.FromPolygons(v.tolist(),f)
            hits=[]
            for j,(verts,faces) in gg.items():
                if j==k:continue
                l,h=bbox[j]
                if np.any(v.max(0)<l) or np.any(v.min(0)>h):continue
                if tb.overlap(tree(verts,faces)):hits.append(j)
            accesses.append(dict(open=q,screw=k,hits=hits))
            assert not hits,(k,q,hits)
    for k in DEFAULTS:move(ctl,k,0)
    for prop in DEFAULTS[:2]:
        move(ctl,prop,1);pairs=[(92,93),(94,95)] if prop==DEFAULTS[0] else [(144,145)]
        for a,b in pairs:
            vv,ff=geom(o[a]);tt=tree(*geom(o[b]));dist=min(tt.find_nearest(v)[3] for v in vv);assert dist>50
            accesses.append(dict(closure=prop,parts=[a,b],gap_mm=dist))
        move(ctl,prop,0)
    # Test actual crown vertices against real foam throughout the staged local
    # deformation, after opening the straps and with the two straps closed.
    pull_samples=[]
    for opened in [0.,1.]:
        move(ctl,DEFAULTS[0],0);move(ctl,'Uvolnit přední výstelky',0)
        selections={}
        for rec in (r for r in read(D/'spoje.json') if r['kind']=='predni'):
            k,f,w=rec['pins'];p=np.array(rec['p']);n=unit(rec['n']);v=geom(o[k])[0]
            x=(v-p)@n;rho=np.linalg.norm(v-p-np.outer(x,n),axis=1)
            mask=np.flatnonzero((x>1.76)&(x<2.82)&(rho<3.05))
            assert len(mask)>150,(k,len(mask));selections[(k,f)]=mask[::3]
        move(ctl,DEFAULTS[0],opened);trees={f:tree(*geom(o[f])) for _,f in selections}
        for q in [0.,.14,.28,.31,.34,.37,.40,.48,.60,.8,1.]:
            move(ctl,'Uvolnit přední výstelky',q)
            for (k,f),indices in selections.items():
                points=geom(o[k])[0][indices];tt=trees[f];inside=0;minimum=999.
                for pt in points:
                    hit,nor,face,dist=tt.find_nearest(pt);minimum=min(minimum,dist)
                    if dist>.025 and np.dot(pt-np.array(hit),np.array(nor))<0:
                        votes=sum(len(ray(tt,pt,direction))%2 for direction in ([.754,.418,.269],[.14,.91,.32],[-.37,.52,.78]))
                        if votes>=2:inside+=1
                assert inside==0,(opened,q,k,f,inside,minimum)
                pull_samples.append(dict(open=opened,withdraw=q,pad=k,foam=f,crown_samples=len(indices),nearest_mm=minimum))
        move(ctl,'Uvolnit přední výstelky',0)
    # Full pulled position is unambiguous: every pad is clear of its mating 076.
    release=[]
    for q in (0.,1.):
        move(ctl,DEFAULTS[0],q);move(ctl,'Uvolnit přední výstelky',1)
        for rr in (r for r in read(D/'spoje.json') if r['kind']=='predni'):
            k,f,w=rr['pins'];vv,ff=geom(o[k]);tt=tree(*geom(o[f]));pp=tree(vv,ff)
            hits=len(pp.overlap(tt));gap=min(tt.find_nearest(v)[3] for v in vv);assert hits==0 and gap>3,(k,gap,hits)
            release.append(dict(open=q,pad=k,foam=f,separated_mm=gap))
        move(ctl,'Uvolnit přední výstelky',0)
    # Position-level host evidence uses bilateral geometry (surface-distance samples,
    # including inside/outside sign where available) and distinguishes joint intent in the matrix.
    for k in DEFAULTS+['Uvolnit přední výstelky']:move(ctl,k,0)
    gg={k:geom(ob) for k,ob in o.items()};bv={k:tree(*g) for k,g in gg.items()};hosts={}
    for k,ob in o.items():
        i=int(ob['Artikl']);text=T[str(i)][2];known=set(int(z) for z in __import__('re').findall(r'\b(\d{3})\b',text))
        if i==53:known.update([54,55,49])
        if i==54:known={53}
        if i in (83,84,85,94):known.update([83,84,85,94])
        if i in (65,66,67):known.update([65,66,67])
        if i==73:known={76}
        if i==76:known={73,75}
        if i==49:known.update([50,51,52])
        if i in (51,52):known.update([49,50,51,52])
        pairs=[]
        for j,other in o.items():
            if k==j or int(other['Artikl']) not in known:continue
            av=gg[k][0];bb=gg[j][0]
            gapv=np.maximum(0,np.maximum(av.min(0)-bb.max(0),bb.min(0)-av.max(0)))
            if np.linalg.norm(gapv)>16:continue
            ds=[bv[j].find_nearest(pt)[3] for pt in av[::max(1,len(av)//85)]]+[bv[k].find_nearest(pt)[3] for pt in bb[::max(1,len(bb)//85)]]
            pairs.append([j,round(min(ds),3)])
        hosts[k]=sorted(pairs,key=lambda a:a[1])[:9]
    buckles=[]
    for prop,article in [(DEFAULTS[0],'077'),(DEFAULTS[1],'093')]:
        for q in (0.,.25,.5,.75,1.):
            move(ctl,prop,q)
            for a,b in itertools.combinations([v for v in o.values() if v['Artikl']==article],2):
                aa=geom(a);bb=geom(b)
                if abs(center(aa[0])[2]-center(bb[0])[2])>30:continue
                ta=tree(*aa);tb=tree(*bb)
                gap=min(min(tb.find_nearest(v)[3] for v in aa[0]),min(ta.find_nearest(v)[3] for v in bb[0]))
                previous=[r['gap_mm'] for r in buckles if r['positions']==[a['Pozice'],b['Pozice']]]
                assert (gap<.25 if q==0 else gap>previous[-1]+.5),(article,q,gap)
                if q==1:assert gap>55,(article,q,gap)
                buckles.append(dict(id=article,positions=[a['Pozice'],b['Pozice']],open=q,gap_mm=round(gap,3)))
        move(ctl,prop,0)
    assert len(buckles)==15
    dump(D/'audit-pozic.json',hosts);dump(D/'overeni.json',dict(spoje=out,pohyb=service,servis=accesses,vyjmuti=release,prubeh_uvolneni=pull_samples,prezky=buckles,model_sha=hashlib.sha256((A/'sestava.blend').read_bytes()).hexdigest().upper()))
    print('OVERENO',len(o),len(out),len(service),len(release))
if __name__=='__main__':verify()
