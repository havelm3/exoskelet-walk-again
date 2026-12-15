"""Kontrola přídavných stěn ve skutečné sestavě. Vzdálenosti v metrech."""
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
s=bpy.context.scene;c=s.objects["Sestava | ovládání obou nohou"];dg=bpy.context.evaluated_depsgraph_get()
def get(o,m):
 e=o.evaluated_get(dg);mesh=e.to_mesh();mesh.calc_loop_triangles()
 v=[m@p.co for p in mesh.vertices];f=[t.vertices[:] for t in mesh.loop_triangles];e.to_mesh_clear();return v,f
def tree(o,m):return BVHTree.FromPolygons(*get(o,m),all_triangles=True)
def box(o,m):
 b=np.array([m@Vector(v) for v in o.bound_box]);return np.asarray((b.min(axis=0),b.max(axis=0)))
def near(a,b,extra=0):return np.all(a[1]+extra>=b[0]) and np.all(a[0]-extra<=b[1])
def pose(h,k):
 c["Kyčel ručně °"]=float(h);c["Koleno ručně °"]=float(k);c.update_tag();bpy.context.view_layer.update()
def additions(name):
 return any(k in name for k in ("měkký lem","rotující překryv","sedlo překryvu","zadní kaps"))
def moving(o):return "rotující" in o.name or "sedlo překryvu" in o.name
def run():
 covers=[o for o in s.objects if 'vnitřní clona' in o.name];full=[o for o in s.objects if o.type in ("MESH","CURVE") and not o.hide_viewport and not o.hide_get() and not o.get("Zadní modul") and o.name!="Figurína | tělo 1700 mm"]
 failures={};states=[];cache={};pairs={}
 for guard in covers:
  head=guard.name.split(" | ")[0]+" | ";ax=guard.parent;inv=ax.matrix_world.inverted()
  added=[o for o in full if o.name.startswith(head) and additions(o.name)]
  assert len(added)==22,(guard.name,len(added))
  nearobjs=set()
  for h,k in [(0,0),(15,30),(30,45),(45,60),(60,90),(0,90),(60,0)]:
   pose(h,k);inv=ax.matrix_world.inverted()
   for o in full:
    if o in added:continue
    b=box(o,inv@o.matrix_world)
    if near(b,np.array([[.002,-.077,-.077],[.020,.077,.077]]),.04):nearobjs.add(o)
  pose(0,0);states.append((ax,added,nearobjs))
 def gettree(o,m):
  ky=(o.name,tuple(np.round(np.array(m).ravel(),6))) if o.type=='MESH' and not o.data.shape_keys else None
  if ky and ky in cache:return cache[ky]
  t=tree(o,m)
  if ky:cache[ky]=t
  return t
 for h,k in [(min(q,60),q) for q in range(91)]+[(0,90),(60,0)]:
  pose(h,k)
  for ax,added,nearobjs in states:
   inv=ax.matrix_world.inverted();group=[(o,inv@o.matrix_world,box(o,inv@o.matrix_world)) for o in nearobjs]
   extra=[(o,inv@o.matrix_world,box(o,inv@o.matrix_world)) for o in added]
   for o,m,b in extra:
    ot=gettree(o,m)
    for j,u,bb in group+extra:
     if j==o or not near(b,bb):continue
     if additions(j.name) and not (moving(o)^moving(j)):continue
     if 'měkký lem' in o.name and 'vnitřní clona' in j.name:continue
     key=(o.name,j.name,tuple(np.round(np.array(m.inverted()@u).ravel(),6))) if j.type=="MESH" and not j.data.shape_keys else None
     if key in pairs:cross=pairs[key]
     else:
      cross=bool(ot.overlap(gettree(j,u)))
      if key:pairs[key]=cross
     if cross:failures.setdefault((o.name,j.name),[]).append((h,k))
  if k in (0,30,60,90):print("KOLIZE",h,k,list(failures),flush=True)
  if len(cache)>850:cache.clear()
 print("VÝSLEDEK",[(kk,len(vv),vv[0],vv[-1]) for kk,vv in failures.items()],flush=True)
 assert not failures
if __name__=="__main__":run()
