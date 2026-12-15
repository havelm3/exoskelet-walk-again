"""Měření tuhých sestav a průniků v samostatné studii pohyblivého štítu."""
from pathlib import Path
from runpy import run_path
from collections import defaultdict
from math import degrees, atan2
import bpy,numpy as np
from mathutils import Vector
D=Path(__file__).resolve().parent.parent
G=run_path(str(D/"skripty/overit-android-kolize.py"));s=G["s"];c=G["c"];geo=G["get"];update=G["setc"]
ANG="Řízený předklon štítu °";ROOT=s.objects["FIT X+ | posun rámu vůči stojné noze"];body=s.objects["Figurína | tělo 1700 mm"]
def child(o,parent):
 while o:
  if o==parent:return True
  o=o.parent
 return False
def key(o):return o.name.replace(" P"," *").replace(" L"," *").split(".")[0]
def validation():
 pivot=s.objects["Náklon | virtuální příčná osa"];park=s.objects["Náklon | otočné uložení pohonu"];tip=s.objects["Náklon | oko pístnice"]
 hardware=[o for o in s.objects if o.type in ("MESH","CURVE") and not o.hide_viewport and not o.hide_get() and not o.name.startswith("FIT |")]
 old=[o for o in hardware if not (o.get("Studie pohyblivého štítu") or child(o,pivot))]
 fixed=[o for o in hardware if o.get("Studie pohyblivého štítu") and not child(o,pivot)]
 moving=[o for o in hardware if child(o,pivot)]; found=defaultdict(set)
 def bounds(v):
  arr=np.asarray(v);return np.array((arr.min(0),arr.max(0)))
 def run(a,pose,rem=0.,open_belt=0.,phone=0.):
  update(**{ANG:a,"Póza rámu":pose,"Póza těla":max(0,pose),"Zobrazit figurínu":True,"Vyjmutí baterie":rem,"Vyjmout telefon":phone,"Rozepnout trupové pásy":open_belt})
  cache={};bb={o:G["bb"](o) for o in old+fixed+moving}
  def data(o):
   if o not in cache:cache[o]=geo(o)
   return cache[o]
  def test(o,b):
   if G["collide"](bb[o],bb[b]) and data(o)[1].overlap(data(b)[1]):found[key(o),key(b)].add(round(a,2))
  for o in fixed+moving:
   for b in old:test(o,b)
  for o in moving:
   for b in fixed:test(o,b)
  tb=data(body)[1];gap=[]
  for prefix in ("Trup | měkká","Opěrka | odnímatelná","Náklon | přední polstrovaná"):
   gap.append(min(tb.find_nearest(v)[3] for o in moving if o.name.startswith(prefix) for v in data(o)[0])*1000)
  lengths=[]
  for o in moving:
   if not o.name.startswith("Pás | popruh "):continue
   v=np.asarray(data(o)[0]).reshape(-1,4,3).mean(1);lengths.append(round(np.linalg.norm(np.diff(v,axis=0),axis=1).sum()*1000,3))
  L=(tip.matrix_world.translation-park.matrix_world.translation).length*1000
  print("POSE",a,pose,rem,open_belt,phone,round(L,3),np.round(gap,3),lengths,flush=True)
  driveparts=[o for o in fixed if child(o,park)]
  stationary=[o for o in fixed if not child(o,park)]
  for o in driveparts:
   for b in stationary:test(o,b)
  output=[o for o in moving if child(o,tip)]
  for o in output:
   for b in moving:
    if b not in output:test(o,b)
  for tag in ("P","L"):
   lug=s.objects["Náklon | prst dorazu "+tag];tips=[o for o in fixed if o.name.startswith("Náklon | pevný doraz "+tag)]
   nearest=min(data(b)[1].find_nearest(pt)[3]*1000 for b in tips for pt in data(lug)[0])
   if a in (0,23):assert nearest<.015,(a,tag,nearest)
   elif .05<=a<=22.95:assert nearest>.18,(a,tag,nearest)
  if open_belt==0:
   assert np.allclose(lengths,[258.910,248.597,274.020,263.701],atol=.01),(a,lengths)
 for aa in (0,.05,1,3,6,9,12,15,18,21,22,22.95,23):run(aa,-1)
 for aa,pp in ((0,0),(12,1),(23,2)):run(aa,pp);run(aa,pp,1,1,1)
 for (a,b),vals in sorted(found.items()):print("PAIR",a,"/",b,sorted(vals),flush=True)
 for (a,b),vals in found.items():
  if a=="Náklon | prst dorazu *" and b=="Náklon | pevný doraz *":assert vals<={0,23}
  else:assert (a,b)==("Náklon | spoj na nosnou stojinu *","Nosič | stojina oblouku *"),(a,b,vals)
if __name__=="__main__":validation()
