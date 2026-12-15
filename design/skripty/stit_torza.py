"""Pevný štít trupu, dvoudílné pásy a pravý rámový dok. V souřadnicích pánve, mm."""
from math import sin,cos,pi,radians
from pathlib import Path
from runpy import run_path
import bpy
from mathutils import Vector,Matrix
D=Path(__file__).resolve().parent.parent
bat=run_path(str(D/"skripty/zadni_baterie.py"));geo=bat["geom"];Parts=geo["Parts"];box=bat["box"];drive=bat["drive"]
FRAME=(.24,.39,.45,1);SKIN=(.12,.33,.41,1);FOAM=(.21,.56,.52,1);WEB=(.21,.34,.40,1);LOCK=(.92,.54,.17,1);USB=(.18,.66,.68,1)
OPEN="Rozepnout trupové pásy";SIZE="Seřízení pásů pro pózu";TAG="Štít torza"
def fillet(o,width):
 geo["soften"](o,width);return o
def sm(t):
 t=max(0,min(1,t));return t*t*(3-2*t)
def patch(p,n,coords,nu,nv,col):
 vertices=[];faces=[]
 for layer in (0,1):
  for i in range(nu+1):
   for j in range(nv+1):vertices.append(coords(i/nu,j/nv,layer))
 def v(l,i,j):return l*(nu+1)*(nv+1)+i*(nv+1)+j
 for i in range(nu):
  for j in range(nv):
   for l in (0,1):faces.append((v(l,i,j),v(l,i+1,j),v(l,i+1,j+1),v(l,i,j+1)))
 for j in range(nv):
  for i in (0,nu):faces.append((v(0,i,j),v(0,i,j+1),v(1,i,j+1),v(1,i,j)))
 for i in range(nu):
  for j in (0,nv):faces.append((v(0,i,j),v(0,i+1,j),v(1,i+1,j),v(1,i,j)))
 o=p.mesh(n,vertices,faces,col)
 for f in o.data.polygons:f.use_smooth=True
 return o
