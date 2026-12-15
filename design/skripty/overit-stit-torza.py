"""Zkoušky hlavního štítu, pevného doku a popruhů na uloženém modelu."""
import bpy,numpy as np
from pathlib import Path
from runpy import run_path
from mathutils import Vector
D=Path(__file__).resolve().parent.parent
G=run_path(str(D/"skripty/overit-android-kolize.py"));s=G["s"];c=G["c"];geo=G["get"];update=G["setc"]
root=s.objects["FIT X+ | posun rámu vůči stojné noze"];body=s.objects["Figurína | tělo 1700 mm"]
def bounds(v):
 a=np.array(v);return np.array((a.min(axis=0),a.max(axis=0)))
def inspect(pose,size,opn,rem,slide,liners=0,compact=False):
 update(**{"Póza rámu":pose,"Póza těla":pose,"Zobrazit figurínu":True,"Seřízení pásů pro pózu":size,"Rozepnout trupové pásy":opn,"Vyjmout telefon":rem,"Vyjmutí baterie":slide,"Sejmout zádové výstelky":liners})
 new=[o for o in s.objects if o.get("Štít torza") and o.type in ("MESH","CURVE")];dg={o:geo(o) for o in new}
 old=[o for o in s.objects if o.type in ("MESH","CURVE") and o not in dg and not o.hide_viewport and not o.hide_get() and not o.name.startswith("FIT |")]
 dgold={};bo={o:G["bb"](o) for o in old};hits=[];newhits=[]
 for i,(o,(v,t)) in enumerate(dg.items()):
  bb=bounds(v)
  for b in old:
   if not G["collide"](bb,bo[b]):continue
   if b not in dgold:dgold[b]=geo(b)
   if t.overlap(dgold[b][1]):hits.append((o.name,b.name))
  if not compact:
   for b in new[i+1:]:
    vb,tb=dg[b]
    if G["collide"](bb,bounds(vb)) and t.overlap(tb):newhits.append((o.name,b.name))
 lungs=geo(body)[1];phone=s.objects["Android | obálka 170 × 85 × 15 mm"];distance=min(lungs.find_nearest(v)[3] for v in dg[phone][0])*1000
 unexpected=[(a,b) for a,b in hits if not ("navařovací patka" in a and b=="Nosič | zádová deska" or a=="Telefon P | USB chránička na rámu" and b in ("USB | přívod do konektoru MCU","Port | USB Android"))]
 crossings=[]
 for a,b in newhits:
  pair={a,b}
  if "Telefon P | USB chránička na rámu" in pair:
   other=(pair-{"Telefon P | USB chránička na rámu"}).pop()
   if not other.startswith(("Telefon P | pružný konec","Telefon P | příchytka chráničky")):crossings.append((a,b))
  if "Telefon P | pružný konec USB" in pair:
   other=(pair-{"Telefon P | pružný konec USB"}).pop()
   if not other.startswith(("USB | krátké odlehčení","Telefon P | USB chránička","Telefon P | příchytka")):crossings.append((a,b))
 print("P",pose,size,opn,rem,slide,liners,"PHONE",round(distance,2),"HITS",unexpected,"USB",crossings,flush=True)
 assert not unexpected and not crossings,(unexpected,crossings)
 return hits,newhits
if __name__=="__main__":
 for q,op,r,sl,ln in ((0,0,0,0,0),(1,0,0,0,0),(2,0,0,0,0),(0,1,1,1,0),(1,1,1,1,0),(2,1,1,1,0),(0,.5,.57,.25,0),(1,.5,.7,.5,0),(2,.5,.85,.75,0),(0,0,0,0,1)):
  inspect(q,q,op,r,sl,ln)
