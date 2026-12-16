"""Read back both hip belt configurations and exercise the real P001 joint controls."""
import json
import runpy
from pathlib import Path

import bpy
import numpy as np

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
PRODUCT = ROOT / "product/michal-havelec-0.8.0"
ARCHIVE = PRODUCT / "design/zdroje/pred-prevzetim-bederniho-pasu-c"
P = runpy.run_path(str(PRODUCT/"overit.py"))
Q = P["Q"]
BASE = P["BASE"]
ZERO = Q["ZERO"]
read = P["read"]


def world_vertices(obj):
    m = np.asarray(obj.matrix_world)
    return 1000*(BASE["vertices"](obj).astype(float)@m[:3,:3].T+m[:3,3])


def belt_motion(scene, ctrl, poses):
    belt = [o for o in scene.objects if o.type == "MESH" and o.name.startswith("Bedra |")]
    assert belt
    reference = {}
    change = {o.name:0. for o in belt}
    for angles in poses:
        Q["set_pose"](scene,ctrl,angles)
        graph = bpy.context.evaluated_depsgraph_get()
        for obj in belt:
            xyz = world_vertices(obj.evaluated_get(graph))
            if obj.name not in reference:
                reference[obj.name] = xyz
            assert xyz.shape == reference[obj.name].shape
            change[obj.name] = max(change[obj.name],float(np.linalg.norm(xyz-reference[obj.name],axis=1).max()))
    return dict(pocet_siti=len(belt),pocet_poloh=len(poses),nejvetsi_posun_vrcholu_mm=max(change.values()),
                posuny_mm=change,ovladac=ctrl.name,uzivatelske_vlastnosti=list(ctrl.keys()),
                omezeni="Změna vyhodnocených světových vrcholů pásu ve 21 produktových pózách kyčlí, kolen a kotníků. Nepopisuje poddajnost textilu nebo těla ani ruční přepolohování pásu.")


def joint_pairs(changed, common, cal):
    objects = changed+common
    bounds = [cal.bounds(o,ZERO)[:2] for o in objects]
    low, high = (np.array([v[i] for v in bounds]) for i in (0,1))
    hits = set()
    for i, a in enumerate(changed):
        possible = np.all((low[i]<=high[i+1:]) & (high[i]>=low[i+1:]),axis=1)
        for j in np.flatnonzero(possible):
            b = objects[i+j+1]
            if cal.overlap(a,b):
                hits.add(tuple(sorted((a.name,b.name))))
    return hits


def names(side):
    base = "A | napojení na tuhou pánevní výztuhu"
    return (base if side=="L" else "FIT X− | "+base,
            f"B | {side} | nosič kyčle", f"B | {side} | přímá kotva s vedením")


def clipped_crossing(first, second, tolerance=.00015):
    """Clip the first triangle to the second triangle's thin tolerance prism."""
    normal=np.cross(second[1]-second[0],second[2]-second[0])
    length=np.linalg.norm(normal)
    if length==0:
        return []
    normal/=length
    bounds=[(second[0],normal),(second[0],-normal)]
    for a,b in zip(second,np.roll(second,-1,axis=0)):
        inward=np.cross(normal,b-a)
        bounds.append((a,inward/np.linalg.norm(inward)))
    points=list(first)
    for origin,inward in bounds:
        polygon=[]
        for a,b in zip(points,points[1:]+points[:1]):
            da=(a-origin)@inward+tolerance
            db=(b-origin)@inward+tolerance
            if da>=0:
                polygon.append(a)
            if (da>=0)!=(db>=0):
                polygon.append(a+da/(da-db)*(b-a))
        points=polygon
        if not points:
            break
    return points


