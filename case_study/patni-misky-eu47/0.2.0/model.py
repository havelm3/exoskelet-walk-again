"""Reproduce the two smooth keyed ankle interfaces from the C foot study. Coordinates in mm."""
from math import cos,sin,pi
from pathlib import Path
from runpy import run_path
import bpy
from mathutils import Vector

OUT=Path(__file__).resolve().parent
DESIGN=OUT.parents[2]/"design"
C=run_path(str(DESIGN/"skripty/studie-patni-misky-eu47.py"))
from kotnik_stavitelny import Parts,boolean,cut
SOURCE=C["TARGET"]
TARGET=OUT/"patni-misky-eu47.blend"
BLUE=C["BLUE"];WHITE=C["WHITE"];METAL=(.67,.73,.77,1)
Y=(-32.,-20.);Z=4.

def rounded(u0,u1,v0,v1,r):
    profile=[]
    for cu,cv,a in ((u1-r,v1-r,0),(u0+r,v1-r,90),(u0+r,v0+r,180),(u1-r,v0+r,270)):
        for i in range(9):
            angle=(a+90*i/8)*pi/180
            profile.append((cu+r*cos(angle),cv+r*sin(angle)))
    return profile

def cheek(p,name,profile,xx,color):
    return p.loft(name,[[(x,y,z) for y,z in profile] for x in xx],color)

def axial_profile(p,name,y,z,levels,color,n=64):
    return p.loft(name,[[(x,y+r*cos(2*pi*j/n),z+r*sin(2*pi*j/n)) for j in range(n)] for x,r in levels],color)

def smoother(t):
    t=max(0,min(1,t))
    return t*t*(3-2*t)

