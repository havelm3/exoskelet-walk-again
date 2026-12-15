"""Ověřit na znovuotevřeném Blenderu s přímým nosičem."""
from math import cos,sin,tau,radians
from pathlib import Path
from runpy import run_path
import bpy
from mathutils import Vector


DIR=Path(__file__).resolve().parent.parent
geo=run_path(str(DIR/"skripty/overit-senzorovou-vlozku.py"))


def mount_check(root,carrier,hub):
    inv=root.matrix_world.inverted()
    def tree(obj):
        return geo["geometry"](obj,inv@obj.matrix_world)
    plate,adapter=tree(carrier),tree(hub)
    def ray(t,x,y,z,sign,d):
        return t.ray_cast(Vector((x,y,z)),Vector((sign,0,0)),d)[0]
    for i in range(8):
        a=i*tau/8
        y,z=36.75*cos(a),36.75*sin(a)
        # Test the through hole, untouched face and counterbore seat.
        assert ray(plate,40,y,z,-1,12) is None
        assert abs(ray(plate,40,y+2.7,z,-1,12).x-39)<.004
        assert abs(ray(plate,28,y+2.7,z,1,12).x-35.5)<.004
    for i in range(6):
        a=radians(.707311571)+i*tau/6
        y,z=-20*cos(a),20*sin(a)
        assert ray(adapter,39,y,z,-1,12) is None
        assert abs(ray(adapter,39,y+3.1,z,-1,12).x-38)<.004
    assert ray(plate,40,29.8,0,-1,11) is None
    assert abs(ray(plate,40,30.2,0,-1,11).x-39)<.004


def run():
    scene=bpy.context.scene
    assert scene.get("Přímý nosič")
    objs=scene.objects
    assembly_controls(objs)
    run_path(str(DIR/"skripty/overit-iko-integraci.py"))["run"]()
    roots=[objs[n+" IKO | pevná osa"] for n in ("Kyčel","Koleno")]
    for r in roots:r["Úhel"]=0;r.update_tag()
    bpy.context.view_layer.update()
    thigh=objs["A | stehenní nosník mezi oběma klouby"]
    shin=objs["Holenní spojka X+ | koleno ke kotníku"]
    pelvis=objs["A | napojení na tuhou pánevní výztuhu"]
    stops=scene.get("Fyzické dorazy X+",False)
    if stops:
        run_path(str(DIR/"skripty/overit-dorazy-iko.py"))["run"]()
    for root,prox,dist,angles in ((roots[0],pelvis,thigh,range(0 if stops else -15,61,5)),(roots[1],thigh,shin,range(0,91,5))):
        tag=root.name.split("|")[0]+"| "
        hub=objs[tag+"motorový náboj 6× M5"]
        disk=objs[tag+"Oldham plovoucí disk"]
        cad=objs[tag+"AKE90-8 | originální STEP"]
        mount_check(root,prox,hub)
        # The motor is stationary in its root frame. Use the complete linked CAD
        # mesh against neighbouring objects; intended housing/adapter lands excluded.
        inv=root.matrix_world.inverted()
        motor=[geo["geometry"](o,inv@cad.matrix_world@o.matrix_world) for o in cad.instance_collection.all_objects if o.type=="MESH"]
        def local(o):
            return geo["geometry"](o,root.matrix_world.inverted()@o.matrix_world)
        for angle in angles:
            root["Úhel"]=angle;root.update_tag();bpy.context.view_layer.update()
            d,pro,h,f=map(local,(dist,prox,hub,disk))
            # At the two designed stops the opposing members share a face.
            # The dedicated test probes that face and tests both sides of it.
            if not (stops and angle in (0,angles[-1])):
                assert not d.overlap(pro),(tag,angle,"ramena")
            for name in ("IKO pevný vnější kroužek",*[f"skříň M4 {j+1}" for j in range(8)]):
                fixed=local(objs[tag+name])
                assert not any(t.overlap(fixed) for t in (d,h,f)),(tag,angle,name)
            assert not pro.overlap(h) and not pro.overlap(f)
            assert not h.overlap(f) and not d.overlap(f),(tag,angle,"Oldham")
            for m in motor:
                assert not m.overlap(d) and not m.overlap(f),(tag,angle,"motor")
                under_knee=(["Přední opěra a holenní manžeta | X+"] if objs.get("Přední opěra a holenní manžeta | X+")
                            else [o.name for o in objs if o.type=="MESH" and o.name.startswith(("Podkolenní upínka |","Pod kolenem |"))])
                for name in ("Pánev","Plášť X+ | vnitřní díl s okny","Plášť X+ | boční víko",*under_knee):
                    assert not m.overlap(local(objs[name])),(tag,angle,name)
        root["Úhel"]=0;root.update_tag();bpy.context.view_layer.update()
    print("Obě přímá sedla, rastry, protičlánky, spojky a CAD motory ověřeny.")


def assembly_controls(objs):
    """Confirm the opening state and the actual driven lid travel before the pose tests."""
    for label in ("Kyčel","Koleno"):
        assert objs[label+" IKO | pevná osa"]["Úhel"]==0
    assert objs["Kotník X+ | nastavení délky"]["Poloha"]==2
    inspector=objs["Senzory X+ | inspekce vedení"]
    guard=objs["Chránič stehna X+ | rozložení"]
    assert not inspector["Otevřít kryty"] and guard["Rozložení"]==0
    lids=[objs[n] for n in ("Plášť X+ | boční víko","Kyčel IKO | odnímatelné víko kabelu",
                            "Koleno IKO | odnímatelné víko kabelu")]
    assert all(not o.hide_viewport and not o.hide_render for o in lids)
    inspector["Otevřít kryty"]=True;inspector.update_tag();bpy.context.view_layer.update()
    assert all(o.hide_viewport and o.hide_render for o in lids)
    inspector["Otevřít kryty"]=False;inspector.update_tag()
    redesign=bool(bpy.context.scene.get("Přepracované stehno X+"))
    names=("Panel | vnější","Panel | vnitřní") if redesign else ("Vysunutí víka | vně","Vysunutí víka | dovnitř")
    key="Víka" if redesign else "Rozložení"
    outer,inner=(objs[name] for name in names)
    neutral=[o.matrix_world.translation.copy() for o in (outer,inner)]
    guard[key]=1.;guard.update_tag();bpy.context.view_layer.update()
    for obj,point,offset in zip((outer,inner),neutral,((.085,0,0),(-.0012,.075,0) if redesign else (-.085,0,0))):
        assert (obj.matrix_world.translation-point-Vector(offset)).length<2e-6
    guard[key]=0.;guard.update_tag();bpy.context.view_layer.update()


if __name__=="__main__":
    run()
