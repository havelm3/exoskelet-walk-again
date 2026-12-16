"""Read back the revision, rotate the complete belt and measure first surface crossings."""
import json
import runpy
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

OUT=Path(__file__).resolve().parent
OLD=OUT.parent/"0.1.0"
legacy=runpy.run_path(str(OLD/"overit.py"))
P,Q,BASE=(legacy[k] for k in ("P","Q","BASE"))
ZERO=(0,0,0)
AXIS=np.array([0.,32.,930.])
STEP=.25
MARGIN=.5


def triangles(obj):
    obj.data.calc_loop_triangles()
    return [t.vertices[:] for t in obj.data.loop_triangles]


def rotate(points,angle):
    v=points-AXIS
    a=np.deg2rad(angle)
    c,s=np.cos(a),np.sin(a)
    return np.column_stack((v[:,0],v[:,1]*c+v[:,2]*s,-v[:,1]*s+v[:,2]*c))+AXIS


def bvh(xyz,faces):
    return BVHTree.FromPolygons(xyz.tolist(),faces,all_triangles=True)


def unhide(meshes):
    for o in meshes:
        if o.get("Varianta kotvy"):
            o.driver_remove("hide_viewport")
            o.hide_viewport=False
            o.hide_set(False)
    bpy.context.view_layer.update()


class Motion:
    """Group identical obstacle transforms across poses; cache triangles only for nearby pairs."""
    def __init__(self, belt, obstacles, poses, ctrl, scene):
        Q["set_pose"](scene,ctrl,[ZERO,ZERO])
        self.belt=[(o.name,legacy["world_vertices"](o),triangles(o)) for o in belt]
        local={o.name:BASE["vertices"](o).astype(float) for o in obstacles}
        corners={n:np.array([[x,y,z] for x in (v[:,0].min(),v[:,0].max())
                for y in (v[:,1].min(),v[:,1].max()) for z in (v[:,2].min(),v[:,2].max())]) for n,v in local.items()}
        indices={}
        self.states=[]
        self.pose_count=len(poses)
        faces={o.name:triangles(o) for o in obstacles}
        for index,angles in enumerate(poses):
            Q["set_pose"](scene,ctrl,angles)
            for o in obstacles:
                m=np.array(o.matrix_world)
                key=(o.name,m.tobytes())
                if key not in indices:
                    coords=1000*(corners[o.name]@m[:3,:3].T+m[:3,3])
                    indices[key]=len(self.states)
                    self.states.append(dict(name=o.name,m=m,local=local[o.name],faces=faces[o.name],tree=None,
                                            low=coords.min(0),high=coords.max(0),poses=[]))
                self.states[indices[key]]["poses"].append(index)
        self.low=np.array([t["low"] for t in self.states])
        self.high=np.array([t["high"] for t in self.states])
        self.cache={}

    def contacts(self,angle):
        key=round(float(angle),9)
        if key in self.cache:
            return self.cache[key]
        hits=[set() for _ in range(self.pose_count)]
        for name,v,f in self.belt:
            position=rotate(v,angle)
            possible=np.flatnonzero(np.all((position.min(0)<=self.high)&(position.max(0)>=self.low),axis=1))
            if not len(possible):
                continue
            tree=bvh(position,f)
            for j in possible:
                obj=self.states[j]
                if obj["tree"] is None:
                    m=obj["m"]
                    xyz=1000*(obj["local"]@m[:3,:3].T+m[:3,3])
                    obj["tree"]=bvh(xyz,obj["faces"])
                if tree.overlap(obj["tree"]):
                    for i in obj["poses"]:
                        hits[i].add((name,obj["name"]))
        self.cache[key]=hits
        return hits


