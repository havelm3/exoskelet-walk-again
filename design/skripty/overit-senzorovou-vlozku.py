"""Kontrola zástavby na otevřené osazené sestavě v Blenderu (mm ve výstupu)."""
from math import radians

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def points(obj):
    return [1000*(obj.matrix_world @ p.co.xyz) for p in obj.data.splines[0].points]


def geometry(obj, matrix=None):
    mesh=obj.data
    mesh.calc_loop_triangles()
    matrix=obj.matrix_world if matrix is None else matrix
    return BVHTree.FromPolygons([1000*(matrix@v.co) for v in mesh.vertices],
                                [f.vertices[:] for f in mesh.loop_triangles],all_triangles=True)


def inside(tree,p):
    """Majority-ray parity away from the boundary; units in the BVH are mm."""
    votes=0
    for angle in ((.8,.29,.51),(-.36,.71,.64),(.17,-.87,.46)):
        direction=Vector(angle).normalized()
        start=p.copy()
        count=0
        while True:
            hit=tree.ray_cast(start,direction)[0]
            if hit is None: break
            start=hit+direction*.002
            count+=1
            if count>150:
                raise ValueError("Chyba při kontrole průchodu uzavřenou sítí.")
        votes+=count%2
    return votes>=2


def cable_surface(obj):
    dg=bpy.context.evaluated_depsgraph_get()
    evaluated=obj.evaluated_get(dg)
    mesh=evaluated.to_mesh()
    mesh.calc_loop_triangles()
    tree=BVHTree.FromPolygons([1000*(obj.matrix_world@v.co) for v in mesh.vertices],
                              [f.vertices[:] for f in mesh.loop_triangles],all_triangles=True)
    evaluated.to_mesh_clear()
    return tree


