"""Zkoušky uložené geometrie opěrky a nezměněných dílů v Blenderu."""
import bpy,numpy as np
from pathlib import Path
from runpy import run_path
from hashlib import sha256
from mathutils import Vector
D=Path(__file__).resolve().parent.parent
g=run_path(str(D/"skripty/overit-android-kolize.py"));s=g["s"];c=g["c"];geo=g["get"];update=g["setc"]
root=s.objects["FIT X+ | posun rámu vůči stojné noze"];body=s.objects["Figurína | tělo 1700 mm"]
parts=[o for o in s.objects if o.type=="MESH" and o.get("Zádová opěrka")]
def bounds(v):
 a=np.array(v);return np.array((a.min(axis=0),a.max(axis=0)))
def shoot(b,x,z):
 ray=root.matrix_world@Vector((x/1000,.32,z/1000));hit=b.ray_cast(ray,(0,-1,0),.7)[0]
 return (root.matrix_world.inverted()@hit).y*1000 if hit else None
def check(pose,service=0,slide=0,show=True):
 update(**{"Póza rámu":pose,"Póza těla":pose,"Zobrazit figurínu":show,"Sejmout zádové výstelky":service,"Vyjmutí baterie":slide})
 items={o:geo(o) for o in parts};bbox={o:bounds(v) for o,(v,t) in items.items()}
 other=[o for o in s.objects if o.type in ("MESH","CURVE") and o not in items and not o.hide_viewport and not o.hide_get() and not o.name.startswith("FIT |")]
 findings=[];tissue=geo(body)[1] if show else None
 if tissue is not None:
  for tag in ("P","L"):
   pad=s.objects["Opěrka | odnímatelná výstelka "+tag];sign=1 if tag=="P" else -1
   points=items[pad][0]
   nearest=min(tissue.find_nearest(v)[3] for v in points)*1000
   gaps=[]
   for z in (1100,1140,1180,1210,1240):
    x=4+sign*37;bp=shoot(tissue,x,z);ray=root.matrix_world@Vector((x/1000,-.35,z/1000))
    ph=items[pad][1].ray_cast(ray,(0,1,0),.7)[0]
    gaps.append(round((root.matrix_world.inverted()@ph).y*1000-bp,2) if bp is not None else None)
   print("PAD",pose,tag,round(nearest,2),gaps,flush=True)
 for ob in other:
  bb=g["bb"](ob);candidates=[o for o in parts if g["collide"](bbox[o],bb)]
  if not candidates:continue
  vs,tree=geo(ob)
  for o in candidates:
   if items[o][1].overlap(tree):findings.append((o.name,ob.name))
 print("KONTAKT",pose,service,slide,findings,flush=True)
 assert len(findings)==4 and all("navařovací patka" in a and b=="Nosič | zádová deska" for a,b in findings),findings
 return findings
def same_existing():
 def fingerprint():
  out={}
  for o in bpy.context.scene.objects:
   if o.get("Zádová opěrka"):continue
   h=sha256();h.update((o.type+"/"+(o.parent.name if o.parent else "")).encode())
   h.update(np.asarray(o.matrix_world).round(6).astype("float32").tobytes())
   if o.type=="MESH":
    a=np.empty(3*len(o.data.vertices),"float32");o.data.vertices.foreach_get("co",a);h.update(a.tobytes())
    ix=np.empty(len(o.data.loops),"int32");o.data.loops.foreach_get("vertex_index",ix);h.update(ix.tobytes())
   if o.type=="CURVE":
    for spline in o.data.splines:
     if spline.points:h.update(np.asarray([p.co[:] for p in spline.points],dtype="float32").tobytes())
   out[o.name]=h.digest()
  return out
 now=fingerprint();arc=D/"archiv/osazena-strana-pred-operkou.blend";assert sha256(arc.read_bytes()).hexdigest()=="ad2f2d5082452b786a37765131876062d5006acc7382e2c8b2eb6b4ee88b3cec"
 bpy.ops.wm.open_mainfile(filepath=str(arc));then=fingerprint()
 assert set(then)==set(now)
 different=[n for n in now if then[n]!=now[n]];assert not different,different
 print("Původní objekty typ, rodič, stoj, geometrie",len(now),"shoda",flush=True)
def dims(p):
 vs,_=geo(p);a,b=bounds([root.matrix_world.inverted()@v*1000 for v in vs]);print("ROZMĚRY",p.name,(b-a).round(2),"extents",a.round(2),b.round(2))
def service_tool():
 obstacles=[o for o in s.objects if o.type in ("MESH","CURVE") and not o.hide_viewport and not o.hide_get() and not o.name.startswith("FIT |")]
 bounds_by={o:g["bb"](o) for o in obstacles}
 for x,z in ((-5.5,1116),(-5.5,1138),(13.5,1116),(13.5,1138),(-27.5,1196),(35.5,1196)):
  start=.065 if z==1196 else .115;reach=.161-start
  pts=[root.matrix_world@Vector(((x+dx)/1000,start,(z+dz)/1000)) for dx,dz in ((0,0),(2,0),(-2,0),(0,2),(0,-2))]
  box=bounds([*pts,*[q+Vector((0,reach,0)) for q in pts]]);bad=[]
  for o in obstacles:
   if not g["collide"](box,bounds_by[o]):continue
   _,t=geo(o)
   if any(t.ray_cast(q,(0,1,0),reach)[0] is not None for q in pts):bad.append(o.name)
  print("NÁSTROJ",x,z,bad,flush=True)
  assert not bad,(x,z,bad)
if __name__=="__main__":
 for o in parts:
  if "skořepina" in o.name or "výstelka" in o.name:dims(o)
 for pose in (0,1,2):check(pose)
 for service,slide in ((.2,0),(.4,0),(.6,0),(.8,0),(1,0),(0,.25),(0,.5),(0,.75),(0,1)):check(0,service,slide,False)
 update(**{"Póza rámu":0,"Póza těla":0,"Zobrazit figurínu":True,"Přídavek výstelky mm":3.,"Sejmout zádové výstelky":0.})
 tissue=geo(body)[1]
 for side,x in (("P",41),("L",-33)):
  pad=geo(s.objects["Opěrka | odnímatelná výstelka "+side])[1];ray=root.matrix_world@Vector((x/1000,-.35,1.18));hit=pad.ray_cast(ray,(0,1,0),.7)[0]
  gap=(root.matrix_world.inverted()@hit).y*1000-shoot(tissue,x,1180)
  assert -2.<gap<-1.2 and bool(pad.overlap(tissue)),gap
  print("3mm silnější vs figurína",side,round(gap,2),flush=True)
 update(**{"Přídavek výstelky mm":0.,"Zobrazit figurínu":False,"Sejmout zádové výstelky":1.});service_tool()
 update(**{"Póza rámu":-1,"Póza těla":0,"Sejmout zádové výstelky":0.,"Vyjmutí baterie":0.})
 if s.objects.get("Trup | pevný zadní štít"):run_path(str(D/"skripty/overit-stit-funkce.py"))["compare"]()
 else:same_existing()