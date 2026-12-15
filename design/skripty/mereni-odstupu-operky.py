"""Nejbližší vzorkované vzdálenosti vrcholů k povrchům sousedních dílů (mm)."""
import bpy,numpy as np
from runpy import run_path
from pathlib import Path
G=run_path(str(Path(__file__).resolve().with_name("overit-zadovou-operku.py")));s=G["s"];geo=G["geo"];bd=G["bounds"];parts=G["parts"];update=G["update"]
for pose in (0,1,2):
 update(**{"Póza rámu":pose,"Póza těla":pose,"Zobrazit figurínu":True})
 ge={o:geo(o) for o in parts};bbox={o:bd(v) for o,(v,t) in ge.items()}
 for label,names in (("tělo/pevné",("Figurína | tělo",)),("kabel",("USB | vedení","USB | zásobník","CAN X","Stav nezávislého STOP","LV jištěný","DC | přívod v chráničce")),("výběr pásů",("Postroj | zadní stavěcí pás","Postroj | polstrované rameno")),("pack",("Pack | společná vana","Pack | vodicí žebro","Pack | společná rukojeť"))):
  best=(1.,None,None)
  for ob in s.objects:
   if not ob.name.startswith(names) or ob.type not in ("CURVE","MESH"):continue
   vo,to=geo(ob);bo=bd(vo)
   for o,(v,t) in ge.items():
    if label=="tělo/pevné" and ("skořepina" not in o.name):continue
    a=bbox[o];dd=np.maximum(0,np.maximum(a[0]-bo[1],bo[0]-a[1]));threshold=float(np.linalg.norm(dd))
    if threshold>=best[0]:continue
    near=min(to.find_nearest(q)[3] for q in v)
    if near<best[0]:best=(near,o.name,ob.name)
    near=min(t.find_nearest(q)[3] for q in vo)
    if near<best[0]:best=(near,o.name,ob.name)
  print("MIN",pose,label,round(best[0]*1000,2),best[1:],flush=True)
