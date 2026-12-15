"""Vnitřní ploška a boční odnímatelné uložení. Pracovní rozměry v mm."""
import hashlib
import sys
from math import cos,sin,pi,tan
from pathlib import Path
from runpy import run_path
import bpy
from mathutils import Quaternion,Vector
DIR=Path(__file__).resolve().parent.parent
OLD=DIR/"archiv/studie-naslapu-eu47.blend"
MAIN=DIR/"hlavni-model/osazena-strana.blend"
TARGET=DIR/"archiv/studie-naslapu-eu47-bocni.blend"
sys.dont_write_bytecode=True
common=run_path(str(DIR/"skripty/studie-naslapu-eu47.py"))
band,outline,left_signature=(common[k] for k in ("band","outline","left_signature"))
from geometrie import geometry
from kotnik_stavitelny import Parts,boolean,cut
SOFT=(.04,.55,.42,1);METAL=(.67,.73,.77,1);PLATE=(.97,.47,.12,1)
GUIDE=(.13,.37,.53,1);DARK=(.15,.22,.27,1);GOLD=(.95,.64,.20,1);SHELL=(.54,.56,.58,1)
GROUP="EU 47 | boční uložení uvnitř obuvi"
CONTROL="EU47 | ovládání rozebrání"
SNAPS=[band(s,t) for s,t in [(78,.14),(250,.85)]]

def flex_bends(points,radius):
    """Tangent circular bends with a physically measurable centreline radius."""
    points=list(map(Vector,points));result=[points[0]];previous=points[0]
    for a,b,c in zip(points,points[1:],points[2:]):
        incoming=(b-a).normalized();outgoing=(c-b).normalized()
        angle=incoming.angle(outgoing)
        axis=incoming.cross(outgoing).normalized()
        tangent=radius*tan(angle/2)
        first=b-tangent*incoming
        assert (first-previous).dot(incoming)>=0
        center=first+radius*axis.cross(incoming)
        result.extend(center+Quaternion(axis,angle*j/12)@(first-center) for j in range(13))
        previous=result[-1]
    assert (points[-1]-previous).dot((points[-1]-points[-2]).normalized())>=0
    return [*result,points[-1]]

