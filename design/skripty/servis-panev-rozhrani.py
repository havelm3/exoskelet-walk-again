"""Přesná minima vůči plášti a servisní dráhy v neutrální poloze."""
from pathlib import Path
from runpy import run_path
import bpy
import numpy as np
from mathutils import Vector
DIR=Path(__file__).resolve().parent.parent
br=run_path(str(DIR/"skripty/overit-vuli-dolni-konzoly.py"));study=run_path(str(DIR/"skripty/overit-bercove-manzety.py"))
part=study["mesh_part"]
def run(scene,report):
    objs=scene.objects;ctrl=objs.get("Sestava | ovládání obou nohou") or objs["FIT X+ | ovládání studie"];shell=objs["FIT pánev | plášť s místními výřezy"]
    left={o["Původ X+"]:o for o in objs if "Původ X+" in o}
    def add(group,a,b,v,clash=False):report.append((0,0,group,a,b,round(v,3),int(clash)))
    # Evaluate original scan with its full neutral world transform before hiding it.
    ctrl["Pánev před úpravou"]=True;ctrl.update_tag();bpy.context.view_layer.update()
    raw=part(objs["Pánev"]);ctrl["Pánev před úpravou"]=False;ctrl.update_tag();bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    def evaluated(obj):
        ev=obj.evaluated_get(dg);mesh=bpy.data.meshes.new_from_object(ev)
        o=bpy.data.objects.new("Dočasný triangulovaný výpočet",mesh);scene.collection.objects.link(o)
        o.matrix_world=ev.matrix_world;o.data.calc_loop_triangles();return o
    shellmesh=evaluated(shell);bpy.context.view_layer.update()
    for sign,tag in ((1,"X+"),(-1,"X−")):
        side=lambda n:objs[n] if sign>0 else left[n]
        r=objs["FIT "+tag+" | polovina pánevní výztuhy"]
        carrier=side("A | napojení na tuhou pánevní výztuhu")
        for o in (carrier,side("Kyčel IKO | IKO pevný vnější kroužek"),r):
            old=bool(raw[1].overlap(part(o)[1]))
            if o!=r:assert old,o.name
            add("před úpravou",o.name,"původní sken",0,old)
            temp=evaluated(o);bpy.context.view_layer.update()
            v=br["gap"](temp,shellmesh)[0]
            assert v>2,(o.name,v)
            add("minimum trojúhelníků",o.name,shell.name,v)
            bpy.data.objects.remove(temp,do_unlink=True)
        other=[shell,carrier,side("Kyčel IKO | IKO pevný vnější kroužek"),side("A | stehenní nosník mezi oběma klouby")]
        other.extend(o for o in scene.objects if not o.hide_viewport and o.type in ("MESH","CURVE") and (o.get("Silová trasa")==tag and not any(k in o.name for k in ("DC přípojná patka","DC servisní odpojovač","odpojitelný kontaktní","vstup jištěné","DC rozvod odnímatelné"))
                     or (o.name if sign==1 and not o.get("Původ X+") else o.get("Původ X+","") if sign==-1 else "").startswith(("Kanál 07","Signál 07","Pánev | skříň","Pánev | příruba"))))
        trees={o:part(o)[1] for o in other}
        for travel,rise in ([(v,0) for v in (1,2,5,12,25,40)]+[(40,v) for v in (2,5,10,20,40,60,85,110,150,200,260)]):
            mat=r.matrix_world.copy();mat.translation.x+=sign*travel/1000;mat.translation.z+=rise/1000;t=part(r,mat)[1]
            hits=[o.name for o,b in trees.items() if t.overlap(b)]
            add("boční vyjmutí výztuhy "+str(travel)+" mm, zdvih "+str(rise)+" mm",r.name,", ".join(hits),len(hits),bool(hits))
            assert not hits,(tag,travel,hits)
        # Through check and straight bit envelope on the external heads.
        adapter=part(carrier)[1];seat=part(r)[1]
        for y in (25,39):
            for z in (923,933):
                ori=Vector(((243 if sign==1 else 8-243)/1000,y/1000,z/1000));direction=Vector((-sign,0,0))
                for tr in (adapter,seat):
                    assert tr.ray_cast(ori,direction,.024)[0] is None
                    assert tr.ray_cast(ori+Vector((0,.003,0)),direction,.024)[0] is not None
                # A filled tool-cylinder with ray-checked centre and boundary.
                for a in np.linspace(0,2*np.pi,33):
                    p=Vector(((239.1 if sign==1 else 8-239.1)/1000,(y+2.3*np.cos(a))/1000,(z+2.3*np.sin(a))/1000))
                    assert all(t.ray_cast(p,-direction,.035)[0] is None for t in trees.values()),(tag,y,z)
        add("nástroj M4","čtyři přístupy "+tag,"obvod Ø4,6 mm a volná délka",35)
    bpy.data.objects.remove(shellmesh,do_unlink=True)
