"""Osazení X+, dva samostatně nesené pohony. Souřadnice součástí v mm."""
from math import cos, sin, pi, radians
from pathlib import Path
from runpy import run_path

import bpy
from mathutils import Vector


DIR = Path(__file__).resolve().parent.parent
A = run_path(str(DIR / "skripty/nosne-klouby.py"))
Parts, cut = A["Parts"], A["cut"]
CASE = (.17,.27,.34,1)
LID = (.30,.44,.49,1)
WIRE = (.99,.53,.10,1)
FEED_ANGLE = radians(34)
CABLE_X = 112.6
INNER_PATH = 35
OUTER_PATH = 59


def attach(obj, parent):
    bpy.context.view_layer.update()
    world = obj.matrix_world.copy()
    obj.parent = parent
    obj.matrix_parent_inverse = parent.matrix_world.inverted()
    obj.matrix_basis = world


def pivot(collection, name, centre):
    obj = bpy.data.objects.new(name, None)
    collection.objects.link(obj)
    obj.empty_display_size = .012
    obj.location = centre / 1000
    return obj


def driver(curve, target, key, expression):
    d = curve.driver
    v = d.variables.new()
    v.name = "q"
    v.targets[0].id = target
    v.targets[0].data_path = key
    d.expression = expression


def mechanism(scene, hip, knee, links,low_profile=False,thigh_y=None,upper_inset=0):
    centres = [o.matrix_world.translation.copy()*1000 for o in (hip,knee)]
    source = bpy.data.collections[A["CAD_NAME"]]
    for root in (hip,knee):
        for obj in list(root.children):
            bpy.data.objects.remove(obj,do_unlink=True)
    thigh,shin,pelvis = A["structure"](scene,links,centres,"A",shin_end=165,thigh_y=thigh_y,upper_inset=upper_inset)
    shin.name = "Holenní spojka X+ | koleno ke kotníku"
    joints = []
    for label,centre in zip(("Kyčel","Koleno"),centres):
        tag = label+" IKO | "
        col = bpy.data.collections.new("X+ | "+tag+"nosný kloub")
        scene.collection.children.link(col)
        fixed = pivot(col,tag+"pevná osa",centre)
        move = pivot(col,tag+"pohyb",centre)
        if joints:
            attach(fixed,joints[0]["move"])
        # Parent directly with a zero local transform, to rotate about the physical centre.
        move.parent=fixed
        move.location=(0,0,0)
        fixed["Úhel"]=0.0
        fixed.id_properties_ui("Úhel").update(min=-15 if not joints else 0,max=60 if not joints else 90,
                description="Úhel v °. Kladná flexe kyčle a kolene má opačný směr.")
        sign = 1 if joints else -1
        driver(move.driver_add("rotation_euler",0),fixed,'["Úhel"]',f"{sign*pi/180}*q")
        groups=[[] for _ in range(7)]
        p=Parts(col,fixed)
        base,reaction=A["crossed"](tag,p,groups)
        A["actuator"](tag,p,groups,base,reaction,source)
        if low_profile:
            run_path(str(DIR/"skripty/iko-nizkoprofilovy.py"))["direct_carrier"](tag,p,groups,A,
                distal_inset=upper_inset if label=="Kyčel" else 0)
        for obj in groups[2]+groups[3]+groups[4]+[o for o in groups[1] if "otočný" in o.name]:
            obj.parent=move
        joints.append(dict(fixed=fixed,move=move,centre=centre,col=col,tag=tag,sign=sign,
                           offset=-25 if low_profile else 0))
    for obj, owner in ((thigh,joints[0]["move"]),(shin,joints[1]["move"]),(pelvis,joints[0]["fixed"])):
        attach(obj,owner)
    # Beams butt against the original A tongues. Integrate their attachment as one
    # continuous member, eliminating external splice heads next to cuff clamps.
    for joint,proximal,distal in ((joints[0],pelvis,thigh),(joints[1],thigh,shin)):
        tag=joint["tag"]
        for beam,part in ((proximal,tag+"deska vnějšího kroužku"),
                          (distal,tag+"unášeč vnitřního kroužku a výstupní rameno")):
            member=scene.objects[part]
            A["common"]["boolean"](beam,member,"UNION",solver="EXACT")
    scene["Integrace IKO"]="A | CRBF5515ATUU + AKE90-8"
    if low_profile:
        scene.name="Studie | přímý nosič AKE90 + IKO"
        scene["Přímý nosič"]=True
    return dict(joints=joints,links=(thigh,shin,pelvis))


