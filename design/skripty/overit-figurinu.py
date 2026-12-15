"""Kontrola výšky, kolene, zachování sestavy a průniků v neutrální poloze."""
import hashlib
from pathlib import Path
from runpy import run_path
from math import cos,sin,tau

import bpy
from mathutils import Vector


DIR=Path(__file__).resolve().parent.parent
geo=run_path(str(DIR/"skripty/overit-senzorovou-vlozku.py"))
params=run_path(str(DIR/"skripty/figurina.py"))


def run():
    scene=bpy.context.scene
    collection=bpy.data.collections[params["COLLECTION"]]
    obj=scene.objects[params["BODY"]]
    assert list(collection.objects)==[obj] and not collection.hide_render and not obj.hide_get()
    before="0661b29085b51d22923e4e0840c3da35107b0c0d0c54e7c1dff52d5ec8ca3d0a"
    snapshot=run_path(str(DIR/"skripty/overit-kratsi-konzolu.py"))["assembly_snapshot"](skip_mannequin=True)
    h=hashlib.sha256()
    for n,key in sorted(snapshot.items()):h.update(n.encode()+b"\0"+key)
    assert len(snapshot)==336 and h.hexdigest()==before,(len(snapshot),h.hexdigest())
    verts=[1000*(obj.matrix_world@v.co) for v in obj.data.vertices]
    lo=min(p.z for p in verts);hi=max(p.z for p in verts)
    assert abs(lo-32.4)<.02 and abs(hi-lo-1700)<.02
    tree=geo["geometry"](obj)
    for sign,x in (("X+",107),("X−",-99)):
        knee=obj["Střed kolene "+sign+" [mm]"]
        hit=tree.ray_cast(Vector((x,-180,knee[2])),Vector((0,1,0)),240)[0]
        assert hit is not None and hit.y< -35,(sign,hit)
        print("koleno",sign,"střed",list(knee),"přední povrch v řezu",hit[:])
    assert abs(obj["Střed kolene X+ [mm]"][2]-1000*scene.objects["Koleno IKO | pevná osa"].matrix_world.translation.z)<.01
    for z,x,y in ((650,101,9),(309,101,4)):
        ring=[]
        for i in range(240):
            direction=Vector((cos(i*tau/240),sin(i*tau/240),0))
            ring.append(tree.ray_cast(Vector((x,y,z)),direction,240)[0])
        assert all(v is not None for v in ring)
        print("vodorovný obvod sítě v Z",z,sum((p-ring[i-1]).length for i,p in enumerate(ring)))
    # Solid fitting ranges apply only in the stored standing pose. The
    # two scanned orthoses and the shared pelvis are partitioned surface scans.
    seen=[];hits=[];buried=[];cuff={}
    for item in scene.objects:
        if item==obj or item.type!="MESH" or item.hide_get() or item.hide_viewport or item.hide_render:continue
        if item.name.startswith("Kontrolní obálka"):continue
        seen.append(item.name)
        pairs=tree.overlap(geo["geometry"](item))
        if pairs:
            ids={v for a,b in pairs for v in obj.data.loop_triangles[a].vertices}
            zmin=min(verts[i].z for i in ids);zmax=max(verts[i].z for i in ids)
            hits.append((item.name,round(zmin),round(zmax)))
        pts=[1000*(item.matrix_world@v.co) for v in item.data.vertices]
        if not pairs and any(geo["inside"](tree,v) for v in pts[::max(1,len(pts)//12)]):
            buried.append(item.name)
        if " | textil " in item.name:
            depth=0
            for v in pts:
                pt,n,_,dist=tree.find_nearest(v)
                if (v-pt).dot(n)<0:depth=max(depth,dist)
            name=item.name.split(" |")[0]
            cuff[name]=max(depth,cuff.get(name,0))
    for name in ("Kyčel","Koleno"):
        inst=scene.objects[name+" IKO | AKE90-8 | originální STEP"]
        for part in inst.instance_collection.all_objects:
            if part.type=="MESH":
                assert not tree.overlap(geo["geometry"](part,inst.matrix_world@part.matrix_world)),(name,part.name)
    print("výška / chodidlo / temeno / vrcholy / porovnané původní objekty",hi-lo,lo,hi,len(verts),len(snapshot))
    print("test povrchů neutrálně na",len(seen),"viditelných sítích a instancích STEP; průniky",hits)
    print("uvnitř bez křížení povrchů",buried)
    print("nejhlubší vzorky textilu pod povrchem těla [mm]",cuff)


if __name__=="__main__":run()