def seat(cal, anchor, carrier, x, sign):
    """Conservative interval of X where a crossing can occur at the seat."""
    va, vb = world_vertices(anchor), world_vertices(carrier)
    fa, fb = np.asarray(cal.faces[anchor.name]), np.asarray(cal.faces[carrier.name])
    hit = cal.tree(anchor,ZERO).overlap(cal.tree(carrier,ZERO))
    intervals=[]
    lower=[]
    no_witness=0
    for i,j in hit:
        u, v = va[fa[i]], vb[fb[j]]
        clip=clipped_crossing(u,v)
        if not clip:
            no_witness+=1
            low=np.maximum(u.min(0),v.min(0))
            high=np.minimum(u.max(0),v.max(0))
        else:
            low,high=np.min(clip,axis=0),np.max(clip,axis=0)
        intervals.append((low[0],high[0]))
        if low[2] <= 1044.4:
            lower.append((low[2],min(high[2],1044.4)))
    limit = max((max(abs(a-x),abs(b-x)) for a,b in intervals), default=0.)
    # Verify a real shared seating plane independently of coplanar BVH reporting.
    checks=[]
    for y in (22.,32.,42.):
        for z in (1026.,1034.,1042.):
            anchor_point=cal.tree(anchor,ZERO).ray_cast((x+sign*2,y,z),(-sign,0,0),3.)[0]
            carrier_point=cal.tree(carrier,ZERO).ray_cast((x-sign*2,y,z),(sign,0,0),3.)[0]
            if anchor_point is not None and carrier_point is not None:
                checks.append([y,z,float(sign*(carrier_point.x-anchor_point.x))])
    return dict(rovina_X_mm=x,pary_trojuhelniku=len(hit),pary_zasahujici_pod_Z1044_4=len(lower),
        konzervativni_max_odchylka_pruniku_od_roviny_mm=round(limit,6),
        tolerance_orezani_trojuhelniku_mm=.00015,pary_bez_svedka_na_orezanem_povrchu=no_witness,
        pouze_v_montazni_rovine=bool(limit<.002),mereni_mezery_Y_Z_mm=checks)


def slide(cal, moving, obstacles, axis, distance):
    remaining=[o for o in obstacles if o not in moving]
    blocks={}
    for step in range(1,distance+1):
        delta=tuple(axis*step)
        for part in moving:
            for other in remaining:
                if cal.overlap(part,other,delta):
                    blocks.setdefault(other.name,set()).add(step)
    return {name:sorted(steps) for name,steps in blocks.items()}


def escape_path(cal,obj,remaining,paths):
    obstacles=[o for o in remaining if o!=obj]
    bounds=[cal.bounds(o,ZERO)[:2] for o in obstacles]
    low,high=(np.array([b[i] for b in bounds]) for i in (0,1))
    l,h,_=cal.bounds(obj,ZERO)
    tried=[]
    for path in paths:
        start=np.zeros(3)
        hit=None
        for segment in path:
            length=int(np.ceil(np.linalg.norm(segment)))
            for step in range(1,length+1):
                delta=start+segment*step/length
                mask=np.all((l+delta<=high)&(h+delta>=low),axis=1)
                for j in np.flatnonzero(mask):
                    if cal.overlap(obj,obstacles[j],tuple(delta)):
                        hit=dict(prekazka=obstacles[j].name,poloha_mm=delta.round(4).tolist())
                        break
                if hit:
                    break
            if hit:
                break
            start+=segment
        record=dict(useky_mm=[v.astype(float).tolist() for v in path],prvni_prunik=hit)
        tried.append(record)
        if not hit:
            return dict(objekt=obj.name,volna=True,draha=record,pocet_pokusu=len(tried))
    return dict(objekt=obj.name,volna=False,pokusy=tried)


def carriage_service(cal,scene,objects,side,axis,removed_m4,anchor):
    pins=[scene.objects[f"Bedra | čep kladky {side}"+suffix] for suffix in ("",".001")]
    rollers=[scene.objects[f"Bedra | nosná kladka {side}"+suffix] for suffix in ("",".001")]
    outer=scene.objects[f"Bedra | pohyblivá příložka {side} vnější"]
    routes=[]
    for pin_direction in (1,-1):
        remaining=[o for o in objects if o not in removed_m4]
        steps=[]
        sequence=[(o,pin_direction*axis,16) for o in pins]+[(outer,axis,18)]+[(o,axis,18) for o in rollers]+[(anchor,-axis,24)]
        for obj,direction,distance in sequence:
            # A detached side plate or roller can leave its seat along X and
            # continue vertically. The pelvis limits a purely lateral stroke.
            paths=[[direction*distance]]
            up=np.array([0.,0.,1.])
            front=np.array([0.,1.,0.])
            if obj not in pins:
                bounds=cal.bounds(obj,ZERO)
                for turn in (up,-up,front,-front):
                    span=float(abs(turn)@(bounds[1]-bounds[0]))
                    for shift in ((.05,.15,.3,1.,3.,7.,10.,14.) if obj==anchor else (3.,7.,10.,14.)):
                        paths.append([direction*shift,turn*(np.ceil(span)+3.)])
            result=escape_path(cal,obj,remaining,paths)
            steps.append(result)
            if not result["volna"]:
                break
            remaining.remove(obj)
        routes.append(dict(smer_cepu="ven" if pin_direction==1 else "dovnitr",uplna_demontaz=steps[-1]["volna"],kroky=steps))
    return routes