def radial(x,r,angle):
    return Vector((x,r*sin(angle),-r*cos(angle)))


def sector(parts,name,x0,x1,r0,r1,first,last,color):
    rings=[]
    steps=max(8,int((last-first)/2)+1)
    for i in range(steps+1):
        a=radians(first+(last-first)*i/steps)
        rings.append([radial(x,r,a) for x,r in ((x0,r0),(x1,r0),(x1,r1),(x0,r1))])
    return parts.loft(name,rings,color)


def loop_and_shell(joint, parts_world, opened, sensors):
    c,tag,fixed,move = (joint[k] for k in ("centre","tag","fixed","move"))
    pf,pm = Parts(parts_world.collection,fixed),Parts(parts_world.collection,move)
    hip="Kyčel" in tag
    bounds=(-34,208) if hip else (26,219)
    sweep=(-26,49) if hip else (34,124)
    offset=joint["offset"]
    def band(p,name,x0,x1,inn,out,angles=None,color=CASE):
        obj=sector(p,tag+name,x0+offset,x1+offset,inn,out,*(angles or bounds),color)
        opened.append(obj)
        return obj
    # The motor body and load-bearing ring are exposed. These shallow sectors
    # enclose only the guided cable. Two columns seat the tray on the custom
    # reaction plate, outside the motor shell, without modifying the motor.
    rear=band(pf,"zadní mezikruží kabelu",107.8,109.0,30.7,64.4)
    end=radial(0,OUTER_PATH,radians(150))
    cut(rear,pf.axial("Průchod pevného vývodu",(107+offset,110+offset),end.y,end.z,9.4,CASE))
    for angle in (85,175):
        location=radial(0,60,radians(angle))
        post=pf.axial(tag+"držák kazety",(64.0+offset,107.82+offset),location.y,location.z,6,CASE)
        A["common"]["boolean"](rear,post,"UNION",solver="EXACT")
    band(pf,"vnitřní stěna kabelu",109,116.2,30.7,32)
    band(pf,"vnější lem zadní",109,110.1,62.9,64.4)
    band(pf,"vnější lem přední",115.1,116.2,62.9,64.4)
    for angles in ((sweep[1]+4,bounds[1]),(bounds[0],sweep[0]-4)):
        if angles[1]-angles[0]>.01:
            band(pf,"lem mimo posuvný vstup",110.1,115.1,62.9,64.4,angles)
    # Enclose the ends of the sector. The small sliding arc spans the complete
    # moving aperture even at the opposite end of the joint range.
    for a in (bounds[0],bounds[1]-1.5):
        band(pf,"stěna kabelu na konci sektoru",109,116.2,30.7,64.4,(a,a+1.5))
    extent=sweep[1]-sweep[0]+5
    sleeve=band(pm,"otočná prachová clona",109.7,115.5,65.0,66.4,
                (34-extent,34+extent),LID)
    hole=pm.box("Vstup posuvné clony",(110.1,115.1),(-2.6,2.6),(-70,-62),CASE)
    hole.location.x=offset/1000
    hole.rotation_euler.x=FEED_ANGLE
    cut(sleeve,hole)
    band(pf,"odnímatelné víko kabelu",116.2,117.4,30.7,64.4,color=LID)
    radii=(INNER_PATH,OUTER_PATH)
    mid=(INNER_PATH+OUTER_PATH)/2
    pts=[]
    # A rolling U uses an inner forward arc, a semicircle and a returning
    # outer arc. Its turnaround angle preserves the ideal centreline length.
    beta,turn,stop=FEED_ANGLE,radians(180 if hip else 165),radians(150)
    factor=radii[0]/sum(radii)
    for i in range(49):
        f=i/48
        pts.append((beta*(1-f)+turn*f,(1-f)+factor*f,INNER_PATH,0))
    for i in range(1,33):
        u=pi*i/32
        pts.append((turn,factor,mid-12*cos(u),12*sin(u)))
    for i in range(1,33):
        f=i/32
        pts.append((turn*(1-f)+stop*f,factor*(1-f),OUTER_PATH,0))
    idx="06" if "Kyčel" in tag else "04"
    curve=sensors["cable"](pf,"Signál "+idx+" | vratná smyčka "+tag.split()[0],
        [radial(CABLE_X+offset,r,a)+Vector((0,t*cos(a),t*sin(a))) for a,k,r,t in pts])
    for point,(a,k,r,t) in zip(curve.data.splines[0].points,pts):
        f=k*joint["sign"]*pi/180
        angle=f"({a:.10f}+{f:.10f}*q)"
        for axis,expr in ((1,f"{r/1000}*sin({angle})+{t/1000}*cos({angle})"),
                          (2,f"-{r/1000}*cos({angle})+{t/1000}*sin({angle})")):
            driver(point.driver_add("co",axis),fixed,'["Úhel"]',expr)


