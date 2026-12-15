"""Průniky dodané kabelové instalace se sousedy ve skutečně uloženém souboru."""
from pathlib import Path
from runpy import run_path
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent.parent;s=bpy.context.scene;c=s.objects["Sestava | ovládání obou nohou"];dg=bpy.context.evaluated_depsgraph_get()
def get(o):
 e=o.evaluated_get(dg);mesh=e.to_mesh();mesh.calc_loop_triangles()
 vv=[e.matrix_world@v.co for v in mesh.vertices];fs=[f.vertices[:] for f in mesh.loop_triangles];e.to_mesh_clear()
 return vv,BVHTree.FromPolygons(vv,fs,all_triangles=True)
def bb(o):
 e=o.evaluated_get(dg);v=np.asarray([e.matrix_world@Vector(p) for p in e.bound_box]);return np.asarray((v.min(axis=0),v.max(axis=0)))
def collide(a,b):return np.all(a[1]>=b[0]) and np.all(a[0]<=b[1])
def setc(**kv):
 for n,v in kv.items():c[n]=v
 c.update_tag();bpy.context.view_layer.update()
def contact(a,b):
 if a.startswith(("HMI | objímka","HMI | opěra mostu")):return b.startswith("Postroj | polstrované rameno")
 if a.startswith(("USB | textilní kapsa","USB | vedení v zadním pásu","USB | průběžná průchodka")):return b in ("Postroj | zadní stavěcí pás P","Postroj | polstrované rameno P")
 if a.startswith("Řízení | přilepená patka stojiny"):return b=="Nosič | zádová deska"
 if "vnitřní přívod k desce" in a:return "AK80 obálka elektroniky" in b and a.split(" | ")[0][4:] in b and a.split(" | ")[1] in b
 if "můstek komory k pevnému krytu" in a:return "silová smyčka zadní deska" in b and a.split(" | ")[0][4:] in b
 return False
def run():
 new=[o for o in s.objects if o.type in ("MESH","CURVE") and o.get("Řídicí instalace") and not o.get("Štít torza")]
 baseline=[o for o in s.objects if o.type in ("MESH","CURVE") and not o.get("Řídicí instalace") and not o.get("Štít torza") and not o.hide_viewport and not o.hide_get() and not o.name.startswith("FIT |")]
 oldfig=s.objects["Figurína | tělo 1700 mm"]
 for pose in (0,1,2,-1):
  setc(**{"Póza rámu":pose,"Póza těla":max(0,pose),"Zobrazit figurínu":True,"Kyčel ručně °":60.,"Koleno ručně °":90.})
  bounds={o:bb(o) for o in baseline};bounds[oldfig]=bb(oldfig);data={};found=[]
  def geo(o):
   if o not in data:data[o]=get(o)
   return data[o]
  for o in new:
   b=bb(o);v,t=geo(o)
   for j,bj in bounds.items():
    if j==oldfig and pose<0:continue
    if collide(b,bj) and t.overlap(geo(j)[1]):found.append((o.name,j.name))
  storage=[o for o in new if o.name.startswith(("USB | zásobník pohyblivé rezervy","USB | víko zásobníku","USB | pohyblivá zásoba U"))]
  circuits=[o for o in new if o.type=="CURVE" and o.name.startswith(("CAN ","LV jištěný","Stav nezávislého STOP"))]
  for a in storage:
   for b in circuits:
    assert not geo(a)[1].overlap(geo(b)[1]),(pose,a.name,b.name)
  unknown=[pair for pair in found if not contact(*pair)]
  print("POZA",pose,"montážní kontakty",len(found)-len(unknown),"ostatní",unknown,flush=True);assert not unknown,unknown
if __name__=="__main__":run()
