"""Kontrola tvarovaných manžet na znovuotevřené samostatné studii."""
import csv
import hashlib
import itertools
from pathlib import Path
from runpy import run_path

import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

DIR=Path(__file__).resolve().parent.parent
cfg=run_path(str(DIR/"skripty/manzety_fit.py"));study=run_path(str(DIR/"skripty/studie-usazeni-nohy.py"))
metrics=run_path(str(DIR/"skripty/overit-studii-usazeni.py"))
CLASSES=("výstelka","textilní nosný","překrytí","hladká","vnější","šroub")

def points(obj):
    ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get()) if obj.data.shape_keys else obj
    return [ev.matrix_world@v.co for v in ev.data.vertices]

def shell_distance(a,b):
    va,ta=a;vb,tb=b
    clash=bool(ta.overlap(tb))
    return min(min(tb.find_nearest(p)[3] for p in va),min(ta.find_nearest(p)[3] for p in vb))*1000,clash

def part(o):
    vs=points(o)
    return vs,metrics["world_bvh"](o,vs)

def closed(obj):
    bm=bmesh.new();bm.from_mesh(obj.data)
    edges=[e for e in bm.edges if not e.is_manifold]
    unseen=set(bm.verts);count=0
    while unseen:
        todo=[unseen.pop()];count+=1
        while todo:
            v=todo.pop()
            for edge in v.link_edges:
                w=edge.other_vert(v)
                if w in unseen:
                    unseen.remove(w);todo.append(w)
    bm.free()
    return len(edges),count

