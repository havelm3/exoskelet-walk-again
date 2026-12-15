"""Vytvoří samostatnou studii ze stojící hlavní sestavy. Délky v mm."""
import hashlib
import struct
import sys
from math import cos, sin, pi, radians
from pathlib import Path
import bpy
from mathutils import Vector

DIR=Path(__file__).resolve().parent.parent
sys.path[:0]=[str(DIR),str(DIR.parent/"completation/001_ergonomicka-vlozka/varianty/47")]
from geometrie import geometry,interpolate,LENGTH
from kotnik_stavitelny import Parts,boolean,cut
from senzory_vlozka import rounded

MAIN=DIR/"hlavni-model/osazena-strana.blend"
TARGET=DIR/"archiv/studie-naslapu-eu47.blend"
GROUP="EU47 X+ | nášlap a patní spoj"
CONTROL="EU47 | ovládání rozebrání"
SOFT=(.04,.55,.42,1)
PLATE=(.19,.31,.40,1)
RIGID=(.99,.48,.12,1)
GUIDE=(.09,.38,.63,1)
BOOT=(.36,.40,.45,1)
PCB=(.18,.68,.60,1)
GOLD=(.96,.68,.22,1)
METAL=(.68,.74,.78,1)
BASE=-39.18
def band(s,t):
    a,b=interpolate(s,1),interpolate(s,2)
    return -54+a+(b-a)*t,48-s

def outline(margin):
    seq=[LENGTH*(1-cos(pi*i/120))/2 for i in range(121)]
    raw=[Vector(band(s,0)) for s in seq]+[Vector(band(s,1)) for s in seq[-2:0:-1]]
    out=[]
    for i,b in enumerate(raw):
        tangent=(raw[(i+1)%len(raw)]-raw[i-1]).normalized()
        out.append(tuple(b+margin*Vector((-tangent.y,tangent.x))*-1))
    return out

def left_signature(scene):
    digest=hashlib.sha256()
    objects=sorted((o for o in scene.objects if o.name.startswith("FIT X− |")),key=lambda o:o.name)
    for o in objects:
        digest.update(o.name.encode())
        digest.update(struct.pack("16f",*(round(x,6) for row in o.matrix_world for x in row)))
        digest.update(bytes((o.hide_viewport,o.hide_render)))
        if o.type=="MESH":
            from array import array
            coords=array("f",[0])*len(o.data.vertices)*3
            o.data.vertices.foreach_get("co",coords)
            digest.update(coords.tobytes())
    return len(objects),digest.hexdigest()

