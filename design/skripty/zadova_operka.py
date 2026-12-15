"""Zádová opora na pevné nosné desce. Geometrie v milimetrech, měřeno na neutrální figuríně."""
from math import sin,cos,pi
from pathlib import Path
from runpy import run_path
import bpy
from mathutils import Vector
D=Path(__file__).resolve().parent.parent
bat=run_path(str(D/"skripty/zadni_baterie.py"));geo=bat["geom"];Parts=geo["Parts"]
SHELL=(.13,.37,.45,1); PAD=(.20,.57,.53,1); FOOT=(.28,.40,.45,1); LOOP=(.12,.19,.23,1)
COL="Záda | tvarovaná opěrka";REMOVE="Sejmout zádové výstelky"
def signed(v,k):return (-1 if v<0 else 1)*abs(v)**k
def install(s,c):
 col=bpy.data.collections.new(COL);s.collection.children.link(col)
 root=s.objects[bat["ROOT"]];p=Parts(col,root)
 c[REMOVE]=0.;c.id_properties_ui(REMOVE).update(min=0.,max=1.,description="Servis mimo tělo: obě výstelky vpřed o 14 mm a poté nahoru o 145 mm.")
 c["Přídavek výstelky mm"]=0.;c.id_properties_ui("Přídavek výstelky mm").update(min=0.,max=3.,description="Přídavek materiálu na líc v centrální oblasti. Rozsah pro porovnání v CAD.")
 carrier=bat["empty"](col,"Opěrka | vyjmutí obou výstelek",root);bat["drive"](carrier,"location",c,REMOVE,"-0.014*min(1,p/0.4)",1);bat["drive"](carrier,"location",c,REMOVE,"0.145*max(0,(p-0.4)/0.6)",2)
 soft=Parts(col,carrier)
 # Trace neutral posterior body skin directly on the saved anthropometric proxy.
 body=s.objects["Figurína | tělo 1700 mm"];old=c["Zobrazit figurínu"];c["Zobrazit figurínu"]=True;c.update_tag();bpy.context.view_layer.update()
 dg=bpy.context.evaluated_depsgraph_get();figure=body.evaluated_get(dg)
 def skin(x,z):
  m=figure.matrix_world.inverted()@root.matrix_world
  good,hit,_,_=figure.ray_cast(m@Vector((x/1000,.32,z/1000)),m.to_3x3()@Vector((0,-1,0)))
  if not good:raise ValueError((x,z))
  return (m.inverted()@hit).y*1000
 def surf(x,z):
  t=max(0,min(1,(z-1215)/32))
  return skin(x,z)+13.0-2.6*t*t*(3-2*t)
 # Concentric superelliptic loops give rounded edges in all three views.
 def panel(parts,name,sg,z0,z1,half,kind):
  rings=10;n=72;verts=[];faces=[]
  for face in (0,1):
   for j in range(rings+1):
    r=j/rings
    for i in range(n if j else 1):
     phi=2*pi*i/n;v=r*signed(sin(phi),.67);z=(z0+z1)/2+(z1-z0)*v/2
     waist=max(0.,1-abs(z-1198)/68)
     x=4+sg*(39+2*v-3*waist+(half-7*waist)*r*signed(cos(phi),.72))
     border=max(0,(r-.75)/.25);ease=border*border*(3-2*border)
     if kind=="liner": y=surf(x,z)-1.0 if face else skin(x,z)+1.4+5.0*ease
     else:y=surf(x,z)+(3.2 if face else 0)+(.5*ease if face==0 else -.3*ease)
     verts.append((x,y,z))
  step=1+rings*n
  def index(f,j,i):return f*step+(0 if not j else 1+(j-1)*n+i%n)
  for face in (0,1):
   for i in range(n):
    faces.append((index(face,0,0),index(face,1,i),index(face,1,i+1)))
   for j in range(1,rings):
    for i in range(n):faces.append((index(face,j,i),index(face,j,i+1),index(face,j+1,i+1),index(face,j+1,i)))
  for i in range(n):faces.append((index(0,rings,i),index(1,rings,i),index(1,rings,i+1),index(0,rings,i+1)))
  o=parts.mesh(name,verts,faces,PAD if kind=="liner" else SHELL)
  if kind=="liner":
   o.shape_key_add(name="Standard")
   key=o.shape_key_add(name="Silnější výstelka +3 mm",from_mix=False)
   for i in range(step):
    ring=0 if i==0 else 1+(i-1)//n
    taper=max(0,min(1,(1-ring/rings)/.25))
    key.data[i].co.y-=.003*taper
   bat["drive"](key,"value",c,"Přídavek výstelky mm","max(0,min(1,p/3))")
  for f in o.data.polygons:f.use_smooth=True
  return o
 for sg,tag in ((1,"P"),(-1,"L")):
  shell=panel(p,"Opěrka | tvarovaná skořepina "+tag,sg,1080,1264,23,"shell")
  liner=panel(soft,"Opěrka | odnímatelná výstelka "+tag,sg,1085,1259,20,"liner")
  for z in (1131,1226):
   x=4+sg*37
   # Two hook/loop strips bridge the 1 mm service seam.
   rings=[[(x+dx,surf(x+dx,z+dz)+yy,z+dz) for dx,dz in ((-9,-14),(9,-14),(9,14),(-9,14))] for yy in (-1.12,.12)]
   p.loft("Opěrka | suchý zip "+tag,rings,LOOP)
 for z in (1124,1131):
  # Separate ribs join the two rigid wings across the spine, behind the padding.
  stations=(-39,-24,-8,4,16,32,47);rings=[]
  for x in stations:
   y=surf(x,z)+3.1
   rings.append([(x,y+dy,z+dz) for dy,dz in ((0,-3),(3.5,-3),(3.5,3),(0,3))])
  p.loft("Opěrka | zadní spojovací žebro",rings,FOOT)
 # The saddle registers against the central web between plate lightening apertures.
 # The front of the welded tapped pad is accessible when the textile liner is removed.
 for x in (-5.5,13.5):
  shoe=bat["box"](p,"Opěrka | navařovací patka s pouzdry",(x-4.3,x+4.3),(168,175),(1111,1143),FOOT,.6)
  flange=bat["box"](p,"Opěrka | odnímatelná příruba",(x-4.3,x+4.3),(165,168),(1111,1143),FOOT,.5)
  # Local cable clearances around the existing DC and LV vertical harnesses.
  for base in (shoe,flange):
   for ox,oy,r in ((4,168,7.3),(22,169.5,5.3)):
    geo["cut"](base,p.vertical("Nástroj",ox,oy,[(1108,r),(1146,r)],FOOT,64))
  for z in (1116,1138):
   for o,diam in ((shoe,3.3),(flange,4.4)):
    geo["cut"](o,bat["rod"](p,"Nástroj",(x,164,z),(x,174,z),diam,FOOT))
   bat["rod"](p,"Opěrka | montážní dřík M4",(x,165,z),(x,173,z),3.1,FOOT)
   head=bat["rod"](p,"Opěrka | hlava M4",(x,162,z),(x,165,z),7,FOOT)
   geo["cut"](head,bat["rod"](p,"Nástroj",(x,161,z),(x,164,z),3.4,FOOT,6))
  for z in (1124,1131):
   y=surf(x,z)+6.5;rings=[]
   for yy,h in ((y,2.4),(y+5,3),(164,3.3),(165.1,3.3)):
    rings.append([(x+dx,yy,z+dz) for dx,dz in ((-2.6,-h),(2.6,-h),(2.6,h),(-2.6,h))])
   p.loft("Opěrka | hloubková konzola",rings,FOOT)
 # Upper pair provides a second reaction station 80 mm above the lower bolts.
 # The access hole is hidden by the fully removable liner when worn.
 for x,tag in ((-27.5,"L"),(35.5,"P")):
  shell=s.objects["Opěrka | tvarovaná skořepina "+tag]
  z=1196
  geo["cut"](shell,bat["rod"](p,"Nástroj",(x,96,z),(x,152,z),9.2,FOOT,36))
  shoe=bat["box"](p,"Opěrka | horní navařovací patka "+tag,(x-4.1,x+4.1),(168,175),(1188,1208),FOOT,.6)
  flange=bat["box"](p,"Opěrka | horní příruba "+tag,(x-4.1,x+4.1),(165,168),(1190,1207),FOOT,.5)
  for o,diam in ((shoe,3.3),(flange,4.4)):
   geo["cut"](o,bat["rod"](p,"Nástroj",(x,164,z),(x,174,z),diam,FOOT))
  bat["rod"](p,"Opěrka | horní dřík M4 "+tag,(x,165,z),(x,173,z),3.1,FOOT)
  head=bat["rod"](p,"Opěrka | horní hlava M4 "+tag,(x,162,z),(x,165,z),7,FOOT)
  geo["cut"](head,bat["rod"](p,"Nástroj",(x,161,z),(x,164,z),3.4,FOOT,6))
  zz=1203;near=surf(x,zz)+3.0
  rings=[[(x+dx,y,zz+dz) for dx,dz in ((-2.6,-2),(2.6,-2),(2.6,2),(-2.6,2))] for y in (near,165.1)]
  p.loft("Opěrka | horní hloubková konzola "+tag,rings,FOOT)
 for o in col.objects:o["Zádová opěrka"]=True
 c["Zobrazit figurínu"]=old;c.update_tag();bpy.context.view_layer.update()