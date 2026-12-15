"""Průniky, kontaktní mezery, přezka a služební polohy nového bederního pásu."""
from pathlib import Path
from runpy import run_path
import bpy,numpy as np
from mathutils import Vector
D=Path(__file__).resolve().parent.parent
G=run_path(str(D/"skripty/overit-android-kolize.py"));s=G["s"];c=G["c"];geo=G["get"];update=G["setc"]
root=s.objects["FIT X+ | posun rámu vůči stojné noze"];body=s.objects["Figurína | tělo 1700 mm"]
def bounds(v):
 a=np.array(v);return np.array((a.min(axis=0),a.max(axis=0)))
def inspect(pose,frame,ha,op,fit,slide):
 update(**{"Póza rámu":frame,"Póza těla":pose,"Zobrazit figurínu":True,"Seřízení pásů pro pózu":pose,"Rozepnout bederní pás":op,"Obvod bederního pásu mm":fit,"Vyjmutí baterie":slide,"Kyčel ručně °":ha,"Koleno ručně °":90. if ha else 0.})
 new=[o for o in s.objects if o.get("Nosný bederní pás") and o.type=="MESH"];dg={o:geo(o) for o in new}
 old=[o for o in s.objects if o.type in ("MESH","CURVE") and o not in dg and not o.hide_viewport and not o.hide_get() and not o.name.startswith("FIT |")]
 bo={o:G["bb"](o) for o in old};hits=[];newhits=[];dgold={}
 for i,(o,(v,t)) in enumerate(dg.items()):
  bb=bounds(v)
  for b in old:
   if not G["collide"](bb,bo[b]):continue
   if b not in dgold:dgold[b]=geo(b)
   if t.overlap(dgold[b][1]):hits.append((o.name,b.name))
  for b in new[i+1:]:
   vb,tb=dg[b]
   if G["collide"](bb,bounds(vb)) and t.overlap(tb):newhits.append((o.name,b.name))
 tb=geo(body)[1];gaps=[round(min(tb.find_nearest(v)[3] for v in dg[s.objects["Bedra | odnímatelné polstrované křídlo "+tag]][0])*1000,2) for tag in ("P","L")]
 expected={("Bedra | dělené sedlo "+side+" "+str(i),"FIT "+axis+" | polovina pánevní výztuhy") for side,axis in (("P","X−"),("L","X+")) for i in (1,2)}
 unexpected=set(hits)-expected
 assert not unexpected,sorted(unexpected)
 assert expected==set(hits),sorted(expected-set(hits))
 moving=("pohyblivá příložka","nosná kladka","čep kladky","pevné spojení křídla","pevná výztuha křídla","polstrované křídlo")
 fixed=("pevná oblouková vodicí deska","žebro pevné kotvy","dělené sedlo")
 clashes=[(a,b) for a,b in newhits if (any(k in a for k in moving) and any(k in b for k in fixed)) or (any(k in b for k in moving) and any(k in a for k in fixed))]
 assert not clashes,clashes
 buckles=[o for o in new if any(k in o.name for k in ("spona ","jazyk ","okraj průvleku","stavěcí můstek","okraj L","čelo spony","záda spony"))]
 cuffs=[o for o in old if "manžeta | horní |" in o.name or "výstelka | horní |" in o.name]
 assert cuffs and buckles
 cuff_min=1000.
 for cuff in cuffs:
  if cuff not in dgold:dgold[cuff]=geo(cuff)
  tree=dgold[cuff][1]
  for buckle in buckles:
   cuff_min=min(cuff_min,min(tree.find_nearest(pt)[3] for pt in dg[buckle][0])*1000)
 print("STATE",pose,frame,ha,op,fit,slide,"mezery P/L",gaps,"kontakty sedel",len(hits),"nejbližší vzorek přezka–stehenní manžeta [mm]",round(cuff_min,2),flush=True)
if __name__=="__main__":
 for args in ((0,0,0,0,0,0),(1,1,0,0,0,0),(2,2,0,0,0,0),(0,-1,60,1,30,1),(0,0,0,.5,15,.25),(1,1,0,.5,0,.5),(2,2,0,1,30,.75),(2,2,0,0,0,1)):inspect(*args)
