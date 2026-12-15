"""Samostatná kinematická studie řízené trupové opory, souřadnice součástí v mm."""
from hashlib import sha256
from math import cos, sin, radians
from pathlib import Path
from runpy import run_path
import bpy
import numpy as np
from mathutils import Vector

D=Path(__file__).resolve().parent.parent
MASTER=D/"archiv/osazena-strana-pred-integraci-pevneho-trupu.blend"
OUT=D/"archiv/studie-pohybliveho-stitu.blend"
HASH="5f6079c1b18a8ef60189f197a9af1f2986d0f20585ce38aeb6084f991faa4c34"
bat=run_path(str(D/"skripty/zadni_baterie.py"))
geom=bat["geom"]; Parts=geom["Parts"]; rod=bat["rod"]; empty=bat["empty"]; drive=bat["drive"]
FRAME=(.18,.40,.48,1); GUIDE=(.36,.51,.55,1); MOVE=(.17,.54,.43,1); STOP=(.96,.51,.12,1); FOAM=(.25,.62,.56,1)
ANGLE="Řízený předklon štítu °"; CHECK="Kontrolní úhel figuríny °"
TAG="Studie pohyblivého štítu"; ROOT=bat["ROOT"]
def arc(x,r,angle):
 a=radians(angle)
 r+=60
 return Vector((x,32+r*sin(a),824+r*cos(a)))
def sector(p,name,x0,x1,r0,r1,a0,a1,color):
 steps=max(3,int(abs(a1-a0)*2))
 return p.loft(name,[[arc(x,r,a0+(a1-a0)*i/steps) for x,r in ((x0,r0),(x1,r0),(x1,r1),(x0,r1))] for i in range(steps+1)],color)
def addvar(driver,n,c,key):
 var=driver.variables.new();var.name=n;var.targets[0].id=c;var.targets[0].data_path='["'+key+'"]'
