"""Měřené vzdálenosti břitu a obruby k rotoru na uložených sítích."""
from pathlib import Path
from runpy import run_path
import bpy
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent.parent;qa=run_path(str(D/"skripty/overit-bocni-uzaver.py"));s=qa["s"];c=qa["c"]
targets=[]
for j in ("Kyčel","Koleno"):
 for side,pref in (("P",""),("L","FIT X− | ")):
  head=j+" "+side+" | "
  moving=s.objects[pref+("A | stehenní nosník mezi oběma klouby" if j=="Kyčel" else ("Holenní spojka X+ | koleno ke kotníku" if not pref else "Holenní spojka | koleno ke kotníku"))]
  wheel=s.objects[head+"rotující překryv"]
  for label,obj,other in (("obruba",s.objects[head+"měkký lem čelní clony"],wheel),("břit A",s.objects[head+"stírací břit zadní kapsy A"],moving),("břit B",s.objects[head+"stírací břit zadní kapsy B"],moving)):
   vs,_=qa["get"](obj,Matrix.Identity(4));vv,ff=qa["get"](other,Matrix.Identity(4));tree=BVHTree.FromPolygons(vv,ff,all_triangles=True)
   targets.append([head+label,obj,other,vs,tree,1e9,-1])
for q in range(91):
 qa["pose"](min(q,60),q)
 for rec in targets:
  name,o,t,vs,tree,old,_=rec;m=t.matrix_world.inverted()@o.matrix_world
  dist=min(tree.find_nearest(m@v)[3]*1000 for v in vs)
  if dist<old:rec[5:]=[dist,q]
for name,*others,dist,q in targets:
 print(name,round(dist,3),q);assert dist>0.1
body=s.objects["Figurína | tělo 1700 mm"]
for i in range(3):
 c["Póza rámu"]=i;c["Póza těla"]=i;c["Zobrazit figurínu"]=True;c.update_tag();bpy.context.view_layer.update()
 bt=qa["tree"](body,body.matrix_world);minimum=(1e9,"")
 for o in s.objects:
  if not (o.get("Mediální chránič") and qa["additions"](o.name)):continue
  vv,ff=qa["get"](o,o.matrix_world);tt=BVHTree.FromPolygons(vv,ff,all_triangles=True);assert not tt.overlap(bt),(i,o.name,"figurína")
  minimum=min(minimum,(min(bt.find_nearest(v)[3] for v in vv)*1000,o.name))
 print("Přídavné stěny / figurína",i,minimum,flush=True)
for key in ("Pouze sejmout čelní clony","Sejmout vnitřní kryty"):
 c[key]=True;c.update_tag();bpy.context.view_layer.update()
 for side in ("P","L"):
  for joint in ("Kyčel","Koleno"):
   h=joint+" "+side+" | ";assert s.objects[h+"vnitřní clona"].hide_viewport
   assert s.objects[h+"rotující překryv"].hide_viewport==(key=="Sejmout vnitřní kryty")
 c[key]=False;c.update_tag();bpy.context.view_layer.update()

# Odsouhlasený postroj a baterie v obou souborech používají identické díly.
import hashlib,numpy as np
def battery_snapshot():
    scene=bpy.context.scene
    result={}
    for o in scene.objects:
        if not o.get("Zadní modul") or o.name=="DC | pevná servisní skříň":continue
        h=hashlib.sha256()
        if o.type=="MESH":
            a=np.empty(3*len(o.data.vertices),np.float32);o.data.vertices.foreach_get("co",a);h.update(a.tobytes())
            ix=np.empty(len(o.data.loops),np.int32);o.data.loops.foreach_get("vertex_index",ix);h.update(ix.tobytes())
            if o.data.shape_keys:
                for block in o.data.shape_keys.key_blocks:
                    block.data.foreach_get("co",a);h.update(a.tobytes())
        result[o.name]=(o.parent.name if o.parent else "",h.digest())
    return result
after=battery_snapshot()
bpy.ops.wm.open_mainfile(filepath=str(D/"archiv/osazena-strana-se-celnimi-kryty-archiv.blend"))
assert battery_snapshot()==after
print("Shodné zadní díly v archivu a nyní:",len(after))
