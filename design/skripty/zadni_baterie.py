"""Zádový postroj a společně vyjímatelný 12S3P modul. Souřadnice v mm."""
from math import cos, sin, pi, radians
from pathlib import Path
from runpy import run_path
import bpy
from mathutils import Vector, Matrix

D=Path(__file__).resolve().parent.parent
geom=run_path(str(D/"skripty/kotnik_stavitelny.py"))
Parts,cut,soften=(geom[k] for k in ("Parts","cut","soften"))
METAL=(.30,.43,.48,1); POLY=(.065,.16,.19,1); LID=(.13,.33,.36,1)
CELL=(.12,.52,.52,1); LOCK=(.99,.53,.12,1); PAD=(.12,.25,.29,1); WEB=(.14,.42,.49,1)
COPPER=(.76,.39,.15,1); EL=(.26,.43,.28,1)
SLIDE="Vyjmutí baterie"; OPEN="Otevřít víko baterie"
ROOT="FIT X+ | posun rámu vůči stojné noze"
COL="Záda | 12S3P a postroj"
def empty(col,n,parent):
    o=bpy.data.objects.new(n,None);col.objects.link(o);o.parent=parent;o.empty_display_size=.012;return o
def drive(o,path,ctrl,key,expr,index=-1):
    d=o.driver_add(path,index).driver;v=d.variables.new();v.name="p";v.targets[0].id=ctrl
    v.targets[0].data_path='["'+key+'"]';d.expression=expr
def rod(p,n,a,b,d,col,sides=20):
    a,b=Vector(a),Vector(b);t=(b-a).normalized();u=t.cross(Vector((1,0,0)) if abs(t.x)<.8 else Vector((0,1,0))).normalized();v=t.cross(u)
    return p.loft(n,[[q+d/2*(u*cos(2*pi*j/sides)+v*sin(2*pi*j/sides)) for j in range(sides)] for q in (a,b)],col)
def cable(p,n,pts,d,col):
    vv=list(map(Vector,pts));rings=[]
    for i,q in enumerate(vv):
        t=(vv[min(i+1,len(vv)-1)]-vv[max(i-1,0)]).normalized()
        u=t.cross(Vector((0,0,1)) if abs(t.z)<.85 else Vector((0,1,0))).normalized();v=t.cross(u)
        if rings and u.dot(last)<0:u=-u;v=-v
        last=u
        rings.append([q+d/2*(u*cos(2*pi*j/16)+v*sin(2*pi*j/16)) for j in range(16)])
    return p.loft(n,rings,col)
def box(p,n,x,y,z,c,r=0):
    o=p.box(n,x,y,z,c)
    if r:soften(o,r)
    return o
def tray(p,n,x,y,z,wall,c):
    o=p.box(n,x,y,z,c)
    cut(o,p.box("Nástroj", (x[0]+wall,x[1]-wall),(y[0]+wall,y[1]+1),(z[0]+wall,z[1]-wall),c))
    soften(o,1);return o
def shift_body(v,ang):
    ctr=Vector((0,32,824));return ctr+Matrix.Rotation(radians(ang),3,'X')@(Vector(v)-ctr)
