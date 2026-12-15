"""Kontroly na skutečné znovuotevřené sestavě. Výstup v mm."""
from pathlib import Path
from math import atan2,degrees,hypot
from runpy import run_path
import bpy
from mathutils import Vector,Matrix


DIR=Path(__file__).resolve().parent.parent
geo=run_path(str(DIR/"skripty/overit-senzorovou-vlozku.py"))


def bounds(coords):
    return tuple((min(p[i] for p in coords),max(p[i] for p in coords)) for i in range(3))


def overlap_bounds(a,b,margin=0):
    return all(a0-margin<=b1 and b0-margin<=a1 for (a0,a1),(b0,b1) in zip(a,b))


def cassette(curve,control,step_range,limits,offset=0):
    """Containment check on the evaluated local centreline, including the wire radius."""
    for angle in step_range:
        control["Úhel"]=angle
        control.update_tag()
        bpy.context.view_layer.update()
        for node in curve.data.splines[0].points:
            x,y,z=node.co.xyz*1000
            r=hypot(y,z)
            a=degrees(atan2(y,-z))
            if a<limits[0]: a+=360
            # Width of the centreline envelope relative to the inner faces.
            assert 32+1.35<r<62.9-1.35 and 109+offset+1.35<x<116.2+offset-1.35,(angle,r,x)
            assert limits[0]+3<a<limits[1]-3,(angle,a)
    control["Úhel"]=0
    control.update_tag()
    bpy.context.view_layer.update()


def dimensions(root,offset=0):
    collection=bpy.data.collections["X+ | chodidlo a chráněná senzorová sběrnice"]
    tag=root.name.split("|")[0]+"| "
    inv=root.matrix_world.inverted()
    vertices=[]
    radial_leads=[]
    for obj in collection.objects:
        if obj.type!="MESH" or not obj.name.startswith((tag,"Kanál ")):continue
        mat=inv@obj.matrix_world
        local=[1000*(mat@v.co) for v in obj.data.vertices]
        if obj.name.startswith(tag):
            vertices.extend(local)
            continue
        # Section through the body of the motor at X74, excluding the other
        # joint and longitudinal runs. Both the entering and leaving ducts count.
        for edge in obj.data.edges:
            a,b=(local[i] for i in edge.vertices)
            if min(a.x,b.x)<74+offset<max(a.x,b.x):
                p=a.lerp(b,(74+offset-a.x)/(b.x-a.x))
                r=hypot(p.y,p.z)
                if r<125:radial_leads.append(r)
    xyz=bounds(vertices)
    radius=max(hypot(p.y,p.z) for p in vertices)
    print(tag,"ROZSAH XYZ",xyz,"R krytu",radius,"R vedení na X",74+offset,max(radial_leads))
    assert abs(radius-66.4)<.02 and abs(xyz[0][1]-117.4-offset)<.02 and max(radial_leads)<85


