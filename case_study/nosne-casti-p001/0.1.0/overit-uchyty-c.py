"""Measure the actual C geometry after reopening the study. Distances are mm."""
import hashlib
import json
import runpy
from pathlib import Path
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

OUT=Path(__file__).resolve().parent
S=runpy.run_path(str(OUT/"sestavit.py"))
Q=runpy.run_path(str(S["PRODUCT"].parent/"michal-havelec-0.7.0"/"overit.py"))


def exact_tree(obj,center,sign):
    v,f=S["geometry"](obj)
    v=(v.astype(float)-center)*[sign,1,1]
    return v,BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)


def endpoints(tree,p,axis,length):
    p=np.asarray(p,dtype=float)
    a=np.eye(3)[axis]
    pts=[tree.ray_cast(p,d*a,length)[0] for d in (-1,1)]
    assert all(pt is not None for pt in pts),(p,axis,length,pts)
    return np.array([pt[axis] for pt in pts])


def main():
    bpy.ops.wm.open_mainfile(filepath=str(OUT/"studie.blend"))
    sc=bpy.context.scene
    control=sc.objects["Studie | výběr nosníku A až D"]
    control["Varianta"]=2
    control.update_tag()
    bpy.context.view_layer.update()
    spec=json.loads((OUT/"geometrie.json").read_text(encoding="utf-8-sig"))
    old={o["Původní protikus"] for o in sc.objects if o.get("Úchyt C")}
    objects=[o for o in sc.objects if o.type=="MESH" and o.name not in old and o.get("Studie varianta") in (None,"C")]
    assert len(objects)==562 and len(old)==56
    cal=Q["Inspector"](objects)
    for o in objects:
        o.data.calc_loop_triangles()
        cal.faces[o.name]=[t.vertices[:] for t in o.data.loop_triangles]
    cal.reset()
    measurements=[]
    services=[]
    tools=[]
    for r in spec["uchyty_C"]:
        sign=-1 if r["strana"]=="X+" else 1
        z=r["stred_objimky_mm"][2]
        beam=next(o for o in objects if o.get("Studie segment")==r["segment"] and o.get("Studie strana")==r["strana"])
        bv,bf=S["geometry"](beam)
        center=S["section"](bv[bf],z).mean(0).astype(float)
        _,bt=exact_tree(beam,center,sign)
        parts={key:sc.objects[name] for key,name in r["role"].items()}
        data={role:exact_tree(o,center,sign) for role,o in parts.items()}
        body_pts,body=data["kazeta"]
        _,fork=data["vidlice"]
        _,jaw=data["celist"]
        d=r["nominalni_vylozeni_os_mm"]
        h=r["roztec_ok_mm"]/2
        symmetric=max(body.find_nearest([u,-v,w])[3] for u,v,w in body_pts)
        assert symmetric<.003,(parts["kazeta"].name,symmetric)
        ports=[]
        for v in (-h,h):
            bores=[]
            for solid,w,diam in ((body,0,4.4),(fork,6,4.4),(fork,-6,3.3)):
                x=endpoints(solid,(d,v,w),0,4)
                y=endpoints(solid,(d,v,w),1,4)
                assert max(abs((x[1]-x[0])-diam),abs((y[1]-y[0])-diam))<.015,(x,y,diam)
                bores.append([float(x.mean()),float(y.mean())])
            assert max(np.linalg.norm(np.asarray(bores)-bores[0],axis=1))<.01
            # At the eye-to-arch tongue root, measure continuous material; at the slot,
            # probe from within its free rectangle to the rounded ends and side walls.
            x=d+7.7
            width=np.diff(endpoints(body,(x,v,0),1,14))[0]
            thick=np.diff(endpoints(body,(x,v,0),2,8))[0]
            slot_v=v+np.sign(v)*10.5
            slot_c=(d+14.7+3.7*(slot_v/h)**2,slot_v,0)
            aperture_width=np.diff(endpoints(body,slot_c,1,5))[0]
            aperture_height=np.diff(endpoints(body,slot_c,2,14))[0]
            assert abs(width-14)<.015 and abs(thick-7.9)<.015
            assert abs(aperture_width-4)<.015 and abs(aperture_height-20)<.015
            # A fully open radial passage exactly at the middle of the slot.
            assert body.ray_cast([d+8.8,slot_v,0],[1,0,0],24.)[0] is None
            ports.append(dict(osa_mistni_mm=bores[0],pruvlak_sirka_vyska_mm=[round(float(aperture_width),4),round(float(aperture_height),4)],
                jazyk_sirka_vyska_mm=[round(float(width),4),round(float(thick),4)],plocha_jazyka_mm2=round(float(width*thick),3)))
        eyes=np.array([p["osa_mistni_mm"] for p in ports])
        span=np.linalg.norm(eyes.mean(0))
        assert abs(span-d)<.005
        # The two faces of the cassette tongue and the clevis slot share the same midplane.
        w_tip=endpoints(body,(d+4.8,h,0),2,7)
        w_clef=endpoints(fork,(d+4.8,h,0),2,7)
        rail=endpoints(bt,(0,0,0),0,10)
        outer=jaw.ray_cast([0,0,0],[-1,0,0],10)[0]
        inner=fork.ray_cast([0,0,0],[1,0,0],10)[0]
        gap=[float(rail[0]-outer.x),float(inner.x-rail[1])]
        assert min(gap)>0 and max(gap)<.25
        measurements.append(dict(strana=r["strana"],stanice=r["stanice"],segment=r["segment"],vylozeni_os_mm=round(float(span),4),
            vylozeni_od_povrchu_po_stred_ok_mm=round(float(span-rail[1]),4),roztec_ok_mm=round(float(np.linalg.norm(eyes[0]-eyes[1])),4),
            odchylka_zrcadleni_kazety_mm=round(float(symmetric),6),excentricita_stredove_roviny_kazeta_vidlice_mm=round(abs(float(w_tip.mean()-w_clef.mean())),5),
            stranove_vule_tvaroveho_sedla_na_ose_mm=[round(x,4) for x in gap],dve_vule_vidlice_mm=np.round(np.abs(w_tip-w_clef),4).tolist(),oka=ports))
        for role,bolt in parts.items():
            if not role.endswith(("sverny","pripoj")):
                continue
            v,_=S["geometry"](bolt)
            axis=np.array([0,0,1.]) if role.endswith("pripoj") else np.array([-sign,0.,0.])
            projection=v@axis
            face=v[projection>projection.max()-.01]
            head=(face.min(0)+face.max(0))/2
            obstacles=cal.tool(head+axis*.05,axis,40,[o for o in objects if o!=bolt])
            tools.append(dict(sroub=bolt.name,draha_nastroje_mm=40,prumer_sondy_mm=3,prekazky=obstacles))
        removed=set()
        for role in ("predni_pripoj","zadni_pripoj","kazeta"):
            obj=parts[role]
            direction=np.array([sign,0,0]) if role=="kazeta" else np.array([0,0,1])
            blocked={}
            for millimeters in range(1,25):
                delta=tuple(direction*millimeters)
                for other in objects:
                    if other==obj or other.name in removed:
                        continue
                    if role!="kazeta" and other==parts["vidlice"] and millimeters<=4:
                        continue
                    if cal.overlap(obj,other,delta):
                        blocked.setdefault(other.name,[]).append(millimeters)
            services.append(dict(objekt=obj.name,zdvih_mm=24,krok_mm=1,pruniky=blocked))
            removed.add(obj.name)
    S["write"](OUT/"uchyty-c-mereni.json",dict(datum="2026-12-15",zdroj_studie_sha256=S["digest"](OUT/"studie.blend"),
        stanice=measurements,demontaz=services,pristup_k_M4=tools,omezeni="Geometrická kontrola nezatížených povrchů. Kolize všech nových dílů v 21 pózách jsou v kontrola.json."))
    print("ROLE",len(objects),"stanice",len(measurements),"servis",[(r["objekt"],r["pruniky"]) for r in services if r["pruniky"]],flush=True)


if __name__=="__main__":
    main()
