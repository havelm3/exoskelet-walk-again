"""Funkční kontrola dorazů, pohonu, vzdáleností od packu a kyčelních dílů."""
from math import degrees,radians,sin,cos
from pathlib import Path
from runpy import run_path
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent.parent
G=run_path(str(D/"skripty/overit-android-kolize.py"));s=G["s"];c=G["c"];geo=G["get"];update=G["setc"]
ANG="Řízený předklon štítu °"
def get_mesh(o):
 if not o.instance_collection:return geo(o)
 child=next(ob for ob in o.instance_collection.all_objects if ob.type=="MESH")
 m=child.data;m.calc_loop_triangles();mat=o.matrix_world@child.matrix_world
 v=[mat@p.co for p in m.vertices]
 return v,BVHTree.FromPolygons(v,[f.vertices[:] for f in m.loop_triangles],all_triangles=True)
def bb(v):
 p=np.asarray(v);return np.array((p.min(axis=0),p.max(axis=0)))
def gap(a,b):
 v,t=a;u,j=b
 return min(min(j.find_nearest(p)[3] for p in v),min(t.find_nearest(p)[3] for p in u[::6]))*1000
def measure():
 pivot=s.objects["Náklon | virtuální příčná osa"];park=s.objects["Náklon | otočné uložení pohonu"];tip=s.objects["Náklon | oko pístnice"]
 parts=[o for o in s.objects if o.type=="MESH" and o.get("Studie pohyblivého štítu")]
 sets={"pack":[o for o in s.objects if o.type=="MESH" and o.name.startswith(("Pack | společná vana","Pack | patka rukojeti","Pack | společná rukojeť","Dok | vedení"))],
       "kyčle":[o for o in s.objects if (o.instance_collection and "ake90" in o.name.lower() and "kyčel" in o.name.lower()) or (o.type=="MESH" and ("kyčel" in o.name.lower() and any(k in o.name.lower() for k in ("vnitřní kroužek","vnější kroužek","doraz","mediální","protiprach","kapsa")) and not o.hide_viewport and not o.hide_get()))]}
 assert len(sets["pack"])>4 and len(sets["kyčle"])>5
 sampled={k:(1e6,None) for k in sets};minimum_lever=1e6
 for a,frame,sl in ((0,0,0),(6,-1,0),(12,1,0),(18,-1,0),(23,2,0),(0,0,.5),(12,1,.75),(23,2,1)):
  update(**{ANG:float(a),"Póza rámu":frame,"Póza těla":max(0,frame),"Vyjmutí baterie":float(sl),"Rozepnout trupové pásy":0.})
  assert abs(degrees(pivot.rotation_euler.x)-a)<.001
  axis=pivot.matrix_world.translation;arm=tip.matrix_world.translation-axis;unit=(tip.matrix_world.translation-park.matrix_world.translation).normalized()
  lever=abs(arm.cross(unit).x)*1000;minimum_lever=min(minimum_lever,lever);l=(tip.matrix_world.translation-park.matrix_world.translation).length*1000
  solids={o:get_mesh(o) for o in parts};boxes={o:bb(v) for o,(v,t) in solids.items()}
  for k,others in sets.items():
   local=(1e6,None)
   for ob in others:
    data=get_mesh(ob);bo=bb(data[0])
    for obj,ga in solids.items():
     box=boxes[obj];lo=np.maximum(0,np.maximum(box[0]-bo[1],bo[0]-box[1]));bound=np.linalg.norm(lo)*1000
     if bound>local[0]:continue
     if bound<=.01:assert not ga[1].overlap(data[1]),(a,obj.name,ob.name)
     d=gap(ga,data)
     if d<local[0]:local=(d,(a,sl,obj.name,ob.name))
   if local[0]<sampled[k][0]:sampled[k]=local
  print("POHON",a,frame,sl,round(l,2),round(lever,2),flush=True)
 for k,v in sampled.items():print("MEZERA",k,round(v[0],3),v[1],flush=True)
 for f in (False,True):
  update(**{"Inspekce sevření brzdy":f});jaw=s.objects["Náklon | pružinová brzdová čelist"]
  assert abs(abs(jaw.location.x)*1000-(0 if f else .45))<.001
 print("BRZDA 0,45 mm boční pohyb do dosednutí; ideální max. síla pro 100 Nm [N]",round(100/(minimum_lever/1000),1),flush=True)
if __name__=="__main__":measure()