def run():
    objs=bpy.context.scene.objects
    assert bpy.context.scene.get("Integrace IKO")
    geo["run"](ankle_only=True)
    curves=sorted((o for o in objs if o.name.startswith("Signál ")),key=lambda o:o.name)
    hip,knee=(objs[n+" IKO | pevná osa"] for n in ("Kyčel","Koleno"))
    low=bpy.context.scene.get("Přímý nosič",False)
    offset=-25 if low else 0
    dimensions(hip,offset)
    dimensions(knee,offset)
    stops=bpy.context.scene.get("Fyzické dorazy X+",False)
    cassette(curves[5],hip,range(0 if stops else -15,61),(-34,208),offset)
    cassette(curves[3],knee,range(91),(26,219),offset)
    failures=set()
    lengths=[[],[]]
    worst=0
    def collision(label,other,pose):
        pair=(label,other)
        if pair not in failures:
            print("PRUNIK",pose,*pair,flush=True)
            failures.add(pair)
    alternate=15 if stops else -15
    for ha,ka in ((0,0),(alternate,0),(0,30),(0,60),(0,90),(30,0),(60,0),(30,60),(60,90),(alternate,90)):
        pose=(ha,ka)
        for ctl,val in ((hip,ha),(knee,ka)):
            ctl["Úhel"]=val
            ctl.update_tag()
        bpy.context.view_layer.update()
        paths=[geo["points"](o) for o in curves]
        worst=max(worst,max((a[-1]-b[0]).length for a,b in zip(paths,paths[1:])))
        for i,k in enumerate((3,5)):
            path=paths[k]
            lengths[i].append(sum((a-b).length for a,b in zip(path,path[1:])))
        solids={}
        def add(name,obj,matrix):
            box=bounds([1000*(matrix@Vector(p)) for p in obj.bound_box])
            solids[name]=(box,obj,matrix)
        for obj in objs:
            n=obj.name
            if obj.instance_type=="COLLECTION" and "IKO | AKE90" in n:
                for part in obj.instance_collection.all_objects:
                    if part.type=="MESH": add(n+part.name,part,obj.matrix_world@part.matrix_world)
            if obj.type!="MESH" or obj.hide_get():continue
            if ("IKO |" in n or n.startswith(("A |","Plášť X+","Objímka stehna","Holenní spojka",
               "Holeň |","Pánev","Kanál ","Svěrný šroub","Šroub víka","Popruh |","Výstelka |","Horní konzola","Objímka vedení",
               "Podkolenní upínka |","Pod kolenem |"))
               or n=="Přední opěra a holenní manžeta | X+"):
                add(n,obj,obj.matrix_world)
        trees={}
        def tree(n):
            if n not in trees:
                _,obj,matrix=solids[n]
                trees[n]=geo["geometry"](obj,matrix)
            return trees[n]
        hardware=[n for n in solids if not any(w in n for w in
                  ("plášť","clona","mezikruží","vložka pláště","stěna kabelu","lem ","čelo","víko kabelu","Kanál ","Plášť X+","Holeň |"))]
        guards=[n for n in solids if n not in hardware]
        for curve,path in zip(curves[2:],paths[2:]):
            box=bounds(path)
            surface=geo["cable_surface"](curve)
            for n,(sbox,obj,mat) in solids.items():
                if not overlap_bounds(box,sbox,1.35):continue
                body=tree(n)
                if surface.overlap(body) or (n not in ("Pánev","Přední opěra a holenní manžeta | X+") and geo["inside"](body,path[len(path)//2])):
                    # The bus plug is the intentional conductive termination.
                    if "zásuvka datové" not in n:collision(curve.name,n,pose)
        for n in guards:
            for other in hardware:
                if not overlap_bounds(solids[n][0],solids[other][0]):continue
                if n.endswith("zadní mezikruží kabelu") and other==n.split("|")[0]+"| reakční deska skříně AKE90":
                    # The ends of the two cassette columns intentionally seat on
                    # the outer plate at X64. Only the common plane may coincide.
                    root=hip if n.startswith("Kyčel") else knee
                    inv=root.matrix_world.inverted()
                    extrema=[]
                    for part_name in (n,other):
                        _,part,matrix=solids[part_name]
                        extrema.append([1000*((inv@matrix)@v.co).x for v in part.data.vertices])
                    assert abs(min(extrema[0])-max(extrema[1]))<.002
                    continue
                if low and n.endswith("zadní mezikruží kabelu"):
                    root=hip if n.startswith("Kyčel") else knee
                    carrier=("A | napojení na tuhou pánevní výztuhu" if root==hip
                             else "A | stehenní nosník mezi oběma klouby")
                    if other==carrier:
                        # The common carrier also contains the long limb. Verify
                        # every overlapping rear-tray triangle is at a column tip.
                        inv=root.matrix_world.inverted()
                        _,tray,matrix=solids[n]
                        for tri,_ in tree(n).overlap(tree(other)):
                            ends=[1000*((inv@matrix)@tray.data.vertices[i].co).x
                                  for i in tray.data.loop_triangles[tri].vertices]
                            assert abs(min(ends)-39)<.003,(pose,n,ends)
                        continue
                # Deliberate fixed mating surfaces of the original cuff/foot design.
                if n.startswith(("Holeň |","Plášť X+")) and not ("IKO |" in other or other.startswith("A |") or "Holenní spojka" in other):continue
                if n.startswith("Kanál 07") and ("skříň senzorového" in other or "zásuvka datové" in other):continue
                if tree(n).overlap(tree(other)):collision(n,other,pose)
        # Cable guards vs cuffs, housing vs adjacent link covers, and moving duct
        # vs stationary motor shell. Same-piece mating faces are intentionally omitted.
        joint_guards=[n for n in guards if "IKO |" in n]
        checkables=[n for n in guards if n.startswith(("Kanál ","Plášť X+","Holeň |"))]
        for n in checkables:
            for other in joint_guards:
                if overlap_bounds(solids[n][0],solids[other][0]) and tree(n).overlap(tree(other)):
                    collision(n,other,pose)
        for n in [q for q in joint_guards if "clona" in q]:
            for other in [q for q in joint_guards if q!=n and q.split("|")[0]==n.split("|")[0]]:
                if overlap_bounds(solids[n][0],solids[other][0]) and tree(n).overlap(tree(other)):
                    collision(n,other,pose)
        for n in [n for n in guards if n.startswith("Kanál ")]:
            for other in [q for q in guards if q.startswith(("Plášť X+","Holeň |"))]:
                if overlap_bounds(solids[n][0],solids[other][0]) and tree(n).overlap(tree(other)):
                    collision(n,other,pose)
        if pose==(0,0):
            # Thigh lid and cable chamber lids travel on straight independent axes.
            for name in ("Plášť X+ | boční víko","Plášť X+ | vnitřní díl s okny",
                         "Kyčel IKO | odnímatelné víko kabelu","Koleno IKO | odnímatelné víko kabelu"):
                obj=objs[name]
                sign=-1 if "vnitřní díl" in name else 1
                rails=[n for n in solids if n!=name and (n.startswith(("Kanál ","A |","Holenní spojka")) or
                       n in joint_guards or ("IKO |" in n and "AKE90" in n))]
                sideways=bpy.context.scene.get("Přepracované stehno X+") and sign<0
                for step in (1,5,10,20,35,55,75 if sideways else 85):
                    mat=Matrix.Translation((-.0012,step/1000,0) if sideways else (sign*step/1000,0,0))@obj.matrix_world
                    moving=geo["geometry"](obj,mat)
                    for other in rails:
                        if moving.overlap(tree(other)):
                            collision(name+" vysunutí "+str(step),other,pose)
        print("POLOHA",pose,flush=True)
    print("SPOJE",worst,"DÉLKY",[(min(v),max(v)) for v in lengths],"KOLIZE",len(failures),flush=True)
    assert worst<.006 and all(max(v)-min(v)<.20 for v in lengths) and not failures


if __name__=="__main__":
    run()
