"""Měření obou připnutých i sejmutých manžet bérce ve studii usazení."""
import csv
import itertools
from math import radians
from pathlib import Path
from runpy import run_path

import bpy
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree

DIR=Path(__file__).resolve().parent.parent
calf=run_path(str(DIR/"skripty/bercove_manzety.py"));fit=run_path(str(DIR/"skripty/overit-manzety-fit.py"))
study=fit["study"];metrics=fit["metrics"]
CL=("výstelka s měkkým lemem","textilní nosný pás","hladká přítlačná destička","vnější destička s nosným přípojem")

def mesh_part(obj,matrix=None):
    dg=bpy.context.evaluated_depsgraph_get();ev=obj.evaluated_get(dg);mesh=ev.to_mesh();mesh.calc_loop_triangles()
    mat=ev.matrix_world if matrix is None else matrix
    vs=[mat@v.co for v in mesh.vertices];tri=[f.vertices[:] for f in mesh.loop_triangles];ev.to_mesh_clear()
    return vs,BVHTree.FromPolygons(vs,tri,all_triangles=True)

def run():
    s=bpy.context.scene;objs=s.objects;ctrl=objs[study["CONTROL"]];body=objs[study["FIG"]]
    assert Path(bpy.data.filepath).name in ("studie-usazeni-nohy.blend","osazena-strana.blend") and ctrl[calf["SWITCH"]]
    if "Zobrazit figurínu" in ctrl:
        ctrl["Zobrazit figurínu"]=True;ctrl.update_tag();bpy.context.view_layer.update()
    col=bpy.data.collections[calf["COL"]]
    def select(i):
        prefix=calf["Cuff"].prefix+calf["Cuff"].labels[i]+" | "
        return {o.name[len(prefix):]:o for o in col.objects if o.name.startswith(prefix)}
    new=[select(i) for i in range(2)]
    tags=calf["TAGS"]
    def switch(value):
        ctrl[calf["SWITCH"]]=value;ctrl.update_tag();bpy.context.view_layer.update()
    rows=[];service=[];environment=[]
    def body_metric(label,i,k,items,tree):
        pts=[];cross=False
        for o in items:
            v,t=mesh_part(o);pts+=v;cross|=bool(t.overlap(tree))
        value,count,total=metrics["surface"](tree,pts)
        rows.append((label,calf["Cuff"].labels[i],k,round(value,3),count,total,int(cross)))
        return value,cross
    switch(False)
    tree=metrics["evaluated_body"](body)
    for i,tag in enumerate(tags):
        assert all(o.hide_viewport for o in new[i].values())
        for k,os in (("textil",[o for o in objs if o.name.startswith(tag+" | textil ")]),
                     ("hladká",[objs[tag+" | hladká vnitřní deska"]]),("nosná",[objs[tag+" | vnější nosná deska"]])):
            body_metric("původní stoj",i,k,os,tree)
        if not i:body_metric("původní stoj",i,"výstelka",[objs["Pod kolenem | snímatelná přední výstelka"]],tree)
    switch(True)
    jaw_xmin=min(p.x*1000 for p in fit["points"](objs[calf["JAW"]]))
    assert jaw_xmin>159.074+1.65
    for i,items in enumerate(new):
        assert len(items)==9 and all(not o.hide_viewport and fit["closed"](o)==(0,1) for o in items.values())
        located=[(n,mesh_part(o)[1]) for n,o in items.items()]
        for (na,a),(nb,b) in itertools.combinations(located,2):
            assert not a.overlap(b),(na,nb)
        # Reused M4 interface and solid material adjacent to both holes.
        carrier=mesh_part(items[CL[3]])[1];cx,cy,lx,z,ax,y0,y1,holes=calf["Cuff"].stations[i]
        jaw=mesh_part(objs[calf["JAW"]] if i else objs["Pod kolenem | nosná čelist vnitřní"])[1]
        for level in holes:
            pp=Vector((ax,y0-1,level))/1000
            assert carrier.ray_cast(pp,Vector((0,1,0)),.009)[0] is None
            assert carrier.ray_cast(pp+Vector((.0028,0,0)),Vector((0,1,0)),.009)[0] is not None
            assert jaw.ray_cast(pp,Vector((0,1,0)),.018)[0] is None
            assert jaw.ray_cast(pp+Vector((.0025,0,0)),Vector((0,1,0)),.018)[0] is not None
        cuff=calf["Cuff"](i,0,tree,col)
        hard=[mesh_part(o)[1] for o in objs if o.type=="MESH" and not o.hide_viewport and o.name.startswith(("Holeň |","Holenní spojka","Kanál 03 |","FIT držák lýtka","Lýtko | nosná","Pod kolenem | nosná"))]
        for ang,w in itertools.product((-56,-39),(-15.3,15.3)):
            p=cuff.point(ang,w,0);d=(cuff.point(ang,w,1)-p).normalized()
            bit=calf["common"]["cylinder"]("Bit Ø4.6 mm",p+d*14.6,p+d*36.6,2.3,col,(1,1,1,1))
            bt=mesh_part(bit)[1];assert not any(bt.overlap(t) for t in hard),(i,ang,w)
            bpy.data.objects.remove(bit,do_unlink=True)
    sep,_=fit["shell_distance"](mesh_part(new[0][CL[0]]),mesh_part(new[1][CL[0]]))
    print("Svisle sousední výstelky, prostorový vzorek",sep,flush=True)
    guards=("Holeň | zadní díl pláště","Holeň | odnímatelné přední víko","Holenní spojka X+ | koleno ke kotníku",
            "Kanál 03 | vedení holeně | základ","Kanál 03 | vedení holeně | víko","Signál 03 | vedení holeně")
    for i,items in enumerate(new):
        meshes=[mesh_part(o) for o in items.values()]
        for n in guards:
            q=mesh_part(objs[n]);found=[fit["shell_distance"](p,q) for p in meshes]
            assert not any(c for d,c in found),(i,n)
            environment.append(("stoj",calf["Cuff"].labels[i],n,round(min(d for d,c in found),3)))
    # Both previous cover halves slide away after releasing the cuff modules.
    # Test the actual two M4 withdrawal motions and then both cover slides.
    roots=[objs[n+" X+ | rozložení úchytu"] for n in calf["MOUNTS"]]
    for step in (0,.05,.1,.2,.26,.35,.45,.55,.65,.85,1):
        for root in roots:root["Rozložení"]=float(step);root.update_tag()
        bpy.context.view_layer.update()
        fixed=[o for o in objs if o.type=="MESH" and not o.hide_viewport and (o.name in guards or o.name==calf["JAW"] or o.name.startswith(("Pod kolenem | nosná čelist","Lýtko | nosná čelist","Lýtko | šroub dělené","Pod kolenem | šroub dělené")))]
        fixed_trees={o:mesh_part(o)[1] for o in fixed}
        for i,items in enumerate(new):
            screws=[o for o in objs if not o.hide_viewport and o.name.startswith(("FIT držák lýtka | přípoj M4" if i else tags[i]+" | přípoj M4"))]
            assert len(screws)==2
            hits=[]
            for o in (*items.values(),*screws):
                aa=mesh_part(o)[1]
                if o in screws:
                    hits.extend(o.name+" / "+item.name for item in items.values() if aa.overlap(mesh_part(item)[1]))
                for other in fixed:
                    # The schematic M4 thread intentionally enters the Ø3.3 core in the jaw.
                    if o in screws and (other.name==calf["JAW"] or other.name.startswith("Pod kolenem | nosná čelist vnitřní")):continue
                    if aa.overlap(fixed_trees[other]):hits.append(o.name+" / "+other.name)
            service.append((step,calf["Cuff"].labels[i],len(hits),", ".join(hits)))
        if step==1:
            for name,sign in zip(guards[:2],(1,-1)):
                for travel in (1,5,15,30,55,80):
                    shell=objs[name];mat=shell.matrix_world.copy();mat.translation.y+=sign*travel/1000
                    shell_tree=mesh_part(shell,mat)[1];hits=[]
                    for o in (*new[0].values(),*new[1].values(),objs[calf["JAW"]],objs["Pod kolenem | nosná čelist vnitřní"]):
                        if shell_tree.overlap(mesh_part(o)[1]):hits.append(o.name)
                    service.append((travel,name,len(hits),", ".join(hits)))
    for root in roots:root["Rozložení"]=0.;root.update_tag()
    bpy.context.view_layer.update()
    def save(name,header,rows):
        with (DIR/name).open("w",encoding="utf-8-sig",newline="") as stream:
            writer=csv.writer(stream,delimiter=";");writer.writerow(header);writer.writerows(rows)
    save("mereni/bercove-manzety-servis.csv",("rozložení nebo dráha krytu mm","stanice / kryt","počet střetů","dvojice"),service)
    print("Střety při servisních vzorcích",[r for r in service if r[-2]],flush=True)
    for idx,par in ((2,20.),(3,10.)):
        ctrl[study["PARAMS"][5 if idx==2 else 1][0]]=par
        if idx==2:ctrl[study["PARAMS"][6][0]]=par
        ctrl.update_tag();bpy.context.view_layer.update();bt=metrics["evaluated_body"](body)
        for i,items in enumerate(new):
            for key in CL:body_metric("oba obvody +20" if idx==2 else "bérec +10",i,key,[items[key]],bt)
        if idx==2:
            ctrl[calf["common"]["FOAM"]]=-1.;ctrl.update_tag();bpy.context.view_layer.update()
            for i,items in enumerate(new):
                v,c=body_metric("oba obvody +20, tenčí výstelka",i,CL[0],[items[CL[0]]],bt)
                assert v>0 and not c
            ctrl[calf["common"]["FOAM"]]=0.
        for j in (1,5,6):ctrl[study["PARAMS"][j][0]]=0.
        ctrl.update_tag();bpy.context.view_layer.update()
    def sample(hip,knee,bt):
        for i,items in enumerate(new):
            for label in CL:
                v,c=body_metric(f"pohyb {hip:g}°/{knee:g}°",i,label,[items[label]],bt)
                assert v>2.65 and not c,(i,label,v)
            for label,components in (("čelist s jazýčkem",[objs[calf["JAW"]] if i else objs["Pod kolenem | nosná čelist vnitřní"]]),
                  ("přípojné M4",[o for o in objs if not o.hide_viewport and o.name.startswith("FIT držák lýtka | přípoj M4" if i else tags[i]+" | přípoj M4")])):
                v,c=body_metric(f"pohyb {hip:g}°/{knee:g}°",i,label,components,bt)
                assert v>2.65 and not c,(i,label,v)
        # Conservative axis-centred cylinder/sphere is intentionally not used.
        # Mesh distances cover the actual guards, finger stops and both carriers.
        bones=[o for o in objs if o.type=="MESH" and not (o.hide_viewport or o.hide_get() or o.hide_render) and o.name.startswith(("Koleno IKO |","Koleno |"))]
        knee_tree=[(o.name,*mesh_part(o)) for o in bones]
        cad=objs["Koleno IKO | AKE90-8 | originální STEP"]
        # A collection instance places its objects relative to the collection's
        # own origin (including Blender's instance offset).
        transform=cad.matrix_world.copy()
        transform=transform@Matrix.Translation(-cad.instance_collection.instance_offset)
        knee_tree.extend((o.name,*mesh_part(o,transform@o.matrix_world)) for o in cad.instance_collection.all_objects if o.type=="MESH")
        def bounds(v):
            return (Vector([min(p[j] for p in v) for j in range(3)]),Vector([max(p[j] for p in v) for j in range(3)]))
        knee_tree=[(name,w,tt,*bounds(w)) for name,w,tt in knee_tree]
        for i,items in enumerate(new):
            lowest=1e6;nearest=""
            for o in items.values():
                v,t=mesh_part(o);lo,hi=bounds(v)
                for name,w,tt,low,high in knee_tree:
                    # Only compute distance when the boxes can improve the running minimum.
                    bound=sum(max(lo[j]-high[j],low[j]-hi[j],0.)**2 for j in range(3))**.5*1000
                    if bound<lowest:
                        d,c=fit["shell_distance"]((v,t),(w,tt));assert not c,(o.name,hip,knee,name)
                        if d<lowest:lowest=d;nearest=name
            environment.append((f"pohyb {hip:g}°/{knee:g}°",calf["Cuff"].labels[i],"kolenní sestava / "+nearest,round(lowest,3)))
    run_path(str(DIR/"skripty/overit-vuli-dolni-konzoly.py"))["run"](sample_callback=sample)
    ankle=objs["Kotník X+ | nastavení délky"];hinge=objs["Kotník X+ | osa pasivního kloubu"]
    moving=[o for o in objs if o.type=="MESH" and not o.hide_viewport and o.name.startswith(("Kotník |","Patní třmen |","Chodidlo |","Výsuvná lišta"))]
    assert len(moving)>7
    for ix,angle in itertools.product(range(5),(-10,0,10)):
        ankle["Poloha"]=ix;ankle.update_tag();hinge.rotation_euler.x=radians(angle);bpy.context.view_layer.update()
        for i,items in enumerate(new):
            # Conservative vertical separation of whole geometry bounds in standing pose.
            m=max(p.z for o in moving for p in fit["points"](o))
            z=min(p.z for o in items.values() for p in fit["points"](o))
            assert z>m,(i,ix,angle)
            environment.append((f"kotník {ix}/{angle}°",calf["Cuff"].labels[i],"svislá mez k oblasti kotníku",round((z-m)*1000,3)))
    save("mereni/bercove-manzety-telo.csv",("scénář","stanice","vrstva","nejmenší vzorek mm","vrcholy pod povrchem","vrcholy celkem","křížení"),rows)
    save("mereni/bercove-manzety-vule.csv",("poloha","stanice","okolí","vzdálenost mm"),environment)
    assert not any(r[-2] for r in service)
    print("Ověřeno",len(rows),len(environment),len(service))

if __name__=="__main__":run()
