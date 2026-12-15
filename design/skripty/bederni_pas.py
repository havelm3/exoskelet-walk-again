"""Jediný nosný pánevní pás pro figurínu 170 cm. Pracuje v mm v systému pánve."""
from math import sin,cos,pi,radians
from pathlib import Path
from runpy import run_path
import bpy,bmesh
from mathutils import Vector
D=Path(__file__).resolve().parent.parent
bat=run_path(str(D/"skripty/zadni_baterie.py"));geo=bat["geom"];Parts=geo["Parts"];drive=bat["drive"];patch=run_path(str(D/"skripty/stit_torza.py"))["patch"]
PAD=(.27,.53,.42,1);SKIN=(.15,.33,.31,1);WEB=(.19,.28,.29,1);METAL=(.40,.49,.51,1);LATCH=(.9,.54,.2,1)
COL="Pánev | nosný bederní pás";TAG="Nosný bederní pás";OPEN="Rozepnout bederní pás";FIT="Obvod bederního pásu mm"
def trim_scan(o):
 # The former front band and the residual lower grey panel belong to one
 # connected component in the source study. Keep the four independent islands.
 world=o.matrix_world.copy()
 def select_main(bm):
  first=max(bm.verts,key=lambda v:(world@v.co).z);front=[first];allverts={first}
  while front:
   v=front.pop()
   for e in v.link_edges:
    q=e.other_vert(v)
    if q not in allverts:allverts.add(q);front.append(q)
  return allverts
 fixed=bmesh.new();fixed.from_mesh(o.data);bmesh.ops.delete(fixed,geom=list(select_main(fixed)),context="VERTS")
 result=bpy.data.meshes.new("Pánev | zachované oddělené boční části");fixed.to_mesh(result);fixed.free();o.data=result
 o["Úprava pro nosný pás"]="Odstraněn starý pás a dolní středový plát. Čtyři oddělené části skenu zachovány."