def run(ankle_only=False):
    s=bpy.context.scene
    s.frame_set(1)
    objs=s.objects
    module=bpy.data.collections["X+ | chodidlo a chráněná senzorová sběrnice"]
    curves=sorted((o for o in module.objects if o.name.startswith("Signál ")),key=lambda o:o.name)
    assert len(curves)==7
    zones=[o for o in module.objects if o.name.startswith("Tlaková zóna ")]
    assert sorted(o["Kanál"] for o in zones)==list(range(1,17))
    for o in module.objects:
        if o.type=="MESH":
            mesh=bmesh.new();mesh.from_mesh(o.data)
            assert mesh.faces and all(e.is_manifold for e in mesh.edges), o.name
            mesh.free()

    insert=objs["Vložka X+ | vyjímatelný nosič"]
    shoe=geometry(objs["Obuv | orientační obálka"])
    plate=geometry(objs["Opora obuvi | pracovní deska 250 × 98"])
    for o in (*zones,insert):
        body=geometry(o)
        assert not plate.overlap(body) and not shoe.overlap(body),o.name
    for i,zone in enumerate(zones):
        assert not any(geometry(zone).overlap(geometry(other)) for other in zones[i+1:])
        assert not geometry(insert).overlap(geometry(zone)),zone.name
    ribbon=geometry(objs["FPC 16 zón | plochý vývod"])
    for solid in (shoe,plate,geometry(objs["Patní miska | boční vedení obuvi"]),
                  geometry(objs["FPC | krycí průchodka obuvi"])):
        assert not ribbon.overlap(solid)

    ankle=objs["Kotník X+ | nastavení délky"]
    hinge=objs["Kotník X+ | osa pasivního kloubu"]
    lengths=[]
    gaps=[]
    ankle_gap=1000
    for index in range(5):
        ankle["Poloha"]=index
        ankle.update_tag()
        for alpha in (-10,0,10):
            hinge.rotation_euler.x=radians(alpha)
            bpy.context.view_layer.update()
            paths=[points(o) for o in curves]
            gaps.extend((a[-1]-b[0]).length for a,b in zip(paths,paths[1:]))
            bend=paths[1]
            lengths.append(sum((a-b).length for a,b in zip(bend,bend[1:])))
            foot_surface=cable_surface(curves[0])
            for name in ("Obuv | orientační obálka","Patní třmen | vidlice a ohnuté rameno",
                         "Pata | skříň ADC a IMU | vana","Pata | skříň ADC a IMU | víko",
                         "Kotník | posuvná clona s průchodkou","Kotník | kryt kompenzační smyčky | vana"):
                assert not foot_surface.overlap(geometry(objs[name])),(index,alpha,name)
            for name in ("Pouzdro | vedení lišty a objímka holeně","Výsuvná lišta | 5 děr a oko kotníku",
                         "Patní třmen | vidlice a ohnuté rameno","Kotník | hlava čepu",
                         "Kotník | průběžný čep Ø8","Kotník | kryt kompenzační smyčky | vana",
                         "Kotník | kryt kompenzační smyčky | víko"):
                solid=geometry(objs[name])
                for a,b in zip(bend,bend[1:]):
                    for j in range(9):
                        sample=a.lerp(b,j/8)
                        d=solid.find_nearest(sample)[3]
                        ankle_gap=min(ankle_gap,d-1.35)
                        assert d>1.35,(index,alpha,name,d)
                assert not inside(solid,bend[len(bend)//2]),(index,alpha,name)
    assert max(gaps)<0.002, max(gaps)
    assert max(lengths)-min(lengths)<0.02,lengths
    hinge.rotation_euler.x=0; ankle["Poloha"]=2;ankle.update_tag();bpy.context.view_layer.update()
    if ankle_only:
        print(f"Kotník 15 poloh, mezera {ankle_gap:.2f} mm, délka {min(lengths):.2f}–{max(lengths):.2f} mm.")
        return
    static={o.name:geometry(o) for o in s.objects if o.type=="MESH" and
            (o.name.startswith(("Plášť X+","Objímka stehna |","Svěrný šroub M4","Výstupní adaptér","Pevná příruba",
                                "Stehenní spojka X+","Holenní spojka X+","Holeň | zadní díl","Holeň | odnímatelné",
                                "Koleno X+ | Výstupní","Koleno X+ | Pevná","Hlava M","Koleno X+ | Hlava M"))
             or "plný kryt pohonu" in o.name or "servisní víko pohonu" in o.name
             or o.name=="Pánev")}
    closed_names=set(static)-{"Pánev"}
    for joint in ("kyčle","kolene"):
        mount=objs[f"Počátek CAD a osa {joint} X+"]
        inst=next(o for o in mount.children if o.instance_type=="COLLECTION")
        for part in inst.instance_collection.all_objects:
            if part.type=="MESH":
                static[joint+part.name]=geometry(part,inst.matrix_world@part.matrix_world)
    static_gap=1000
    for curve in curves[2:]:
        path=points(curve)
        sheath=cable_surface(curve)
        for obj in module.objects:
            if obj.type=="MESH" and (obj.name.startswith("Kanál ") or "vnější kryt oblouku" in obj.name):
                assert not sheath.overlap(geometry(obj)),(curve.name,obj.name)
        for a,b in zip(path,path[1:]):
            count=max(1,int((b-a).length/2)+1)
            for j in range(count):
                p=a.lerp(b,j/count)
                for name,solid in static.items():
                    near,normal,_,distance=solid.find_nearest(p)
                    d=distance-1.35
                    assert d>0,(curve.name,name,p,d)
                    if name in closed_names and (p-near).dot(normal)<0:
                        assert not inside(solid,p),("uvnitř",curve.name,name,p)
                    static_gap=min(static_gap,d)
    ctrl=objs["Senzory X+ | inspekce vedení"]
    for opened in (True,False):
        ctrl["Otevřít kryty"]=opened;ctrl.update_tag();bpy.context.view_layer.update()
        assert objs["Obuv | orientační obálka"].hide_viewport==opened
        assert all(not o.hide_viewport for o in curves)
    print(f"16 zón; rozdíl konců max. {max(gaps):.4f} mm, délka smyčky {min(lengths):.2f}–{max(lengths):.2f} mm,"
          f" mezera k testovaným dílům kotníku {ankle_gap:.2f} mm, pevné trasy {static_gap:.2f} mm.")


if __name__=="__main__":
    if bpy.context.scene.get("Integrace IKO"):
        from pathlib import Path
        from runpy import run_path
        run_path(str(Path(__file__).with_name("overit-iko-integraci.py")))["run"]()
    else:
        run()