def finish(scene,system,common,guard,sensors):
    hip,knee=system["joints"]
    thigh,shin,pelvis=system["links"]
    for label in ("Kyčel","Koleno","Holenní kryt"):
        scene.objects[label+" | X+"].hide_render=True
    attach(scene.objects["Přední opěra a holenní manžeta | X+"],knee["move"])
    attach(scene.objects["Chránič stehna X+ | rozložení"],hip["move"])
    def routes(main,opened):
        world=Parts(main.collection,None)
        # Cut back the longitudinal shells before they reach the two annular guards.
        for name in ("Plášť X+ | boční víko","Plášť X+ | vnitřní díl s okny"):
            part=scene.objects[name]
            limits=(564.5,728.5) if "boční" in name else (551,742)
            for bounds in ((0,limits[0]),(limits[1],1100)):
                cut(part,world.box("Zkrácení krytu stehna",(130,320),(-80,145),bounds,CASE))
            cut(part,world.box("Vyústění pod kyčelním límcem",(234,320),(63,105),(717,757),CASE))
        for obj in list(main.collection.objects):
            if obj.name.startswith("Holeň |"):
                if obj.type=="MESH" and "úchyt" not in obj.name:
                    cut(obj,world.box("Zkrácení krytu holeně",(130,300),(-100,150),(386,500),CASE))
                if "úchyt drážky" in obj.name:
                    bpy.data.objects.remove(obj,do_unlink=True)
                else:
                    attach(obj,knee["move"])
        loop_and_shell(hip,world,opened,sensors)
        loop_and_shell(knee,world,opened,sensors)
        def moving_lead(j):
            c=j["centre"]
            if j["offset"]:
                return [c+radial(x,r,FEED_ANGLE) for x,r in ((32,85),(43,81),(60,73),(81,73),(87.6,72),(87.6,INNER_PATH))]
            return [c+radial(x,r,FEED_ANGLE) for x,r in ((32,85),(58,82),(69,82),(86,73),(106,73),(CABLE_X,72),(CABLE_X,INNER_PATH))]
        def fixed_lead(j):
            c=j["centre"]
            if j["offset"]:
                return [c+radial(x,r,radians(150)) for x,r in ((87.6,OUTER_PATH),(72,OUTER_PATH),(50,72),(37,86))]
            return [c+radial(x,r,radians(150)) for x,r in ((CABLE_X,OUTER_PATH),(96,OUTER_PATH),(73,81),(54,81),(37,86))]
        anchor=sensors["FRAME"]+Vector((21,52,159))
        path3=[anchor,(198,72.8,165),(191,53,183),(191,41,194),(194,41,237),
                (211,36,320),(219,36,348),*moving_lead(knee)]
        th=lambda z: Vector((217,32,z))+Vector((*guard["center"](z-824),0))+Vector((7,34,0))
        path5=[*fixed_lead(knee), (214,47,547), th(557),*[th(z) for z in range(565,706,5)],
               th(718),*moving_lead(hip)]
        path7=[*fixed_lead(hip),(253,95,911),(248,118,922),(231,145,920),(196,145,920)]
        for n,path,owner in (("03 | vedení holeně",path3,knee["move"]),
                             ("05 | vedení stehna",path5,hip["move"]),
                             ("07 | přívod pánve",path7,hip["fixed"])):
            path=sensors["rounded"](path,4)
            curve=sensors["cable"](world,"Signál "+n,path)
            attach(curve,owner)
            # Keep only cable inside the rolling chamber, with duct ends
            # outside the sleeve and just through the prepared stationary port.
            duct=path[:]
            if n[:2] in ("03","05"):
                j=knee if n[:2]=="03" else hip
                duct[-1]=j["centre"]+radial(CABLE_X+j["offset"],68,FEED_ANGLE)
            if n[:2] in ("05","07"):
                j=knee if n[:2]=="05" else hip
                duct[0]=j["centre"]+radial(109.1+j["offset"],OUTER_PATH,radians(150))
            sensors["race"](world,"Kanál "+n,duct,opened,2.4,3.7)
            for part in opened[-2:]:
                attach(part,owner)
            # Cut an open notch from the lateral edge: the shell can slide off
            # the duct, as opposed to a buried bore trapping a continuous cable.
            if n[:2] in ("03","05"):
                samples=[Vector(v) for v in duct]
                notch=world.loft("Nástroj | otevřené sedlo vedení",
                        [[(p.x-4.9,p.y-4.9,p.z),(p.x+95,p.y-4.9,p.z),
                          (p.x+95,p.y+4.9,p.z),(p.x-4.9,p.y+4.9,p.z)]
                         for p in samples if (188<p.z<383 if n[:2]=="03" else 548<p.z<744)
                         and p.x< (246 if n[:2]=="03" else 270)],CASE)
                targets=(["Holeň | zadní díl pláště"]
                         if n[:2]=="03" else ["Plášť X+ | boční víko"])
                for name in targets:
                    common["cut"](scene.objects[name],notch,keep=True)
                bpy.data.objects.remove(notch,do_unlink=True)
            if n[:2]=="03":
                rear=scene.objects["Holeň | zadní díl pláště"]
                cut(rear,world.box("Vyústění drážky k horní hraně",(209,262),(34,67),(346,398),CASE))
                cut(rear,world.box("Vyústění k průchodce kotníku",(191,207),(55,86),(143,171),CASE))
                for z in (205,305):
                    a,b=next((a,b) for a,b in zip(path,path[1:]) if a.z<=z<b.z)
                    t=(b-a).normalized()
                    c=a.lerp(b,(z-a.z)/(b.z-a.z))
                    collar=sensors["grommet"](world,f"Objímka vedení holeně {z}",c,t,4.0,5.6)
                    base=world.box("Patka objímky",(c.x-2,c.x+2),(c.y+4.4,c.y+11),(z-1.6,z+1.6),CASE)
                    common["boolean"](collar,base,"UNION",solver="MANIFOLD")
                    attach(collar,owner)
        sensors["housing"](world,common["cut"],"Pánev | skříň senzorového rozbočovače",
                ((157,203),(135,158),(903,943)),[((200,206),(139.5,150.5),(914.5,925.5))],opened,2.2)
        world.box("Pánev | PCB senzorového rozbočovače",(162,198),(139,140.6),(909,938),sensors["PCB"])
        world.box("Pánev | zásuvka datové sběrnice",(192,200),(140.6,148),(916,924),CASE)
        for x in (167,187):
            world.box(f"Pánev | příruba skříně {x}",(x-3,x+3),(128,136),(909,934),LID)
    sensors["build_sensor_system"](scene,common,guard,routing=routes)
