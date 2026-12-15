"""Kontrola upínek na aktuálním uloženém modelu. Souřadnice v mm."""
from pathlib import Path
from runpy import run_path

import bmesh
import bpy
from mathutils import Matrix,Vector

DIR=Path(__file__).resolve().parent.parent
geo=run_path(str(DIR/"skripty/overit-senzorovou-vlozku.py"))


def verify_pack(tag,frame):
    s=bpy.context.scene
    parts=[o for o in s.objects if o.type=="MESH" and o.name.startswith(tag+" |")]
    inside=s.objects[tag+" | hladká vnitřní deska"]
    outside=s.objects[tag+" | vnější nosná deska"]
    screws=[o for o in parts if " | M3 " in o.name]
    cloth=[o for o in parts if "textil" in o.name]
    assert len(screws)==4 and len(cloth)==2
    x,y,z=inside["Původ upínky [mm]"]
    inv=frame.matrix_world.inverted()
    def body(o):return geo["geometry"](o,inv@o.matrix_world)
    a,b=body(inside),body(outside)
    for obj in parts:
        bm=bmesh.new();bm.from_mesh(obj.data)
        assert bm.faces and all(e.is_manifold for e in bm.edges),obj.name
        bm.free()
    for dy in (-9,-5,5,9):
        ribbon=body(cloth[0] if dy>0 else cloth[1])
        for dz in (-8,0,8):
            p=Vector((x+7.3,y+dy,z+dz))
            for dx,solid,expected in ((-1,a,6.6),(1,b,8.),(-1,ribbon,6.6),(1,ribbon,8.)):
                hit=solid.ray_cast(p,Vector((dx,0,0)),5)[0]
                assert hit is not None and abs(hit.x-(x+expected))<.003,(tag,dy,dz,dx,hit)
    assert not body(cloth[0]).overlap(body(cloth[1])),tag+" překryv textilu"
    for obj in screws:
        points=[1000*((inv@obj.matrix_world)@v.co) for v in obj.data.vertices]
        assert abs(min(p.x for p in points)-x-3.1)<.003
        assert abs(max(p.x for p in points)-x-13.2)<.003
        yy=(min(p.y for p in points)+max(p.y for p in points))/2
        zz=(min(p.z for p in points)+max(p.z for p in points))/2
        assert abs(abs(yy-y)-6.5)<.004 and abs(abs(zz-z)-17)<.004
        # Blind pocket bottom and unbroken medial face on the same axis.
        for start,direction,target in ((x+7,-1,x+2.6),(x-2,1,x+.2)):
            hit=a.ray_cast(Vector((start,yy,zz)),Vector((direction,0,0)),12)[0]
            assert hit is not None and abs(hit.x-target)<.003
    print(tag,"počátek",list(inside["Původ upínky [mm]"]),"mezera 1.4, dno 2.4, hlava -0.2 mm")
    return parts


