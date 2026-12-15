"""Zástavba vyjímatelného telefonu, řídicí elektroniky a svazků. Jednotky mm."""
from math import sin,cos,pi,radians
from pathlib import Path
from runpy import run_path
import bpy
from mathutils import Vector,Matrix
D=Path(__file__).resolve().parent.parent
bat=run_path(str(D/"skripty/zadni_baterie.py"));geo=bat["geom"];sig=run_path(str(D/"skripty/senzory_vlozka.py"))
Parts,cut,soften=geo["Parts"],geo["cut"],geo["soften"]
box,drive,empty=bat["box"],bat["drive"],bat["empty"]
SHELL=(.12,.28,.32,1);PAD=(.16,.22,.24,1);METAL=(.47,.54,.56,1);USB=(.15,.62,.65,1)
CANM=(.68,.37,.75,1);CANS=(.22,.69,.43,1);STOP=(.85,.29,.26,1);AUX=(.72,.59,.22,1);PCB=(.13,.46,.32,1)
BODY="Póza těla";TILT="Vyklopení displeje °";REMOVE="Vyjmout telefon";OPEN="Zobrazit elektroniku pod víky"
def subgroup(s,n):
 c=bpy.data.collections.new("Elektronika | "+n);s.collection.children.link(c);return c
def wire(p,n,pts,d,col,rounding=3):
 return sig["cable"](p,n,sig["rounded"](pts,rounding) if rounding else pts,d/2,col)
def flex(ctrl,o,n,coords):
 # coords is a list of complete centre-lines in mm with identical topology.
 o.shape_key_add(name="Stoj")
 for i,arr in enumerate(coords[1:],1):
  key=o.shape_key_add(name=n+str(i),from_mix=False)
  for point,q in zip(key.data,arr):point.co=Vector(q)/1000
  drive(key,"value",ctrl,BODY,"p=="+str(i))
def prop(c,key,val,lo,hi):
 c[key]=val;c.id_properties_ui(key).update(min=lo,max=hi)
def hide(o,c):
 for attr in ("hide_viewport","hide_render"):drive(o,attr,c,OPEN,"p")
def frame(col,name,parent,pivot):
 o=empty(col,name,parent);o.location=Vector(pivot)/1000
 d=empty(col,name+" | datum",o);d.location=-Vector(pivot)/1000
 return o,d
def ring_around_ribbon(p,n,ring,col):
 # Slender saddles cup the actual local strap section, preserving both belt edges.
 q=sum(ring,Vector())/4;ac=(ring[1]-ring[0]).normalized();out=((ring[2]+ring[3]-ring[0]-ring[1])/2).normalized();t=ac.cross(out).normalized()
 pts=[q+ac*x+out*y+t*z for z in (-6,6) for x,y in ((-20,-4),(20,-4),(20,4),(-20,4))]
 o=p.loft(n,[pts[:4],pts[4:]],col)
 aperture=[[q+ac*x+out*y+t*z for x,y in ((-19.55,-3.3),(19.55,-3.3),(19.55,3.3),(-19.55,3.3))] for z in (-8,8)]
 cut(o,p.loft("Nástroj",aperture,col));return q+out*4
def station(o,i):
 return [v.co.copy()*1000 for v in o.data.vertices[i*4:i*4+4]]
