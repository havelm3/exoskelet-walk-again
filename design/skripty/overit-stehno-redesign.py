"""Ověření geometrie a nezávislé obsluhy přepracovaného stehna po otevření studie."""
from pathlib import Path
from runpy import run_path
import bmesh
import bpy
from mathutils import Matrix,Vector

DIR=Path(__file__).resolve().parent.parent
design=run_path(str(DIR/"skripty/stehno-redesign.py"))
geo=run_path(str(DIR/"skripty/overit-senzorovou-vlozku.py"))
bvh=geo["geometry"]

def set_value(obj,key,value):
    obj[key]=value;obj.update_tag();bpy.context.view_layer.update()

def connected(obj):
    m=bmesh.new();m.from_mesh(obj.data)
    remaining=set(m.verts);count=0
    while remaining:
        count+=1;todo=[remaining.pop()]
        while todo:
            v=todo.pop()
            for e in v.link_edges:
                w=e.other_vert(v)
                if w in remaining:remaining.remove(w);todo.append(w)
    bad=sum(not e.is_manifold for e in m.edges);m.free()
    assert count==1 and not bad,(obj.name,count,bad)

def run():
    s=bpy.context.scene
    assert s.get("Přepracované stehno X+")
    objs=s.objects;root=objs[design["ROOT"]];frame=objs[design["FRAME"]]
    beam=objs[design["BEAM"]]
    shells=[objs[n] for n in ("Plášť X+ | boční víko","Plášť X+ | vnitřní díl s okny")]
    assert root["Rozložení"]==0 and root["Víka"]==0
    groups=[run_path(str(DIR/"skripty/overit-pasove-upinky.py"))["verify_pack"](tag,frame) for tag,*_ in design["STATIONS"]]
    hardware=[o for group in groups for o in group if "textil" not in o.name]
    for o in [beam,*shells,*hardware]:connected(o)
    bt=bvh(beam)
    for z in range(578,723):
        y=design["sy"](z)+9.5
        a=bt.ray_cast(Vector((208,y,z)),Vector((1,0,0)),23)[0]
        b=bt.ray_cast(Vector((230,y,z)),Vector((-1,0,0)),23)[0]
        assert a is not None and b is not None and abs(a.x-216)<.005 and abs(b.x-224)<.005,(z,a,b)
    for tag,ex,ey,z in design["STATIONS"]:
        back=bvh(objs[tag+" | vnější nosná deska"])
        for dz in (-4.5,4.5):
            pos=Vector((215.9,ey,z+dz))
            assert bt.ray_cast(pos,Vector((1,0,0)),9)[0] is None
            hit=back.ray_cast(pos+Vector((.4,0,0)),Vector((-1,0,0)),20)[0]
            assert hit is not None and abs(hit.x-204.8)<.004
            # 50mm straight approach for a Ø4 mm tool from outside the closed shell.
            for item in shells:
                t=bvh(item)
                assert all(t.ray_cast(Vector((228.03,ey+dy,z+dz+dd)),Vector((1,0,0)),50)[0] is None
                           for dy,dd in ((0,0),(2,0),(-2,0),(0,2),(0,-2)))
    ducts=[o for o in objs if o.name.startswith("Kanál 05")]
    attachments=[o for o in objs if o.name.startswith("Panel | šroub M3")]
    states=(0,.06,.16,.20,.24,.30,.40,.50,.65,.8,1)
    for cover,grip in [(k,0) for k in states]+[(0,k) for k in states]+[(1,k) for k in states]+[(k,1) for k in states]:
        set_value(root,"Víka",cover);set_value(root,"Rozložení",grip)
        shell_trees=[(o,bvh(o)) for o in shells]
        duct_trees=[(o,bvh(o)) for o in ducts]
        for o in hardware:
            test=bvh(o)
            for other,t in shell_trees+duct_trees:
                assert not test.overlap(t),(cover,grip,o.name,other.name)
            if "vnější nosná" in o.name:
                clear=bvh(o,Matrix.Translation((-.00002,0,0))@o.matrix_world)
                assert not clear.overlap(bt),(cover,grip,o.name,beam.name)
            if " | kotva " in o.name:
                # The underhead surface seats at X224. Withdraw 0.02 mm to
                # distinguish that face contact from interference in the bore.
                clear=bvh(o,Matrix.Translation((.00002,0,0))@o.matrix_world)
                assert not clear.overlap(bt),(cover,grip,o.name,"otvor nosníku")
        for panel,t in shell_trees:
            assert not t.overlap(bt),(cover,grip,panel.name,beam.name)
            for duct,dt in duct_trees:assert not t.overlap(dt),(panel.name,duct.name)
        assert not shell_trees[0][1].overlap(shell_trees[1][1])
        for screw in attachments:
            assert not bvh(screw).overlap(bt),(cover,screw.name,beam.name)
    set_value(root,"Víka",0);set_value(root,"Rozložení",0)
    hip,knee=(objs[n+" IKO | pevná osa"] for n in ("Kyčel","Koleno"))
    torso=[objs["Pánev"],objs["A | napojení na tuhou pánevní výztuhu"]]
    lower=[o for o in objs if o.type=="MESH" and o.name.startswith(
        ("Holenní spojka","Pod kolenem |","Podkolenní upínka |","Lýtko |",
         "Lýtková upínka |","Holeň |","Koleno IKO |"))]
    moving=[o for group in groups for o in group]+shells
    for ha,ka in ((0,0),(15,0),(0,30),(0,60),(0,90),(30,0),(60,0),(30,60),(60,90),(15,90)):
        set_value(hip,"Úhel",ha);set_value(knee,"Úhel",ka)
        obstacles=[(o.name,bvh(o)) for o in torso+lower]
        obstacles.extend((o.name,geo["cable_surface"](o)) for o in objs if o.name.startswith(("Signál 03","Signál 04","Signál 05","Signál 06","Signál 07")))
        for item in moving:
            t=bvh(item)
            for name,other in obstacles:
                assert not t.overlap(other),(ha,ka,item.name,name)
    set_value(hip,"Úhel",0);set_value(knee,"Úhel",0)
    print("Přímý profil X216..224 při 145 řezech; čtyři kotvy, 44 vzorků pořadí rozebrání a 10 poloh kloubů.")
if __name__=="__main__":run()
