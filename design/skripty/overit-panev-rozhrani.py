"""Měření obou pánevních rozhraní v znovuotevřené oboustranné studii."""
import csv,math
from pathlib import Path
from runpy import run_path
import bpy
import numpy as np
from mathutils import Vector

DIR=Path(__file__).resolve().parent.parent
cfg=run_path(str(DIR/"skripty/panev_rozhrani.py"));bl=run_path(str(DIR/"skripty/overit-bercove-manzety.py"))
sample=run_path(str(DIR/"skripty/overit-vuli-dolni-konzoly.py"));part=bl["mesh_part"]
def run():
    s=bpy.context.scene;objs=s.objects;ctrl=objs.get("Sestava | ovládání obou nohou") or objs["FIT X+ | ovládání studie"]
    left={o["Původ X+"]:o for o in objs if "Původ X+" in o}
    rail=[o for o in objs if "polovina pánevní" in o.name]
    addons=list(bpy.data.collections["Studie | nosná pánev a napájení"].objects)
    raw=objs["Pánev"];shell=objs[cfg["SOLID"]]
    report=[];clashes=set()
    def sample_pose(ha,ka,body):
        meshes={}
        def mesh(o):
            if o.name not in meshes:
                if o.instance_collection:
                    sub=next(q for q in o.instance_collection.all_objects if q.type=="MESH")
                    vs,tree=part(sub,o.matrix_world@sub.matrix_world)
                else:vs,tree=part(o)
                a=np.asarray(vs)
                meshes[o.name]=(vs,tree,a.min(axis=0),a.max(axis=0))
            return meshes[o.name]
        def metrics(a,b,dist=True):
            va,ta,alo,ahi=mesh(a);vb,tb,blo,bhi=mesh(b)
            overlap=not ((ahi<blo).any() or (bhi<alo).any()) and bool(ta.overlap(tb))
            if not dist:return overlap
            ga=min(tb.find_nearest(v)[3] for v in va)
            if len(vb)<15000:ga=min(ga,min(ta.find_nearest(v)[3] for v in vb))
            return ga*1000,overlap
        def row(group,a,b,val,flag):
            report.append((ha,ka,group,a,b,round(val,3),int(flag)))
            if flag:clashes.add((group,a,b))
        for sign,label in cfg["SIDES"]:
            legacy=lambda n:objs[n] if sign>0 else left[n]
            for obj in [legacy(cfg["CARRIER"]),legacy("Kyčel IKO | IKO pevný vnější kroužek"),*[o for o in addons if o.get("Strana")==label]]:
                v,c=metrics(obj,shell);row("plášť",obj.name,"výřez",v,c)
            powers=[o for o in addons if o.get("Silová trasa")==label]
            ext= [legacy(n) for n in left if (n.startswith(("A |","Plášť X+ |","Kanál 05","Kanál 07","Signál 05","Signál 06","Signál 07","Kyčel IKO |","Koleno IKO |","FIT manžeta |","Pánev |")) and (legacy(n).type in ("MESH","CURVE") or legacy(n).instance_collection) and not legacy(n).hide_viewport)]
            for o in powers:
                vs,t,lo,hi=mesh(o);dist,_,_=bl["metrics"]["surface"](body,vs)
                row("figurína",o.name,"tělo",dist,bool(t.overlap(body)))
                for b in [shell,*ext]:
                    if metrics(o,b,False):
                        if "pevný sloupek" in o.name and b in (legacy(cfg["CARRIER"]),legacy("A | stehenní nosník mezi oběma klouby")):
                            # Validate nominal seating plane on the load carrier.
                            root=legacy(("Kyčel" if "kyčel" in o.name else "Koleno")+" IKO | pevná osa")
                            inv=root.matrix_world.inverted()
                            minimum=min((inv@p).x for p in vs)*1000
                            assert abs(minimum-39)<.005
                            row("dosednutí na čelo X39",o.name,b.name,minimum,False)
                        else:row("okolí",o.name,b.name,0,True)
            for o in rail:
                vs,t,_,_=mesh(o);v,_,_=bl["metrics"]["surface"](body,vs)
                row("výztuha tělo",o.name,"figurína",v,bool(t.overlap(body)))
            xmin=min(mesh(o)[2][0] for o in powers);xmax=max(mesh(o)[3][0] for o in powers)
            outward=(xmax-.217 if sign>0 else -.209-xmin)*1000
            row("vnější dosah silové trasy od kyčle",label,"X mm",outward,False)
            for o in powers:
                if "DC pár" not in o.name and " fáze " not in o.name:continue
                for b in powers:
                    if o==b or (not any(k in b.name for k in ("lišta","vana","víko","lem","deska","průchodka"))):continue
                    if metrics(o,b,False):row("svazek",o.name,b.name,0,True)
            loop=next(o for o in powers if "kompenzační smyčka DC pár" in o.name)
            def line(o):
                ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
                return np.array([ev.matrix_world@p.co.to_3d() for p in ev.data.splines[0].points])*1000
            points=line(loop);segments=np.diff(points,axis=0);length=np.linalg.norm(segments,axis=1).sum()
            aa,bb=segments[:-1],segments[1:];den=2*np.linalg.norm(np.cross(aa,bb),axis=1)
            radii=(np.linalg.norm(aa,axis=1)*np.linalg.norm(bb,axis=1)*np.linalg.norm(aa+bb,axis=1))/np.maximum(den,1e-12)
            row("volná smyčka délka",loop.name,"střednice mm",length,False)
            row("volná smyčka ohyb",loop.name,"nejmenší poloměr trojice mm",radii.min(),False)
            assert radii.min()>19.8
            for lbl,idx,j in (("pevný",-1,-1),("stehenní",0,0)):
                conn=next(o for o in powers if "koleno "+lbl+" přívod DC pár" in o.name)
                delta=np.linalg.norm(points[idx]-line(conn)[j])
                assert delta<.005,(conn.name,ha,delta)
                row("návaznost DC",conn.name,loop.name,delta,False)
        print("POZA",ha,ka,"střety",len(clashes),flush=True)
        if ha in (55.,0.):print(sorted(clashes),flush=True)
    run_path(str(DIR/"skripty/servis-panev-rozhrani.py"))["run"](s,report)
    sample["run"](sample_pose)
    with (DIR/"mereni/panev-rozhrani-mereni.csv").open("w",encoding="utf-8-sig",newline="") as stream:
        w=csv.writer(stream,delimiter=";");w.writerow(("kyčel °","koleno °","zkouška","díl A","díl B","vzorkovaná vůle mm","křížení trojúhelníků"));w.writerows(report)
    assert not clashes,clashes
if __name__=="__main__":run()
