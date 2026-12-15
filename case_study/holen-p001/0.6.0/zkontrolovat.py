"""Measure thread clearances, blocking without rotation, service access and relative motion in the saved release."""
from pathlib import Path
import math,sys,itertools
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
import runpy
globals().update({k:v for k,v in runpy.run_path(str(D/'podklad-kolene.py')).items() if not k.startswith('__')})
OUT,OLD,PRE=TARGET,BASE,D.parent/'0.5.0'
members=on_side
def verify():
    hashes={'new_sha':read(PRE/'overeni.json')['002']['sha256']}
    assert digest(OLD/'sestava.blend')==hashes['new_sha'] and digest(MAIN)==MAIN_SHA and digest(SRC)==SRC_SHA
    for part in read(D/'rozhrani.json'):
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/part['file']));ob,=bpy.context.scene.objects
        assert closed(ob)==(0,1) and np.allclose(np.ptp(geom(ob)[0],axis=0),part['size'],atol=.0002)
    bpy.ops.wm.open_mainfile(filepath=str(OUT/'sestava.blend'));sc=bpy.context.scene
    control=next(o for o in sc.objects if 'Rozpad' in o);assert control['Rozpad']==control['Koleno °']==0
    contacts=[];count=0;rows=[];section={};check_sections=[];tools_list=[]
    for sg,side in [(1,'X+'),(-1,'X−')]:
        group=[o for o in sc.objects if o.type=='MESH' and o['Strana']==side and 'váleček' not in o.name]
        assert not members(sc,'029',side)
        geomap={o.name:geom(o) for o in group}
        bv={o.name:tree(*geomap[o.name]) for o in group}
        bounds={name:[v.min(0),v.max(0)] for name,(v,f) in geomap.items()}
        host=members(sc,'REF',side)[0];clona=members(sc,'027',side)[0]
        for bolt in members(sc,'030',side):
            seat,R=seat_for(bolt,sg);ax=R[:,0]
            pad=min(members(sc,'028',side),key=lambda ob:np.linalg.norm(center(geomap[ob.name][0])-seat))
            def radius(o,x,t):
                d=R@np.array([0,math.cos(t),math.sin(t)])
                hits=intersections(bv[o.name],seat+x*ax,d,8.)
                assert hits,(o.name,x,t)
                return hits[0]
            def slices(o,dy,dz):
                return np.array(intersections(bv[o.name],seat-1.5*ax+R@np.array([0,dy,dz]),ax,46.))-1.5
            c=slices(clona,1.67,.02);b=slices(bolt,1.67,.02);h=slices(host,2.7,.02);p=slices(pad,2.7,.02)
            c2=slices(clona,2.7,.02);ap=slices(pad,.01,.01);ah=slices(host,.01,.01);ab=slices(bolt,.01,.01)
            assert np.allclose([c[0]-b[-1],p[0]-c2[-1],h[0]-p[-1]],[0,0,0],atol=.001),(c,b,p,h,c2)
            assert np.allclose([ab[-1],ap[0],ap[-1],ah[0]],[3.20,4.,9.5,11.0],atol=.003),(ab,ap,ah)
            pairs=[]
            for male,female,pitch,low,high,start,tip,complete in [(bolt,pad,.45,1.39,2.92,1.11,3.2,(1.45,2.92)),(pad,host,.7,5.08,8.94,4.50,9.5,(5.02,9.04))]:
                gaps=[];locked=[];unscrew=[]
                for x in np.linspace(low,high,29):
                    for t in .041+np.arange(19)*math.tau/19:
                        r=radius(female,x,t);gaps.append(r-radius(male,x,t))
                        if x+pitch/2<high:locked.append(r-radius(male,x+pitch/2,t))
                for pull in np.r_[pitch/8,pitch/4,pitch/2,pitch, np.linspace(pitch+.13,tip-start-.10,12)]:
                    gg=[]
                    for x in start+(tip-start-pull)*np.array([.22,.55,.81]):
                        for t in .03+np.arange(9)*math.tau/9:
                            gg.append(radius(female,x,t)-radius(male,x+pull,t+pull/pitch*math.tau))
                    unscrew.append([round(pull,5),round(min(gg),5)])
                min_depth=.25 if pitch==.45 else .40
                for x in np.linspace(*complete,11):
                    for ob in (male,female):
                        sweep=[radius(ob,x,t) for t in np.arange(60)*math.tau/60+.019]
                        assert np.ptp(sweep)>min_depth,(ob.name,x,np.ptp(sweep))
                assert min(gaps)>.012 and min(locked)<-.14 and all(g>.008 for u,g in unscrew),(male.name,min(gaps),min(locked),unscrew)
                pairs.append(dict(male=male.name,female=female.name,pitch_mm=pitch,radial_gap_min_mm=round(min(gaps),4),radial_gap_max_mm=round(max(gaps),4),blocked_axial_half_pitch_mm=round(min(locked),4),unscrew=unscrew,complete_common_profile_mm=round(complete[1]-complete[0],4),nominal_turns_of_complete_profile=round((complete[1]-complete[0])/pitch,3)))
            # The carrier must have material around the full threaded socket and a closed floor.
            wall=[]
            for x in [4.8,6.,8.5,10.8]:
                for t in np.arange(60)*math.tau/60+.019:
                    direct=R@np.array([0,math.cos(t),math.sin(t)])
                    v=intersections(bv[host.name],seat+x*ax,direct,170.)
                    assert len(v)>=2,(side,pad.name,x,t,v)
                    wall.append(v[1]-v[0])
            assert min(wall)>.5
            # Verify access after removing the front plate and bolt; a cylinder also bounds the turning hex.
            sh,tool=cyl(seat+4.47*ax,-ax,4.20,27.)
            blocked=[]
            for o in group:
                if o in (bolt,pad,clona) or o['Artikl'] in ('031','030'):continue
                l,h1=bounds[o.name]
                if np.any(sh.max(0)<l) or np.any(h1<sh.min(0)):continue
                if tool.overlap(bv[o.name]) or inside(bv[o.name],seat+1.*ax):blocked.append(o.name)
            tools_list.append(dict(pad=pad.name,tool_outer_diameter_mm=8.40,length_mm=27,prunik=blocked))
            assert not blocked,(side,pad.name,blocked)
            rows.append(dict(side=side,bolt=bolt.name,standoff=pad.name,head_seat_mm=round(c[0]-b[-1],4),face_seat_mm=round(p[0]-c2[-1],4),shoulder_seat_mm=round(h[0]-p[-1],4),inner_engagement_mm=round(ab[-1]-p[0],4),inner_floor_margin_mm=round(ap[0]-ab[-1],4),outer_engagement_mm=round(ap[-1]-h[0],4),outer_floor_margin_mm=round(ah[0]-ap[-1],4),carrier_floor_remaining_mm=round(ah[-1]-ah[0],4),min_radial_wall_sample_mm=round(min(wall),4),threads=pairs))
            if sg==1 and '.001' in bolt.name:
                for o in (bolt,pad,host,clona):
                    scan=[]
                    for y in np.linspace(-4.3,4.3,431):
                        cuts=slices(o,y,.003).tolist()
                        if len(cuts)%2:cuts.append(45.)
                        scan.append([round(y,4),[[round(a,4),round(v,4)] for a,v in zip(cuts[::2],cuts[1::2])]])
                    section[o['Artikl']]=scan
    # Compare every fixed/moving hip pair for each sample; exclude internal rolling contact in the purchased bearing.
    for q in range(0,91,5):
        control['Koleno °']=float(q);control.update_tag();bpy.context.view_layer.update()
        for side in ('X+','X−'):
            grp=[o for o in sc.objects if o.type=='MESH' and o['Strana']==side and 'váleček' not in o.name]
            geometry={o.name:geom(o) for o in grp};bounds={k:(p.min(0),p.max(0)) for k,(p,f) in geometry.items()};bvs={}
            def tr(o):
                if o.name not in bvs:bvs[o.name]=tree(*geometry[o.name])
                return bvs[o.name]
            for a,b in itertools.combinations(grp,2):
                if a['Pohyblivý']==b['Pohyblivý'] or a['Artikl']==b['Artikl']=='023':continue
                count+=1;l,h=bounds[a.name];l2,h2=bounds[b.name]
                if np.any(h<l2-.0001) or np.any(h2<l-.0001):continue
                if tr(a).overlap(tr(b)) or inside(tr(a),geometry[b.name][0][0]) or inside(tr(b),geometry[a.name][0][0]):contacts.append([q,side,a.name,b.name])
    # Existing genuine contact can include a coplanar protective skirt; compare identified local cases
    # to the matching old pose, and report them individually instead of silently excluding them.
    if any('ART028' in x or 'ART028' in y for q,s,x,y in contacts):
        raise ValueError(('Nový kontakt patky',contacts))
    bpy.ops.wm.open_mainfile(filepath=str(BASE/'sestava.blend'));base=bpy.context.scene
    origcontrol=next(o for o in base.objects if 'Rozpad' in o)
    for q in set(c[0] for c in contacts):
        origcontrol['Koleno °']=float(q);origcontrol.update_tag();bpy.context.view_layer.update()
        for phase,side,a,b in contacts:
            if phase!=q:continue
            av,af=geom(base.objects[a]);bv,bf=geom(base.objects[b]);ta,tb=tree(av,af),tree(bv,bf)
            assert ta.overlap(tb) or inside(ta,bv[0]) or inside(tb,av[0]),(phase,side,a,b)
    bpy.ops.wm.open_mainfile(filepath=str(OUT/'sestava.blend'));sc=bpy.context.scene
    control=next(o for o in sc.objects if 'Rozpad' in o)
    control['Koleno °']=0.;control['Rozpad']=1.;control.update_tag();bpy.context.view_layer.update()
    assert all(abs(o.location.x)>.01 for side in ('X+','X−') for o in members(sc,'028',side))
    data=dict(cases=rows,wrench=tools_list,angles=list(range(0,91,5)),pairs_tested=count,contacts=contacts,old_sha=hashes['new_sha'],new_sha=digest(OUT/'sestava.blend'),main_sha=MAIN_SHA,personal_sha=SRC_SHA)
    dump(D/'overeni.json',data);dump(D/'.pracovni/rez.json',section)
    print('OVERENO',count,contacts,[r['min_radial_wall_sample_mm'] for r in rows],flush=True)
if __name__=='__main__':verify()


