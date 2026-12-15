"""Měření pevného doku, skutečných pásů, volného předklonu a historické geometrie."""
from hashlib import sha256
from pathlib import Path
from runpy import run_path
import bpy,numpy as np
from mathutils import Vector
D=Path(__file__).resolve().parent.parent
G=run_path(str(D/"skripty/overit-android-kolize.py"));s=G["s"];c=G["c"];geo=G["get"];update=G["setc"]
root=s.objects["FIT X+ | posun rámu vůči stojné noze"];body=s.objects["Figurína | tělo 1700 mm"]
def center(o):
 v,_=geo(o);pts=np.array(v);return Vector((pts.min(axis=0)+pts.max(axis=0))/2)
def line(n):
 o=s.objects[n].evaluated_get(G["dg"]);p=o.data.splines[0].points
 if o.data.shape_keys:
  base,k=o.data.shape_keys.key_blocks[:2]
  return [o.matrix_world@(Vector(v.co[:3]).lerp(Vector(w.co[:3]),k.value))*1000 for v,w in zip(base.data,k.data)]
 return [o.matrix_world@Vector(v.co[:3])*1000 for v in p]
def lens():
 for o in s.objects:
  if o.get("Volná délka větve [mm]") or o.get("Vratná zásoba [mm]"):print("PÁSY",o.name,list(o.get("Volná délka větve [mm]",o.get("Vratná zásoba [mm]"))),flush=True)
def check_phone():
 r=s.objects["Android | obálka 170 × 85 × 15 mm"];connect=s.objects["USB | zasunutí koncovky"];minimum=1000.;slack=[];shellgaps=[];belts=[];softgaps=[]
 prior=s.objects["Trup | pevný zadní štít"]
 for pose in (0,1,2):
  update(**{"Póza rámu":pose,"Póza těla":pose,"Zobrazit figurínu":True,"Vyjmout telefon":0.,"Rozepnout trupové pásy":0.,"Seřízení pásů pro pózu":pose})
  # Report a physical posterior station along Y in the pelvis frame.
  x,z=34,1340
  tb=geo(body)[1];ts=geo(prior)[1];p1=root.matrix_world@Vector((x/1000,.32,z/1000));p2=root.matrix_world@Vector((x/1000,-.4,z/1000))
  bh=tb.ray_cast(p1,(0,-1,0),1)[0];sh=ts.ray_cast(p2,(0,1,0),1)[0];shellgaps.append(round((sh.y-bh.y)*1000,2))
  softgaps.append(round(min(tb.find_nearest(v)[3] for n in ("P","L") for v in geo(s.objects["Trup | měkká boční a zádová vložka "+n])[0])*1000,2))
  # A 50 mm line in front of each clasp tests direct external access from the front.
  for level in ("horní","dolní"):
   buckle=s.objects["Pás | přední spona "+level+" P"];at=center(buckle);start=at+Vector((0,-.055,0));stop=at+Vector((0,-.006,0))
   blockers=[body,s.objects["Trup | pevný zadní štít"],r]
   assert not any(geo(ob)[1].ray_cast(start,(0,1,0),(stop-start).length)[0] is not None for ob in blockers)
  for rem in (0,.15,.3,.43,.57,.7,.85,1.):
   update(**{"Vyjmout telefon":rem})
   pp=geo(r);bb=geo(body)
   assert not pp[1].overlap(bb[1])
   dist=min(min(bb[1].find_nearest(v)[3] for v in pp[0]),min(pp[1].find_nearest(v)[3] for v in bb[0]))*1000
   minimum=min(dist,minimum);fw=line("Telefon P | pružný konec USB");tr=line("Telefon P | USB chránička na rámu")
   tip=connect.matrix_world@(Vector((101,-112.5,1203.5))/1000)*1000
   assert (fw[0]-tip).length<.03 and (fw[-1]-tr[0]).length<.03 and (tr[-1]-line("USB | přívod do konektoru MCU")[0]).length<.03
   assert not pp[1].overlap(geo(s.objects["USB | zasouvaný jazýček"])[1])
   if rem>.31:
    for o in s.objects:
     if o.name.startswith(("HMI | boční vedení","HMI | spodní hrana","HMI | opěrná podložka","HMI | západka","Telefon P | pevný nosník","Pás |")) and o.type=="MESH":assert not pp[1].overlap(geo(o)[1]),(pose,rem,o.name)
   slack.append(sum((a-b).length for a,b in zip(fw,fw[1:])))
  # With the neutral adjustment locked, the deep figure intersects the old web location.
  update(**{"Seřízení pásů pro pózu":0})
  tb=geo(body)[1];engaged=[o.name for o in s.objects if o.name.startswith("Pás | popruh ") and geo(o)[1].overlap(tb)]
  belts.append(len(engaged))
 for sg in (-1,1):
  for level in ("horní","dolní"):
   update(**{"Seřízení pásů pro pózu":0,"Rozepnout trupové pásy":0.});n="Pás | přední spona "+level+" "+("P" if sg<0 else "L");a=center(s.objects[n])
   update(**{"Rozepnout trupové pásy":1.});b=center(s.objects[n]);assert abs((b.x-a.x)*1000-sg*33)<.05 and abs((b.y-a.y)*1000+38)<.05
 print("TELEFON 24 vzorků [mm] nejbližší vrchol",round(minimum,2),"přední úsek",round(min(slack),2),round(max(slack),2),"pevná chránička",round(sum((a-b).length for a,b in zip(tr,tr[1:])),2),"odstup štítu v řezu",shellgaps,"výstelky štítu",softgaps,"průnik větví při ponechání neutrální délky",belts,flush=True)
 lens()