def mounting(cal,scene,common,group,side):
    old,carrier,anchor=names(side)
    tag,sign=("X+",1) if side=="L" else ("X−",-1)
    x=265. if sign==1 else -257.
    carrier,anchor=(scene.objects[n] for n in (carrier,anchor))
    not_moving=common+group
    axis=np.array([sign,0.,0.])
    bolts=[]
    removed_m4=[]
    for y in (25,39):
        for z in (1029,1039):
            suffix=f"{y}-{z-106}"
            shaft=scene.objects[f"FIT {tag} | M4 dřík {suffix}"]
            head=scene.objects[f"FIT {tag} | M4 hlava {suffix}"]
            removed_m4.extend((shaft,head))
            # Measure both diameters and their centres in the same Y/Z frame.
            ports=[]
            for obj,offset in ((anchor,-1.75),(carrier,2.),(shaft,-1.75)):
                origin=np.array([x+sign*offset,y,z])
                spans=[]
                for d in np.eye(3)[1:]:
                    walls=[cal.tree(obj,ZERO).ray_cast(origin,s*d,10.)[0] for s in (-1,1)]
                    assert all(p is not None for p in walls),(obj.name,origin,walls)
                    spans.append([np.dot(p,d) for p in walls])
                s=np.array(spans)
                ports.append(dict(objekt=obj.name,rez_X_mm=float(origin[0]),prumer_Y_Z_mm=(s[:,1]-s[:,0]).round(5).tolist(),
                                  stred_Y_Z_mm=s.mean(axis=1).round(5).tolist()))
            centers=np.array([r["stred_Y_Z_mm"] for r in ports])
            # The model uses separate shank and head meshes. Move them together.
            sh=world_vertices(shaft)@axis
            hd=world_vertices(head)
            end=(hd[(hd@axis)>(hd@axis).max()-.01].max(0)+hd[(hd@axis)>(hd@axis).max()-.01].min(0))/2
            others=[o for o in not_moving if o not in (shaft,head)]
            blocks=slide(cal,[shaft,head],others,axis,24)
            bolts.append(dict(drik=shaft.name,hlava=head.name,rezy=ports,
                max_odchylka_stredu_mm=round(float(np.linalg.norm(centers-centers[-1],axis=1).max()),5),
                prekryti_driku_v_jmenovitem_pasmu_prilozky_mm=round(float(max(0,min(sh.max(),sign*x)-max(sh.min(),sign*x-3.5))),5),
                servis_posuv_ven_mm=24,krok_mm=1,pruniky_behem_vyjmuti=blocks,
                nastroj_40mm_prumer_3mm=cal.tool(end+.05*axis,axis,40.,others)))
    original=scene.objects[old]
    comparison={}
    for z_limit in (1043.,1044.399):
        bands=[]
        for obj,other in ((original,carrier),(carrier,original)):
            points=world_vertices(obj)
            points=points[points[:,2]<=z_limit+.00002]
            tree=cal.tree(other,ZERO)
            errors=[tree.find_nearest(p)[3] for p in points]
            worst=int(np.argmax(errors))
            bands.append(dict(z=obj.name,na=other.name,pocet_vrcholu=len(points),
                max_odstup_mm=round(errors[worst],6),kriticky_vrchol_mm=points[worst].round(5).tolist()))
        comparison[str(z_limit)]=bands
    traces=[]
    for z in (1042.95,1043.,1043.25,1043.5,1043.75,1044.,1044.2,1044.39):
        a,b=[cal.tree(o,ZERO).ray_cast((x-sign*2,32.,z),axis,4.)[0] for o in (original,carrier)]
        if a is not None and b is not None:
            traces.append(dict(Y_mm=32.,Z_mm=z,zmena_X_mm=round(float(b.x-a.x),6)))
    result=dict(styk=seat(cal,anchor,carrier,x,sign),M4=bolts,
                porovnani_povrchu_nosice_do_Z_mm=comparison,rez_srovnani_horniho_sedadla=traces)
    roller_gaps=[]
    original_guide=scene.objects[f"Bedra | pevná oblouková vodicí deska {side}"]
    for suffix in ("",".001"):
        roller=scene.objects[f"Bedra | nosná kladka {side}"+suffix]
        xyz=world_vertices(roller)
        center=(xyz.min(0)+xyz.max(0))/2
        rays=[]
        for direction in (np.array([0.,0.,1.]),np.array([0.,0.,-1.])):
            # A roller has a central pin bore. Probe its outer wall from outside.
            outer=cal.tree(roller,ZERO).ray_cast(center+direction*8.,-direction,8.)[0]
            assert outer is not None,roller.name
            radius=float((np.array(outer)-center)@direction)
            hits=[cal.tree(o,ZERO).ray_cast(center,direction,10.) for o in (original_guide,anchor)]
            assert all(hit[0] is not None for hit in hits),(roller.name,hits)
            rays.append(dict(smer=direction.tolist(),vnejsi_polomer_kladky_mm=round(radius,5),
                             vule_A_mm=round(hits[0][3]-radius,5),vule_B_mm=round(hits[1][3]-radius,5)))
        roller_gaps.append(dict(kladka=roller.name,stred_mm=center.round(5).tolist(),mereni=rays))
    result["vule_kladek_v_drazce_ve_svislem_rezu"]=roller_gaps
    if not any(b["pruniky_behem_vyjmuti"] or b["nastroj_40mm_prumer_3mm"] for b in bolts):
        result["rozborka_voziku"]=carriage_service(cal,scene,not_moving,side,axis,removed_m4,anchor)
    return result


