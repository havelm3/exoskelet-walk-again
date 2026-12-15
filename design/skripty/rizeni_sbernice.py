"""Fyzické vedení dvou oddělených CAN a samostatné kabelové komory pro pohyb kyčle."""
from math import sin,cos,pi,radians
from pathlib import Path
from runpy import run_path
import bpy
from mathutils import Vector
D=Path(__file__).resolve().parent.parent
M=(.65,.36,.78,1);S=(.20,.68,.44,1);CASE=(.17,.23,.33,1);STOP=(.85,.29,.26,1);LOW=(.45,.49,.53,1)
def install(scene,c,col,root,Parts,box,wire,bat,geo,sig):
 ik=run_path(str(D/"skripty/integrace_iko.py"))
 p=Parts(col,None);thigh=scene.objects["Kyčel IKO | pohyb"];axis=scene.objects["Kyčel IKO | pevná osa"]
 def own(o,owner):
  o.parent=owner;o.matrix_parent_inverse=owner.matrix_world.inverted()
  return o
 def guide(n,pts,d,colr,owner=root,rounding=7):
  # The visibly coloured outer envelope is a dedicated rugged conduit/jacket.
  return own(wire(p,n,pts,d,colr,rounding),owner)
 def devbox(n,x,y,z,cc,owner=root):
  return own(box(p,n,x,y,z,cc,1),owner)
 # MCU motor/sensor ports each use two inline legs, with a centre-node tap.
 for i,(name,x,cc) in enumerate((("Motor",-18,M),("Senzor",-2,S))):
  y=183 if name=="Motor" else 132
  guide("CAN "+name+" | krátká odbočka",[(x,156,1302),(x,156,1299),(x,y,1295),(x,y,1284)],3.8,cc)
  devbox("CAN "+name+" | průběžný spoj",(x-7,x+5),(y-4,y+4),(1279,1285),cc)
 # Low-voltage and independent stop: reserve a separate harness/isolated feed on the fixed distribution bay.
 for name,x,x0,cc in (("LV jištěný přívod",46,15,LOW),("Stav nezávislého STOP",30,-3,STOP)):
  y=162 if x==46 else 154
  # Low-voltage branch/fault-state contact enter the existing fixed bay on
  # its anterior wall, entirely below the removable cartridge.
  station=22 if x==46 else -19
  guide(name+" | samostatná chránička",[(x,156,1302),(x,156,1295),(x,170,1288),(station,170,1278),(station,169.5,1050),
         (station,173,1038),(station,181,1034),(station,202,1034)],4,cc)
  bay=scene.objects["DC | pevná servisní skříň"]
  geo["cut"](bay,bat["rod"](p,"Nástroj",(station,200,1034),(station,206,1034),5.2,cc))
  bay["Opracování pro sběrnici"]="Dva vstupy Ø5,2 do pevné nízkonapěťové přípojky"
  own(sig["grommet"](p,"DC rozhraní | "+name,(station,199.9,1034),(0,1,0),2.02,4),root)
 # Optional AUX is sealed with a removable cap; no fictitious LiDAR or EEG cable.
 devbox("AUX | krytka rezervy LiDAR",(10,18),(152,160),(1299,1301),(.72,.59,.22,1))
 for side,sg in (("X+",1),("X−",-1)):
  def X(x):return x if sg>0 else 8-x
  def co(v):return Vector((X(v[0]),v[1],v[2]))
  def sec(n,x0,x1,r0,r1,first,last,cc,owner=root):
   rings=[]
   for j in range(int(abs(last-first))+1):
    a=radians(first+(last-first)*j/int(abs(last-first)))
    rings.append([co((217+xx,32+r*sin(a),824-r*cos(a))) for xx,r in ((x0,r0),(x1,r0),(x1,r1),(x0,r1))])
   return own(p.loft("CAN "+side+" | "+n,rings,cc),owner)
  def lead(n,pts,cc=M,owner=root,d=4):
   return guide("CAN "+side+" | "+n,[co(v) for v in pts],d,cc,owner)
  def part(n,xx,yy,zz,cc,owner=root):return devbox("CAN "+side+" | "+n,sorted(map(X,xx)),yy,zz,cc,owner)
  # Sensor backbone lands at the existing pelvic aggregator; the heel ADC/IMU
  # and full sensor harness below it already exist on both sides.
  yy=153 if sg>0 else 176
  xx=162 if sg>0 else 177
  xs=-4
  y0=132
  path=[(xs,159,1281),(12,y0,1282),(58,y0,1282),(60,139,1264),(57,145,1160),(68,149,1146),
        (100,169,1130),(125,170,1080),(147,yy,1030),((157,yy,970) if sg>0 else (177,yy,990)),(xx,yy,950),(xx,yy,942)]
  starting=Vector((-2+sg*5,132,1282));guide("CAN "+side+" | senzory až k pánvi",[starting,*[co(v) for v in path[1:]]],4.6,S)
  lid=scene.objects[("" if sg>0 else "FIT X− | ")+"Pánev | skříň senzorového rozbočovače | víko"]
  geo["cut"](lid,p.vertical("Nástroj",X(xx),yy,[(939,2.4),(945,2.4)],S));lid["Opracování pro sběrnici"]="Ø4,8 mm pro senzorový přívod"
  own(sig["grommet"](p,"CAN "+side+" | průchod senzory",co((xx,yy,945.1)),(0,0,1),2.32,4),root)
  # Fixed motor trunk terminates at the hip controller; the continuing branch
  # goes through its own rolling bend on the front half of the same axis plane.
  y0=183
  path=[(0,183,1282),(22,y0,1282),(62,y0,1282),(66,159,1258),(49,157,1162),(73,164,1140),
        (113,180,1115),(143,193,1080),(183,191,1040),(224,169,1002),(266,116,963),(293,50,929),(306,-8,903),(306,-29,876),(299,-30,846),(299,-20,846),(306,-20,846)]
  guide("CAN "+side+" | motorový kmen k prvnímu měniči",[Vector((-18+sg*5,183,1282)),*[co(v) for v in path[1:]]],4.6,M)
  part("kyčel | průběžný spoj k měniči",(301,311),(-24,-16),(842,850),M)
  lead("kyčel | krátký přívod do skříně",[(306,-20,846),(306,-12,846)])
  for tag,xx,y,z,owner in (("kyčel",306,-12,846,root),("koleno",274,-40,489,thigh)):
   case=scene.objects["FIT "+side+" | "+tag+" měnič | vana"]
   geo["cut"](case,bat["rod"](p,"Nástroj",co((xx,y-1,z)),co((xx,y+4,z)),5,M))
   lead(tag+" | vnitřní přívod k desce",[(xx,y,z),(xx,y+6,z)],M,owner,3.8)
   case["Opracování pro sběrnici"]="Ø5 mm na přední stěně, oddělené od DC a fází"
   own(sig["grommet"](p,"CAN "+side+" | "+tag+" průchodka dat",co((xx,y-2.1,z)),(0,1,0),2.32,4),owner)
  f,a0,aend=map(radians,(-130.,-75.,-103.));ri,ro=42.,72.;rat=ri/(ri+ro);plane=124.
  def at(r,a,t=0):return Vector((217+plane,32+r*sin(a)+t*cos(a),824-r*cos(a)+t*sin(a)))
  specs=[]
  for j in range(31):
   u=j/30;specs.append((f*(1-u)+a0*u,(1-u)+rat*u,ri,0))
  for j in range(1,31):
   u=pi*j/30;specs.append((a0,rat,(ri+ro)/2-15*cos(u),15*sin(u)))
  for j in range(1,31):
   u=j/30;specs.append((a0*(1-u)+aend*u,rat*(1-u),ro,0))
  pts=[co(at(r,a,t)) for a,k,r,t in specs]
  flex=own(wire(p,"CAN "+side+" | dynamická smyčka kyčle",pts,3.8,M,0),root)
  for pt,(a,k,r,t) in zip(flex.data.splines[0].points,specs):
   ang=f"({a:.10f}-{k*pi/180:.10f}*q)"
   for ix,exp in ((1,f".032+{r/1000}*sin({ang})+{t/1000}*cos({ang})"),(2,f".824-{r/1000}*cos({ang})+{t/1000}*sin({ang})")):
    ik["driver"](pt.driver_add("co",ix),axis,'["Úhel"]',exp)
  # Anterior compartment with the moving port on the outer face.
  sec("zadní stěna komory",120,121.2,38,77,-198,-56,CASE)
  sec("vnější obvod komory",121.2,127,75.5,77,-198,-56,CASE)
  sec("vnitřní obvod komory",121.2,127,38,39.4,-198,-56,CASE)
  cover=sec("víko komory",127,128.2,38,77,-198,-56,CASE)
  tool=sec("výřez vnitřního konce",119,131,36,49,-73,-55,CASE)
  # Keep the inner fixed return out of the swept DC elbow.
  for partname in ("zadní stěna komory","vnitřní obvod komory","víko komory"):
   geo["cut"](scene.objects["CAN "+side+" | "+partname],tool,keep=True)
  bpy.data.objects.remove(tool,do_unlink=True)
  for r0,r1,b0,b1 in ((39.6,45,-194,-119),(68,76,-110,-98)):
   tool=sec("vyústění",126,130,r0,r1,b0,b1,CASE);geo["cut"](cover,tool)
  for attr in ("hide_viewport","hide_render"):bat["drive"](cover,attr,c,"Zobrazit elektroniku pod víky","p")
  # Axial exit followed by anterior channels on the fixed and moving members.
  ef=at(ro,aend);em=at(ri,f)
  lead("kyčel | k vratné smyčce",[(306,-20,846),(316,-20,846),(323,-52,853),(344,-57,854),(353,-55,848),(354,ef.y,ef.z),(341,ef.y,ef.z)])
  lead("stehno | k měniči kolene",[em,(353,em.y,em.z),(358,-17,em.z),(361,-33,805),(347,-57,746),(314,-69,687),
    (287,-64,630),(274,-56,557),(274,-57,502),(274,-50,489),(274,-40,489)],M,thigh)
  # Bracketed strain reliefs on the separate anterior chamber and thigh.
  for b0,b1 in ((-57,-45),(-206,-197)):
   sec("můstek komory k pevnému krytu",119,120,67,75,b0,b1,CASE)