def run():
    scene=bpy.context.scene;objs=scene.objects;ctrl=objs[study["CONTROL"]];body=objs[study["FIG"]]
    assert Path(bpy.data.filepath).name in ("studie-usazeni-nohy.blend","osazena-strana.blend") and ctrl[cfg["SELECTION"]]
    assert hashlib.sha256((DIR/"archiv/osazena-strana-jednostranna-archiv.blend").read_bytes()).hexdigest()=="166170e83781e6e5a20a82c41db1a84f8005dd8bc771df569e47615313fa04fc"
    if "Zobrazit figurínu" in ctrl:
        ctrl["Zobrazit figurínu"]=True;ctrl.update_tag();bpy.context.view_layer.update()
    def pose(b=0,m=0,par=None,variant=True):
        ctrl["Póza těla"]=b;ctrl["Póza rámu"]=m;ctrl[cfg["SELECTION"]]=variant
        for i,(name,_) in enumerate(study["PARAMS"]):ctrl[name]=(par or {}).get(i,0.)
        ctrl.update_tag();bpy.context.view_layer.update()
    def selected(i):
        prefix="FIT manžeta | "+cfg["LABELS"][i]+" | "
        collection=bpy.data.collections["Studie | tvarované stehenní manžety X+"]
        return {name:[o for o in collection.objects if o.name.startswith(prefix+name)] for name in CLASSES}
    def original(i):
        tag=cfg["TAGS"][i]
        return {"výstelka":[objs["Polstrování pásu | "+cfg["LABELS"][i]]],"textilní nosný":[o for o in objs if o.name.startswith(tag+" | textil ")],
                "hladká":[objs[tag+" | hladká vnitřní deska"]],"vnější":[objs[tag+" | vnější nosná deska"]]}
    pose()
    tree=metrics["evaluated_body"](body)
    candidates=[];allsets=[[],[]];trialcol=bpy.data.collections.new("Dočasné úhlové varianty");scene.collection.children.link(trialcol)
    for i in range(2):
        curr=selected(i);assert all(curr[k] for k in CLASSES)
        assert all(not o.hide_viewport for group in curr.values() for o in group)
        for k,group in curr.items():
            for o in group:assert closed(o)==(0,1),(o.name,closed(o))
        local=[(o.name,part(o)) for group in curr.values() for o in group]
        for (na,(_,ta)),(nb,(_,tb)) in itertools.combinations(local,2):
            assert not ta.overlap(tb),(na,nb)
        cuff=cfg["Cuff"](i,cfg["ANGLES"][i],tree,trialcol)
        back=part(curr["vnější"][0])[1]
        for z in cuff.holes:
            p=Vector((cuff.ax,cuff.y0-1,z))/1000
            assert back.ray_cast(p,Vector((0,1,0)),(cuff.y1-cuff.y0+2)/1000)[0] is None
            assert back.ray_cast(p+Vector((.0028,0,0)),Vector((0,1,0)),.01)[0] is not None
        hards=[part(o)[1] for o in objs if o.type=="MESH" and o.name!=cfg["ORIGINAL_COVER"] and o.name.startswith(("FIT kryt |","Plášť X+ |","Objímka stehna |","Kanál 05 |","A | stehenní nosník"))]
        for angle,width in itertools.product((-56,-39),(-15.3,15.3)):
            p=cuff.point(angle,width,0);d=(cuff.point(angle,width,1)-p).normalized()
            tip=cfg["GAP"]+cfg["PAD"]+7.8
            probe=cfg["cylinder"]("Bit Ø4.6 mm",p+d*tip,p+d*(tip+22),2.3,trialcol,(1,1,1,1))
            bt=part(probe)[1];assert not any(bt.overlap(t) for t in hards),(i,angle,width)
            bpy.data.objects.remove(probe,do_unlink=True)
        pose(variant=False)
        assert all(o.hide_viewport for group in curr.values() for o in group)
        assert not any(o.hide_viewport for group in original(i).values() for o in group)
        pose()
        for a in (0,14,29):
            if a==cfg["ANGLES"][i]:arr=curr
            else:
                parts=cfg["Cuff"](i,a,tree,trialcol).make();p=next(iter(curr.values()))[0].parent
                for o in parts.values():cfg["parent_world"](o,p)
                arr={k:[o for o in parts.values() if o.name.split(" | ")[2].startswith(k)] for k in CLASSES}
                bpy.context.view_layer.update()
            candidates.append((i,a,arr));allsets[i].append((a,arr))
    case_rows=[];angle_rows=[];clear_rows=[]
    for label,b,m,par in (("stoj",0,0,{}),("mezifáze",1,1,{}),("hlubší",2,2,{}),("oba obvody +20",2,2,{3:20,4:20}),
                          ("posun tibie 10",2,2,{7:10}),("bérec +20",2,2,{1:20}),("nezávislé pózy",1,2,{})):
        pose(b,m,par)
        bodytree=metrics["evaluated_body"](body)
        for i,a,arr in candidates:
            for k,items in arr.items():
                if k=="šroub":continue
                pts=[p for o in items for p in points(o)]
                v=metrics["surface"](bodytree,pts)
                cross=any(bodytree.overlap(part(o)[1]) for o in items)
                case_rows.append((label,cfg["LABELS"][i],a,"tvarovaná",k,round(v[0],3),v[1],v[2],int(cross)))
        pose(b,m,par,False)
        for i in range(2):
            for k,items in original(i).items():
                pts=[p for o in items for p in points(o)];v=metrics["surface"](bodytree,pts)
                case_rows.append((label,cfg["LABELS"][i],(29,0)[i],"původní",k,round(v[0],3),v[1],v[2],int(any(bodytree.overlap(part(o)[1]) for o in items))))
    for label,b,m in (("stoj",0,0),("mezifáze",1,1),("hlubší",2,2)):
        pose(b,m)
        pelvis=part(objs["Pánev"])
        for i,a,arr in candidates:
            near=1e6;hits=0
            for k in ("výstelka","textilní nosný","překrytí","hladká","vnější"):
                gg=part(arr[k][0]);value,cross=shell_distance(gg,pelvis);near=min(near,value);hits+=cross
            angle_rows.append((label,cfg["LABELS"][i],a,"pánevní sken",round(near,3),hits))
    pose()
    for i,a,arr in candidates:
        if i:
            min_z=min(p.z for p in points(arr["výstelka"][0]))*1000
            angle_rows.append(("stoj","dolní",a,"nejnižší lem nad osou kolene Z",round(min_z-469,3),0))
    for i,a,arr in candidates:
        group=[cfg["FITTED_COVER"],"A | stehenní nosník mezi oběma klouby","Objímka stehna | "+cfg["LABELS"][i]+" vnitřní"]
        others={o:part(objs[o]) for o in group}
        for k,items in arr.items():
            for o in items:
                gg=part(o)
                for n,h in others.items():
                    d,c=shell_distance(gg,h);clear_rows.append((cfg["LABELS"][i],a,k,n,round(d,3),int(c)))
    for a,top in allsets[0]:
        for b,low in allsets[1]:
            t=part(top["výstelka"][0]);l=part(low["výstelka"][0]);val,c=shell_distance(t,l)
            angle_rows.append(("stoj","horní",a,"dolní výstelka "+str(b)+"°",round(val,3),int(c)))
    foam_rows=[]
    for label,b,params in (("stoj",0,{}),("hlubší",2,{}),("oba obvody +20",2,{3:20,4:20})):
        pose(b,b,params);bt=metrics["evaluated_body"](body)
        for delta in (-1,0,1):
            ctrl[cfg["FOAM"]]=float(delta);ctrl.update_tag();bpy.context.view_layer.update()
            for i in range(2):
                ob=selected(i)["výstelka"][0];vs,t=part(ob);val=metrics["surface"](bt,vs)
                foam_rows.append((label,cfg["LABELS"][i],delta,round(val[0],3),val[1],int(bool(bt.overlap(t)))))
    ctrl[cfg["FOAM"]]=0.;pose()
    service_rows=[]
    guard=objs["Chránič stehna X+ | rozložení"]
    for step in (0,.05,.1,.15,.21,.28,.38,.55,.75,1):
        guard["Rozložení"]=float(step);guard.update_tag();bpy.context.view_layer.update()
        names=[cfg["FITTED_COVER"],"Plášť X+ | boční víko","A | stehenní nosník mezi oběma klouby"]
        names+=[o.name for o in objs if o.name.startswith(("Objímka stehna |","Kanál 05 |")) and o.type=="MESH"]
        names+=[o.name for o in objs if any(o.name.startswith(t+" | přípoj M4") for t in cfg["TAGS"])]
        obstacle={n:part(objs[n])[1] for n in names}
        for i in range(2):
            hits=[]
            for group in selected(i).values():
                for o in group:
                    _,t=part(o)
                    for n,t2 in obstacle.items():
                        if t.overlap(t2):hits.append(o.name.split(" | ")[-1]+" / "+n)
            service_rows.append((step,cfg["LABELS"][i],len(hits),", ".join(hits)))
    guard["Rozložení"]=0.;guard.update_tag();bpy.context.view_layer.update()
    def write(file,header,rows):
        with (DIR/file).open("w",encoding="utf-8-sig",newline="") as stream:
            w=csv.writer(stream,delimiter=";");w.writerow(header);w.writerows(rows)
    write("mereni/manzety-fit-telo.csv",("scénář","stanice","sklon °","varianta","vrstva","nejmenší vzorek mm","vrcholy pod povrchem","vrcholy celkem","křížení povrchů"),case_rows)
    write("mereni/manzety-fit-sklony.csv",("póza","stanice","sklon °","okolí","nejmenší vzorek mm","počet střetů"),angle_rows)
    write("mereni/manzety-fit-ram.csv",("stanice","sklon °","díl","okolí","nejmenší vzorek mm","křížení povrchů"),clear_rows)
    write("mereni/manzety-fit-vystelka.csv",("scénář","stanice","změna tloušťky mm","nejmenší vzorek mm","vrcholy pod povrchem","křížení povrchů"),foam_rows)
    write("mereni/manzety-fit-servis.csv",("rozložení","stanice","počet střetů","dvojice"),service_rows)
    assert not any(row[-2] for row in service_rows),[row for row in service_rows if row[-2]]
    for label,station,angle,version,layer,value,buried,_,cross in case_rows:
        if label in ("stoj","mezifáze","hlubší") and version=="tvarovaná" and angle==cfg["ANGLES"][cfg["LABELS"].index(station)]:
            assert value>1.7 and buried==0 and not cross,(label,station,layer,value)
    assert not any(row[-1] for row in clear_rows if row[1]==cfg["ANGLES"][cfg["LABELS"].index(row[0])])
    print("PRŮNIKY RÁMU",[(r[0:4]) for r in clear_rows if r[-1]],flush=True)
    print("Ověřeno",len(case_rows),len(angle_rows),len(clear_rows))

if __name__=="__main__":run()
