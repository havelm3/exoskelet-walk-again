"""Vytvoří dvě srovnávací scény nad aktuální osazenou sestavou, v mm."""
from math import cos, pi, radians, sin, tau
from pathlib import Path
from runpy import run_path

import bpy
from mathutils import Euler, Vector


DIR = Path(__file__).resolve().parent.parent
common = run_path(str(DIR / "skripty/kotnik_stavitelny.py"))
Parts = common["Parts"]
FIXED = (.18,.42,.55,1)
MOVING = (.94,.56,.20,1)
STEEL = (.60,.66,.68,1)
BRONZE = (.70,.45,.20,1)
DISK = (.20,.74,.66,1)
HUB = (.31,.34,.39,1)
CAD_NAME = "Pohon | AKE90-8 | CAD CubeMars"


def cut(part,tool):
    common["cut"](part,tool,solver="MANIFOLD")


def annulus(p,name,x0,x1,inner,outer,color):
    profile=[(x0,inner),(x0,outer),(x1,outer),(x1,inner)]
    n=96
    verts=[(x,r*cos(tau*i/n),r*sin(tau*i/n)) for x,r in profile for i in range(n)]
    faces=[(j*n+i,j*n+(i+1)%n,((j+1)%4)*n+(i+1)%n,((j+1)%4)*n+i)
           for j in range(4) for i in range(n)]
    return p.mesh(name,verts,faces,color)


def holes(p,obj,x0,x1,r,d,n,phase=0,reverse=False):
    for i in range(n):
        a=phase+tau*i/n
        cut(obj,p.axial("Nástroj", (x0,x1), (-1 if reverse else 1)*r*cos(a),
                        r*sin(a), d,STEEL,40))


def lug(p,name,x,y,z,color=MOVING):
    return p.box(name,x,y,z,color)


def fuse(p,a,b):
    common["boolean"](a,b,"UNION",solver="MANIFOLD")
    return a


def drum(p,name,x0,x1,r,color):
    return p.axial(name,(x0,x1),0,0,2*r,color,96)


def fastener(p,name,seat,direction,y,z,diameter,head_d,height):
    """Illustrative head envelope with inset hex, shaft length left to joint design."""
    end=seat+direction*height
    obj=p.axial(name,tuple(sorted((seat,end))),y,z,head_d,STEEL)
    span=tuple(sorted((end-direction*height*.55,end+direction*.2)))
    cut(obj,p.axial("Klíč",span,y,z,diameter*.85,STEEL,6))
    return obj


def mounting_polygon(p,name,x0,x1,z0,z1,width,color):
    return p.box(name,(x0,x1),(-width/2,width/2),(z0,z1),color)


def crossed(pfx,p,groups):
    stationary=annulus(p,pfx+"deska vnějšího kroužku",6,12,46,73,FIXED)
    holes(p,stationary,5,13,52.5,4.2,8)
    fuse(p,stationary,mounting_polygon(p,"horní dosednutí",6,12,56,95,28,FIXED))
    groups[0].append(stationary)
    outer=annulus(p,pfx+"IKO pevný vnější kroužek",12,27,46,60,STEEL)
    holes(p,outer,11,28,52.5,5.5,8)
    holes(p,outer,21.6,28,52.5,9.5,8)
    inner=annulus(p,pfx+"IKO otočný vnitřní kroužek",12,27,27.5,39.3,BRONZE)
    holes(p,inner,11,28,32.5,4.2,8)
    groups[1].extend((outer,inner))
    for i in range(8):
        a=i*pi/4
        groups[1].append(fastener(p,pfx+f"vnější kroužek M5 {i+1}",21.6,1,
                                   52.5*cos(a),52.5*sin(a),5,8.5,5))
    # Illustrate alternating roller axes. Raceway and roller layout are schematic.
    for i in range(32):
        a=tau*i/32
        rad=Vector((0,cos(a),sin(a)))
        direction=(Vector((1,0,0))+(-1 if i%2 else 1)*rad).normalized()
        centre=Vector((19.5,0,0))+42.65*rad
        tang=Vector((0,-sin(a),cos(a)))
        perp=direction.cross(tang)
        rings=[[centre+ax*direction+2.7*(cos(tau*j/24)*tang+sin(tau*j/24)*perp)
                for j in range(24)] for ax in (-2.55,2.55)]
        groups[1].append(p.loft(pfx+f"váleček schematicky {i+1:02}",rings,STEEL))
    moving=drum(p,pfx+"unášeč vnitřního kroužku a výstupní rameno",27,34,39.2,MOVING)
    # Keep the moving tongue clear of the stationary outer ring, even where it crosses its face.
    fuse(p,moving,mounting_polygon(p,"dolní dosednutí",28.2,34,-91,-26,27,MOVING))
    holes(p,moving,26,35,32.5,5.5,8)
    for i in range(8):
        a=tau*i/8
        groups[2].append(fastener(p,pfx+f"unášeč M5 {i+1}",34,1,32.5*cos(a),32.5*sin(a),5,8.5,5))
    groups[2].append(moving)
    return 42,12