def install(s,c):
 root=s.objects[bat["ROOT"]];col=bpy.data.collections.new(COL);s.collection.children.link(col);p=Parts(col,root)
 c[OPEN]=0.;c.id_properties_ui(OPEN).update(min=0.,max=1.,description="Přední rozepnutí obou polovin spony.")
 c[FIT]=0.;c.id_properties_ui(FIT).update(min=0.,max=30.,description="Nominální prodloužení vnější přední cesty při modelovém povolení.")
 ctrl=bat["empty"](col,"Bedra | pasivní obloukové vedení",root);ctrl.location=Vector((4,32,824))/1000
 drive(ctrl,"rotation_euler",c,"Póza těla","radians(0 if p<.5 else (12 if p<1.5 else 23))",0)
 datum=bat["empty"](col,"Bedra | pohyblivý datum",ctrl);datum.location=-ctrl.location
 m=Parts(col,datum);trim_scan(s.objects["FIT pánev | plášť s místními výřezy"])
 c["Zobrazit figurínu"]=True;c.update_tag();bpy.context.view_layer.update()
 figure=s.objects["Figurína | tělo 1700 mm"].evaluated_get(bpy.context.evaluated_depsgraph_get());inv=figure.matrix_world.inverted()@root.matrix_world
 def pt(a,z,d=0):
  a=radians(a);direction=Vector((sin(a),cos(a),0));org=Vector((4,22,z))
  ok,hit,_,_=figure.ray_cast(inv@(org/1000),inv.to_3x3()@direction);assert ok,(a,z)
  return inv.inverted()@hit*1000+direction*d
 def component(part,n,xx,r0,r1,first,last,color):
  rings=[]
  for j in range(32):
   alpha=radians(first+(last-first)*j/31)
   rings.append([(x,32+r*sin(alpha),824+r*cos(alpha)) for x,r in ((xx[0],r0),(xx[1],r0),(xx[1],r1),(xx[0],r1))])
  return part.loft(n,rings,color)
 def mid(a):return 951-17*(a/180)**1.4
 def web_z(a):
  # The front wing's lower rim is already raised by 32 mm; its actual
  # midpoint at the 144° sewing station sits 16 mm above the original web.
  # Carry this level through the buckle and the return tails.
  return mid(144)+16 if a>=135 else mid(a)
 def half(a):return 26+21*sin(radians(min(a,150)*1.12))**.8
 def web_adjust(o,parent,travel,front_weight=None):
  o.parent=parent;o.shape_key_add(name="Výchozí");k=o.shape_key_add(name="Povolení",from_mix=False)
  for i,v in enumerate(k.data):
   w=front_weight(i) if front_weight else 1.;v.co.y-=travel*w/1000
  drive(k,"value",c,FIT,travel_driver)
 # Both buckle halves must have exactly the same fore-aft position when locked.
 # Calibrate their common travel from the sum of the actual web centre-lines.
 front_centres=[]
 for sign in (-1,1):
  line=[]
  for j in range(41):
   a=144+27*j/40;z=web_z(a)
   line.append(sum((pt(sign*a,z+dz,d) for dz,d in ((-18,14.4),(18,14.4),(18,16.6),(-18,16.6))),Vector())/4)
  front_centres.append(line)
 def pair_length(amount):
  total=0.
  for line in front_centres:
   new=[v+Vector((0,-amount*(j/40)**1.5,0)) for j,v in enumerate(line)]
   total+=sum((a-b).length for a,b in zip(new,new[1:]))
  return total
 initial=pair_length(0);moves=[0.]
 for payout_target in (5,10,15,20,25,30):
  lo,hi=0.,75.
  for step in range(28):
   test=(lo+hi)/2
   if pair_length(test)-initial>payout_target:hi=test
   else:lo=test
  moves.append((lo+hi)/2)
 travel=moves[-1]
 travel_driver="+".join(f"{(b-a)/travel:.8f}*min(1,max(0,(p-{5*j})/5))" for j,(a,b) in enumerate(zip(moves,moves[1:])))
 for sg,tag,side in ((1,"L","X+"),(-1,"P","X−")):
  X=lambda r:4+sg*r
  rang=lambda a,b:sorted((X(a),X(b)))
  # Side fixed anchors are matched split saddles on the original metal rail.
  x0,y0,z0=sg*183+4,137,984;center=Vector((x0,y0,z0));along=Vector((-sg*.57,.8216,0)).normalized();wide=Vector((sg*.8216,.57,0)).normalized()
  def cp(u,v,h):return center+along*u+wide*v+Vector((0,0,h))
  rail=s.objects["FIT "+side+" | polovina pánevní výztuhy"]
  for idx,(bot,top) in enumerate(((-13,-.25),(.25,13))):
   o=p.loft("Bedra | dělené sedlo "+tag+" "+str(idx+1),[[cp(u,v,h) for u,v in ((-8,-20),(8,-20),(8,20),(-8,20))] for h in (bot,top)],METAL)
   geo["cut"](o,rail,keep=True)
   for v in (-16.5,16.5):
    q=cp(0,v,0);geo["cut"](o,p.vertical("Nástroj",q.x,q.y,[(z0-15,2.25),(z0+15,2.25)],METAL))
  for v in (-16.5,16.5):
   q=cp(0,v,0);p.vertical("Bedra | svorník sedla "+tag,q.x,q.y,[(z0-17,1.9),(z0+14,1.9)],METAL)
   hd=p.vertical("Bedra | hlava sedla "+tag,q.x,q.y,[(z0+13,3.5),(z0+16.5,3.5)],METAL)
   geo["cut"](hd,p.vertical("Nástroj",q.x,q.y,[(z0+15,1.75),(z0+18,1.75)],METAL,6))
   p.vertical("Bedra | matice sedla "+tag,q.x,q.y,[(z0-17,3.9),(z0-13,3.9)],METAL,6)
  # Fixed guide is an arcuate through-slot; two captive rollers share the
  # torso's virtual sagittal axis. The drive motor remains outside the belt load path.
  gx=201
  fixed=component(p,"Bedra | pevná oblouková vodicí deska "+tag,rang(gx,gx+5),111,143,-34,11,METAL)
  tool=component(p,"Nástroj",rang(gx-1,gx+6),121.6,130.4,-30.8,8.0,METAL);geo["cut"](fixed,tool)
  for a in (-24,5):
   th=radians(a);end=Vector((X(gx+4.4),32+138*sin(th),824+138*cos(th)))
   seat=cp(5 if a<0 else -5,7 if a<0 else -7,12.5);up=seat+Vector((0,0,13));out=Vector((X(gx+14),end.y,end.z))
   elbow=Vector((out.x,out.y+7,up.z))
   for j,(aa,bb) in enumerate(((seat,up),(up,elbow),(elbow,out),(out,end))):bat["rod"](p,"Bedra | žebro pevné kotvy "+tag,aa,bb,6.4,METAL)
  for inward,xx in ((True,rang(gx-4.2,gx-.5)),(False,rang(gx+5.5,gx+8.2))):
   cheek=component(m,"Bedra | pohyblivá příložka "+tag+(" vnitřní" if inward else " vnější"),xx,118,134,-7,7,SKIN)
   for a in (-4,4):
    th=radians(a);yy,zz=32+126*sin(th),824+126*cos(th)
    geo["cut"](cheek,m.axial("Nástroj",rang(gx-5,gx+9),yy,zz,4.4,METAL))
  for a in (-4,4):
   th=radians(a);yy,zz=32+126*sin(th),824+126*cos(th)
   roll=m.axial("Bedra | nosná kladka "+tag,rang(gx-.15,gx+5.15),yy,zz,8.0,METAL,32);geo["cut"](roll,m.axial("Nástroj",rang(gx-.6,gx+6),yy,zz,4.1,METAL))
   m.axial("Bedra | čep kladky "+tag,rang(gx-4.1,gx+8),yy,zz,4,METAL,32)
  # Back half-wings cup the iliac region in a single belt with a front closure.
  def coords(u,v,layer,soft):
   a=(2+148*u) if soft else (1+151*u);zz=mid(a)+(2*v-1)*(half(a)-(2.3 if soft else 0))
   t=max(0,min(1,(a-84)/26));zz+=32*t*t*(3-2*t)*(1-v)
   edge=1-min(1,8*min(u,1-u,v,1-v));dd=2.2+3.3*edge+layer*(9-3.3*edge) if soft else 11.6+layer*2.7
   return pt(sg*a,zz,dd)
  wing=patch(m,"Bedra | pevná výztuha křídla "+tag,lambda u,v,l:coords(u,v,l,False),60,16,SKIN)
  foam=patch(m,"Bedra | odnímatelné polstrované křídlo "+tag,lambda u,v,l:coords(u,v,l,True),60,16,PAD)
  # Local textile anchor patches bridge the web/wing seam at both ends.
  # Front patch sits at the opening fold so the free length can swing away.
  for anchor,an in (("přední",144),("zadní",5)):
   z=web_z(an)
   bat["rod"](m,"Bedra | "+anchor+" kotvicí nášivka "+tag,pt(sg*an,z,13.2),pt(sg*an,z,16.9),9,WEB)
  for a in (55,110):
   z=mid(a);bat["rod"](m,"Bedra | plocha spoje výstelky "+tag,pt(sg*a,z,10.9),pt(sg*a,z,12.2),14,WEB)
  q=pt(86*sg,949,13.3);bat["rod"](m,"Bedra | pevné spojení křídla s vozíkem "+tag,q,(X(gx-3.3),32,950),10,METAL)
  # Full perimeter includes the flexible rear bridge and the two adjustable front tabs.
  # The unsecured front tab swings about its lateral root when the latch opens.
  hub=bat["empty"](col,"Bedra | závěs otevření popruhu "+tag,datum);hub.location=pt(sg*144,web_z(144),15.5)/1000
  drive(hub,"rotation_euler",c,OPEN,str(sg)+"*radians(62)*p",2)
  drive(hub,"rotation_euler",c,OPEN,"-radians(25)*p",0)
  flap=bat["empty"](col,"Bedra | přední větev "+tag,hub);flap.location=-hub.location
  def rings(a0,a1,w,depth,N=40):
   result=[]
   for j in range(N+1):
    a=a0+(a1-a0)*j/N;zz=web_z(abs(a));result.append([pt(sg*a,zz+dz,d) for dz,d in ((-w,depth),(w,depth),(w,depth+2.2),(-w,depth+2.2))])
   return result
  def length(points):return sum((a-b).length for a,b in zip(points,points[1:]))
  N=40;front=rings(144,171,18,14.4,N);centres=[sum(r,Vector())/4 for r in front]
  def changed(travel):return [v+Vector((0,-travel*(i/N)**1.5,0)) for i,v in enumerate(centres)]
  payout=length(changed(travel))-length(centres)
  web=m.loft("Bedra | přední tahový popruh "+tag,front,WEB);web_adjust(web,flap,travel,lambda i:(i//4/N)**1.5)
  web["Délky krajních poloh mm"]=[length(centres),length(changed(travel))]
  m.loft("Bedra | zadní spojovací popruh "+tag,rings(0,8,19,14.4,8),WEB)
  # Reversal over the front adjuster: consume 15 mm from each visible web tail.
  tr=rings(171,141,16,19,60);V=[sum(r,Vector())/4 for r in tr];dist=[0.]
  for v,w in zip(V,V[1:]):dist.append(dist[-1]+(w-v).length)
  def tail_at(q):
   shifted=[]
   for i,rr in enumerate(tr):
    u=i/(len(tr)-1);shifted.append([v+Vector((0,-q*travel*(1-u)**1.5,0)) for v in rr])
   vv=[sum(rr,Vector())/4 for rr in shifted];arc=[0.]
   for v,w in zip(vv,vv[1:]):arc.append(arc[-1]+(w-v).length)
   out=[]
   for j in range(33):
    desired=(48-length(changed(travel*q))+length(centres))*j/32;k=next((k for k in range(len(arc)-1) if arc[k+1]>=desired),len(arc)-2);t=(desired-arc[k])/(arc[k+1]-arc[k])
    out.append([a.lerp(b,t) for a,b in zip(shifted[k],shifted[k+1])])
   return out
  tail=m.loft("Bedra | vratný konec "+tag,tail_at(0),WEB);tail.parent=flap;tail.shape_key_add(name="Základ")
  for idx,position in enumerate(moves[1:],1):
   target=tail_at(position/travel);key=tail.shape_key_add(name=f"Povolení {idx*5} mm",from_mix=False)
   for i,v in enumerate(key.data):v.co=target[i//4][i%4]/1000
   drive(key,"value",c,FIT,f"max(0,1-abs(p-{idx*5})/5)")
  base=pt(180,web_z(180),15.5);base.x=4
  bits=[("spona P",(-21,-.2),(-5,3),(-17,17)),("jazyk P",(-1,9),(-3.2,1),(-9,9))] if sg<0 else [
   ("spona L",(10,21),(-5,3),(-17,17)),("horní okraj L",(0,11),(-5,3),(10,16.8)),("dolní okraj L",(0,11),(-5,3),(-16.8,-10)),("čelo spony L",(0,11),(-5,-4),(-10,10)),("záda spony L",(0,11),(2,3),(-10,10))]
  for name,xx,yy,zz in bits:
   o=m.box("Bedra | "+name,(4+xx[0],4+xx[1]),(base.y+yy[0],base.y+yy[1]),(base.z+zz[0],base.z+zz[1]),LATCH);web_adjust(o,flap,travel)
  for dz in (-19,19):
   o=m.box("Bedra | okraj průvleku "+tag,rang(16,30),(base.y-7,base.y+4),(base.z+dz-1.6,base.z+dz+1.6),METAL);web_adjust(o,flap,travel)
  for x in (20,28):
   o=m.box("Bedra | stavěcí můstek "+tag,rang(x-1.5,x+1.5),(base.y-6,base.y+2),(base.z-18,base.z+18),METAL);web_adjust(o,flap,travel)
 c["Zobrazit figurínu"]=False;c.update_tag();bpy.context.view_layer.update()
 for o in col.objects:o[TAG]=True
