"""Měření obvodu, čelního přístupu, dráhy kloubu a rozdílů proti archivu."""
from pathlib import Path
from runpy import run_path
from hashlib import sha256
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent.parent
G=run_path(str(D/"skripty/overit-android-kolize.py"));s=G["s"];c=G["c"];geo=G["get"];update=G["setc"]
root=s.objects["FIT X+ | posun rámu vůči stojné noze"];body=s.objects["Figurína | tělo 1700 mm"]
new=[o for o in s.objects if o.type=="MESH" and o.get("Nosný bederní pás")]
def limits(v):
 p=np.asarray(v);return np.array((p.min(axis=0),p.max(axis=0)))
def mesh(o):
 if not o.instance_collection:return geo(o)
 child=next(ob for ob in o.instance_collection.all_objects if ob.type=="MESH");m=child.data;m.calc_loop_triangles();mat=o.matrix_world@child.matrix_world
 v=[mat@p.co for p in m.vertices];return v,BVHTree.FromPolygons(v,[f.vertices[:] for f in m.loop_triangles],all_triangles=True)
def web_length(n):
 vs=geo(s.objects[n])[0];m=[sum(vs[j:j+4],Vector())/4 for j in range(0,len(vs),4)];return sum((a-b).length for a,b in zip(m,m[1:]))*1000
def check():
 widths=[]
 for tag in ("P","L"):
  pad=s.objects["Bedra | odnímatelné polstrované křídlo "+tag];v=geo(pad)[0];b=limits(v)*1000
  # Each angular section contains 17 successive stations through height.
  widths.append(max((max(v[i+j].z for j in range(17))-min(v[i+j].z for j in range(17)))*1000 for i in range(0,61*17,17)))
  print("KŘÍDLO",tag,b.round(2),"největší svislá šířka",round(widths[-1],2),flush=True)
 samples=[]
 for fit in (0.,15.,30.):
  update(**{"Póza rámu":0,"Póza těla":0,"Zobrazit figurínu":True,"Rozepnout bederní pás":0.,"Obvod bederního pásu mm":fit})
  lengths=[web_length("Bedra | přední tahový popruh "+t) for t in ("P","L")]
  tails=[web_length("Bedra | vratný konec "+t) for t in ("P","L")]
  samples.append((sum(lengths),sum(tails)));print("WEB",fit,lengths,tails,flush=True)
 for delta,(front,tail) in zip((0,15,30),samples):
  assert abs(front-samples[0][0]-delta)<.12 and abs(samples[0][1]-tail-delta)<.15,samples
 for pose in (0,1,2):
  update(**{"Póza rámu":pose,"Póza těla":pose,"Seřízení pásů pro pózu":pose,"Rozepnout bederní pás":0.,"Obvod bederního pásu mm":0.})
  for tag in ("P","L"):
   o=s.objects["Bedra | spona "+tag];v,t=geo(o);at=sum(v,Vector())/len(v)
   front=s.objects["Bedra | pohyblivý datum"].matrix_world.to_3x3()@Vector((0,-1,0));points=[at+front*.090+Vector((dx,0,dz)) for dx,dz in ((0,0),(.004,0),(-.004,0),(0,.004),(0,-.004))]
   for other in (body,s.objects["FIT pánev | plášť s místními výřezy"],s.objects["Android | obálka 170 × 85 × 15 mm"],*[x for x in s.objects if x.name.startswith("Pás | popruh ")]):
    tt=geo(other)[1];assert not any(tt.ray_cast(q,-front,.078)[0] is not None for q in points),(pose,o.name,other.name)
 # Sweep each supported frame hip angle independently of the three belt pitches.
 # STEP instances are included with the same rigid transform as their original mesh.
 targets=[o for o in s.objects if (o.instance_collection and "AKE90" in o.name) or (o.type=="MESH" and ("doraz" in o.name.lower() or "kyčel" in o.name.lower() or "kryt" in o.name.lower() or "stehenní" in o.name.lower()) and not o.hide_viewport and not o.hide_get())]
 total=0;extreme=10000.
 for pose in (0,1,2):
  for deg in range(0,61,5):
   update(**{"Póza rámu":-1,"Póza těla":pose,"Kyčel ručně °":float(deg),"Koleno ručně °":float(deg)*1.5})
   tests=[(o,*mesh(o)) for o in new];bb={o:limits(v) for o,v,t in tests}
   for ob in targets:
    coarse=G["bb"](ob) if not ob.instance_collection else None
    if coarse is not None and not any(G["collide"](bx,coarse) for bx in bb.values()):continue
    vol,t=mesh(ob);bo=limits(vol)
    for o,v,tree in tests:
     if G["collide"](bb[o],bo):assert not tree.overlap(t),(pose,deg,o.name,ob.name)
    if ob.instance_collection and "kyčel" in ob.name.lower() and (pose,deg) in ((0,0),(1,30),(2,60)):
     for o,v,tree in tests:extreme=min(extreme,min(t.find_nearest(pt)[3] for pt in v[::24])*1000)
   total+=1
 print("KYČEL",total,"poloh, vzorkovaný minimální odstup od instancí CAD",round(extreme,2),flush=True)
def snapshot():
 out={}
 for o in bpy.context.scene.objects:
  if o.get("Nosný bederní pás") or o.get("Převzatá přední opora"):continue
  h=sha256();h.update((o.type+"/"+(o.parent.name if o.parent else "")).encode());h.update(np.asarray(o.matrix_world).round(6).astype("float32").tobytes())
  if o.type=="MESH":
   a=np.empty(3*len(o.data.vertices),"float32");o.data.vertices.foreach_get("co",a);h.update(a.tobytes());ix=np.empty(len(o.data.loops),"int32");o.data.loops.foreach_get("vertex_index",ix);h.update(ix.tobytes())
  if o.type=="CURVE":
   for sp in o.data.splines:
    if sp.points:h.update(np.asarray([p.co[:] for p in sp.points],"float32").tobytes())
  out[o.name]=h.digest()
 return out
def compare():
 update(**{"Póza rámu":-1,"Póza těla":0,"Seřízení pásů pro pózu":0,"Kyčel ručně °":0.,"Koleno ručně °":0.,"Zobrazit figurínu":False,"Vyjmutí baterie":0.,"Rozepnout bederní pás":0.,"Obvod bederního pásu mm":0.})
 fixed_torso=s.objects.get("Trup | přední polstrovaná opora P") is not None
 now=snapshot();arc=D/"archiv/osazena-strana-pred-bedernim-pasem.blend";assert sha256(arc.read_bytes()).hexdigest()=="44d5741a9f7da69eefeb1800ec07d07378b227f4df1be099963c3ebd7ac45f13"
 bpy.ops.wm.open_mainfile(filepath=str(arc));then=snapshot();assert set(then)==set(now)
 different=[n for n in then if now[n]!=then[n]]
 expected={"FIT pánev | plášť s místními výřezy"}
 if fixed_torso:expected.add("Figurína | tělo 1700 mm")
 assert set(different)==expected,different
 print("ARCHIV",len(then)-len(different),"shodných; změněný původní objekt",different,flush=True)
if __name__=="__main__":check();compare()