def cubic(points,count=12):
    a,b,c,d=map(Vector,points)
    return [tuple((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d) for t in (i/count for i in range(count))]

def build():
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE))
    sc=bpy.context.scene;objs=sc.objects
    r=bpy.data.collections["C47 | pravá patní miska X+"]
    h=objs["Kotník X+ | osa pasivního kloubu"]
    ctrl=objs["EU47 | ovládání rozebrání"]
    p=Parts(r,h)
    old=[objs["C47 X+ | "+s] for s in ("pevná patní miska s boční stojinou","kotníková vidlice",
                                        "ramenní šroub M4 -40.5","ramenní šroub M4 -24.5")]
    cup=C["rigid_layer"](p)
    # Broad root follows the heel rim in Y. Through the shoe collar the outer surface
    # stays inboard of the model shoe wall, then eases toward the flat joint face.
    rings=[]
    for i in range(39):
        t=i/38;f=smoother(t)
        lo=-42.5+5.0*f;hi=3.0-18.0*f
        ring=[]
        for outer in (False,True):
            for j in (range(25) if not outer else reversed(range(25))):
                u=j/24
                y=lo+u*(hi-lo)
                edge=C["edges"](48-y)[1];edge_z=C["inside"](48-y,edge)
                z=(1-t)*(edge_z-1.95)+t*(-1.7)
                face=edge-54+.70 + 1.65*smoother((z-edge_z+2)/7)
                face=face+(-6.52-face)*smoother((z+14.2)/11.9)
                thick=2.65+6.6*smoother((z+19.5)/15.)
                x=face if outer else face-thick
                # Rounded leading and trailing edges through the visible root.
                if j in (0,24):x+=( -.52 if outer else .52)
                ring.append((x,y,z))
        rings.append(ring)
    rib=p.loft("Plynulá boční stojina",rings,WHITE)
    for face in rib.data.polygons:
        face.use_smooth=abs(face.normal.x)>.50
    boolean(cup,rib,"UNION")
    profile=rounded(-37.9,-14.5,-5.5,10.2,2.4)
    flange=cheek(p,"Široká dosedací plocha",profile,(-15.75,-6.5),WHITE)
    boolean(cup,flange,"UNION")
    # Double-shear pivot yoke. The thin web to the mating plate stays outside the rail.
    ring=[(-12,-27),(12,-27),(11,0)]+[(11*cos(pi*i/32),11*sin(pi*i/32)) for i in range(1,33)]
    fork=cheek(p,"Vidlice",ring,(-8.5,8.5),BLUE)
    cut(fork,p.box("Drážka pro lištu",(-4,4),(-14,14),(-17,13),BLUE))
    # Broad backing extends directly from the joint to the near fork cheek.
    web=[]
    for points in [
        [(-27,8.5),(-15,8.3),(-7,10),(-1,9.5)],
        [(-1,9.5),(7,8),(9,-8),(5,-24)],
        [(5,-24),(-8,-25),(-10,-16),(-18,-10)],
        [(-18,-10),(-24,-5.3),(-31,-5),(-33,-4.1)],
        [(-33,-4.1),(-36,1),(-34,8.3),(-27,8.5)]]:
        web+=cubic(points)
    boolean(fork,cheek(p,"Oblá výztuha vidlice",web,(-6.47,-4.12),BLUE),"UNION")
    boolean(fork,cheek(p,"Čelní příruba vidlice",profile,(-6.5,-1.),BLUE),"UNION")
    cut(fork,p.axial("Průchod osy v obou bočnicích",(-10,10),0,0,8.2,BLUE))
    # Shear key between screws, normal to the joint. 0.20 mm side clearance, 0.35 mm at bottom.
    key=rounded(-29.5,-22.5,-3.15,-.15,.85)
    pocket=rounded(-29.7,-22.3,-3.35,.05,1.05)
    boolean(fork,cheek(p,"Zaoblený smykový klíč",key,(-8.7,-6.3),BLUE),"UNION")
    cut(cup,cheek(p,"Kapsa klíče",pocket,(-9.05,-6.25),WHITE))
    bolts=[]
    for y in Y:
        # Ø4 is the male thread envelope. Female threads are represented at their
        # envelope for collision testing; the manufacturing tap drill is not this bore.
        cut(cup,p.axial("Obálka slepého závitu",(-14.0,-6.20),y,Z,4.14,WHITE))
        cut(fork,axial_profile(p,"Průchod a sedlo",y,Z,[(-6.8,2.18),(-3.02,2.18),(-.83,4.37)],BLUE))
        screw=axial_profile(p,"Zápustný šroub",y,Z,[(-13.2,1.78),(-12.98,2.),(-3.2,2.),(-1.22,3.98)],METAL)
        cut(screw,axial_profile(p,"Šestihran",y,Z,[(-2.95,1.45),(-1.0,1.45)],METAL,6))
        bolts.append(screw)
    for source,new in zip(old,[cup,fork,*bolts]):
        left=objs[source.name.replace("X+","X−")]
        source.data=left.data=new.data
        bpy.data.objects.remove(new,do_unlink=True)
    for o,desc in zip(old[2:],("přední","zadní")):
        left=objs[o.name.replace("X+","X−")]
        o.name="C47 X+ | zápustný šroub M4 "+desc;left.name=o.name.replace("X+","X−")
    for side in ("X+","X−"):
        for obj in [o for o in sc.objects if o.name.startswith("C47 "+side+" |") and o.animation_data]:
            for d in obj.animation_data.drivers:
                if d.data_path=="location" and d.array_index==2:
                    expr="-0.013*max(0,(e-0.81)/0.19)"
                    if "stélka" in obj.name:expr+="+0.075*min(1,max(0,(e-0.25)/0.47))"
                    d.driver.expression=expr
    ctrl["List"]="0.2.0 / vysunout M4, vyjmout stélku, stranově uvolnit klíč, pak spustit botu."
    sc["EU47 | verze"]="0.2.0 / oboustranná hladká stojina a klíčovaná příruba"
    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(TARGET),compress=True,relative_remap=True)
if __name__=="__main__":build()