def install(s,c):
 root=s.objects[bat["ROOT"]];bdy=s.objects["Figurína | tělo 1700 mm"]
 group=bpy.data.collections.new("Trup | štít, pásy a pravý dok");s.collection.children.link(group);p=Parts(group,root)
 c[OPEN]=0.;c.id_properties_ui(OPEN).update(min=0.,max=1.,description="Přední rozepnutí obou spon")
 c[SIZE]=0;c.id_properties_ui(SIZE).update(min=0,max=2,description="Ručně nastavená délka pro stoj / střed / hlubší předklon")
 c["Zobrazit figurínu"]=True;c.update_tag();bpy.context.view_layer.update()
 figure=bdy.evaluated_get(bpy.context.evaluated_depsgraph_get());inv=figure.matrix_world.inverted()@root.matrix_world
 def pt(a,z,d=0):
  a=radians(a);direction=Vector((sin(a),cos(a),0));org=Vector((4,22,z))
  ok,hit,_,_=figure.ray_cast(inv@(org/1000),inv.to_3x3()@direction);assert ok,(a,z)
  return inv.inverted()@hit*1000+direction*d
 def lower(a):return 1309-186*sm((abs(a)-30)/24)
 def upper(a):return 1401-50*(abs(a)/69)**2
 def surface(u,v,l,sg=None):
  a=-69+138*u if sg is None else sg*(12+53*u)
  low=lower(a)+(0 if sg is None else 9);high=upper(a)-(0 if sg is None else 7)
  z=low+(high-low)*v
  d=13.0+3.6*l if sg is None else 2.2+9.9*l+1.7*(1-l)*(1-sm(min(u,1-u,v,1-v)/.10))
  return pt(a,z,d)
 shell=patch(p,"Trup | pevný zadní štít",surface,96,26,SKIN);fillet(shell,.7)
 for sg in (-1,1):
  tag="P" if sg<0 else "L";x=4+sg*69
  pad=patch(p,"Trup | měkká boční a zádová vložka "+tag,lambda u,v,l:surface(u,v,l,sg),40,24,FOAM);fillet(pad,.7)
  for z in (1137,1250):
   a=sg*59;end=pt(a,z,15.2);bat["rod"](p,"Trup | čep vložky "+tag,pt(a,z,11),end,7,FRAME)
  # Four dedicated mounting feet register on the permanent metal backplate.
  for z in (1116,1184):
   foot=box(p,"Trup | navařovací patka "+tag,(x-4.5,x+4.5),(169,175),(z-8,z+8),FRAME,.6)
   geo["cut"](foot,bat["rod"](p,"Nástroj",(x,168,z),(x,174,z),3.3,FRAME))
  rail=p.loft("Trup | nosná stojina "+tag,[[(x+dx,y,z) for dx,y in ((-4.5,y0),(4.5,y0),(4.5,y1),(-4.5,y1))] for z,y0,y1 in ((1106,161,169),(1120,161,169),(1132,170.8,174.6),(1152,170.8,174.6),(1168,161,169),(1245,161,169))],FRAME);fillet(rail,.5)
  for z in (1116,1184):
   geo["cut"](rail,bat["rod"](p,"Nástroj",(x,159,z),(x,170,z),4.5,FRAME))
   bat["rod"](p,"Trup | šroub M4 "+tag,(x,161,z),(x,174,z),3.1,FRAME)
   hd=bat["rod"](p,"Trup | hlava M4 "+tag,(x,157.5,z),(x,161,z),7,FRAME);geo["cut"](hd,bat["rod"](p,"Nástroj",(x,157,z),(x,160,z),3.4,FRAME,6))
  for z in (1150,1237):
   end=pt(60*sg,z,20.0)
   patch(p,"Trup | patice ramene "+tag,lambda u,v,l:pt(sg*(57+6*u),z-10+20*v,16.3+4*l),8,4,FRAME)
   bat["rod"](p,"Trup | rameno křídla "+tag,(x,171.1 if z==1150 else 165,z),end,7.7,FRAME)
 # Locate torso rings from inside. In the armpit the simplified mannequin
 # blends arm into flank; use two belt elevations below the junction.
 from math import atan2
 def rotate(q,ang):return bat["shift_body"](q,ang)
 def keys(o,states,select,openable=False):
  o.shape_key_add(name="Stoj")
  for i,coords in enumerate(states[1:],1):
   k=o.shape_key_add(name="Seřízení "+str(i),from_mix=False)
   for v,q in zip(k.data,coords):v.co=Vector(q)/1000
   drive(k,"value",c,select,"p=="+str(i))
 def belt(sg,z):
  name=("horní" if z>1180 else "dolní")+(" L" if sg>0 else " P")
  # A wide sliding buckle at the rim is mechanically attached through the shell;
  # web exits the outboard side, the padding starts further towards the sternum.
  anchor=pt(67*sg,z,21)
  bat["rod"](p,"Pás | nosný průvlak "+name,pt(67*sg,z,14),anchor,10,FRAME)
  def point(t,dz,depth,pose):
   ang=(0,12,23)[pose];start=pt(67*sg,z+dz,21+depth)
   b=rotate(pt(97*sg,z+dz,8+depth),ang)
   if t<=.36:
    u=t/.36
    # Stay on the outside of the torso while fixed and mobile stations diverge.
    side=Vector((sg*(7+3*pose)*sin(pi*u),0,0))
    return start.lerp(b,u)+side
   u=(t-.36)/.64
   return rotate(pt(sg*(97+73*u),z+dz,8+depth),ang)
  def strip(pre,t0,t1,half,deep,col):
   states=[];N=48
   for pose in (0,1,2):
    rings=[[point(t0+(t1-t0)*j/N,dz,dd,pose) for dz,dd in ((-half,deep[0]),(half,deep[0]),(half,deep[1]),(-half,deep[1]))] for j in range(N+1)]
    states.append([v for ring in rings for v in ring])
   o=p.loft(pre+name,[states[0][j:j+4] for j in range(0,len(states[0]),4)],col)
   keys(o,states,SIZE)
   op=o.shape_key_add(name="Uvolnit vpředu",from_mix=False)
   for j,v in enumerate(op.data):
    u=t0+(t1-t0)*(j//4)/N;w=sm((u-.35)/.65)
    v.co+=Vector((sg*33*w,-38*w,0))/1000
   drive(op,"value",c,OPEN,"p")
   if pre.startswith("Pás | popruh"):
    lengths=[]
    for arr in states:
     ctr=[sum(arr[j:j+4],Vector())/4 for j in range(0,len(arr),4)]
     lengths.append(round(sum((b-a).length for a,b in zip(ctr,ctr[1:])),2))
    o["Volná délka větve [mm]"]=lengths
  strip("Pás | popruh ",0,1,14,(0,2.4),WEB)
  strip("Pás | hrudní polstrování ",.43,.94,16,(-4,0),FOAM)
  # Free tail doubles back on the exterior. Each length setting consumes an
  # equal amount of the reserve. Longest free setting retains about 40 mm.
  edges=[]
  for pose in (0,1,2):
   line=[point(j/120,0,1.2,pose) for j in range(121)];ls=[0.]
   for aa,bb in zip(line,line[1:]):ls.append(ls[-1]+(aa-bb).length)
   edges.append(ls)
  reserves=[edges[2][-1]-ls[-1]+40 for ls in edges]
  states=[];params=[]
  for pose,ls in enumerate(edges):
   rings=[];tt=[]
   for j in range(33):
    desired=ls[-1]-reserves[pose]*j/32
    idx=next((k for k in range(120) if ls[k+1]>=desired),119)
    t=(idx+(desired-ls[idx])/(ls[idx+1]-ls[idx]))/120;tt.append(t)
    rings.append([point(t,dz,dd,pose) for dz,dd in ((-12,3.8),(12,3.8),(12,5.3),(-12,5.3))])
   states.append([v for ring in rings for v in ring]);params.append(tt)
  tail=p.loft("Pás | vratný konec "+name,[states[0][j:j+4] for j in range(0,len(states[0]),4)],(.27,.43,.46,1))
  keys(tail,states,SIZE);tail["Vratná zásoba [mm]"]=[round(i,2) for i in reserves]
  # Release displacement follows the same local strap station after adjustment.
  for pose,tt in enumerate(params):
   k=tail.shape_key_add(name="Rozepnutí "+str(pose),from_mix=False)
   for j,v in enumerate(k.data):
    w=sm((tt[j//4]-.35)/.65);v.co+=Vector((sg*33*w,-38*w,0))/1000
   drv=k.driver_add("value").driver
   for var,key in (("r",OPEN),("s",SIZE)):
    vv=drv.variables.new();vv.name=var;vv.targets[0].id=c;vv.targets[0].data_path='["'+key+'"]'
   drv.expression="r*(s=="+str(pose)+")"
  # Female socket has an open throat, the opposite half has the captured tongue.
  solids=[("přední spona ",(-16,0),(-5,1),(-11,11)),("západkový jazyk ",(0,8),(-3.6,-.6),(-5,5))] if sg<0 else [
   ("přední spona ",(9,16),(-5,1),(-11,11)),("horní okraj spony ",(0,10),(-5,1),(6.1,10.9)),
   ("dolní okraj spony ",(0,10),(-5,1),(-10.9,-6.1)),("kryt jazyku ",(0,10),(-5,-4.05),(-6.1,6.1)),("záda spony ",(0,10),(0,1),(-6.1,6.1))]
  # Rounded cross-bar represents the return of web at the accessible front clasp.
  solids.append(("stavěcí můstek ",(sg*15-2,sg*15+2),(-7,1),(-12,12)))
  for prefix,extent,yr,zr in solids:
   states=[]
   for pose,ang in enumerate((0,12,23)):
    base=pt(180,z,9.3);base.x=4
    states.append([rotate(base+Vector((dx,dy,dz)),ang) for dz in zr for dx,dy in ((extent[0],yr[0]),(extent[1],yr[0]),(extent[1],yr[1]),(extent[0],yr[1]))])
   o=p.loft("Pás | "+prefix+name,[states[0][:4],states[0][4:]],LOCK if "spon" in prefix else FRAME);keys(o,states,SIZE)
   k=o.shape_key_add(name="Rozpojení",from_mix=False)
   for v in k.data:v.co+=Vector((sg*33,-38,0))/1000
   drive(k,"value",c,OPEN,"p")
 for z in (1144,1205):
  for sg in (-1,1):belt(sg,z)
 # After peeling the lumbar pad clear, guide it forward past the new thoracic shield.
 lin=s.objects["Opěrka | vyjmutí obou výstelek"]
 f=next(fc for fc in lin.animation_data.drivers if fc.data_path=="location" and fc.array_index==1)
 f.driver.expression="-0.014*min(1,p/.25)-.018*max(0,min(1,(p-.68)/.17))"
 run_path(str(D/"skripty/telefon_na_ramu.py"))["install"](s,c,group,p,root)
 for o in group.objects:o[TAG]=True
 c["Zobrazit figurínu"]=False;c.update_tag();bpy.context.view_layer.update()