def fork(pfx,p,groups):
    # Both cheeks are united by a crosspiece above the moving eye.
    sides=[]
    for x0,x1 in ((4,12),(34,42)):
        cheek=annulus(p,pfx+"pevná tvář vidlice",x0,x1,13,23,FIXED)
        fuse(p,cheek,mounting_polygon(p,"ucho",x0,x1,15,67,26,FIXED))
        sides.append(cheek)
        groups[1].append(annulus(p,pfx+"radiální pouzdro Ø20/26",x0,x1,10,13,BRONZE))
    crown=p.box(pfx+"vidlice a reakční příčník",(4,42),(-50,50),(49,58),FIXED)
    for cheek in sides:
        fuse(p,crown,cheek)
    fuse(p,crown,mounting_polygon(p,"horní dosednutí",6,12,56,95,28,FIXED))
    groups[0].append(crown)
    for a,b in ((12,13.5),(32.5,34)):
        groups[1].append(annulus(p,pfx+"axiální podložka Ø21/38",a,b,10.5,19,BRONZE))
    moving=annulus(p,pfx+"středové oko s ramenem",14,32,10,23,MOVING)
    fuse(p,moving,mounting_polygon(p,"dolní dosednutí",24,32,-91,-16,27,MOVING))
    # One continuous key locks the centre eye and the torque hub to the rotating pin.
    pin=drum(p,pfx+"otočný čep Ø20",3.6,50,10,STEEL)
    fuse(p,pin,drum(p,"integrální hlava čepu",1.5,3.8,14,STEEL))
    keycut=lambda start,end: p.box("Drážka pro pero",(start,end),(-2.5,2.5),(8,12),STEEL)
    # Keep the bearing journals round; the two keyed seats are separated by the outer bush.
    for a,b in ((15,31),(43,49)):
        cut(pin,keycut(a,b))
        groups[2].append(p.box(pfx+"pero",(a,b),(-2.5,2.5),(8,11.8),BRONZE))
    cut(moving,keycut(15,31))
    cut(pin,p.vertical("Důlek pro zajištění náboje",47,0,[(-11,1.7),(-8.5,1.7)],STEEL))
    groups[2].extend((moving,pin))
    groove=annulus(p,"drážka pojistky",42.3,43.5,9.3,10.4,STEEL)
    cut(pin,groove)
    retaining=annulus(p,pfx+"pojistný kroužek čepu",42.35,43.45,9.3,12.5,STEEL)
    cut(retaining,p.box("mezera kroužku",(42,44),(-1.6,1.6),(8,14),STEEL))
    groups[2].append(retaining)
    return 50,42