def compare():
 belt=any(o.get("Nosný bederní pás") for o in s.objects)
 fixed_torso=s.objects.get("Trup | přední polstrovaná opora P") is not None
 def snap():
  out={}
  for o in bpy.context.scene.objects:
   if belt and (o.get("Nosný bederní pás") or o.name=="FIT pánev | plášť s místními výřezy"):continue
   h=sha256();arr=np.array(o.matrix_world).round(6).astype("float32");h.update(arr.tobytes());h.update((o.type+"/"+(o.parent.name if o.parent else "")).encode())
   m=sha256()
   if o.type=="MESH":
    a=np.empty(3*len(o.data.vertices),"float32");o.data.vertices.foreach_get("co",a);m.update(a.tobytes())
    ix=np.empty(len(o.data.loops),"int32");o.data.loops.foreach_get("vertex_index",ix);m.update(ix.tobytes())
   if o.type=="CURVE":
    for spline in o.data.splines:
     if spline.points:m.update(np.asarray([p.co[:] for p in spline.points],dtype="float32").tobytes())
   out[o.name]=(h.digest(),m.digest())
  return out
 update(**{"Póza těla":0,"Póza rámu":-1,"Vyjmout telefon":0.,"Vyjmutí baterie":0.,"Rozepnout trupové pásy":0.,"Seřízení pásů pro pózu":0,"Zobrazit figurínu":False})
 current=snap();arc=D/"archiv/osazena-strana-pred-stitem.blend";assert sha256(arc.read_bytes()).hexdigest()=="206c36c45cdcf0f54e686ee8d323255e09926c785a0cbb7e26fd5ba13c57a0b2"
 bpy.ops.wm.open_mainfile(filepath=str(arc));original=snap()
 diff={n for n in set(current)&set(original) if current[n]!=original[n]}
 removed=set(original)-set(current)
 assert all(n.startswith(("Postroj |","HMI |","USB |")) for n in removed),removed
 assert all((n.startswith(("HMI |","USB |","Android |")) or (fixed_torso and n=="Figurína | tělo 1700 mm")) and current[n][1]==original[n][1] for n in diff),diff
 print("ARCHIV shodné",len(original)-len(removed)-len(diff),"přesunuté",len(diff),"odstraněné",len(removed),"nové",len(set(current)-set(original)),flush=True)
if __name__=="__main__":check_phone();compare()
