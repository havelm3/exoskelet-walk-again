"""Spustit v Blenderu nad nosne-klouby-porovnani.blend."""
from math import cos, pi, radians, sin

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree


def tree(mesh,transform):
    mesh.calc_loop_triangles()
    return BVHTree.FromPolygons([1000*(transform@v.co) for v in mesh.vertices],
                                [f.vertices[:] for f in mesh.loop_triangles],all_triangles=True)


def curves_and_covers(ref):
    bpy.context.window.scene=ref
    dg=bpy.context.evaluated_depsgraph_get()
    out={}
    for obj in ref.objects:
        if obj.name.startswith("Signál ") or "plný kryt pohonu" in obj.name or "vnější kryt oblouku" in obj.name:
            ev=obj.evaluated_get(dg); mesh=ev.to_mesh()
            out[obj.name]=tree(mesh,obj.matrix_world)
            ev.to_mesh_clear()
    return out


def closed(obj):
    bm=bmesh.new();bm.from_mesh(obj.data)
    bad=sum(not e.is_manifold for e in bm.edges);bm.free()
    assert not bad,(obj.name,bad)


def check():
    ref=bpy.data.scenes["0 | Výchozí sestava, kryty a kabely"]
    master=curves_and_covers(ref)
    for kind,scname in (("A","A | Křížové ložisko IKO"),("B","B | Čep ve vidlici")):
        scene=bpy.data.scenes[scname]
        bpy.context.window.scene=scene;bpy.context.view_layer.update()
        for joint,old in (("kyčel","kyčle"),("koleno","kolene")):
            tag=f"{kind} {joint} | "
            c=next(c for c in scene.collection.children if c.name.startswith(tag))
            root=c.objects[tag+"osa a rozpad"]
            original=ref.objects[f"Počátek CAD a osa {old} X+"]
            assert (root.matrix_world.translation-original.matrix_world.translation).length<1e-6
            motor=c.objects[tag+"AKE90-8 | originální STEP"]
            inv=root.matrix_world.inverted()
            meshes=[(o,o.matrix_world) for o in c.objects if o.type=="MESH"]
            for o,_ in meshes: closed(o)
            meshes.extend((o,motor.matrix_world@o.matrix_world) for o in motor.instance_collection.all_objects if o.type=="MESH")
            bounds=[]
            for obj,matrix in meshes:
                local=inv@matrix
                bounds.extend(1000*(local@Vector(pt)) for pt in obj.bound_box)
            lo,hi=min(v.x for v in bounds),max(v.x for v in bounds)
            base=42 if kind=="A" else 50
            assert abs(lo-(6 if kind=="A" else 1.5))<.01 and abs(hi-(base+64.5))<.01,(lo,hi)
            hub=c.objects[tag+"motorový náboj 6× M5"]; plate=c.objects[tag+"reakční deska skříně AKE90"]
            for obj,r,n,d,phase in ((hub,20,6,5.5,radians(.707311571)),(plate,36.75,8,4.5,0)):
                for i in range(n):
                    a=i*2*pi/n+phase
                    y=(-1 if n==6 else 1)*r*cos(a);z=r*sin(a)
                    for dy,want_hit in ((0,False),(d/2-.14,False),(d/2+.24,True)):
                        hit=obj.ray_cast(Vector((base+25,y+dy,z))/1000,Vector((-1,0,0)))[0]
                        assert hit==want_hit,(obj.name,i,dy)
            disk=c.objects[tag+"Oldham plovoucí disk"]
            driven=(c.objects[tag+"unášeč vnitřního kroužku a výstupní rameno"] if kind=="A"
                    else c.objects[tag+"hnaný náboj s příčným kamenem"])
            fixed=tree(driven.data,driven.matrix_world)
            for dy in (-.75,0,.75):
                for dz in (-.75,0,.75):
                    diskpos=Matrix.Translation((0,0,dz/1000))@disk.matrix_world
                    hubpos=Matrix.Translation((0,dy/1000,dz/1000))@hub.matrix_world
                    floating=tree(disk.data,diskpos)
                    assert not floating.overlap(fixed) and not floating.overlap(tree(hub.data,hubpos)), (kind,dy,dz)
            moving=driven if kind=="A" else c.objects[tag+"středové oko s ramenem"]
            stationary=[o for o in c.objects if o.type=="MESH" and
                        (o.parent.name==tag+"sestavení 1" or "pevný vnější kroužek" in o.name or
                         "reakční deska" in o.name or "vnější kroužek M5" in o.name)]
            fixed_trees={o.name:tree(o.data,o.matrix_world) for o in stationary}
            for angle in ((-15,0,15,30,45,60) if joint=="kyčel" else (0,15,30,45,60,75,90)):
                pivot=root.matrix_world@Matrix.Rotation(radians(angle),4,"X")@inv
                m=tree(moving.data,pivot@moving.matrix_world)
                assert not any(m.overlap(other) for other in fixed_trees.values()),(kind,joint,angle)
            intersections=set()
            for o,matrix in meshes:
                model=tree(o.data,matrix)
                for name,existing in master.items():
                    if model.overlap(existing): intersections.add(name)
            root["Rozpad"]=1.;root.update_tag();bpy.context.view_layer.update()
            assert abs((inv@motor.matrix_world.translation).x*1000-(base+32+138))<.01
            root["Rozpad"]=0.;root.update_tag();bpy.context.view_layer.update()
            print(f"{kind} {joint}: X {lo:.1f}..{hi:.1f}, šířka {hi-lo:.1f} mm; kolize s původní zástavbou:", sorted(intersections))


if __name__=="__main__":
    check()