def actuator(pfx,p,groups,base,reaction_start,source):
    # local +X points away from the wearer; motor output faces the leg.
    j=base
    drive=drum(p,pfx+"hnaný náboj s příčným kamenem",j-8 if j==42 else 44,j,17.5,HUB)
    if j==50:
        cut(drive,drum(p,"Průchod čepu",43,51,10,HUB))
        cut(drive,p.box("Drážka pera",(43,49),(-2.5,2.5),(8,12),STEEL))
        cut(drive,p.vertical("Jádro radiálního závitu",47,0,[(-18,1.65),(-9,1.65)],STEEL))
        screw=p.vertical(pfx+"zajištění náboje na čepu",47,0,[(-17.4,1.62),(-8.55,1.62)],STEEL)
        cut(screw,p.vertical("Imbus stavěcího šroubu",47,0,[(-18,1.2),(-15.9,1.2)],STEEL,6))
        groups[2].append(screw)
    fuse(p,drive,lug(p,"dolní kámen",(j if j==50 else j-.2,j+4),(-3,3),(-13,13),HUB))
    if j==42:
        moving=next(o for o in groups[2] if "unášeč vnitřního" in o.name)
        fuse(p,moving,drive)
    else:
        groups[2].append(drive)
    disk=drum(p,pfx+"Oldham plovoucí disk",j+.5,j+12.5,18,DISK)
    cut(disk,p.box("Drážka Z",(j,j+4.5),(-3.25,3.25),(-19,19),DISK))
    cut(disk,p.box("Drážka Y",(j+8.5,j+13),(-19,19),(-3.25,3.25),DISK))
    groups[3].append(disk)
    out=j+21
    hub=drum(p,pfx+"motorový náboj 6× M5",j+13,out,27,MOVING)
    cut(hub,drum(p,"středové odlehčení čela",out-.5,out+.5,11.5,HUB))
    fuse(p,hub,lug(p,"horní kámen",(j+9,j+13.2),(-13,13),(-3,3),MOVING))
    phase=radians(.707311571)
    holes(p,hub,j+12,out+1,20,5.5,6,phase,True)
    holes(p,hub,j+12,j+18.5,20,9,6,phase,True)
    for i in range(6):
        a=phase+i*tau/6
        groups[4].append(fastener(p,pfx+f"výstup M5 {i+1}",j+18.5,-1,-20*cos(a),20*sin(a),5,8.5,5))
    groups[4].append(hub)
    plate=annulus(p,pfx+"reakční deska skříně AKE90",out-5,out+1,30,73,FIXED)
    holes(p,plate,out-6,out+2,36.75,4.5,8)
    groups[5].append(plate)
    for i in range(8):
        a=i*tau/8
        groups[5].append(fastener(p,pfx+f"skříň M4 {i+1}",out-5,-1,36.75*cos(a),36.75*sin(a),4,7,4))
    for y in (-45,45):
        fixed_member=groups[0][0]
        fuse(p,fixed_member,p.axial(pfx+"pevný reakční sloupek",(reaction_start-.7,out-5),y,53,9,FIXED))
        cut(fixed_member,p.axial("jádro M5 sloupku",(out-14,out-4),y,53,4.2,STEEL))
        cut(plate,p.axial("otvor M5 sloupku",(out-6,out+2),y,53,5.5,STEEL))
        groups[5].append(fastener(p,pfx+"reakční sloupek M5",out+1,1,y,53,5,8.5,5))
    cad=bpy.data.objects.new(pfx+"AKE90-8 | originální STEP",None)
    p.collection.objects.link(cad);cad.parent=p.parent
    cad.instance_type="COLLECTION";cad.instance_collection=source
    cad.location.x=(out+11)/1000;cad.rotation_euler.z=-pi/2;cad.empty_display_size=.01
    groups[6].append(cad)


def structure(scene,collection,centres,kind,shin_end=179,thigh_y=None,upper_inset=0):
    p=Parts(collection,None)
    hip,knee=centres
    top=hip+Vector((30.5 if kind=="A" else 28,0,-91))
    top.x-=upper_inset
    lower=knee+Vector((9,0,95))
    rings=[]
    stations={i/32 for i in range(33)}
    if thigh_y is not None:
        # Refine only the constant-X seat zones. This resolves the curved
        # sagittal tangencies without changing the existing X/Z silhouette.
        stations.update(j/256 for j in range(1,16))
        stations.update(1-j/256 for j in range(1,16))
    for t in sorted(stations):
        u=max(0,min(1,(t-.09)/.82)); blend=u*u*(3-2*u)
        c=top.lerp(lower,blend);c.z=top.z+(lower.z-top.z)*t
        if thigh_y is not None:
            c.y=thigh_y(c.z)
        half=(3.5 if kind=="A" else 4)*(1-blend)+3*blend
        rings.append([c+Vector((dx,dy,0)) for dx,dy in ((-half,-13.5),(half,-13.5),(half,13.5),(-half,13.5))])
    thigh=p.loft(kind+" | stehenní nosník mezi oběma klouby",rings,MOVING)
    # A study-length shank web reaches the same upper ankle receiver as the master.
    top=knee+Vector((30.5 if kind=="A" else 28,0,-91))
    low=Vector((177,20.817,shin_end))
    rings=[]
    for i in range(33):
        t=i/32;u=max(0,min(1,(t-.09)/.82));blend=u*u*(3-2*u)
        c=top.lerp(low,blend); c.z=top.z+(low.z-top.z)*t
        half=(3.5 if kind=="A" else 4)*(1-blend)+3*blend
        rings.append([c+Vector((dx,dy,0)) for dx,dy in ((-half,-13),(half,-13),(half,13),(-half,13))])
    shin=p.loft(kind+" | holenní nosník k původnímu kotníku",rings,MOVING)
    top=hip+Vector((9,0,95))
    knots=[top,top+Vector((0,0,18)),top+Vector((-1,20,33)),top+Vector((-8,51,43)),top+Vector((-35,83,48))]
    rings=[[c+Vector((dx,dy,0)) for dx,dy in ((-3,-14),(3,-14),(3,14),(-3,14))] for c in knots]
    pelvis=p.loft(kind+" | napojení na tuhou pánevní výztuhu",rings,FIXED)
    return thigh,shin,pelvis


