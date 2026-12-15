import bpy,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
import numpy as np
s=bpy.context.scene;c=s.objects['Sestava | ovládání obou nohou'];dg=bpy.context.evaluated_depsgraph_get()
def get(o,m):
 e=o.evaluated_get(dg);mesh=e.to_mesh();mesh.calc_loop_triangles()
 vv=[m@v.co for v in mesh.vertices];fs=[i.vertices[:] for i in mesh.loop_triangles];e.to_mesh_clear();return BVHTree.FromPolygons(vv,fs,all_triangles=True),vv
covers=[o for o in s.objects if 'vnitřní clona' in o.name]
assert len(covers)==4
for o in covers:
 inv=o.parent.matrix_world.inverted()
 tt,vs=get(o,inv@o.matrix_world)
 heads=[get(j,inv@j.matrix_world)[0] for j in o.users_collection[0].objects if j.name.startswith(o.name.split(' | ')[0]+' | zapuštěná hlava')]
 a,sgn,l=(88,-1,60) if 'Kyčel' in o.name else (-118,1,90);fail=[]
 for q in range(l+1):
  for side in (-1,1):
   b=math.radians(a+sgn*q+side*4.5)
   for r in (61,65,68.5):
    for x in (6.6,12.7):
     target=Vector((x,r*math.sin(b),-r*math.cos(b)))/1000
     for az in range(0,360,45):
      v=Vector((-1,math.cos(math.radians(az))*.57735,math.sin(math.radians(az))*.57735)).normalized()
      if not any(t.ray_cast(target,v,.05)[0] is not None for t in (tt,*heads)):fail.append((q,side,r,x,az))
 print('Přímé dráhy 30°',o.name,len(fail),fail[:3],flush=True);assert not fail
 # Axial removal subpath at neutral, without figure, after removing screws.
 for distance in (0,-2,-4,-7,-10,-15,-20,-28,-36,-44,-52,-60,-68,-76,-84,-92,-100,-108):
  shift=Matrix.Translation(Vector((distance/1000,0,0)))@inv
  front=[o];lip=s.objects.get(o.name.split(" | ")[0]+" | měkký lem čelní clony")
  if lip:front.append(lip)
  front_geom=[get(j,shift@j.matrix_world) for j in front];box=np.asarray([v for _,vs in front_geom for v in vs]);lo,hi=box.min(axis=0),box.max(axis=0)
  for j in s.objects:
   if 'Kyčel' in o.name and j.name=='FIT pánev | plášť s místními výřezy':continue
   if j.type not in ('MESH','CURVE') or j.hide_get() or j.hide_viewport or j.get('Zadní modul'):continue
   if j.get('Mediální chránič') and not any(k in j.name for k in ('zadní kaps','rotující překryv','sedlo překryvu')):continue
   mat=inv@j.matrix_world;bb=np.array([mat@Vector(p) for p in j.bound_box])
   if np.any(bb.max(axis=0)<lo) or np.any(bb.min(axis=0)>hi):continue
   v,_=get(j,mat)
   assert all(not t0.overlap(v) for t0,vs in front_geom),("servis",o.name,distance,j.name)
for j in range(3):
 c['Póza rámu']=j;c['Póza těla']=j;c['Zobrazit figurínu']=True;c.update_tag();bpy.context.view_layer.update()
 for o in covers:
  b=s.objects['Figurína | tělo 1700 mm'];inv=o.parent.matrix_world.inverted();t,v=get(o,inv@o.matrix_world);bt,_=get(b,inv@b.matrix_world)
  print('Odstup figuríny [mm]',j,o.name,round(min(bt.find_nearest(q)[3] for q in v)*1000,2));assert not t.overlap(bt)