def install(s,c):
 chest=subgroup(s,"telefon a postroj");usb=subgroup(s,"USB a délková rezerva");elec=subgroup(s,"řídicí uzel");net=subgroup(s,"sběrnice a periferie")
 root=s.objects[bat["ROOT"]];p=Parts(elec,root)
 prop(c,TILT,12.,0.,65.);prop(c,REMOVE,0.,0.,1.);c[OPEN]=False
 torso,datum=frame(chest,"HMI | hrudní soustava",root,(0,32,824));drive(torso,"rotation_euler",c,BODY,"radians(0 if p<0.5 else (12 if p<1.5 else 23))",0)
 thor=Parts(chest,datum);pivot=(4,-101,1250)
 hinge,tilted=frame(chest,"HMI | sklopný závěs",datum,pivot);drive(hinge,"rotation_euler",c,TILT,"-radians(min(65,max(0,p)))",0)
 carrier=Parts(chest,tilted)
 # Upper bridge under the sternum closure, with two independently sewn strap saddles.
 for side in ("P","L"):
  strap=s.objects["Postroj | polstrované rameno "+side]
  seat=ring_around_ribbon(thor,"HMI | objímka ramenního popruhu "+side,station(strap,84),METAL)
  near=Vector((86 if side=="P" else -78,-89,1250))
  bat["rod"](thor,"HMI | opěra mostu "+side,seat,near,8,METAL)
 box(thor,"HMI | příčka mezi popruhy",(-77,85),(-92,-87),(1246,1254),SHELL,1.4)
 for x in (-65,73):
  box(thor,"HMI | rameno závěsu",(x-3,x+3),(-102,-89),(1246,1254),SHELL,1)
  thor.axial("HMI | osa a třecí kloub",(x-5,x+5),-101,1250,6,METAL)
  box(carrier,"HMI | sedlo kloubu",(x-8,x-5.3),(-104,-98),(1240,1253),SHELL,1)
 box(carrier,"HMI | opěrná podložka",(-82,90),(-104,-100),(1160,1243),SHELL,2.5)
 box(carrier,"HMI | spodní hrana",(-82,90),(-123,-102),(1157,1161),SHELL,1.5)
 for x in (-82.5,90.5):
  for z0,z1 in ((1161,1192),(1213,1244)):
   box(carrier,"HMI | boční vedení",(x-1,x+1),(-121,-104),(z0,z1),SHELL,.6)
 slide=empty(chest,"HMI | vysunutí telefonu",tilted);phone=Parts(chest,slide)
 drive(slide,"location",c,REMOVE,"-0.090*max(0,min(1,(p-0.3)/0.7))",1)
 o=box(phone,"Android | obálka 170 × 85 × 15 mm",(-81,89),(-120,-105),(1161,1246),(.07,.09,.11,1),3)
 box(phone,"Android | displej",(-77,85),(-120.2,-120),(1165,1242),(.09,.40,.55,1),2)
 bpy.context.view_layer.objects.active=o
 for modifier in list(o.modifiers):bpy.ops.object.modifier_apply(modifier=modifier.name)
 cut(o,phone.box("Nástroj",(83.5,90),(-114.8,-110.2),(1200.8,1206.2),PAD))
 # Flexible hooked corners retract independently before forward removal.
 for sign,x in ((-1,-78),(1,86)):
  latch=box(carrier,"HMI | západka "+str(sign),(x-4,x+4),(-122,-120.7),(1237,1246),AUX,1)
  drive(latch,"location",c,REMOVE,("-.012" if sign<0 else ".012")+"*min(1,p/0.3)",0)
  box(carrier,"HMI | tělo západky "+str(sign),(x-4,x+4),(-118,-103),(1246.4,1249),SHELL,.6)
 plug=empty(chest,"USB | zasunutí koncovky",tilted);pp=Parts(usb,plug)
 drive(plug,"location",c,REMOVE,"0.015*min(1,p/0.3)",0)
 box(pp,"USB | zasouvaný jazýček",(84.5,89.3),(-114.3,-110.7),(1201.4,1205.6),METAL,.4)
 box(pp,"USB | rozpojitelný USB-C",(89,97),(-115,-110),(1200,1207),USB,1)
 box(pp,"USB | krátké odlehčení",(97,101),(-114.8,-110.2),(1200.4,1206.6),PAD,.7)
 # Flex from USB plug to fixed side of hinge. Geometry follows BOTH pull and tilt.
 cablepaths=[]
 for angle in (0,65):
  for un in (0,15):
   R=Matrix.Rotation(radians(-angle),3,"X");O=Vector(pivot)
   z=[O+R@(Vector(q)-O) for q in [(101+un,-112.5,1203.5),(108+un,-112.5,1203.5),(117+un/2,-112,1208),(122,-110,1225),(122,-105,1240)]]
   z.extend(map(Vector,[(121,-99,1251),(115,-88,1258),(108,-76,1260)]));cablepaths.append(sig["rounded"](z,7))
 frontwire=wire(Parts(usb,datum),"USB | chráněná ohebná propojka",cablepaths[0],4.6,USB,0)
 # Each point turns about the physical hinge. The phone endpoint remains on
 # the plug, including partial tilt and unplugging. Ease the final length into
 # a fixed strain relief on the shoulder.
 for j,pt in enumerate(frontwire.data.splines[0].points):
  q=cablepaths[0][j];delta=cablepaths[1][j]-q
  w=max(0,min(1,(len(cablepaths[0])-1-j)/(len(cablepaths[0])*.25)))
  # Points downstream of the hinge-side fixed ferrule stay on the shoulder.
  if j==len(cablepaths[0])-1:w=0
  ang=f"(-radians(sklon)*{w:.7f})"
  dy,dz=q.y-pivot[1],q.z-pivot[2]
  for ix,expr in ((0,f"{q.x/1000:.10f}+{delta.x/1000:.10f}*min(1,vysuv/0.3)"),
                  (1,f"{pivot[1]/1000:.9f}+({dy/1000:.9f})*cos({ang})-({dz/1000:.9f})*sin({ang})"),
                  (2,f"{pivot[2]/1000:.9f}+({dy/1000:.9f})*sin({ang})+({dz/1000:.9f})*cos({ang})")):
   drv=pt.driver_add("co",ix).driver
   for vname,key in (("sklon",TILT),("vysuv",REMOVE)):
    v=drv.variables.new();v.name=vname;v.targets[0].id=c;v.targets[0].data_path='["'+key+'"]'
   drv.expression=expr
 # Sleeve stitched to the outer surface of the shoulder strap, not the skin.
 st=s.objects["Postroj | polstrované rameno P"];should=[]
 for i in range(81,-1,-1):
  ring=station(st,i);mid=(ring[2]+ring[3])/2;normal=((ring[2]+ring[3]-ring[0]-ring[1])/2).normalized()
  should.append(mid+(ring[2]-ring[3]).normalized()*6+normal*2.35)
 shoulder_path=[Vector((108,-76,1260)),*should]
 wire(Parts(usb,datum),"USB | textilní kapsa přes rameno",shoulder_path,5.6,USB,0)
 def length(path):return sum((a-b).length for a,b in zip(path,path[1:]))
 # The rear short harness segment stretches geometrically with body lean.
 # Let the cable slide through a fairlead into a protected rolling U.
 fixed=Vector((70,167,1188));mid=Vector((80,151,1190));ppoints=[]
 for a in (0,12,23):
  top=bat["shift_body"](should[-1],a);mid_a=mid.lerp(bat["shift_body"](mid,a),.5)
  ppoints.append(sig["rounded"]([top,mid_a,fixed],5))
 trans=wire(Parts(usb,root),"USB | vedení v zadním pásu",ppoints[0],5.4,USB,0);flex(c,trans,"Trup ",ppoints)
 # Sleeve and cable model represent one protected outside envelope.
 b=Parts(usb,root);wire(b,"USB | průběžná průchodka do zásobníku",[fixed,(52,163,1188),(28,155,1185),(15,151,1186),(15,151,1193)],5.2,USB)
 store=bat["tray"](b,"USB | zásobník pohyblivé rezervy",(-19,22),(142,159),(1189,1291),2,SHELL)
 for x in (-13,15):cut(store,bat["rod"](b,"Nástroj",(x,151,1187),(x,151,1195),5.4,USB))
 lid=box(b,"USB | víko zásobníku",(-19,22),(159,161),(1189,1291),SHELL,1);hide(lid,c)
 plans=[]
 for path in ppoints:
  h=1272-(length(path)-length(ppoints[0]))/2
  plans.append([Vector((15,151,1193)),*[Vector((1+14*cos(pi*j/36),151,h+14*sin(pi*j/36))) for j in range(37)],Vector((-13,151,1193))])
 roll=wire(b,"USB | pohyblivá zásoba U",plans[0],4.2,USB,0);flex(c,roll,"Zásoba ",plans)
 roll["Poloměr modelu [mm]"]=14.;roll["Délka přechodu [mm]"]=[round(length(v),2) for v in ppoints]
 wire(b,"USB | chráněný výstup ze zásobníku",[(-13,151,1193),(-13,151,1182),(-27,151,1178),(-34,156,1186),(-34,156,1304)],4.8,USB)
 # Main enclosure above the battery handle, supported by the fixed metal backplate.
 for x in (-47,55):
  box(p,"Řízení | stojina",(x-3,x+3),(170.5,174.8),(1200,1330),METAL,.8)
  box(p,"Řízení | přilepená patka stojiny",(x-7,x+7),(174.8,175),(1200,1209),METAL)
  bat["rod"](p,"Řízení | montážní čep",(x,171,1326),(x,177,1326),4,METAL)
 housing=bat["tray"](p,"Řízení | skříň 110 × 75 × 32",(-51,59),(147,177),(1306,1381),2,SHELL)
 lid=box(p,"Řízení | servisní víko",(-51,59),(177,179),(1306,1381),SHELL,1);hide(lid,c)
 for name,x,col in (("USB Android",-34,USB),("CAN motor",-18,CANM),("CAN senzory",-2,CANS),("AUX",14,AUX),("STOP stav",30,STOP),("LV vstup",46,METAL)):
  cut(housing,p.box("Nástroj",(x-4.1,x+4.1),(152,160),(1304,1309),SHELL))
  box(p,"Port | "+name,(x-4,x+4),(152.1,159.9),(1301,1311),col,.6)
 # USB exit stays in the central bay without routing through the board.
 box(p,"Řízení | nosná deska",(-47,31),(154,155.6),(1313,1376),PCB,1)
 box(p,"Řízení | Teensy 4.1 – obálka",(-44,16.96),(156.5,160),(1351,1368.78),(.11,.35,.30,1),.6)
 for x,col in ((-31,CANM),(-7,CANS)):
  box(p,"Řízení | CAN transceiver",(x,x+13),(156,161),(1321,1331),col,.5)
 box(p,"Řízení | pánevní IMU",(-38,-28),(156,159),(1336,1345),AUX,.7)
 box(p,"Řízení | přepážka DC/DC",(33,35),(149,175),(1310,1378),METAL,.3)
 box(p,"Řízení | DC/DC prostor",(38,55),(151,170),(1320,1373),AUX,1)
 wire(p,"USB | vnitřní propoj k Teensy",[(-34,156,1311),(-43,165,1318),(-44,165,1348),(-41,160,1354)],3.6,USB)
 # Physical endpoint reaches the USB port, keep the compensator independent of battery travel.
 wire(b,"USB | přívod do konektoru MCU",[(-34,156,1304),(-34,156,1306)],4,USB,0)
 run_path(str(D/"skripty/rizeni_sbernice.py"))["install"](s,c,net,root,Parts,box,wire,bat,geo,sig)
 for group in (chest,usb,elec,net):
  for obj in group.objects:obj["Řídicí instalace"]=True