def splice(p,name,centre,xface,plane_z,member,pad):
    x,y,z=centre
    x+=xface;z+=plane_z
    doubler=p.box(name,(x,x+4),(y-12,y+12),(z-15,z+15),STEEL)
    for dz in (-8,8):
        for dy in (-6,6):
            cut(doubler,p.axial("průchod M4",(x-1,x+5),y+dy,z+dz,4.5,STEEL))
            for body in (member,pad):
                cut(body,p.axial("jádro závitu M4",(x-10,x+1),y+dy,z+dz,3.3,STEEL))
            fastener(p,name+" M4",x+4,1,y+dy,z+dz,4,7,4)


def build():
    if bpy.context.scene.get("Integrace IKO"):
        bpy.ops.wm.open_mainfile(filepath=str(DIR/"archiv/kycel-ake90-8.blend"))
        run_path(str(DIR/"skripty/osazena-strana.py"))["build"](integrated=False,save=False)
    ref=bpy.context.scene
    ref.name="0 | Výchozí sestava, kryty a kabely"
    centres=[1000*ref.objects[f"Počátek CAD a osa {name} X+"].matrix_world.translation
             for name in ("kyčle","kolene")]
    cad=bpy.data.collections[CAD_NAME]
    for kind,label in (("A","Křížové ložisko IKO"),("B","Čep ve vidlici")):
        scene=bpy.data.scenes.new(kind+" | "+label)
        scene.unit_settings.system="METRIC";scene.unit_settings.length_unit="MILLIMETERS"
        scene.world=ref.world
        bpy.context.window.scene=scene
        scene.collection.children.link(bpy.data.collections["Strana X−"])
        scene.collection.children.link(bpy.data.collections["X+ | stavitelný kotník a pata"])
        scene.collection.objects.link(ref.objects["Pánev"])
        links=bpy.data.collections.new(kind+" | nosníky");scene.collection.children.link(links)
        thigh,shin,pelvis=structure(scene,links,centres,kind)
        for short,centre in zip(("kyčel","koleno"),centres):
            tag=f"{kind} {short} | "
            c=bpy.data.collections.new(tag+label);scene.collection.children.link(c)
            root=bpy.data.objects.new(tag+"osa a rozpad",None);c.objects.link(root)
            root.location=centre/1000;root.empty_display_size=.015;root["Rozpad"]=0.0
            root.id_properties_ui("Rozpad").update(min=0,max=1)
            p=Parts(c,root);groups=[[] for _ in range(7)]
            base,reaction=(crossed if kind=="A" else fork)(tag,p,groups)
            actuator(tag,p,groups,base,reaction,cad)
            for i,parts in enumerate(groups):
                group=bpy.data.objects.new(tag+f"sestavení {i+1}",None);c.objects.link(group)
                group.empty_display_size=.003;group.parent=root
                for obj in parts: obj.parent=group
                if i:
                    d=group.driver_add("location",0).driver
                    v=d.variables.new();v.name="t";v.type="SINGLE_PROP"
                    v.targets[0].id=root;v.targets[0].data_path='["Rozpad"]'
                    d.expression=f"{i*.023}*t"
            bpy.context.view_layer.update()
            proximal=next(o for o in groups[0] if o.type=="MESH")
            distal=next(o for o in groups[2] if "unášeč vnitřního" in o.name or "středové oko" in o.name)
            wp=Parts(links,None)
            splice(wp,tag+"příložka proximální",centre,12,95,pelvis if short=="kyčel" else thigh,proximal)
            splice(wp,tag+"příložka distální",centre,34 if kind=="A" else 32,-91,
                   thigh if short=="kyčel" else shin,distal)
    bpy.context.window.scene=bpy.data.scenes["A | Křížové ložisko IKO"]
    for scr in bpy.data.screens:
        for area in scr.areas:
            if area.type=="VIEW_3D":
                v=area.spaces.active.region_3d
                v.view_location=(.12,.025,.62); v.view_distance=1.5
                v.view_rotation=Euler((1.37,0,.49)).to_quaternion()
                v.view_perspective="ORTHO"
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(DIR/"archiv/nosne-klouby-porovnani.blend"))


if __name__=="__main__":
    build()