def main():
    source = ARCHIVE/"sestava.blend"
    study = OUT/"studie.blend"
    sha = P["digest"](source)
    history = read(ARCHIVE/"kontrola.json")
    assert history["sestava_sha256"] == sha
    poses = [p["poloha"] for p in history["polohy"]]
    assert len(poses) == 21
    original = P["open_meshes"](source)
    scene = bpy.context.scene
    ctrl = P["profile"](scene)
    expected = {o.name:P["signature"](o) for o in original}
    preserved_c = {o.name for o in original if o.get("Úchyt C") or o.get("Studie varianta")=="C"}
    assert len(expected)==562 and len(preserved_c)==60
    motion = belt_motion(scene,ctrl,poses)
    meshes = P["open_meshes"](study)
    scene = bpy.context.scene
    ctrl = P["profile"](scene)
    groups = {v:[] for v in ("A","B")}
    common = []
    for obj in meshes:
        variant = obj.get("Varianta kotvy")
        if variant is None:
            common.append(obj)
        else:
            assert variant in groups,(obj.name,variant)
            groups[variant].append(obj)
            obj.driver_remove("hide_viewport")
            obj.hide_viewport=False
            obj.hide_set(False)
    Q["set_pose"](scene,ctrl,[ZERO,ZERO])
    assert groups["A"] and groups["B"]
    assert {o.name for o in common+groups["A"]} == expected.keys()
    assert preserved_c <= {o.name for o in common}
    for obj in common+groups["A"]:
        assert P["same_mesh"](expected[obj.name],P["signature"](obj)),obj.name
    cal = BASE["Inspector"](meshes)
    for obj in meshes:
        obj.data.calc_loop_triangles()
        cal.faces[obj.name]=[t.vertices[:] for t in obj.data.loop_triangles]
    topology = {}
    for obj in groups["B"]:
        islands,bad = BASE["mesh_check"](obj)
        hits = Q["intersection_pairs"](obj, (BASE["vertices"](obj).astype(float)*1000).mean(0))
        topology[obj.name]=dict(komponenty=islands,nemanifold_hrany=bad,samopruniky=len(hits))
    result=dict(datum="2026-12-15",zdroj_produkt_sha256=sha,studie_sha256=P["digest"](study),
                prevzate_site=len(common),prevzate_site_C=sorted(preserved_c),shodne_site_A=562,
                pohyb_bederniho_pasu_produkt=motion,topologie_B=topology,
                metoda="BVH průsečíky skutečných triangulovaných povrchů; všechna tělesa dané varianty včetně vzájemných kontaktů uvnitř kotvy. Úplné vnoření bez průsečíku povrchů a pohyb mezi diskrétními pózami test nepokrývá.",
                varianty={})
    for variant, group in groups.items():
        size = len(group)
        total = len(common)+size
        result["varianty"][variant]=dict(pocet_aktivnich_siti=total,pocet_dilu_kotvy=size,
            pary_na_polohu=size*len(common)+size*(size-1)//2,polohy=[])
    fixed={o.name:np.array(o.matrix_world) for o in groups["B"]}
    rigid_delta={n:0. for n in fixed}
    for index,angles in enumerate(poses):
        Q["set_pose"](scene,ctrl,angles)
        cal.reset()
        for n,matrix in fixed.items():
            rigid_delta[n]=max(rigid_delta[n],float(abs(np.array(scene.objects[n].matrix_world)-matrix).max()))
        for variant,group in groups.items():
            hits=joint_pairs(group,common,cal)
            result["varianty"][variant]["polohy"].append(dict(index=index,poloha=angles,pruniky=sorted(hits)))
    for row in result["varianty"].values():
        row["unikatni_pruniky"]=sorted({p for pose in row["polohy"] for p in pose["pruniky"]})
    Q["set_pose"](scene,ctrl,[ZERO,ZERO])
    cal.reset()
    result["montaz_B"]={side:mounting(cal,scene,common,groups["B"],side) for side in ("L","P")}
    assert max(rigid_delta.values())<1.e-7,rigid_delta
    result["max_zmena_matic_kotev_B_ve_21_pozach"]=rigid_delta
    expected_names={names(s)[i] for s in ("L","P") for i in (1,2)}
    assert {o.name for o in groups["B"]} == expected_names
    for row_a,row_b in zip(result["varianty"]["A"]["polohy"],result["varianty"]["B"]["polohy"],strict=True):
        baseline=set(row_a["pruniky"])
        inherited=[]
        seats=[]
        unexpected=[]
        for pair in row_b["pruniky"]:
            replacements={names(s)[1]:names(s)[0] for s in ("L","P")}
            if tuple(sorted(replacements.get(n,n) for n in pair)) in baseline:
                inherited.append(pair)
                continue
            side=next((s for s in ("L","P") if set(pair)==set(names(s)[1:])),None)
            if side and result["montaz_B"][side]["styk"]["pouze_v_montazni_rovine"]:
                seats.append(pair)
            else:
                unexpected.append(pair)
        row_b.update(pruniky_nosice_stejne_pary_jako_A=inherited,kontakty_montazni_roviny=seats,nepovolene_pruniky=unexpected)
    result["nepovolene_pruniky_B_unikatni"]=sorted({p for r in result["varianty"]["B"]["polohy"] for p in r["nepovolene_pruniky"]})
    result["kontrola_B"]=dict(
        site_bez_chyb=all((x["komponenty"],x["nemanifold_hrany"],x["samopruniky"])==(1,0,0) for x in topology.values()),
        bez_nepovolenych_pruniku=not result["nepovolene_pruniky_B_unikatni"],
        vsechny_M4_volne=all(not b["pruniky_behem_vyjmuti"] and not b["nastroj_40mm_prumer_3mm"]
            for m in result["montaz_B"].values() for b in m["M4"]),
        uplna_demontaz_na_obou_stranach=all(any(r["uplna_demontaz"] for r in m.get("rozborka_voziku",[]))
            for m in result["montaz_B"].values()),
        omezeni_servisu="Posuv celých tuhých dílů v neutrálu s krokem nejvýše 1 mm. Po úspěšném zdvihu se díl vyjme z dalších kroků. Pás a vnitřní příložka jsou po celou dobu ve výchozí pozici. Bez rukou, přístupu uživatele a simulace deformací.")
    assert P["digest"](source)==sha and P["digest"](study)==result["studie_sha256"]
    (OUT/"kontrola.json").write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print("Ověřeno",len(meshes),"sítí,",len(poses),"póz.",flush=True)


if __name__=="__main__":
    main()