def study():
 if Path(bpy.data.filepath).resolve()!=MASTER.resolve():bpy.ops.wm.open_mainfile(filepath=str(MASTER))
 assert sha256(MASTER.read_bytes()).hexdigest()==HASH
 s=bpy.context.scene;c=s.objects["Sestava | ovládání obou nohou"];root=s.objects[ROOT];body=s.objects["Figurína | tělo 1700 mm"]
 group=bpy.data.collections.new("Studie | vedení, pohon a opora trupu");s.collection.children.link(group)
 c[ANGLE]=0.;c.id_properties_ui(ANGLE).update(min=0.,max=23.,description="Poloha pohonu. 0–23° dopředu, pevná délka hrudních pásů.")
 c[CHECK]=-1.;c.id_properties_ui(CHECK).update(min=-1.,max=23.,description="Ve stoji −1 zobrazí trup nesený štítem, 0–23° umožní nezávislé srovnání. Pózy těla 1 a 2 používají původní figurínu.")
 c["Zobrazit figurínu"]=True;c.update_tag();bpy.context.view_layer.update()
 pivot=empty(group,"Náklon | virtuální příčná osa",root);pivot.location=Vector((4,32,824))/1000
 drive(pivot,"rotation_euler",c,ANGLE,"radians(max(0,min(23,p)))",0)
 datum=empty(group,"Náklon | pohyblivý rám",pivot);datum.location=-pivot.location
 fixed=Parts(group,root);moving=Parts(group,datum)
 # Remove the old fixed lumbar spacers. The metal phone upright stays bolted to the backplate.
 keep_lumbar=("Opěrka | tvarovaná skořepina","Opěrka | odnímatelná výstelka","Opěrka | suchý zip","Opěrka | zadní spojovací žebro","Opěrka | vyjmutí obou výstelek")
 for o in list(s.objects):
  if o.name.startswith("Opěrka |") and not o.name.startswith(keep_lumbar):
   bpy.data.objects.remove(o,do_unlink=True);continue
  if o.name.startswith(("Trup | rameno křídla","Trup | nosná stojina L","Trup | šroub M4 L","Trup | hlava M4 L","Trup | navařovací patka L")):
   bpy.data.objects.remove(o,do_unlink=True);continue
  if o.name.startswith(keep_lumbar+("Trup | pevný zadní štít","Trup | měkká","Trup | čep vložky","Trup | patice ramene","Pás |")):
   if o.parent==root:o.parent=datum
  if o.name.startswith("Pás |") and o.type=="MESH" and o.data.shape_keys:
   # Remove two old pose-dependant payout shapes; retain independent opening driver.
   for name in ("Seřízení 1","Seřízení 2"):
    k=o.data.shape_keys.key_blocks.get(name)
    if k:
     k.driver_remove("value");o.shape_key_remove(k)
   for key in ("Volná délka větve [mm]","Vratná zásoba [mm]"):
    if key in o:o[key]=[o[key][0]]*3
 if "Seřízení pásů pro pózu" in c: del c["Seřízení pásů pro pózu"]
 # Interpolation for bench display only. End-point checking also uses the original
 # three body poses, independently of this standing-body illustration.
 basis=body.data.shape_keys.key_blocks[0];co=np.array([v.co[:] for v in basis.data])
 field=run_path(str(D/"skripty/studie-usazeni-nohy.py"))
 weight=np.where(abs(co[:,0])<.205,field["ramp"](co[:,2]*1000,775,855),1.)[:,None]
 delta=co-np.array((0,.032,.824));quad=delta.copy();quad[:,0]=0
 cross=np.column_stack((delta[:,0]*0,-delta[:,2],delta[:,1]))
 for name,displacement,expr in (("sin",.4*cross,"sin(a)/.4"),("cos",.1*quad,"(cos(a)-1)/.1")):
  k=body.shape_key_add(name="Studie | ilustrace předklonu "+name);k.data.foreach_set("co",np.asarray(co+weight*displacement,dtype="float32").ravel());k.slider_min=-1
  dd=k.driver_add("value").driver
  for n,key in (("h",ANGLE),("q",CHECK),("b","Póza těla")):addvar(dd,n,c,key)
  dd.expression="("+expr.replace("a","radians(h if q<0 else q)")+") if b<=0 else 0"
 waist=s.objects["Bedra | pasivní obloukové vedení"];dd=waist.animation_data.drivers[0].driver;addvar(dd,"h",c,ANGLE)
 dd.expression="radians(h if p<=0 else (12 if p<1.5 else 23))"
 # Separate front pads spread restraint across both straps; each opens with its belt half.
 figure=body.evaluated_get(bpy.context.evaluated_depsgraph_get());inv=figure.matrix_world.inverted()@root.matrix_world
 def pt(a,z,d):
  a=radians(a);direction=Vector((sin(a),cos(a),0));org=Vector((4,22,z))
  ok,hit,_,_=figure.ray_cast(inv@(org/1000),inv.to_3x3()@direction);assert ok
  return inv.inverted()@hit*1000+direction*d
 patch=run_path(str(D/"skripty/stit_torza.py"))["patch"]
 for sg,tag in ((-1,"P"),(1,"L")):
  def chest(u,v,l):
   a=118+50*u; taper=8*(2*u-1)**4
   return pt(sg*a,1133+taper+(84-2*taper)*v,2.1+2.35*l)
  pad=patch(moving,"Náklon | přední polstrovaná opora "+tag,chest,32,18,FOAM);pad.shape_key_add(name="Zapnuto")
  k=pad.shape_key_add(name="Uvolnění")
  for i,q in enumerate(k.data):
   u=((i//19)%33)/32.;a=118+50*u;t=.36+.64*(a-97)/73
   w=max(0,min(1,(t-.35)/.65));w=w*w*(3-2*w)
   q.co+=Vector((sg*33*w,-38*w,0))/1000
  drive(k,"value",c,"Rozepnout trupové pásy","p")
  # Link the lumbar shell to two stations on the common moving support.
  x=4+sg*153
  inner=x-sg*18
  a=arc(inner,260,70);ankle=Vector((inner,310,1035))
  outside=4+sg*214
  stations=(a,ankle,Vector((outside,310,1054)),Vector((outside,133,1054)),
            Vector((inner,117,1071)),Vector((inner,106,1085)),Vector((inner,110,1150)),Vector((inner,114,1237)))
  rod(moving,"Náklon | kořen nosníku "+tag,arc(x-sg*6,260,70),a,8,MOVE)
  for j,(aa,bb) in enumerate(zip(stations,stations[1:])):
   rod(moving,"Náklon | boční nosník "+tag+str(j),aa,bb,12,MOVE)
  for z in (1150,1237):
   dest=pt(60*sg,z,18);rod(moving,"Náklon | přípoj štítu "+tag,(inner,110 if z==1150 else 114,z),dest,8,MOVE)
  for z,cy in ((1130,134),(1202,140)):
   origin=(inner,109 if z<1150 else 112,z)
   xx=4+sg*32
   lumbar=s.objects["Opěrka | tvarovaná skořepina "+("P" if sg>0 else "L")]
   ok,v,_,_=lumbar.ray_cast(Vector((xx,310,z))/1000,(0,-1,0));assert ok
   mount=v*1000;mount.y-=1
   via=Vector((inner,132,z));rod(moving,"Náklon | boční mezikus opory "+tag,origin,via,7,MOVE)
   rod(moving,"Náklon | přípoj bederní opory "+tag,via,mount,7,MOVE)
  # Fixed double rail, captive flanged rollers and stop pads in a separate axial plane.
  def xr(aa,bb):return sorted((x+sg*aa,x+sg*bb))
  for r0,r1 in ((247,253.55),(266.45,273)):
   sector(fixed,"Náklon | pevná oběžná dráha "+tag,*xr(-4,4),r0,r1,35,82,GUIDE)
  for ang in (35.5,81.5):
   sector(fixed,"Náklon | propoj pevných drah "+tag,*xr(-4,4),247,273,ang-.5,ang+.5,GUIDE)
  for side in (-1,1):
   sector(moving,"Náklon | příložka vozíku "+tag,*xr(side*6-.9,side*6+.9),251,269,62,78,MOVE)
  for ang in (64,76):
   v=arc(x,260,ang)
   wheel=moving.axial("Náklon | nosná kladka "+tag,xr(-4.4,4.4),v.y,v.z,12,GUIDE)
   geom["cut"](wheel,moving.axial("Nástroj",xr(-5,5),v.y,v.z,4.5,GUIDE))
   moving.axial("Náklon | osa kladky "+tag,xr(-7,7),v.y,v.z,4.2,STOP)
  sector(moving,"Náklon | prst dorazu "+tag,*xr(5.5,10),258,269,69,71,STOP)
  for start in (44,71):
   sector(fixed,"Náklon | pevný doraz "+tag,*xr(7.7,11.8),258,274,start,start+2,STOP)
   sector(fixed,"Náklon | přemostění dorazu "+tag,*xr(3,10),270,273,start,start+2,GUIDE)
  # Forked structural bracket to existing fixed support on each side.
  for ang,z in ((42,1034),(78,1015)):
   p0=arc(x+sg*3,272,ang);p1=arc(x+sg*21,272,ang);p2=Vector((x+sg*21,185,z));corner=Vector((p2.x,260,z))
   rod(fixed,"Náklon | montážní nálitek "+tag,p0,p1,4,FRAME)
   rod(fixed,"Náklon | vzpěra dráhy "+tag,p1,corner,9,FRAME)
   rod(fixed,"Náklon | žebro pevné konzoly "+tag,corner,p2,8,FRAME)
   rod(fixed,"Náklon | spoj na nosnou stojinu "+tag,p2,(4+sg*56,185,z),8,FRAME)
 # A central fixed clevis supports one length-controlled screw drive.
 pin=Vector((4,310,673)); tip=arc(4,260,75)
 for sg in (-1,1):
  x=4+sg*153
  low=Vector((x+sg*21,310,790))
  rod(fixed,"Náklon | spodní trojúhelník",(4+sg*12,310,673),low,9,FRAME)
  rod(fixed,"Náklon | zadní stojina",low,arc(x+sg*21,271,78),9,FRAME)
  rod(fixed,"Náklon | stabilizační diagonála",low,(x+sg*21,260,1015),8,FRAME)
  rod(moving,"Náklon | uchycení příčníku",arc(x-sg*18,260,70),arc(x-sg*18,260,75),8,MOVE)
 for xend,xstart in ((-131,-7),(139,15)):
  rod(moving,"Náklon | příčník vozíků",arc(xend,260,75),arc(xstart,260,75),12,MOVE)
  xlo,xhi=sorted((xstart,4+(-8 if xstart<4 else 8)))
  lug=moving.axial("Náklon | ucho pohyblivé vidlice",(xlo,xhi),tip.y,tip.z,19,MOVE)
  geom["cut"](lug,moving.axial("Nástroj",(xlo-1,xhi+1),tip.y,tip.z,8.4,MOVE))
 moving.axial("Náklon | čep pohyblivé vidlice",(-8,16),tip.y,tip.z,8,GUIDE)
 target=empty(group,"Náklon | oko pístnice",datum);target.location=tip/1000
 frame=empty(group,"Náklon | otočné uložení pohonu",root);frame.location=pin/1000
 tail=empty(group,"Náklon | vratný směr pístnice",target)
 for who,tgt in ((frame,target),(tail,frame)):
  track=who.constraints.new("DAMPED_TRACK");track.target=tgt;track.track_axis="TRACK_Z"
 f=Parts(group,frame);t=Parts(group,tail)
 def sleeve(name,lo,hi,diam,inner,col):
  o=f.vertical(name,0,0,[(lo,diam/2),(hi,diam/2)],col)
  geom["cut"](o,f.vertical("Nástroj",0,0,[(lo-1,inner/2),(hi+1,inner/2)],col))
  return o
 sleeve("Náklon | těleso šroubového pohonu",12,191,34,19,FRAME)
 sleeve("Náklon | pružinový zámek tyče",172,198,49,32,STOP)
 sleeve("Náklon | nosič brzdových čelistí",191,198,32.4,25.0,STOP)
 c["Inspekce sevření brzdy"]=False
 c.id_properties_ui("Inspekce sevření brzdy").update(description="Detail geometrie při výpadku. Pružina tlačí protilehlé čelisti na tyč. Držnou sílu ani automatickou dynamiku tento přepínač nesimuluje.")
 for sg in (-1,1):
  rings=[]
  for j in range(25):
   a=radians((-56+112*j/24)+(180 if sg<0 else 0))
   rings.append([(r*cos(a),r*sin(a),h) for r,h in ((7,192),(12.8,192),(12.8,197),(7,197))])
  jaw=f.loft("Náklon | pružinová brzdová čelist",rings,FOAM)
  drive(jaw,"location",c,"Inspekce sevření brzdy",str(sg)+"*.00045*(1-p)",0)
  # Captive spring thrust on opposing wedge shoes, electrically released.
  segments=[]
  for j in range(65):
   a=2*3.14159265*j/16
   segments.append((sg*(13.0+9.2*j/64),1.25*cos(a),194.5+1.25*sin(a)))
  bat["cable"](f,"Náklon | pružina radiální čelisti",segments,.7,GUIDE)
 f.box("Náklon | elektromagnet uvolnění brzdy",(-14,14),(21,34),(169,196),STOP)
 sleeve("Náklon | vodicí pouzdro",164,187,19.5,14.5,GUIDE)
 lo_eye=f.axial("Náklon | spodní oko pohonu",(-9,9),0,0,24,GUIDE)
 geom["cut"](lo_eye,f.axial("Nástroj",(-10,10),0,0,10.4,GUIDE))
 f.vertical("Náklon | stopka spodního oka",0,0,[(8,7),(13,7)],GUIDE)
 t.vertical("Náklon | nosná výstupní tyč",0,0,[(7,7),(191,7)],GUIDE)
 hi_eye=t.axial("Náklon | horní oko pohonu",(-6.5,6.5),0,0,18,GUIDE)
 geom["cut"](hi_eye,t.axial("Nástroj",(-7,7),0,0,8.4,GUIDE))
 f.box("Náklon | motor a převod návrhová obálka",(-16,16),(-48,-14),(19,89),FRAME)
 f.box("Náklon | převod na šroub",(-12,12),(-45,9),(12,26),FRAME)
 fixed.axial("Náklon | pevný čep pohonu",(-12,20),pin.y,pin.z,10,GUIDE)
 for sg in (-1,1):
  xx=4+sg*12
  lug=fixed.axial("Náklon | ucho pevné vidlice",(xx-2,xx+2),pin.y,pin.z,17,FRAME)
  geom["cut"](lug,fixed.axial("Nástroj",(xx-3,xx+3),pin.y,pin.z,10.4,FRAME))
 for o in group.objects:o[TAG]=True
 s.name="Studie | pohyblivá opora pasivního trupu"
 c.select_set(True);bpy.context.view_layer.objects.active=c
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(OUT),compress=True)
if __name__=="__main__":study()