def install():
    original=hashlib.sha256(MAIN.read_bytes()).hexdigest()
    bpy.ops.wm.open_mainfile(filepath=str(MAIN))
    scene=bpy.context.scene
    mainctrl=scene.objects["Sestava | ovládání obou nohou"]
    mainctrl["Póza rámu"]=-1
    for n in ("Kyčel ručně °","Koleno ručně °","Kotník ručně °"):mainctrl[n]=0.
    mainctrl.update_tag();bpy.context.view_layer.update()
    original_left=left_signature(scene)
    hinge=scene.objects["Kotník X+ | osa pasivního kloubu"]
    col=bpy.data.collections.new(GROUP)
    scene.collection.children.link(col)
    p=Parts(col,hinge)
    ctrl=bpy.data.objects.new(CONTROL,None);col.objects.link(ctrl);ctrl.parent=hinge
    ctrl["Rozpad"]=0.
    ctrl.id_properties_ui("Rozpad").update(min=0,max=1,description="Neutrální stoj. 0 složeno, 1 rozpad ve třech krocích.")
    ctrl["List"]="X+, 001/47 základ 0.1.0; upravené studijní těleso s pevným patním jazýčkem."
    old=[o for o in scene.objects if (o.name in ("Obuv | orientační obálka","Patní miska | boční vedení obuvi",
          "Opora obuvi | pracovní deska 250 × 98","Vložka X+ | vyjímatelný nosič","FPC 16 zón | plochý vývod",
          "FPC | krycí průchodka obuvi") or o.name.startswith("Tlaková zóna ") and o.parent==hinge)]
    holder=scene.objects["Pata | držák skříně na misce"]
    old.append(holder)
    assert len(old)==23,len(old)
    reference=bpy.data.collections.new("EU47 | původní X+ skryté, vazby protější strany")
    scene.collection.children.link(reference)
    for o in old:
        for owner in list(o.users_collection):owner.objects.unlink(o)
        reference.objects.link(o)
    reference.hide_viewport=True;reference.hide_render=True
    def slab(name,xy,z0,z1,color):
        return p.loft(name,[[(x,y,z) for x,y in xy] for z in (z0,z1)],color)
    def box(n,x,y,z,c):return p.box(n,x,y,z,c)
    def vhole(o,x,y,rad,lo,hi):cut(o,p.vertical("vrták",x,y,[(lo,rad),(hi,rad)],METAL))
    def across(name,lo,hi,x,z,r,color,sides=48):
        return p.loft(name,[[(x+r*cos(2*pi*i/sides),y,z+r*sin(2*pi*i/sides)) for i in range(sides)] for y in (lo,hi)],color)
    def plus(o,t):boolean(o,t,"UNION")
    def stage(ob,delta,from_,to_):
        for i,d in enumerate(delta):
            if not d:continue
            driver=ob.driver_add("location",i).driver
            v=driver.variables.new();v.name="e";v.targets[0].id=ctrl;v.targets[0].data_path='["Rozpad"]'
            driver.expression=f"{d/1000}*min(1,max(0,(e-{from_})/{to_-from_}))"
    # Deck follows the actual EU47 forefoot. The separate rear shelf serves the heel lock.
    deck=slab("47 | nosná deska s patní policí",outline(7),-52,-47,PLATE)
    shelf=[(-97,12),(-11,12),(-11,55),(-19,66),(-89,66),(-97,55)]
    plus(deck,slab("police",shelf,-52,-47,PLATE))
    for x in (-34,-74):
        cut(deck,p.vertical("zahloubení",x,0,[(-53,2.25),(-49,2.25),(-46,5.25)],METAL))
    outsole=slab("47 | podešev účelové boty",outline(3.2),-47,-39.82,BOOT)
    for medial in (False,True):
        wall=[]
        for i in range(63):
            s=4+77*i/62
            x,y=band(s,0 if medial else 1); sign=-1 if medial else 1
            inner=x+sign*1.1;outer=x+sign*2.9
            top=-23-9*(s/81)**2
            wall.append([(inner,y,-42),(outer,y,-42),(outer,y,top),(inner,y,top)])
        plus(outsole,p.loft("patní bočnice",wall,BOOT))
    cut(outsole,box("vývod v bočnici",(-40,-10),(29.7,42.4),(-40.3,-17),BOOT))
    cut(outsole,box("zadní ústí pro zámek",(-75,-33),(49.8,53),(-47.5,-38.5),BOOT))
    # Two accessible fasteners anchor the separate receiver to the rear shelf.
    bracket=box("47 | protikus s tvarovanou zásuvkou",(-77,-31),(50.5,65),(-47,-43.5),GUIDE)
    for xa,xb in ((-66,-61.4),(-46.6,-42)):
        plus(bracket,box("lícnice",(xa,xb),(50.5,65),(-44.1,-28.3),GUIDE))
    plus(bracket,box("zadní doraz",(-63,-45),(63.5,65),(-44,-29),GUIDE))
    for xa,xb in [(-63,-59.4),(-48.6,-45)]:
        plus(bracket,box("přední klíč",(xa,xb),(50.5,51.4),(-44,-29),GUIDE))
    for x in (-72,-36):
        vhole(bracket,x,57,1.7,-48,-42)
        vhole(deck,x,57,1.25,-53,-46)
        sh=p.vertical("47 | kotva zásuvky M3 "+str(x),x,57,[(-51.5,1.20),(-47,1.2),(-46.9,1.48),
                (-43.5,1.48),(-43.48,2.7),(-40.8,2.7)],METAL)
        cut(sh,p.vertical("šestihran",x,57,[(-42.3,1.44),(-40,1.44)],METAL,6))
    cut(bracket,p.axial("vedení čepu",(-47,-40),57,-34.6,3.4,METAL))
    cut(bracket,p.axial("jádro závitu M3",(-67,-61),57,-34.6,2.5,METAL))
    keyshape=[(-66,22),(-42,22),(-42,35),(-49,44),(-49,54),(-59,54),(-59,44),(-66,35)]
    key=slab("47 | pevná vložená patka s jazýčkem",keyshape,-38.60,-36.90,RIGID)
    plus(key,box("klíč",(-61,-47),(51.8,63),(-39.05,-29.4),RIGID))
    for x in (-60,-48):vhole(key,x,30,2,-40,-35)
    cut(key,p.axial("příčný otvor",(-63,-45),57,-34.6,3.4,METAL))
    vv,ff=geometry()
    soft=p.mesh("47 | tvarovaná TPU vložka s kapsou",[(x-54,48+y,BASE+z) for x,y,z in vv],ff,SOFT)
    cut(soft,key,keep=True)
    for f in soft.data.polygons:f.use_smooth=f.normal.z>.15
    for o in (soft,key):stage(o,(0,0,85),.34,.74)
    pin=p.axial("47 | výsuvný šroubový čep M3",(-61.35,-42),57,-34.6,3,METAL)
    plus(pin,p.axial("závit",(-65.8,-60.9),57,-34.6,2.4,METAL))
    plus(pin,p.axial("hlava",(-42.2,-39.2),57,-34.6,5.5,METAL))
    cut(pin,p.axial("imbus",(-40.6,-38.7),57,-34.6,2.89,METAL,6))
    stage(pin,(34,0,0),0,.28)
    # Sensor carrier and electrodes are separate from the co-moulded heel tang.
    carrier=slab("47 | pružný nosič šestnácti zón",outline(-1.6),-39.82,-39.52,PCB)
    stage(carrier,(0,0,42),.74,1)
    zones=[]
    groups=[("pata vzadu",9,34,3),("pata vpředu",40,73,3),("klenba",82,151,2),
            ("přednoží",160,246,5),("prsty",254,300,3)]
    for label,lo,hi,n in groups:
        for j in range(n):
            # At the arch keep the two zones at the perimeter and leave the middle free.
            if label=="klenba": left,right=[(.08,.31),(.69,.92)][j]
            else:left,right=.09+.82*j/n+.014,.09+.82*(j+1)/n-.014
            start,end=lo,hi
            if label=="pata vzadu":
                start,end=(29,37) if j==1 else (20,37)
                left,right=[(.08,.24),(.36,.64),(.76,.92)][j]
            rings=[]
            for step in range(13):
                s=start+(end-start)*step/12
                middle=(left+right)/2
                width=(right-left)*(.82 if step in (0,12) else 1)
                l,y=band(s,middle-width/2);r,_=band(s,middle+width/2)
                rings.append([(l,y,-39.52),(r,y,-39.52),(r,y,BASE),(l,y,BASE)])
            idx=len(zones)+1
            zone=p.loft(f"47 | zóna {idx:02d} {label}",rings,GOLD)
            zone["Kanál"]=idx;zones.append(zone);stage(zone,(0,0,42),.74,1)
    # Flex rises outboard of the foot before turning towards the retained ZIF/ADC.
    path=rounded([(-45,36,-39.50),(-26.2,36,-39.50),(-22,36,-35),
                  (-22,36,-20),(-18,36,-16),(-11.5,36,-16)],3)
    # The final cable width tapers to its 8 mm ZIF tongue; the whole model is schematic.
    def ribbon_sections(points,profile):
        rings=[]
        for i,m in enumerate(points):
            t=(points[min(i+1,len(points)-1)]-points[max(0,i-1)]).normalized()
            normal=t.cross(Vector((0,1,0))).normalized()
            rings.append([m+u*Vector((0,1,0))+v*normal for u,v in profile])
        return rings
    flex=p.loft("47 | FPC od nosiče do ZIF",ribbon_sections(path,[(-4,-.17),(4,-.17),(4,.17),(-4,.17)]),GOLD)
    # Open a physical notch in the laminate at the flat flex overlap, leaving an edge joint.
    for o in [carrier,*zones]:cut(o,flex,keep=True)
    # Remove the projected ribbon / first bend volume from the boot and soft body if needed.
    for o in [outsole,soft]:cut(o,flex,keep=True)
    stage(flex,(0,0,42),.74,1)
    plug=scene.objects["FPC | odpojitelný jazýček"]
    # Schematic elastic bow of the disconnected tail, with stationary foil at the first bend.
    flex.shape_key_add(name="Připojeno")
    released=flex.shape_key_add(name="Vytažení koncovky")
    for point in released.data:
        x,y,z=point.co*1000
        weight=max(0,min(1,(z+30)/14))
        point.co.x-=.004*weight
        point.co.z+=.0025*sin(pi*weight)
    driver=released.driver_add("value").driver
    var=driver.variables.new();var.name="e";var.targets[0].id=ctrl;var.targets[0].data_path='["Rozpad"]'
    driver.expression="min(1,max(0,(e-.25)/.09))"
    stage(plug,(-4,0,0),.25,.34);stage(plug,(0,0,42),.74,1)
    protected=[m for m in path if m.x>=-26.35 and m.x<=-11.49]
    profile=[(-5.4,-1.15),(5.4,-1.15),(5.4,-.55),(-4.5,-.55),(-4.5,.55),(-5.4,.55)]
    cover_profile=[(-5.4,.55),(4.5,.55),(4.5,-.55),(5.4,-.55),(5.4,1.15),(-5.4,1.15)]
    base=p.loft("47 | ochranný kanál FPC a odlehčení",ribbon_sections(protected,profile),GUIDE)
    lid=p.loft("47 | snímatelné víko kanálu FPC",ribbon_sections(protected,cover_profile),PLATE)
    for x,z,xx,zz in [(-14,-12.3,(-16.1,-11.8),(-15.05,-10.7)),
                        (-18.7,-29.3,(-21.0,-16.6),(-31.5,-27.1))]:
        for half,yy,r in [(base,(30.6,36),.8),(lid,(36,41.4),1.1)]:
            plus(half,box("ucho",xx,yy,zz,GUIDE))
            cut(half,across("otvor šroubu",29,43,x,z,r,METAL))
        screw=across("47 | šroub odlehčení M2 "+str(x),31.4,36.03,x,z,.76,METAL)
        plus(screw,across("dřík",35.95,41.5,x,z,.98,METAL))
        plus(screw,across("hlava",41.35,43.25,x,z,1.85,METAL))
        cut(screw,across("imbus",42.1,43.5,x,z,.9,METAL,6))
        stage(screw,(0,32,0),0,.12)
    plus(base,box("žebro pevného oka",(-16,-11.9),(30.61,31.45),(-15.65,-14.85),GUIDE))
    plus(lid,box("žebro odnímatelného oka",(-21.8,-20.7),(40.56,41.35),(-31.4,-27.2),PLATE))
    stage(lid,(0,25,0),.12,.25)
    # Elastomer jaws at the straight reinforced terminal, one follows the removable half.
    for face,zz in [("pevná",(-16.55,-16.17)),("snímatelná",(-15.83,-15.45))]:
        jaw=box("47 | pružné sevření "+face,(-14.6,-12.0),(31.5,40.5),zz,SOFT)
        if face=="snímatelná":stage(jaw,(0,25,0),.12,.25)
    # Pocket for the covered bend, with 1 mm clearance at the lateral heel.
    notch=box("odlehčení pro patní vývod",(-27.8,-12),(29.4,43),(-40.4,-31),SOFT)
    for part in (soft,outsole,carrier):cut(part,notch,keep=True)
    bpy.data.objects.remove(notch,do_unlink=True)
    # Foot-side bracket lands on deck and carries the old ADC support without relying on a shoe upper.
    podfoot=box("47 | stojina podpěry ADC",(-17,-12),(42,49),(-47,-25.99),GUIDE)
    plus(podfoot,box("patka",(-23,-10.5),(40.5,52),(-47,-44),GUIDE))
    plus(podfoot,box("konzola",(-15.6,-12.5),(30.6,44),(-26.6,-24.5),GUIDE))
    plus(podfoot,box("sloupek",(-15.6,-12.5),(30.6,31.25),(-25.5,-16.95),GUIDE))
    reference_bracket=holder.copy();reference_bracket.data=holder.data.copy()
    p.collection.objects.link(reference_bracket)
    cut(reference_bracket,box("výřez stojiny pro pásek",(-27.5,-17.5),(38,41.9),(-27,-21.2),GUIDE))
    plus(podfoot,reference_bracket)
    for y in (42.7,49.5):
        vhole(podfoot,-20,y,1.35,-48,-43.7);vhole(deck,-20,y,1.025,-53,-46.8)
        anch=p.vertical("47 | kotva stojiny M2,5 "+str(y),-20,y,[(-51.5,1.0),(-47,1.0),
                      (-46.98,1.23),(-44.0,1.23),(-43.98,2.1),(-41.6,2.1)],METAL)
        cut(anch,p.vertical("imbus",-20,y,[(-42.9,1.15),(-41.3,1.15)],METAL,6))
    for o in [outsole,soft]:cut(o,podfoot,keep=True)
    plus(base,podfoot)
    base["Uložení"]="Společná stojina s držákem ADC, dvě přístupné kotvy M2,5 do desky."
    list_fixed=[deck,outsole,bracket,base,lid]
    for obj in [soft,key,carrier,flex,bracket,deck,pin,*zones,*list_fixed]:
        obj["Studie"]="EU47 / koncepční zástavba X+"
    # Default view targets the foot, while all original opposite-side mechanics remain available.
    bpy.context.view_layer.update()
    assert left_signature(scene)==original_left
    scene["EU47 | otisk X− ve stoji"]=original_left[1]
    for screen in bpy.data.screens:
        for a in screen.areas:
            if a.type=="VIEW_3D":
                sp=a.spaces.active;sp.overlay.show_overlays=False;sp.shading.color_type="OBJECT"
                v=sp.region_3d;v.view_location=hinge.matrix_world@Vector((-.055,-.095,-.005))
                v.view_distance=.57;v.view_rotation=Vector((.75,.65,.60)).to_track_quat("Z","Y")
                v.view_perspective="ORTHO"
    bpy.ops.object.select_all(action="DESELECT");ctrl.select_set(True);bpy.context.view_layer.objects.active=ctrl
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(TARGET),compress=True)
    assert hashlib.sha256(MAIN.read_bytes()).hexdigest()==original
if __name__=="__main__":install()
