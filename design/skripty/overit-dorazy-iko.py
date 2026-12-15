"""Kontrola skutečných sítí dorazů v uloženém modelu. Souřadnice v mm."""
from math import cos,sin,radians,degrees
from pathlib import Path
from runpy import run_path

import bpy
import bmesh
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree

DIR=Path(__file__).resolve().parent.parent
geo=run_path(str(DIR/"skripty/overit-senzorovou-vlozku.py"))
setup=run_path(str(DIR/"skripty/dorazy_iko.py"))


def pose(root,q):
    root["Úhel"]=q
    root.update_tag()
    bpy.context.view_layer.update()


def at(x,r,a):
    return Vector((x,r*sin(radians(a)),-r*cos(radians(a))))


def sector(x0,x1,r0,r1,first,last):
    rings=[]
    steps=max(8,int((last-first)/2)+1)
    for i in range(steps+1):
        a=first+(last-first)*i/steps
        rings.extend(at(x,r,a) for x,r in ((x0,r0),(x1,r0),(x1,r1),(x0,r1)))
    faces=[[0,1,2,3],list(range(steps*4,steps*4+4))]
    for i in range(steps):
        for j in range(4):
            v=i*4+j;w=i*4+(j+1)%4
            faces.append([v,w,w+4,v+4])
    return BVHTree.FromPolygons(rings,faces)


def surroundings(s,fixed,stat,dist,angle,sign,limit):
    """Check added volumes against nearby meshes, linked CAD and sensor wires."""
    volumes=[]
    half=setup["HALF_FINGER"]
    for q,p in ((0,-sign),(limit,sign)):
        face=angle+sign*q+p*half
        low,high=sorted((face,face+p*10))
        volumes.extend((sector(6.4,32.4,60.9,69.5,low,high),
                        sector(29.4,34,58.4,69.5,low+.04,high-.04)))
    candidates=[]
    for o in s.objects:
        if o in (stat,dist) or o.hide_get():continue
        if o.instance_type=="COLLECTION" and "AKE90" in o.name:
            candidates.extend((o,part) for part in o.instance_collection.all_objects if part.type=="MESH")
        elif o.type=="MESH" or o.name.startswith("Signál "):
            candidates.append((o,None))
    cached={}
    close=False
    for q in sorted({0,.25,limit-.25,limit,*range(1,limit,2)}):
        pose(fixed,q)
        theta=angle+sign*q
        finger=sector(6.5,12.8,37.5,68.5,theta-half,theta+half)
        world=fixed.matrix_world.inverted()
        for o,part in candidates:
            item=part if part else o
            mat=world@o.matrix_world
            if part:mat=mat@part.matrix_world
            corners=[1000*(mat@Vector(p)) for p in item.bound_box]
            lo=[min(p[i] for p in corners) for i in range(3)]
            hi=[max(p[i] for p in corners) for i in range(3)]
            if hi[0]<6.3 or lo[0]>34.1 or any(hi[i]<-70 or lo[i]>70 for i in (1,2)):continue
            if item.type=="CURVE":
                ev=item.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh()
                tree=BVHTree.FromPolygons([1000*(mat@v.co) for v in m.vertices],[p.vertices[:] for p in m.polygons])
                ev.to_mesh_clear()
            else:
                key=(item.name,tuple(round(c,7) for row in mat for c in row))
                if key not in cached:cached[key]=geo["geometry"](item,mat)
                tree=cached[key]
            for added in (*volumes,finger):
                assert not added.overlap(tree),(fixed.name,q,item.name,"okolí dorazu")
                close=True
        # Bound cache growth for moving parts in the dense angular sweep.
        if len(cached)>160:cached.clear()
    assert close
    pose(fixed,0)


def run():
    s=bpy.context.scene
    assert s.get("Fyzické dorazy X+")
    for member in setup["MEMBERS"]:
        bm=bmesh.new();bm.from_mesh(s.objects[member].data)
        assert all(e.is_manifold for e in bm.edges),member
        bm.free()
    for i,(tag,a,sign,limit) in enumerate(setup["STATIONS"]):
        fixed,rot=(s.objects[tag+" IKO | "+t] for t in ("pevná osa","pohyb"))
        curve=s.objects["Signál "+("06" if i==0 else "04")+" | vratná smyčka "+tag]
        stat,dist=(s.objects[n] for n in setup["MEMBERS"][i:i+2])
        ui=fixed.id_properties_ui("Úhel").as_dict()
        assert ui["min"]==0 and ui["max"]==limit
        def body(o,extra=None):
            mat=fixed.matrix_world.inverted()@o.matrix_world
            return geo["geometry"](o,extra@mat if extra is not None else mat)
        for endpoint,invalid in ((0,-12),(limit,limit+17)):
            pose(fixed,endpoint)
            data=[p.co.copy() for p in curve.data.splines[0].points]
            pose(fixed,invalid)
            rel=fixed.matrix_world.inverted()@rot.matrix_world
            assert abs(degrees(rel.to_euler().x)-sign*endpoint)<.001
            assert max((p.co-v).length for p,v in zip(curve.data.splines[0].points,data))<1e-8
        st=body(stat)
        for endpoint,polarity in ((0,-sign),(limit,sign)):
            pose(fixed,endpoint)
            tip=body(dist)
            face=a+sign*endpoint+polarity*setup["HALF_FINGER"]
            normal=polarity*Vector((0,cos(radians(face)),sin(radians(face))))
            for x in (7.2,9.5,12.1):
                for r in (62,65,67.5):
                    contact=at(x,r,face)
                    for target,direction in ((st,normal),(tip,-normal)):
                        hit=target.ray_cast(contact-.5*direction,direction,1)[0]
                        assert hit is not None and (hit-contact).length<.003,(tag,endpoint,contact,hit)
            # Both body meshes would occupy common volume past this actual face.
            over=Matrix.Rotation(radians(polarity*.5),4,'X')
            assert body(dist,over).overlap(st),(tag,"virtuální přejezd",endpoint)
        for q in sorted({.25,limit-.25,*range(1,limit)}):
            pose(fixed,q)
            assert not body(dist).overlap(st),(tag,"ramena",q)
        pose(fixed,0)
        surroundings(s,fixed,stat,dist,a,sign,limit)
        print(tag,"0 až",limit,"°; oba kontakty, čtvrt stupně před dorazem a půl stupně za ním ověřeno.")


if __name__=="__main__":
    run()
