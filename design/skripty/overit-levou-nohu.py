"""Zkouška protější sestavy na otevřeném souboru v Blenderu 5.2."""
import csv
from math import cos,sin,radians,tau
from pathlib import Path
from runpy import run_path
import bpy
import numpy as np
from mathutils import Matrix,Vector

DIR=Path(__file__).resolve().parent.parent
cfg=run_path(str(DIR/"skripty/leva_noha_fit.py"))
base=run_path(str(DIR/"skripty/overit-bercove-manzety.py"))
sampling=run_path(str(DIR/"skripty/overit-vuli-dolni-konzoly.py"))
geo=run_path(str(DIR/"skripty/overit-senzorovou-vlozku.py"))["geometry"]
part=base["mesh_part"]
F=cfg["FRAME"];SRC=cfg["SOURCE"]


def run():
    s=bpy.context.scene;objs=s.objects;left={o[SRC]:o for o in objs if SRC in o}
    ctrl=objs.get("Sestava | ovládání obou nohou") or objs["FIT X+ | ovládání studie"];scan=bpy.data.collections["Strana X−"]
    dk=bpy.context.evaluated_depsgraph_get()
    rows=[];clashes={};bounds=[];body_rows=[];power=[]
    def record(pose,kind,item,value,unit):
        rows.append((*pose,kind,item,value,unit))
    def update():ctrl.update_tag();bpy.context.view_layer.update()
    assert len(left)>=330 and len(scan.objects)==8
    for mode in (0,2,1):
        ctrl[cfg["SWITCH"]]=mode;update()
        assert all(o.hide_viewport==(mode!=2) for o in scan.objects)
        assert left["A | stehenní nosník mezi oběma klouby"].hide_viewport==(mode!=1)
    # Inspection and service use the original controls for both sides.
    service=objs["Senzory X+ | inspekce vedení"]
    lid="Kyčel IKO | odnímatelné víko kabelu"
    for state in (True,False):
        service["Otevřít kryty"]=state;service.update_tag();bpy.context.view_layer.update()
        assert left[lid].hide_viewport==state
    def matrix_check():
        for n,o in left.items():
            src=objs[n]
            if o.hide_viewport:continue
            correct=(cfg["MIRROR"] if src.instance_collection else cfg["TURN_HUB"]
                     if " | motorový náboj " in n or " | výstup M5 " in n else Matrix.Identity(4))
            desired=F@src.matrix_world@correct
            assert np.max(np.abs(np.asarray(desired)-np.asarray(o.matrix_world)))<2e-6,n
            if src.instance_collection:
                assert o.instance_collection==src.instance_collection and abs(o.matrix_world.to_3x3().determinant()-1)<2e-5
            else:
                assert (src.data==o.data or o.get("Úprava")) and [m.type for m in src.modifiers]==[m.type for m in o.modifiers],(n,len(src.modifiers))
    matrix_check()
    def mesh_or_instance(o):
        if o.instance_collection:
            source=next(q for q in o.instance_collection.all_objects if q.type=="MESH")
            return part(source,o.matrix_world@source.matrix_world)
        return part(o)
    def max_xmin(o):
        target=next(iter(o.instance_collection.all_objects)) if o.instance_collection else o
        mat=o.matrix_world@target.matrix_world if o.instance_collection else o.matrix_world
        xs=[(mat@Vector(c)).x for c in target.bound_box]
        return min(xs),max(xs)
    def reference_pelvis():
        obj=objs["Pánev"]
        matrix=obj.parent.matrix_world@obj.matrix_parent_inverse@obj.matrix_basis
        return part(obj,matrix)
    pelvis=reference_pelvis()
    shells=[part(left[n]) for n in ("Kanál 07 | přívod pánve | základ","Kanál 07 | přívod pánve | víko")]
    cable=part(left["Signál 07 | přívod pánve"])
    for q in shells:
        assert not q[1].overlap(cable[1]),"Kabel mimo dutinu kanálu"
    case=[(n,o) for n,o in left.items() if n.startswith("Pánev |")]
    for n,o in case+[(o.name,o) for o in objs if o.name.startswith("FIT X− | podložka rozbočovače")]:
        vs,tr=part(o)
        assert not tr.overlap(pelvis[1]),n
        gap=min(pelvis[1].find_nearest(pt)[3] for pt in vs)*1000
        record((0,0),"rozbočovač proti skenu pánve",n,round(gap,3),"mm vzorek")
    tray=part(left["Pánev | skříň senzorového rozbočovače | vana"])[1]
    assert not cable[1].overlap(tray) and not any(q[1].overlap(tray) for q in shells),"Průchod do rozbočovače"
    end=left["Signál 07 | přívod pánve"]
    endpt=end.matrix_world@end.data.splines[0].points[-1].co.to_3d()
    socket=part(left["Pánev | zásuvka datové sběrnice"])[1]
    assert socket.find_nearest(endpt)[3]<.005
    endgap=min(q[1].find_nearest(v)[3] for v in cable[0] for q in shells)*1000
    record((0,0),"chráněný úsek 07","plášť kabelu – kanál",round(endgap,3),"mm nejbližší vrchol kabelu")
    motors={}
    for joint,carrier in (("Kyčel","A | napojení na tuhou pánevní výztuhu"),("Koleno","A | stehenní nosník mezi oběma klouby")):
        tag=joint+" IKO | ";cad=left[tag+"AKE90-8 | originální STEP"];hub=left[tag+"motorový náboj 6× M5"];rot=left[tag+"pevná osa"]
        cad_src=next(o for o in cad.instance_collection.all_objects if o.type=="MESH")
        inv=rot.matrix_world.inverted()
        motor=geo(cad_src,inv@cad.matrix_world@cad_src.matrix_world)
        adapter=geo(hub,inv@hub.matrix_world);fixed=geo(left[carrier],inv@left[carrier].matrix_world)
        def xhit(tree,x,y,z,sign,d):
            result=tree.ray_cast(Vector((x,y,z)),Vector((sign,0,0)),d)[0]
            return result.x if result else None
        for n in (4,5):
            nbores=8 if n==4 else 6
            for i in range(nbores):
                a=tau*i/nbores+(0 if n==4 else radians(.707311571))
                radius=36.75 if n==4 else 20
                y,z=radius*cos(a),radius*sin(a)
                face=39 if n==4 else 38
                tree=fixed if n==4 else adapter
                assert xhit(tree,face+.25,y,z,-1,8) is None,(joint,n,i)
                assert abs(xhit(tree,face+.25,y+3.1,z,-1,8)-face)<.01,(joint,n,i)
                land=xhit(motor,face-.2,y+3.3,z,1,14)
                hole=xhit(motor,face-.2,y,z,1,14)
                assert land is not None and abs(land-face)<.02 and (hole is None or hole>face+5),(joint,n,i,land,hole)
            record((0,0),"rastr "+str(n),joint,nbores,"otvorů STEP, nosič/náboj")
        motors[joint]=(cad,hub,tag,carrier)
    def sample(hip,knee,body):
        matrix_check();pose=(round(hip,3),round(knee,3))
        hard=[(n,o) for n,o in left.items() if not o.hide_viewport and not o.hide_get() and (o.type in ("MESH","CURVE") or o.instance_collection)]
        xl,nl=max((max_xmin(o)[1],n) for n,o in hard);xr,nr=min((max_xmin(objs[n])[0],n) for n,o in hard)
        diff=(xr-xl)*1000;assert diff>0,(pose,diff,nl,nr)
        bounds.append(diff);record(pose,"oddělení rovinou X",nl,round(diff,3),"mm dolní mez mezi stranami")
        for n,o in hard:
            if not (n.startswith(("FIT manžeta |","FIT bérec |")) and any(w in n for w in ("výstelka s","textilní nosný","hladká přítlačná","vnější destička"))):continue
            points,t=part(o);gap,count,total=base["metrics"]["surface"](body,points)
            cross=bool(t.overlap(body))
            body_rows.append((n,gap,cross));record(pose,"figurína X−",n,round(gap,3),f"mm; průnik {int(cross)}")
        pvs,p=reference_pelvis()
        ptlo=np.min(np.asarray(pvs),axis=0);pthi=np.max(np.asarray(pvs),axis=0)
        for side in ("X−","X+"):
            contacts=[]
            for n,lo in hard:
                o=lo if side=="X−" else objs[n]
                if o.instance_collection:box=mesh_or_instance(o)[0]
                else:box=[o.matrix_world@Vector(b) for b in o.bound_box]
                arr=np.asarray(box)
                if (arr.max(axis=0)<ptlo).any() or (arr.min(axis=0)>pthi).any():continue
                if mesh_or_instance(o)[1].overlap(p):contacts.append(n)
            clashes[side]=set(contacts)|clashes.get(side,set())
            record(pose,"skutečný sken pánve "+side," / ".join(contacts),len(contacts),"dílů s průnikem povrchů")
        for joint,(cad,hub,tag,carrier) in motors.items():
            t=mesh_or_instance(cad)[1];disc=part(left[tag+"Oldham plovoucí disk"])[1]
            distal="A | stehenní nosník mezi oběma klouby" if joint=="Kyčel" else "Holenní spojka X+ | koleno ke kotníku"
            arm=part(left[distal])[1];hb=part(hub)[1]
            if joint=="Kyčel":
                for short,item in (("skříň motoru",cad),("pevné ložisko",left[tag+"IKO pevný vnější kroužek"]),("pánevní nosič",left[carrier]),("vnější víko stehna",left["Plášť X+ | boční víko"])):
                    verts,tree=mesh_or_instance(item)
                    val,_,_=base["metrics"]["surface"](body,verts)
                    record(pose,"horní mechanika proti figuríně",short,round(val,3),f"mm; průnik {int(bool(tree.overlap(body)))}")
            assert not t.overlap(disc) and not disc.overlap(hb) and not t.overlap(arm),(pose,joint)
        print("POZA",pose,round(diff,3),flush=True)
    sampling["run"](sample)
    print("GAP",min(bounds),"PELVIS",clashes,"BODY",sorted(body_rows,key=lambda v:v[1])[:6],flush=True)
    with (DIR/"mereni/leva-noha-mereni.csv").open("w",encoding="utf-8-sig",newline="") as stream:
        writer=csv.writer(stream,delimiter=";");writer.writerow(("kyčel °","koleno °","zkouška","díl","hodnota","jednotka / výklad"));writer.writerows(rows)

if __name__=="__main__":run()