def first_stop(check,direction):
    last=0.
    for step in np.arange(STEP,60.+STEP/2,STEP):
        angle=direction*step
        if not any(check.contacts(angle)):
            last=angle
            continue
        first=angle
        while abs(last-first)>.0001:
            mid=(last+first)/2
            if any(check.contacts(mid)):
                first=mid
            else:
                last=mid
        pairs=check.contacts(first)
        return dict(uhel_bez_pruniku_deg=last, uhel_s_prunikem_deg=first,
                    oblouk_mm=round(abs(np.deg2rad(last)*126),4),
                    dotykove_pary_ve_21_pozach=[sorted(row) for row in pairs])
    raise ValueError(f"Nenalezen doraz do 60 stupňů ve směru {direction}")


def bridge_checks(old, new):
    def samples(vs,tri):
        return np.unique(np.vstack((vs,tri.mean(1),((tri+np.roll(tri,1,axis=1))/2).reshape(-1,3))),axis=0)

    def tri_key(t):
        return tuple(sorted(tuple(v) for v in t.round(9)))

    results=[]
    for source,target in ((old,new),(new,old)):
        vs=legacy["world_vertices"](source)
        tri=vs[np.asarray(triangles(source))]
        # Include every original vertex, centres of all edges and centroids so
        # a change of triangulation on a non-planar face can be detected.
        points=samples(vs,tri)
        vt=legacy["world_vertices"](target)
        tf=triangles(target)
        target_triangles=vt[np.asarray(tf)]
        target_points={tuple(v) for v in samples(vt,target_triangles).round(9)}
        target_keys={tri_key(t) for t in target_triangles}
        tree=bvh(vt,tf)
        angle=np.rad2deg(np.arctan2(points[:,1]-32,points[:,2]-930))
        zones={}
        for label,mask in (("vne_desky_abs_X_minus4_nad248_001",abs(points[:,0]-4)>248.001),
                           ("stredni_sektor_do_7_deg",abs(angle)<=7.)):
            selected=points[mask]
            assert len(selected)
            direct=[tuple(p) in target_points for p in selected.round(9)]
            ds=[0. if same else tree.find_nearest(p)[3] for p,same in zip(selected,direct)]
            i=int(np.argmax(ds))
            triangles_in_zone=((abs(tri[:,:,0]-4)>248.001) if label.startswith("vne") else
                (abs(np.rad2deg(np.arctan2(tri[:,:,1]-32,tri[:,:,2]-930)))<=7.)).all(1)
            local=tri[triangles_in_zone]
            zones[label]=dict(vzorku=len(ds),souhlasne_vzorky_do_1e_9_mm=sum(direct),
                cele_trojuhelniky_v_oblasti=len(local),shodne_trojice_vrcholu=sum(tri_key(t) in target_keys for t in local),
                max_odchylka_mm=round(ds[i],6),kriticky_bod_mm=selected[i].round(5).tolist())
        results.append(dict(z=source.name,na=target.name,oblasti=zones))
    return results


def helper_state(sc):
    return {o.name:(o.type,o.parent.name if o.parent else None,
                    *(np.array(m) for m in (o.matrix_basis,o.matrix_parent_inverse,o.matrix_local,o.matrix_world)))
            for o in sc.objects if o.type!="MESH"}


def service_c(cal,scene,objects,side):
    tag,sign=("X+",1.) if side=="L" else ("X−",-1.)
    axis=np.array([sign,0.,0.])
    screws=[]
    removed=[]
    for y in (25,39):
        for z in (923,933):
            shaft,head=(scene.objects[f"FIT {tag} | M4 {role} {y}-{z}"] for role in ("dřík","hlava"))
            removed.extend((shaft,head))
            remaining=[o for o in objects if o not in (shaft,head)]
            blocks=legacy["slide"](cal,[shaft,head],remaining,axis,24)
            v=legacy["world_vertices"](head)
            cap=v[(v@axis)>(v@axis).max()-.01]
            head_center=(cap.min(0)+cap.max(0))/2
            tools=cal.tool(head_center+.05*axis,axis,40.,remaining)
            screws.append(dict(drik=shaft.name,hlava=head.name,zdvih_ven_mm=24,krok_mm=1,pruniky=blocks,
                               prekazky_nastroje_3x40_mm=tools))
    anchor=scene.objects[f"C | {side} | přímá kotva s vedením"]
    routes=[]
    if not any(r["pruniky"] or r["prekazky_nastroje_3x40_mm"] for r in screws):
        routes=legacy["carriage_service"](cal,scene,objects,side,axis,removed,anchor)
    return dict(M4=screws,rozborka_voziku=routes,uplna_demontaz=any(r["uplna_demontaz"] for r in routes))