def run():
    s=bpy.context.scene;objs=s.objects
    ctl=objs["Lýtko X+ | rozložení úchytu"]
    below=objs["Pod kolenem X+ | rozložení úchytu"]
    thigh=objs["Chránič stehna X+ | rozložení"]
    hip,knee=(objs[n+" IKO | pevná osa"] for n in ("Kyčel","Koleno"))
    assert not any("distanční konzola s okem" in o.name for o in objs)
    assert not objs.get("Objímka stehna | dolní vnitřní a oko")
    orient=objs.get("Sklon horní stehenní upínky")
    up=verify_pack("Stehenní upínka",orient or thigh)
    lower=verify_pack("Dolní stehenní upínka",thigh)
    low=verify_pack("Lýtková upínka",ctl)
    proximal=verify_pack("Podkolenní upínka",below)
    assert not objs.get("Přední opěra a holenní manžeta | X+")
    assert objs.get("Přední opěra a holenní manžeta | X−")
    for parts,frame,old,extra in ((up,thigh,(134.05,14.44,715),38),
                                   (lower,thigh,(122.33,4.19,585),16),
                                   (proximal,below,(119.41,-2.46,355),17.5),
                                   (low,ctl,(99.47,7.56,260),0)):
        cloth=next(o for o in parts if "textil" in o.name)
        backing=next(o for o in parts if "vnější nosná" in o.name)
        centre=cloth.matrix_world@(Vector(cloth["Nominální střed manžety [mm]"])/1000)
        target=(101.495,14.44,671.065) if orient and parts is up else (old[0]-extra,*old[1:])
        assert (centre*1000-Vector(target)).length<.02,centre
        assert abs(backing["Prodloužení distanční konzoly [mm]"]-extra)<.001
    obstacles=[o for o in objs if o.type=="MESH" and o.name.startswith(
        ("Plášť X+ |","Objímka stehna | dolní","Šroub víka M3 | dolní",
         "Svěrný šroub M4 | dolní","A | stehenní nosník","Dolní stehenní upínka | vnější",
         "Dolní stehenní upínka | hladká"))]
    for member in ("Objímka stehna | dolní vnitřní","Plášť X+ | vnitřní díl s okny"):
        bm=bmesh.new();bm.from_mesh(objs[member].data)
        assert all(e.is_manifold for e in bm.edges),member
        bm.free()
    jaw=geo["geometry"](objs["Objímka stehna | dolní vnitřní"])
    for screw in [o for o in lower if "přípoj M4" in o.name]:
        vec=1000*screw.matrix_world.translation
        # Fixed cheek starts 5 mm behind the transverse screw's seating plane.
        for depth in (5.2,8,11.8):
            for dx,dz in ((2.4,0),(-2.4,0),(0,2.4),(0,-2.4)):
                assert geo["inside"](jaw,vec+Vector((dx,depth,dz))),(screw.name,"stěna",depth,dx,dz)
        for other in obstacles:
            body=geo["geometry"](other)
            for dx,dz in ((0,0),(2,0),(-2,0),(0,2),(0,-2)):
                start=vec+Vector((dx,-4.05,dz))
                assert body.ray_cast(start,Vector((0,-1,0)),60)[0] is None,(screw.name,"přístup M4",other.name)
    def support_jaws(label):
        return [o for o in objs if o.name.startswith((label+" | nosná čelist",label+" | šroub dělené objímky"))]
    jaws,near_jaws=support_jaws("Lýtko"),support_jaws("Pod kolenem")
    pad=objs["Pod kolenem | snímatelná přední výstelka"]
    shin=objs["Holenní spojka X+ | koleno ke kotníku"]
    base=geo["geometry"](shin)
    for item in proximal+[o for o in near_jaws if "šroub" in o.name]:
        assert not base.overlap(geo["geometry"](item)),(item.name,"holenní nosník")
    for member in [pad,*near_jaws]:
        bm=bmesh.new();bm.from_mesh(member.data)
        assert all(e.is_manifold for e in bm.edges),member.name
        bm.free()
    def heights(group):
        return [1000*(o.matrix_world@v.co).z for o in group for v in o.data.vertices]
    textile=lambda group:[o for o in group if "textil" in o.name]
    assert abs(min(heights(textile(proximal)))-max(heights(textile(low)))-70)<.01
    assert abs(min(heights([pad]))-max(heights(textile(low)))-64.5)<.01
    for screw in [o for o in proximal if "přípoj M4" in o.name]:
        v=1000*screw.matrix_world.translation
        for item in near_jaws+proximal+[shin,pad,objs["Holeň | zadní díl pláště"],objs["Holeň | odnímatelné přední víko"]]:
            if item==screw:continue
            t=geo["geometry"](item)
            for dx,dz in ((0,0),(2,0),(-2,0),(0,2),(0,-2)):
                assert t.ray_cast(v+Vector((dx,-4.05,dz)),Vector((0,-1,0)),50)[0] is None,(screw.name,item.name)
    old=[objs[n] for n in ("Holeň | zadní díl pláště","Holeň | odnímatelné přední víko",
         "Plášť X+ | boční víko","Plášť X+ | vnitřní díl s okny",
         "Pouzdro | vedení lišty a objímka holeně","Výsuvná lišta | 5 děr a oko kotníku")]
    cableparts=[o for o in objs if o.type=="MESH" and o.name.startswith(("Kanál 03","Kanál 05","Objímka vedení","Polstrování pásu |","Koleno IKO |","Šroub víka M3 | dolní","Svěrný šroub M4 | dolní","A | stehenní nosník"))]
    failures=set()
    def flag(a,b):failures.add((a,b))
    alternate=15 if s.get("Fyzické dorazy X+") else -15
    for ha,ka in ((0,0),(alternate,0),(60,0),(0,30),(0,60),(0,90),(60,90),(alternate,90)):
        hip["Úhel"]=ha;knee["Úhel"]=ka;hip.update_tag();knee.update_tag();bpy.context.view_layer.update()
        fixed=[(o.name,geo["geometry"](o)) for o in old+cableparts]
        fixed.extend((o.name,geo["cable_surface"](o)) for o in objs if o.name.startswith(("Signál 03","Signál 05")))
        for obj in up+lower+low+jaws+proximal+near_jaws+[pad]:
            t=geo["geometry"](obj)
            for name,other in fixed:
                # The removable liner rests on the web.
                if "Polstrování" in name and "textil" in obj.name:continue
                if t.overlap(other):flag(obj.name,name)
        against=[(o.name,geo["geometry"](o)) for o in low+jaws+lower+up if o.type=="MESH"]
        for new in proximal+near_jaws+[pad]:
            t=geo["geometry"](new)
            for name,existing in against:
                if t.overlap(existing):flag(new.name,name)
        for new in proximal:
            if geo["geometry"](new).overlap(geo["geometry"](pad)):flag(new.name,pad.name)
    hip["Úhel"]=0;knee["Úhel"]=0;hip.update_tag();knee.update_tag();bpy.context.view_layer.update()
    for angle in range(0,91,5):
        knee["Úhel"]=angle;knee.update_tag();bpy.context.view_layer.update()
        comparison=[(o.name,geo["geometry"](o)) for o in up+lower+cableparts]
        comparison.extend((o.name,geo["cable_surface"](o)) for o in objs if o.name.startswith(("Signál 03","Signál 04","Signál 05")))
        for obj in proximal+near_jaws+[pad]:
            t=geo["geometry"](obj)
            for name,other in comparison:
                if t.overlap(other):flag(obj.name+" koleno "+str(angle),name)
    knee["Úhel"]=0;knee.update_tag();bpy.context.view_layer.update()
    ankle=objs["Kotník X+ | nastavení délky"]
    for pos in range(5):
        ankle["Poloha"]=pos;ankle.update_tag();bpy.context.view_layer.update()
        slide=geo["geometry"](objs["Výsuvná lišta | 5 děr a oko kotníku"])
        for part in low+jaws+proximal+near_jaws+[pad]:
            if slide.overlap(geo["geometry"](part)):flag(part.name,"posuv kotníku")
    ankle["Poloha"]=2;ankle.update_tag();bpy.context.view_layer.update()
    for ctrl,which,shells in ((ctl,low,old[:2]),(below,proximal,old[:2]),(thigh,up,old[2:4]),(thigh,lower,old[2:4])):
        tag="dolní" if which is lower else "horní"
        support=(jaws if ctrl==ctl else near_jaws) if ctrl!=thigh else [o for o in objs if o.name.startswith("Objímka stehna | "+tag)]
        for step in (0,.05,.1,.14,.18,.2,.21,.24,.3,.38,.55,.65,.75,.83,.92,1):
            ctrl["Rozložení"]=step;ctrl.update_tag();bpy.context.view_layer.update()
            for obj in which:
                if "textil" in obj.name:continue
                t=geo["geometry"](obj)
                for other in shells:
                    if t.overlap(geo["geometry"](other)):flag(obj.name+" servis",other.name)
                if which is lower:
                    for other in obstacles:
                        if other.name.startswith(("Šroub víka M3","Svěrný šroub M4","A | stehenní nosník")):
                            if t.overlap(geo["geometry"](other)):flag(obj.name+" servis",other.name)
                if "přípoj M4" not in obj.name:
                    # The backing ear seats on a plane of the fixed tongue.
                    # Check for penetrations beyond that surface using a 0.02 mm withdrawal.
                    tested=geo["geometry"](obj,Matrix.Translation((0,-.00002,0))@obj.matrix_world)
                    for other in support:
                        if tested.overlap(geo["geometry"](other)):flag(obj.name+" proti objímce",other.name)
        inner=next(o for o in which if "hladká vnitřní deska" in o.name)
        assert abs(inner.location.x+.012)<.00001
        assert all(abs(o.location.x-.016)<.00001 for o in which if " | M3 " in o.name)
        # Accessible from the lateral side after removal of the cassette,
        # with the M3s still on their seats.
        ctrl["Rozložení"]=.65;ctrl.update_tag();bpy.context.view_layer.update()
        # Check a 20 mm long axis and four radial samples of a Ø4 tool stem.
        for screw in [o for o in which if " | M3 " in o.name]:
            toolspace=(orient.matrix_world if orient and which is up else Matrix.Identity(4))
            to_local=toolspace.inverted()
            pts=[1000*((to_local@screw.matrix_world)@v.co) for v in screw.data.vertices]
            head=max(p.x for p in pts)
            y=(min(p.y for p in pts)+max(p.y for p in pts))/2
            z=(min(p.z for p in pts)+max(p.z for p in pts))/2
            for other in which+shells+support:
                if other==screw or "textil" in other.name:continue
                body=geo["geometry"](other,to_local@other.matrix_world)
                for dy,dz in ((0,0),(2,0),(-2,0),(0,2),(0,-2)):
                    if body.ray_cast(Vector((head+.02,y+dy,z+dz)),Vector((1,0,0)),20)[0] is not None:
                        flag(screw.name+" nástroj",other.name)
        if ctrl!=thigh:
            for cover,direction in zip(shells,(1,-1)):
                for dy in (1,4,8,15,30,55,80):
                    mat=Matrix.Translation((0,direction*dy/1000,0))@cover.matrix_world
                    body=geo["geometry"](cover,mat)
                    for part in jaws+near_jaws:
                        if body.overlap(geo["geometry"](part)):
                            flag(cover.name+" sejmutí "+str(dy),part.name)
        ctrl["Rozložení"]=0;ctrl.update_tag();bpy.context.view_layer.update()
    for issue in sorted(failures):print("PRUNIK",issue)
    assert not failures,failures
    print("Čtyři upínky, 8 postojů, podkolenní pás při 19 úhlech, rozložení a vysunutí holenních krytů ověřeno.")


if __name__=="__main__":
    run()