def build():
    checks=[hashlib.sha256(o.read_bytes()).hexdigest() for o in (OLD,MAIN)]
    bpy.ops.wm.open_mainfile(filepath=str(OLD))
    sc=bpy.context.scene
    before=left_signature(sc)
    objs=sc.objects
    hinge=objs["Kotník X+ | osa pasivního kloubu"]
    ctrl=objs[CONTROL];ctrl["Rozpad"]=0.;ctrl["Řez obuvi"]=True
    ctrl["List"]="Vnitřní pevná vložka, boční rozhraní nad límcem, samostatné vrstvy TPU a senzoru."
    col=bpy.data.collections["EU47 X+ | nášlap a patní spoj"];col.name=GROUP
    reference=next(c for c in bpy.data.collections if c.name.startswith("EU47 | původní"))
    zones=[o for o in col.objects if o.name.startswith("47 | zóna ")]
    for o in list(col.objects):
        if o!=ctrl and o not in zones:bpy.data.objects.remove(o,do_unlink=True)
    plug=objs["FPC | odpojitelný jazýček"]
    plug.animation_data_clear();plug.location=(0,0,0)
    for o in [plug,objs["Patní třmen | vidlice a ohnuté rameno"],*[o for o in objs if o.name.startswith("Uchycení paty | zapuštěná hlava")]]:
        for owner in list(o.users_collection):owner.objects.unlink(o)
        reference.objects.link(o)
    p=Parts(col,hinge)
    def slab(n,xy,z0,z1,color):
        return p.loft(n,[[(x,y,z) for x,y in xy] for z in (z0,z1)],color)
    def box(n,xx,yy,zz,color=GUIDE):return p.box(n,xx,yy,zz,color)
    def unite(o,t):boolean(o,t,"UNION")
    def vhole(o,x,y,r,lo,hi):cut(o,p.vertical("vrták",x,y,[(lo,r),(hi,r)],METAL))
    def driver(fcurve,key,expr):
        d=fcurve.driver
        v=d.variables.new();v.name="e";v.targets[0].id=ctrl;v.targets[0].data_path='["'+key+'"]'
        d.expression=expr
    def stage(ob,delta,a,b):
        for i,k in enumerate(delta):
            if k:driver(ob.driver_add("location",i),"Rozpad",f"{k/1000}*min(1,max(0,(e-{a})/{b-a}))")
    def shift_sheet(o):
        stage(o,(-4,0,0),.45,.55)
        stage(o,(0,0,39),.55,.74)
    def rect_y(n,region,y0,y1,color):
        return p.loft(n,[[(x,y,z) for x,z in region] for y in (y0,y1)],color)
    def right_wall(y):
        knots=[(-67,-12.1),(-45,-11.6),(-16,-11.6),(10,-13),(25,-23),(43,-23),(46,-29)]
        for (u,l),(v,r) in zip(knots,knots[1:]):
            if u<=y<=v:return l+(r-l)*(y-u)/(v-u)
        return -24
    # Floor and two heel-quarter sections show only the space needed inside a shoe.
    proxy=slab("B47 | řez podlahou boty",outline(6),-49,-43,SHELL)
    rims=[]
    for sign in (-1,1):
        rings=[]
        for i in range(114):
            y=-67+i
            x=max(right_wall(y),band(48-y,1)[0]+3.1) if sign>0 else band(48-y,0)[0]-5.5
            z=-12.5 if sign>0 else -14
            rings.append([(x,y,-43),(x+1.4*sign,y,-43),(x+1.4*sign,y,z),(x,y,z)])
        rims.append(p.loft("B47 | límec "+("vnější" if sign>0 else "vnitřní"),rings,SHELL))
    for o in [proxy,*rims]:
        for path in ["hide_viewport","hide_render"]:driver(o.driver_add(path),"Řez obuvi","not e")
        stage(o,(-16,0,-13),.76,1)
    # Primary footplate. A radiused bend at the outer edge carries load to the upper cheek.
    plate=slab("B47 | vnitřní pevná ploška s boční stojinou",outline(1.0),-43,-40.6,PLATE)
    centerx,centerz=-21.8,-37.4
    curve=[(centerx+r*cos(a),centerz+r*sin(a)) for r,angles in
           [(5.6,[(-90+i*90/18)*pi/180 for i in range(19)]),(3.2,[(-i*90/18)*pi/180 for i in range(19)])] for a in angles]
    root=rect_y("válcový ohyb",curve,-46,-19,PLATE)
    stem=[(-18.6,-37.5),(-16.2,-37.5),(-16.2,-10.0),(-7.0,-3.0),
          (-7.0,9),(-9.4,9),(-9.4,-1.7),(-18.6,-8.7)]
    unite(root,rect_y("stojina",stem,-46,-19,PLATE))
    unite(plate,root)
    unite(plate,box("zesílené slepé lůžko",(-13.7,-6.50),(-46,-19),(-.8,11),PLATE))
    for y in (-40.5,-24.5):
        cut(plate,p.axial("slepé jádro M4",(-12.7,-6),y,5,3.3,METAL))
        cut(plate,p.axial("vedení osazení",(-8.5,-6),y,5,4.2,METAL))
    for x,y in SNAPS:
        vhole(plate,x,y,1.64,-44,-40)
        vhole(plate,x,y,2.18,-43.1,-42.00)
    stage(plate,(-16,0,-13),.76,1)
    # Retain original axis, bearing cheeks and pin, replacing only the bent under-shoe arm.
    ring=[(-12,-27),(12,-27),(11,0)]+[(11*cos(pi*i/32),11*sin(pi*i/32)) for i in range(1,33)]
    fork=p.loft("B47 | kotníková vidlice s bočním protikusem",
          [[(x,y,z) for y,z in ring] for x in (-8.5,8.5)],GUIDE)
    cut(fork,box("vidlice",(-4,4),(-14,14),(-17,13)))
    cut(fork,p.axial("průchod čepu Ø8",(-10,10),0,0,8.2,METAL))
    cheek=[(-46,11),(-19,11),(-19,-2),(-10,-19),(6,-20),(6,-25),(-15,-25),(-26,-6),(-46,-6)]
    unite(fork,p.loft("rameno s příložkou",[[(x,y,z) for y,z in cheek] for x in (-6.5,-1)],GUIDE))
    for y in (-40.5,-24.5):
        cut(fork,p.axial("otvor šroubu",(-7,-.5),y,5,4.25,METAL))
        bolt=p.axial("B47 | ramenní šroub M4 "+str(y),(-12.35,-8.30),y,5,3.2,METAL)
        unite(bolt,p.axial("osazení",(-8.38,-.96),y,5,4,METAL))
        unite(bolt,p.axial("hlava",(-1.0,2.8),y,5,6.8,METAL))
        cut(bolt,p.axial("imbus",(0.8,3.3),y,5,3.46,METAL,6))
        stage(bolt,(23,0,0),0,.19)
    # Heel ADC and outgoing signal cable stay in their original foot-local coordinates.
    unite(fork,box("vzpěra k ADC",(-4,.2),(8,43),(-26.6,-24.1),GUIDE))
    unite(fork,box("sedlo ADC",(-8.7,4.5),(30,51),(-27,-24),GUIDE))
    unite(fork,box("odbočka pro kanál",(-16.4,-7.9),(26,34),(-27,-24),GUIDE))
    vhole(fork,-12.35,29.4,.8,-26.85,-23.8)
    # Thin carrier and 16 distinct active footprints previously matched to 001/47.
    foil=slab("B47 | pružná senzorová vrstva",outline(-1.6),-40.6,-40.30,(.18,.58,.54,1))
    for x,y in SNAPS:vhole(foil,x,y,1.55,-41,-40)
    shift_sheet(foil)
    for zone in zones:
        zone.animation_data_clear();zone.location=(0,0,0)
        for v in zone.data.vertices:v.co.z-=.00078
        zone.name=zone.name.replace("47 |","B47 |",1)
        shift_sheet(zone)
    vv,ff=geometry()
    soft=p.mesh("B47 | měkká vložka s pružnými západkami",[(x-54,48+y,z-39.96) for x,y,z in vv],ff,SOFT)
    for x,y in SNAPS:
        peg=p.vertical("měkký hřib",x,y,[(-42.82,1.15),(-42.57,1.85),(-42.11,1.85),
                                        (-41.94,1.24),(-39.79,1.24)],SOFT)
        unite(soft,peg)
    for f in soft.data.polygons:f.use_smooth=f.normal.z>.18
    for part in (soft,foil):
        relief=[(-37,30),(-35.5,28.7),(-10,28.7),(-10,43),(-35.5,43),(-37,41.7)]
        cut(part,slab("odlehčení vývodu",relief,-41,-28,DARK))
        margin=[(-23.3,-47),(-22.2,-48.3),(-10,-48.3),(-10,-16.5),(-22.2,-16.5),(-23.3,-17.8)]
        cut(part,slab("okraj kolem bočního ohybu",margin,-41,-28,DARK))
    soft.shape_key_add(name="V klidu")
    pinch=soft.shape_key_add(name="Pružné stažení hlav pro rozpad")
    for v in pinch.data:
        pt=v.co*1000
        if pt.z<-41.96:
            cx,cy=min(SNAPS,key=lambda a:(a[0]-pt.x)**2+(a[1]-pt.y)**2)
            pt.x=cx+.73*(pt.x-cx);pt.y=cy+.73*(pt.y-cy);v.co=pt/1000
    driver(pinch.driver_add("value"),"Rozpad","min(1,max(0,(e-.12)/.07))")
    stage(soft,(0,0,80),.20,.44)
    # FPC crosses above the modelled collar without cutting the shoe sole or upper.
    raw=[(-44,36,-40.25),(-33,36,-40.25),(-30.8,36,-36),(-30.8,36,-6),
         (-27.4,36,-1),(-21,36,-1),(-15.9,36,-5),(-15.9,36,-16),(-11.5,36,-16)]
    path=flex_bends(raw,3.0)
    def sweep(n,points,profile,color):
        sections=[]
        for i,m in enumerate(points):
            t=(points[min(i+1,len(points)-1)]-points[max(0,i-1)]).normalized()
            normal=t.cross(Vector((0,1,0))).normalized()
            sections.append([m+u*Vector((0,1,0))+v*normal for u,v in profile])
        return p.loft(n,sections,color)
    full=[(-4,-.17),(4,-.17),(4,.17),(-4,.17)]
    flex=sweep("B47 | FPC přes límec do ZIF",path,full,GOLD)
    cut(foil,flex,keep=True)
    protected=[m for m in path if m.z>=-37.45]
    # Soft shoe-side edge relief below the sleeve; original shape remains elsewhere.
    # A two-part channel grips the reinforced terminal and protects the collar crossing.
    lower=[(-5.1,-1.25),(5.1,-1.25),(5.1,-.60),(-4.48,-.60),(-4.48,.60),(-5.1,.60)]
    upper=[(-5.1,.60),(4.48,.60),(4.48,-.60),(5.1,-.60),(5.1,1.25),(-5.1,1.25)]
    base=sweep("B47 | pevné vedení přes límec",protected,lower,GUIDE)
    lid=sweep("B47 | servisní víko vedení",protected,upper,DARK)
    stage(lid,(0,25,0),.08,.22)
    for tag,zz in [("dolní",(-16.61,-16.17)),("horní",(-15.83,-15.39))]:
        jaw=box("B47 | odlehčení FPC "+tag,(-12.7,-11.7),(32,40),zz,SOFT)
        if tag=="horní":stage(jaw,(0,25,0),.08,.22)
        else:shift_sheet(jaw)
    # Cover lugs on side edges, out of the 8 mm ribbon width.
    for z in (-25,-12):
        def cross(n,ya,yb,r,x=-33.3,sides=36):
            return p.loft(n,[[(x+r*cos(2*pi*i/sides),y,z+r*sin(2*pi*i/sides)) for i in range(sides)] for y in (ya,yb)],METAL)
        for half,yy,r in [(base,(30.95,35.9),.80),(lid,(36.0,41.05),1.08)]:
            unite(half,box("oko",(-35.25,-31.74),yy,(z-1.85,z+1.85),GUIDE))
            yedge=(30.95,31.49) if half==base else (40.52,41.05)
            unite(half,box("žebro",(-32.1,-30.45),yedge,(z-1.60,z+1.60),GUIDE))
            cut(half,cross("otvor",30,42,r))
        scr=cross("B47 | svěrný šroub M2 "+str(z),31.4,36.03,.76)
        unite(scr,cross("dřík",35.95,41.09,.98))
        unite(scr,cross("hlava",41.03,42.85,1.7))
        cut(scr,cross("šestihran",41.85,43,.86,sides=6))
        stage(scr,(0,29,0),0,.08)
    # Fixed conduit terminates at the foot-side ADC shelf. Its saddle attaches above the outer collar.
    arm=box("kontakt kanálu",(-14.6,-11.55),(30.98,31.42),(-23.3,-16.50),GUIDE)
    unite(arm,box("snímatelná patka",(-14.35,-10.28),(27.5,32.5),(-24,-21.8),GUIDE))
    vhole(arm,-12.35,29.4,1.10,-24.3,-21.5)
    unite(base,arm)
    mount=p.vertical("B47 | pojistka úchytu kanálu M2",-12.35,29.4,
                     [(-26.5,.76),(-24,.76),(-23.98,.97),(-21.8,.97),(-21.78,1.75),(-19.9,1.75)],METAL)
    cut(mount,p.vertical("imbus",-12.35,29.4,[(-21,.87),(-19.7,.87)],METAL,6))
    stage(mount,(0,0,20),0,.19)
    # Once the TPU studs are lifted, sheet, guide and terminal slide together to unplug.
    tip=plug.copy();tip.data=plug.data.copy();tip.name="B47 | odpojitelný jazýček ZIF";col.objects.link(tip)
    shift_sheet(tip);shift_sheet(flex)
    # Released from the outer saddle, the protective half and sensor can be lifted together.
    shift_sheet(base)
    bpy.context.view_layer.update()
    assert left_signature(sc)==before
    sc["EU47 | otisk X− ve stoji"]=before[1];sc["EU47 | verze"]="B – pevná ploška uvnitř obuvi"
    bpy.ops.object.select_all(action="DESELECT");ctrl.select_set(True);bpy.context.view_layer.objects.active=ctrl
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(TARGET),compress=True)
    assert checks==[hashlib.sha256(o.read_bytes()).hexdigest() for o in (OLD,MAIN)]
if __name__=="__main__":build()