def harness(p,body,ctrl):
    ev=body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    def shoulder(x,ang,offset):
        direction=Vector((0,cos(radians(ang)),sin(radians(ang))))
        centre=Vector((x,24,1285))
        ok,hit,n,_=ev.ray_cast(centre/1000,direction)
        assert ok and hit.z<1.48,(x,ang,hit)
        return hit*1000+n*offset
    def morph(obj,weights):
        obj.shape_key_add(name="Stoj")
        for idx,ang in enumerate((12,23),1):
            k=obj.shape_key_add(name="Předklon "+str(ang),from_mix=False)
            for j,pt in enumerate(k.data):
                q=obj.data.shape_keys.key_blocks[0].data[j].co*1000;pt.co=q.lerp(shift_body(q,ang),weights[j//4])/1000
            drive(k,"value",ctrl,"Póza těla","p=="+str(idx))
    def ribbon(n,rings,weights,col):
        o=p.loft(n,rings,col);morph(o,weights);return o
    for side in (-1,1):
        lab=" L" if side<0 else " P"
        rings=[]
        # Both ribbon edges follow separate rays on the synthetic torso.
        for ang in range(-48,242,3):
            pts=[shoulder(x,ang,h) for x,h in ((4+side*94-18,6),(4+side*94+18,6),(4+side*94+18,10),(4+side*94-18,10))]
            rings.append(pts)
        ribbon("Postroj | polstrované rameno"+lab,rings,[1.]*len(rings),WEB)
        for end,name in ((0,"zadní"),(-1,"boční")):
            edge=rings[end];tip=sum(edge,Vector())/4
            if end==0:
                points=[(4+side*69,180,1188),(4+side*77,163,1190),tip]
            else:
                points=[(4+side*68,181,1148),(4+side*138,166,1156),(4+side*173,70,1164),(4+side*167,-26,1177),(4+side*135,-63,1192),tip]
            sec=[];ww=[]
            for j,q in enumerate(points):
                q=Vector(q);t=j/(len(points)-1)
                if j==len(points)-1: sec.append(edge)
                else:
                    # Side band changes from vertical in the flank to transverse under the shoulder.
                    u=Vector((1,0,0)) if end==0 else Vector((t,0,1-t)).normalized()
                    chord=(Vector(points[j+1])-q).normalized();normal=chord.cross(u).normalized()
                    sec.append([q+sgn*u*13+out*normal*1.1 for sgn,out in ((-1,-1),(1,-1),(1,1),(-1,1))])
                ww.append(t if end==0 else min(1,t*1.8))
            ribbon("Postroj | "+name+" stavěcí pás"+lab,sec,ww,PAD)
    # Detachable two-piece sternum closure on the front, closely following torso.
    for side in (-1,1):
        rings=[]
        for j in range(15):
            x=4+side*(4+j*6.4);rr=[]
            for dz,out in ((-8,6),(8,6),(8,9),(-8,9)):
                z=1310+dz;ok,q,n,_=ev.ray_cast(Vector((x,-450,z))/1000,Vector((0,1,0)));assert ok
                rr.append(q*1000+n*out)
            rings.append(rr)
        ribbon("Postroj | prsní pás "+str(side),rings,[1.]*len(rings),WEB)
    rings=[]
    for x in (-7,15):
        ok,q,n,_=ev.ray_cast(Vector((x,-450,1310))/1000,Vector((0,1,0)))
        v=q*1000
        rings.append([v+Vector((0,-y,z)) for y,z in ((10,-11),(10,11),(16,11),(16,-11))])
    ribbon("Postroj | hrudní přezka",rings,[1,1],LOCK)

def install(s,ctrl,body):
    c=bpy.data.collections.new(COL);s.collection.children.link(c)
    fixed=s.objects[ROOT];p=Parts(c,fixed);mov=empty(c,"Baterie | vysunutí společného celku",fixed);m=Parts(c,mov)
    ctrl[SLIDE]=0.;ctrl.id_properties_ui(SLIDE).update(min=0.,max=1.,description="0 zamčeno, 0,25 odjištěno, 1 vytaženo o 138 mm dozadu.")
    ctrl[OPEN]=False
    drive(mov,"location",ctrl,SLIDE,"0.138*max(0,min(1,(p-0.25)/0.75))",1)
    # Split collars on the straight metal arch, space left for prior central splice and DC pods.
    for i,x in enumerate((-48,56)):
        tag=(" L"," P")[i]
        for j,ys in enumerate(((180,190.6),(191.4,202))):
            a=p.box("Nosič | objímka "+str(j)+tag,(x-6,x+6),ys,(970,1002),METAL)
            cut(a,p.box("Nástroj",(x-7,x+7),(184.85,197.15),(977.85,994.15),METAL))
            for z in (974,998):
                cut(a,rod(p,"Nástroj",(x,178,z),(x,204,z),4.4,METAL))
            soften(a,.55)
        for z in (974,998):
            rod(p,"Nosič | stahovací M4"+tag+str(z),(x,181,z),(x,202,z),4,METAL)
            rod(p,"Nosič | hlava M4"+tag+str(z),(x,202,z),(x,205,z),7,METAL)
        # Forward lower clamp half is continuous into the stay.
        p.loft("Nosič | stojina oblouku"+tag,[[(x+dx,y,z) for dx,y in ((-6,a),(6,a),(6,b),(-6,b))] for z,a,b in ((1002,180,190.6),(1027,175,185),(1080,173,183))],METAL)
    # Backplate with actual lightening apertures and bolted polymer dock.
    back=p.box("Nosič | zádová deska",( -72,80),(175,180),(1052,1210),METAL)
    for z in (1090,1164):
        cut(back,p.box("Nástroj",(-35,43),(174,181),(z-19,z+19),METAL))
    soften(back,2)
    for x in (-64,72):
        for z in (1060,1200):
            rod(p,"Nosič | montážní šroub",(x,173,z),(x,185,z),4,METAL)
    face=box(p,"Dok | čelo držáku",(-75,83),(180,184),(1047,1215),POLY,1)
    for x in (-76,84):
        # C section: mouth towards the rear, female guide and male runner separated 1 mm.
        outside=x<0
        a,b=(x-5,x+5) if outside else (x-5,x+5)
        for z in (1050,1192):
            guide=p.box("Dok | vedení "+str(x)+"/"+str(z),(a,b),(184,250),(z,z+12),POLY)
            left,right=(x-1,b+1) if outside else (a-1,x+1)
            cut(guide,p.box("Nástroj",(left,right),(183,251),(z+3,z+9),POLY))
            box(m,"Pack | vodicí žebro",(x,x+6.5) if outside else (x-6.5,x),(186,248),(z+4,z+8),LID)
    # Shell wall, individual holders and single service lid.
    case=tray(m,"Pack | společná vana",(-70,78),(185,268),(1042,1251),2.5,POLY)
    cut(case,m.box("Nástroj",(-11.4,19.4),(184,190),(1218.6,1237.4),POLY))
    lid=box(m,"Pack | servisní víko",(-70,78),(268,271),(1042,1251),LID,1.8)
    for path in ("hide_viewport","hide_render"):drive(lid,path,ctrl,OPEN,"p")
    for x in (-34,42):
        box(m,"Pack | patka rukojeti",(x-5,x+5),(233,243),(1250,1273),LID,1.5)
    m.axial("Pack | společná rukojeť",(-38,46),238,1274,12,LID,32)
    for idx,base in enumerate((1047,1125)):
        for y in (190,261):
            h=m.box("Kazeta "+str(idx+1)+" | čelo držáku "+str(y),(-66,74),(y,y+3),(base,base+74),METAL)
            for row in range(3):
                for col in range(6):
                    x=4+23*(col-2.5);z=base+14+23*row
                    cut(h,rod(m,"Nástroj",(x,y-1,z),(x,y+4,z),22.2,CELL,28))
        for row in range(3):
            for col in range(6):
                x=4+23*(col-2.5);z=base+14+23*row
                o=rod(m,f"P45B | {idx*18+row*6+col+1:02}",(x,192,z),(x,262.2,z),21.6,CELL,40)
                o["Sériová skupina"]=idx*6+col+1
    for n,x,z,col in (("12S BMS",(-64,17),(1204,1245),EL),("hlavní DC pojistka",(21,44),(1204,1245),LOCK),("servisní odpojovač",(48,72),(1204,1245),METAL)):
        box(m,"Pack | prostor "+n,x,(195,254),z,col,2)
    box(m,"Pack | přepážka elektroniky",(-67,75),(188,265),(1200,1202),METAL)
    # Connector mates along removal direction. Its exterior faces are flush.
    cradle=p.box("Dok | rámeček trakční zásuvky",(-16,24),(180,185),(1212,1241),POLY)
    cut(cradle,p.box("Nástroj",(-11.2,19.2),(179,186),(1218.8,1237.2),POLY))
    box(p,"Dok | pevná polovina DC",(-11,19),(181,185),(1219,1237),LOCK,1)
    box(m,"Pack | trakční rozhraní",(-11,19),(185,190),(1219,1237),LOCK,1)
    # External lugs and captive pins clear the moving runner/pack above the upper guides.
    for side,x in ((-1,-76),(1,84)):
        fixed_lug=p.box("Dok | pevné oko "+str(side),(x-4,x+4),(207,219),(1214,1226),METAL)
        moving_lug=m.box("Pack | pojistné oko "+str(side),(x-4,x+4),(207,219),(1207,1213),LID)
        for o in (fixed_lug,moving_lug):
            cut(o,p.vertical("Nástroj",x,213,[(1205,2.7),(1228,2.7)],METAL))
        box(p,"Dok | zadní spoj oka "+str(side),(x-4,x+4),(183,208),(1215,1225),POLY)
        box(m,"Pack | patka oka "+str(side),(-73,-69) if side<0 else (77,81),(207,219),(1207,1213),LID)
        pin=p.vertical("Dok | aretační čep "+str(side),x,213,[(1207,2.4),(1227,2.4),(1227,5),(1230,5)],LOCK)
        drive(pin,"location",ctrl,SLIDE,"0.015*min(1,max(0,p*4))",2)
    # Fixed bay off the removable cartridge; braking volume exposed to rear.
    box(p,"Nosič | příčka spodní skříně",(-49,57),(181,185),(1019,1027),METAL,.6)
    for x in (-30,38):
        box(p,"DC | závěs skříně",(x-3,x+3),(183,204),(1020,1026),METAL,.5)
    bay=tray(p,"DC | pevná servisní skříň",(-42,50),(202,243),(1006,1039),2,POLY)
    for x in (-42,50):cut(bay,p.axial("Nástroj",(x-3,x+3),211,1017,7.8,POLY))
    cut(bay,rod(p,"Nástroj",(4,200,1032),(4,206,1032),8.8,POLY))
    for name,x in (("stykač",(-38,-13)),("přednabíjení",(-10,16)),("brzdná větev",(19,46))):
        box(p,"DC | rezerva "+name,x,(206,239),(1010,1035),EL if name!="brzdná větev" else COPPER,1)
    box(p,"DC | čelní kryt rozvodu",(-42,50),(243,245),(1006,1039),LID,1)
    for x in (23,28,33,38,43):box(p,"DC | chladicí žebro",(x,x+2),(245,252),(1011,1034),METAL,.5)
    # Rearward side of backplate has no longitudinal room for a conduit: run down its flank.
    cable(p,"DC | přívod v chráničce",[(4,182,1228),(4,174,1228),(4,168,1220),(4,168,1046),(4,180,1032),(4,202,1032)],8,PAD)
    for side in (-1,1):
        cable(p,"DC | chráněná větev "+str(side),[(4+side*42,211,1017),(4+side*48,211,1017),(4+side*52,211,1012),(4+side*52,211,995),(4+side*57,211,987),(4+side*64,211,987)],7,PAD)
    # Rigid anchor wings seat against side edges of the backplate.
    for side in (-1,1):
        for z in (1148,1188):
            box(p,"Postroj | kotva do desky",(4+side*68-9,4+side*68+9),(174,180),(z-9,z+9),METAL,1)
    ctrl["Zobrazit figurínu"]=True;ctrl.update_tag();bpy.context.view_layer.update()
    harness(p,body,ctrl)
    ctrl["Zobrazit figurínu"]=False
    for o in c.objects:o["Zadní modul"]=True
