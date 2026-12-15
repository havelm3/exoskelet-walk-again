"""Kontrola telefonu, svazků, výměny baterie a rozdílů proti archivní sestavě."""
from hashlib import sha256
from pathlib import Path
from runpy import run_path
import bpy,numpy as np
from mathutils import Vector
D=Path(__file__).resolve().parent.parent
g=run_path(str(D/"skripty/overit-android-kolize.py"))
s=bpy.context.scene;c=g["c"];update=g["setc"];dg=g["dg"]
def obj(n):return s.objects[n]
def centreline(n):
 o=obj(n).evaluated_get(dg);keys=o.data.shape_keys
 if keys:
  k=max(keys.key_blocks[1:],key=lambda b:b.value);pts=k.data if k.value>.99 else keys.key_blocks[0].data
 else:pts=o.data.splines[0].points
 return [o.matrix_world@Vector(p.co[:3])*1000 for p in pts]
def length(p):return sum((a-b).length for a,b in zip(p,p[1:]))
def meshbb(n):
 vs,t=g["get"](obj(n));pts=np.array(vs)*1000;return pts.min(axis=0),pts.max(axis=0)
shield=s.objects.get("Trup | pevný zadní štít") is not None
if shield:run_path(str(D/"skripty/overit-stit-funkce.py"))["check_phone"]()
else:
 assert c["Vyjmout telefon"]==0 and c["Vyklopení displeje °"]==12 and not c["Zobrazit elektroniku pod víky"]
 bs="USB | vedení v zadním pásu";u="USB | pohyblivá zásoba U";pigtail="USB | chráněná ohebná propojka";over="USB | textilní kapsa přes rameno";rear="USB | průběžná průchodka do zásobníku"
 def endpoint(o,co):return obj(o).evaluated_get(dg).matrix_world@Vector(co)/1000
 stats=[];front=[];gaps=[]
 for pose in (0,1,2):
  update(**{"Póza rámu":pose,"Póza těla":pose,"Zobrazit figurínu":True})
  paths=[centreline(n) for n in (over,bs,rear,u)]
  for a,b in zip(paths,paths[1:]):assert (a[-1]-b[0]).length<.03,(pose,a[-1],b[0])
  stats.append((length(paths[1]),length(paths[3])))
  for tilt in (0,32.5,65):
   for rem in (0,.15,.3,.65,1):
    update(**{"Vyklopení displeje °":tilt,"Vyjmout telefon":rem})
    fp=centreline(pigtail)
    plug=obj("USB | zasunutí koncovky").evaluated_get(dg)
    target=plug.matrix_world@(Vector((101,-112.5,1203.5))/1000)*1000
    assert (fp[0]-target).length<.03 and (fp[-1]-paths[0][0]).length<.03
    front.append(length(fp))
    assert abs(obj("HMI | vysunutí telefonu").location.y*1000+90*max(0,(rem-.3)/.7))<.01
    assert abs(obj("USB | zasunutí koncovky").location.x*1000-15*min(1,rem/.3))<.01
    ph=g["get"](obj("Android | obálka 170 × 85 × 15 mm"))[1]
    assert not ph.overlap(g["get"](obj("USB | zasouvaný jazýček"))[1]),(pose,tilt,rem,"jazýček")
    for nb in (obj("Figurína | tělo 1700 mm"),*[o for o in s.objects if o.type=="MESH" and "hrudní" in o.name.lower() and o.get("Zadní modul")]):
     assert not ph.overlap(g["get"](nb)[1]),(pose,tilt,rem,nb.name)
  for sw in (0,.25,.5,.75,1):
   update(**{"Vyjmutí baterie":sw})
   base=meshbb("Řízení | skříň 110 × 75 × 32")[0]
   moving=obj("Baterie | vysunutí společného celku")
   high=max(meshbb(o.name)[1][2] for o in moving.children if o.type=="MESH")
   gaps.append(base[2]-high)
 assert min(gaps)>20
 assert max(sum(x) for x in stats)-min(sum(x) for x in stats)<.08
 for yes in (True,False):
  update(**{"Zobrazit elektroniku pod víky":yes});assert obj("Řízení | servisní víko").hide_viewport==yes
 print("USB délky zadní pás / U [mm]",stats,"přední propojka rozsah",min(front),max(front),"min odstup skříně nad vysouvaným packem dle Z",min(gaps),flush=True)
 
for side in ("X+","X−"):
 lens=[]
 for angle in range(0,61,5):
  update(**{"Póza rámu":-1,"Kyčel ručně °":float(angle)})
  moving=centreline("CAN "+side+" | stehno | k měniči kolene")
  fixed=centreline("CAN "+side+" | kyčel | k vratné smyčce")
  loop=centreline("CAN "+side+" | dynamická smyčka kyčle")
  assert (loop[0]-moving[0]).length<.03 and (loop[-1]-fixed[-1]).length<.03,(side,angle)
  lens.append(length(loop))
 assert max(lens)-min(lens)<.08,(side,lens)
 print("CAN",side,"kontinuita 0..60° po 5°, délka",min(lens),max(lens),flush=True)
belt=any(o.get("Nosný bederní pás") for o in s.objects)
def snap():
 result={}
 for o in bpy.context.scene.objects:
  if o.type!="MESH" or o.get("Nosný bederní pás") or (belt and o.name=="FIT pánev | plášť s místními výřezy") or o.get("Štít torza") or (shield and o.name.startswith("Postroj |")) or o.get("Zádová opěrka") or o.get("Řídicí instalace"):continue
  vs=np.empty(3*len(o.data.vertices),np.float32);ix=np.empty(len(o.data.loops),np.int32)
  o.data.vertices.foreach_get("co",vs);o.data.loops.foreach_get("vertex_index",ix)
  result[o.name]=sha256(vs.tobytes()+ix.tobytes()).digest()
 return result
archive=D/"archiv/osazena-strana-pred-elektronikou.blend"
assert sha256(archive.read_bytes()).hexdigest()=="e47ce84f4fd6016a3cf6d3a5f68f5b1105544e812e1ccb5d6e096afbc8cf12af"
expected={o.name for o in s.objects if o.get("Opracování pro sběrnici")}
current=snap();bpy.ops.wm.open_mainfile(filepath=str(archive));base=snap()
assert set(current)==set(base)
diff={n for n in base if base[n]!=current[n]}
assert diff==expected and len(diff)==7,(expected,diff)
print("Shodné původní mesh díly",len(base)-len(diff),"otvory změnily přesně sedm sítí:",sorted(diff))
