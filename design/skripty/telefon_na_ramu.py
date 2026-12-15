"""Pravý postranní rámový držák; přenáší hotovou vaničku a telefon beze změny rozměru."""
from math import sin,cos,radians
from pathlib import Path
from runpy import run_path
import bpy
from mathutils import Vector,Matrix
D=Path(__file__).resolve().parent.parent
bat=run_path(str(D/"skripty/zadni_baterie.py"));geo=bat["geom"];sig=run_path(str(D/"skripty/senzory_vlozka.py"))
FRAME=(.24,.39,.45,1);USB=(.18,.66,.68,1)
def install(s,c,group,p,root):
 def collect_child(o):return list(o.children_recursive)
 # Preserve original validated 170×85×15 tray, latches, USB plug and removal slide.
 dock=bat["empty"](group,"Telefon P | pevný dok na rámu",root)
 normal=Vector((.62,0,.7846018)).normalized();ax=Vector((0,1,0));ay=-normal;az=ax.cross(ay)
 R=Matrix((ax,ay,az)).transposed()
 src=Vector((4,-112.5,1203.5));dest=Vector((-325,-32,1119))
 def conv(v):return dest+R@(Vector(v)-src)
 dock.matrix_basis=Matrix.Translation(conv((0,0,0))/1000)@R.to_4x4()
 keep=[]
 for o in list(s.objects):
  if o.parent and o.parent.name=="HMI | sklopný závěs | datum" and not o.name.startswith("HMI | sedlo kloubu"):
   o.parent=dock;keep.extend([o,*collect_child(o)])
  if o.name.startswith("USB | zasunutí koncovky") and o.parent!=dock:
   o.parent=dock;keep.extend([o,*collect_child(o)])
 slide=s.objects["HMI | vysunutí telefonu"]
 curve=next(fc for fc in slide.animation_data.drivers if fc.data_path=="location" and fc.array_index==1)
 curve.driver.expression="-.026*max(0,min(1,(p-.3)/.27))"
 bat["drive"](slide,"location",c,"Vyjmout telefon","-.098*max(0,min(1,(p-.57)/.43))",0)
 bat["drive"](slide,"location",c,"Vyjmout telefon",".003*max(0,min(1,(p-.3)/.27))+.022*max(0,min(1,(p-.57)/.43))",2)
 for o in dict.fromkeys(keep):
  for col in list(o.users_collection):col.objects.unlink(o)
  group.objects.link(o)
 obsolete=[]
 for o in s.objects:
  if o in keep:continue
  if o.name.startswith(("Postroj |","HMI |","USB |")) and o.name not in ("USB | vnitřní propoj k Teensy","USB | přívod do konektoru MCU"):
   obsolete.append(o)
 for o in obsolete:bpy.data.objects.remove(o,do_unlink=True)
 if "Vyklopení displeje °" in c:del c["Vyklopení displeje °"]
 # Triangulated cantilever from the right structural upright, behind the arm.
 stern=Vector((-65,164,1170));a=Vector((-139,152,1173));b=Vector((-280,100,1150));h=Vector((-302,78,1104))
 target=conv((4,-98,1203.5))
 pts=[stern,a,b,h,Vector((-303,42,1098)),target]
 for j,(aa,bb) in enumerate(zip(pts,pts[1:])):bat["rod"](p,"Telefon P | pevný nosník "+str(j),aa,bb,10,FRAME)
 bat["rod"](p,"Telefon P | diagonála",(-65,165,1108),b,9,FRAME)
 for dx in (-55,55):
  end=conv((4+dx,-101.0,1203.5));bat["rod"](p,"Telefon P | podpěra vaničky",target,end,7,FRAME)
 # Dedicated protected cable runs along the rear/upper edge of the arm.
 start=conv((101,-112.5,1203.5));fixed=Vector((-324,94,1139))
 def wire(n,pts,d,rad=4):return sig["cable"](p,n,sig["rounded"](pts,rad) if rad else pts,d/2,USB)
 def front(off):
  q=start+ax*off
  return sig["rounded"]([q,q+ax*5,Vector((-338,83+off*.45,1128)),Vector((-343,96,1136)),fixed],6)
 w=wire("Telefon P | pružný konec USB",front(0),4.4,0);w.shape_key_add(name="V doku")
 k=w.shape_key_add(name="Koncovka vyjmuta",from_mix=False)
 for v,q in zip(k.data,front(15)):v.co=Vector(q)/1000
 bat["drive"](k,"value",c,"Vyjmout telefon","min(1,p/.3)")
 path=[fixed,(-279,106,1159),(-139,160,1182),(-84,170,1183),(-78,152,1198),(-76,145,1220),(-64,141,1278),(-44,141,1293),(-34,148,1295),(-34,156,1299),(-34,156,1304)]
 wire("Telefon P | USB chránička na rámu",path,5.2,6)
 for j,(pa,pb) in enumerate(((a,(-139,160,1182)),(b,(-279,106,1159)),(h,fixed))):
  bat["rod"](p,"Telefon P | příchytka chráničky "+str(j),pa,pb,6,FRAME)