def main():
    before=OLD/"studie.blend"
    current=OUT/"studie.blend"
    old_sha=P["digest"](before)
    current_sha=P["digest"](current)
    previous=P["read"](OLD/"kontrola.json")
    assert previous["studie_sha256"]==old_sha
    old_objects=P["open_meshes"](before)
    unhide(old_objects)
    P["profile"](bpy.context.scene)
    expected={o.name:P["signature"](o) for o in old_objects}
    old_helpers=helper_state(bpy.context.scene)
    meshes=P["open_meshes"](current)
    sc=bpy.context.scene
    ctrl=P["profile"](sc)
    groups={v:[o for o in meshes if o.get("Varianta kotvy")==v] for v in "ABC"}
    common=[o for o in meshes if not o.get("Varianta kotvy")]
    retained=[o for o in groups["B"] if o.get("Role kotvy")=="nosič kyčle"]
    active={v:common+groups[v] for v in "AB"}
    active["C"]=common+retained+groups["C"]
    selector=sc.objects["Studie | přímá kotva bederního pásu"]
    visibility={}
    variants=[o for group in groups.values() for o in group]
    for index,name in enumerate("ABC"):
        selector["Varianta"]=index
        selector.update_tag()
        bpy.context.view_layer.update()
        wanted={o.name for o in active[name] if o in variants}
        viewport={o.name for o in variants if not o.hide_viewport and not o.hide_get()}
        render={o.name for o in variants if not o.hide_render}
        assert wanted==viewport==render,(name,wanted^viewport,wanted^render)
        visibility[name]=dict(aktivni_site=len(active[name]),aktivni_variantni=sorted(wanted))
    unhide(meshes)
    Q["set_pose"](sc,ctrl,[ZERO,ZERO])
    helpers=helper_state(sc)
    assert old_helpers.keys()<=helpers.keys()
    for n,old_values in old_helpers.items():
        other=helpers[n]
        assert old_values[:2]==other[:2] and all(np.allclose(a,b,rtol=0,atol=1.e-7)
            for a,b in zip(old_values[2:],other[2:])),n
    new={o.name for o in groups["C"]}
    assert len(new)==2 and len(expected)==566 and set(expected)=={o.name for o in meshes}-new
    for o in meshes:
        if o.name in expected:
            assert P["same_mesh"](expected[o.name],P["signature"](o)),o.name
    assert len(active["C"])==528 and len(retained)==2
    poses=[r["poloha"] for r in previous["varianty"]["B"]["polohy"]]
    cal=BASE["Inspector"](active["C"])
    cal.faces={o.name:triangles(o) for o in active["C"]}
    topology={}
    bridge={}
    seats={}
    cal.reset()
    for o in groups["C"]:
        connectivity=BASE["mesh_check"](o)
        count=BASE["SolidSections"](o).self_intersections(o)
        topology[o.name]=dict(komponenty=connectivity[0],nemanifold_hrany=connectivity[1],samopruniky=count)
        bridge[o.name]=bridge_checks(sc.objects[o.name.replace("C |","B |",1)],o)
        side=o["Strana kotvy"]
        sign=1 if side=="L" else -1
        seats[side]=legacy["seat"](cal,o,sc.objects[legacy["names"](side)[1]],265. if sign==1 else -257.,sign)
    service={side:service_c(cal,sc,active["C"],side) for side in ("L","P")}
    static=[]
    rest=[o for o in active["C"] if o.name not in new]
    for idx,pose in enumerate(poses):
        Q["set_pose"](sc,ctrl,pose)
        cal.reset()
        hits=legacy["joint_pairs"](groups["C"],rest,cal)
        canonical={tuple(sorted(n.replace("C |","B |",1) if n in new else n for n in pair)) for pair in hits}
        old={tuple(p) for p in previous["varianty"]["B"]["polohy"][idx]["pruniky"]
             if any("přímá kotva s vedením" in name for name in p)}
        static.append(dict(index=idx,poloha=pose,pruniky=sorted(hits),navic_proti_B=sorted(canonical-old),
                           chybejici_proti_B=sorted(old-canonical)))
    belt=[o for o in common if o.name.startswith("Bedra |")]
    assert len(belt)==47
    fixed=[o for o in active["C"] if o not in belt]
    motion=Motion(belt,fixed,poses,ctrl,sc)
    assert not any(motion.contacts(0.))
    front=first_stop(motion,-1)
    rear=first_stop(motion,1)
    low=front["uhel_bez_pruniku_deg"]+MARGIN
    high=rear["uhel_bez_pruniku_deg"]-MARGIN
    front_degrees=-front["uhel_bez_pruniku_deg"]
    rear_degrees=rear["uhel_bez_pruniku_deg"]
    samples=sorted(set([low,0.,high,*np.arange(low,high,STEP)]))
    unexpected=[dict(uhel=q,pary_dle_poz=[sorted(r) for r in motion.contacts(q)]) for q in samples if any(motion.contacts(q))]
    result=dict(datum="2026-12-15",zdroj_010_sha256=old_sha,studie_sha256=current_sha,
        pocet_puvodnich_shodnych_siti=len(expected),metoda_shody="SHA lokálních vrcholů, hran, smyček, ploch, materiálových indexů, shoda materiálových slotů, názvu a rodiče. Matice ve stoji s tolerancí 1e-7.",
        shodne_puvodni_pomocne_objekty=sorted(old_helpers),nove_pomocne_objekty=sorted(helpers.keys()-old_helpers.keys()),
        viditelnost=visibility,topologie_C=topology,porovnani_mustku=bridge,dosednuti_C=seats,servis_C=service,staticke_kotvy_C=static,staticke_pary_na_polohu=2*len(rest)+1,
        pohyb=dict(osa_Y_Z_mm=[32,930],polomer_pro_delku_mm=126,smer="-Y dopředu, +Y dozadu",pohyblive_site=sorted(o.name for o in belt),
            pocet_poz_nohou=len(poses),pocet_statickych_protikusu=len(fixed),pary_pas_okoli_na_polohu=len(belt)*len(fixed),
            krok_skenu_deg=STEP,presnost_puleni_deg=.0001,dopredu=front,dozadu=rear,
            rezerva_deg=MARGIN,bezpecnostni_rezerva_mm_po_oblouku=round(np.deg2rad(MARGIN)*126,4),
            zdvih_mezi_dorazy_mm=round(np.deg2rad(front_degrees+rear_degrees)*126,4),
            podil_drahy_dopredu_procent=round(100*front_degrees/(front_degrees+rear_degrees),5),
            interval_s_rezervou_deg=[low,high],zdvih_s_rezervou_mm=round(np.deg2rad(high-low)*126,4),
            dostupne_dopredu_dozadu_s_rezervou_mm=[round(np.deg2rad(abs(q))*126,4) for q in (low,high)],
            pocet_vzorku_s_rezervou=len(samples),vzorky_deg=samples,pruniky_v_intervalu=unexpected),
        omezeni="Průsečíky triangulovaných tuhých povrchů BVH v diskrétních pózách a úhlech. Společný pohyb 47 sítí nemění jejich vzájemné polohy. Úhel není simulace těla ani deformace textilu. Nepokrývá úplné vnoření bez překřížení povrchů.")
    assert old_sha==P["digest"](before) and current_sha==P["digest"](current)
    (OUT/"kontrola.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("Ověřeno",len(meshes),"sítí a",len(samples)*len(poses),"kombinací s rezervou.",flush=True)


if __name__=="__main__":
    main()
