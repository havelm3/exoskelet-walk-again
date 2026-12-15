"""Vložka X+, pohyblivá smyčka a kryté vedení k pánvi. Návrhové jednotky mm."""

from math import cos, pi, sin

import bpy
from mathutils import Vector


CASE = (0.15, 0.27, 0.34, 1)
COVER = (0.24, 0.37, 0.43, 1)
SEAL = (0.09, 0.13, 0.15, 1)
WIRE = (0.98, 0.53, 0.12, 1)
PCB = (0.15, 0.48, 0.42, 1)
FLEX = (0.78, 0.46, 0.18, 1)
ROWS = (("prsty", -174, -145, 3), ("přednoží", -139, -88, 5),
        ("klenba", -80, -23, 2), ("pata vpředu", -16, 10, 3), ("pata vzadu", 14, 43, 3))
# Insole widths, measured across X at the listed shoe-local Y stations.
OUTLINE = ((-178, 30), (-170, 48), (-155, 64), (-135, 70), (-108, 66),
           (-78, 54), (-46, 46), (-16, 48), (12, 48), (33, 45), (43, 39), (48, 27))
FRAME = Vector((177,20.817,0))


def width(y):
    for (a,wa),(b,wb) in zip(OUTLINE,OUTLINE[1:]):
        if a <= y <= b:
            return wa + (wb-wa)*(y-a)/(b-a)
    raise ValueError(f"Mimo obrys vložky: {y}")


def level(y):
    for (a,_),(b,_) in zip(OUTLINE,OUTLINE[1:]):
        if a <= y <= b:
            low,high=[-42.6+8*(max(0,-pos-130)/60)**2 for pos in (a,b)]
            return low+(high-low)*(y-a)/(b-a)
    raise ValueError(f"Mimo délku vložky: {y}")


def rounded(points, radius=5):
    points = [Vector(p) for p in points]
    samples = [points[0]]
    for a,b,c in zip(points,points[1:],points[2:]):
        r = min(radius,(b-a).length*.35,(c-b).length*.35)
        p,q = b+(a-b).normalized()*r,b+(c-b).normalized()*r
        samples.append(p)
        for i in range(1,9):
            t=i/8
            samples.append((1-t)**2*p+2*t*(1-t)*b+t*t*q)
    return [*samples,points[-1]]


def cable(parts,name,points,radius=1.35,color=WIRE):
    data=bpy.data.curves.new(name,"CURVE")
    data.dimensions="3D"
    data.bevel_depth=radius/1000
    data.bevel_resolution=3
    data.use_fill_caps=True
    spl=data.splines.new("POLY")
    spl.points.add(len(points)-1)
    for pt,p in zip(spl.points,points):
        pt.co=(*[v/1000 for v in p],1)
    obj=bpy.data.objects.new(name,data)
    parts.collection.objects.link(obj)
    obj.parent=parts.parent
    obj.color=color
    return obj


def race(parts,name,path,opened,inner=3.0,outer=5.0):
    """Two solid half shells around a continuous conduit void."""
    path=[Vector(p) for p in path]
    last=None
    axes=[]
    for i,p in enumerate(path):
        t=(path[min(i+1,len(path)-1)]-path[max(0,i-1)]).normalized()
        if last is None:
            last=Vector((1,0,0)) if abs(t.x)<.85 else Vector((0,1,0))
        normal=(last-t*t.dot(last)).normalized()
        axes.append((normal,t.cross(normal).normalized()))
        last=normal
    for side in range(2):
        rings=[]
        for p,(u,v) in zip(path,axes):
            ring=[]
            for rad,steps in ((outer,range(13)),(inner,reversed(range(13)))):
                for j in steps:
                    ang=pi*(side+j/12)
                    ring.append(p+rad*(cos(ang)*u+sin(ang)*v))
            rings.append(ring)
        obj=parts.loft(name+(" | základ" if side==0 else " | víko"),rings,CASE if not side else COVER)
        for face in obj.data.polygons:
            face.use_smooth=len(face.vertices)==4
        opened.append(obj)


def grommet(parts,name,point,path_direction,inner,outer):
    p=Vector(point)
    t=Vector(path_direction).normalized()
    u=t.cross(Vector((1,0,0)) if abs(t.x)<.85 else Vector((0,1,0))).normalized()
    v=t.cross(u)
    rings=[]
    for along,r in ((-2,inner),(-2,outer),(2,outer),(2,inner)):
        rings.append([p+along*t+r*(u*cos(i*pi/20)+v*sin(i*pi/20)) for i in range(40)])
    verts=[p for ring in rings for p in ring]
    faces=[(j*40+i,j*40+(i+1)%40,((j+1)%4)*40+(i+1)%40,((j+1)%4)*40+i)
           for i in range(40) for j in range(4)]
    return parts.mesh(name,verts,faces,SEAL)


def housing(parts,cut,name,bounds,ports,opened,wall=2):
    """Split box, open tray underneath a removable lid, with actual feedthroughs."""
    (x0,x1),(y0,y1),(z0,z1)=bounds
    tray=parts.box(name+" | vana",(x0,x1),(y0,y1),(z0,z1-wall),CASE)
    cut(tray,parts.box("Nástroj | dutina",(x0+wall,x1-wall),(y0+wall,y1-wall),
                       (z0+wall,z1+.5),CASE))
    lid=parts.box(name+" | víko",(x0,x1),(y0,y1),(z1-wall,z1),COVER)
    opened.append(lid)
    for port in ports:
        for obj in (tray,lid):
            cut(obj,parts.box("Nástroj | vstup",*port,SEAL))
    return tray


def make_insole(parts,ankle,shoe,opened):
    cut=ankle["cut"]
    # Hollow the supplied proxy shoe and make a real collar and lateral flex outlet.
    inner=shoe.copy()
    inner.data=shoe.data.copy()
    parts.collection.objects.link(inner)
    for vert in inner.data.vertices:
        x,y,z=vert.co*1000
        floor=-47+ankle["toe_rise"](y)
        vert.co=Vector((-54+(x+54)*.94, -65+(y+65)*.974, floor+3.45+(z-floor)*.88))/1000
    cut(shoe,inner)
    collar=parts.vertical("Nástroj | vstup nohy",-54,17,[(-22,20),(26,27)],CASE)
    cut(shoe,collar)
    cut(shoe,parts.box("Nástroj | boční vývod FPC",(-43,-14),(29,43),(-20.5,-13),CASE))
    opened.append(shoe)
    rings=[]
    for y,w in OUTLINE:
        z=level(y)
        rings.append([(-54-w/2,y,z),(-54+w/2,y,z),(-54+w/2,y,z+1.6),(-54-w/2,y,z+1.6)])
    insert=parts.loft("Vložka X+ | vyjímatelný nosič",rings,(.16,.22,.28,1))
    insert["Vrstva"]="Uvnitř boty nad dnem. Vyjímatelná, 1,6 mm bez elektrod."
    index=0
    for group,y0,y1,n in ROWS:
        for j in range(n):
            rings=[]
            for y in sorted({y0,y1,*[yy for yy,_ in OUTLINE if y0<yy<y1]}):
                w=width(y)-4
                left=-54-w/2+j*w/n+1
                right=-54-w/2+(j+1)*w/n-1
                z=level(y)+1.62
                rings.append([(left,y,z),(right,y,z),(right,y,z+.30),(left,y,z+.30)])
            index+=1
            zone=parts.loft(f"Tlaková zóna {index:02} | "+group,rings,(.17,.71,.67,1))
            zone["Kanál"]=index
    # Flat flex tail rises inside the shoe and crosses the lateral wall above the heel cup.
    path=rounded([(-54,36,-40.65),(-38,36,-40.65),(-35,36,-35),
                  (-34,36,-20),(-30,36,-16),(-11.5,36,-16)],3)
    sections=[]
    for i,p in enumerate(path):
        tangent=(path[min(len(path)-1,i+1)]-path[max(0,i-1)]).normalized()
        v=tangent.cross(Vector((0,1,0))).normalized()*.26
        u=Vector((0,4.0,0))
        sections.append([p-u-v,p+u-v,p+u+v,p-u+v])
    parts.loft("FPC 16 zón | plochý vývod",sections,FLEX)
    # Sliding plug stays with the insole; socket and inertial measurement stay on the heel.
    parts.box("FPC | odpojitelný jazýček",(-12,-7.2),(31.5,40.5),(-16.7,-15.3),FLEX)
    connector=parts.box("ZIF | zásuvka ADC",(-8,-3),(30,42),(-18.2,-13.8),SEAL)
    cut(connector,parts.box("Nástroj | vstup ZIF",(-9,-7),(31.2,40.8),(-17,-15),SEAL))
    ports=[((-12,-6),(30,42),(-18.5,-13.5)), ((1,9),(42,50),(-8,0))]
    housing(parts,cut,"Pata | skříň ADC a IMU",((-10,7),(27,56),(-24,4)),ports,opened,1.8)
    parts.box("Pata | PCB převodník a vysílač",(-6.5,4.5),(30,52),(-19,-18),PCB)
    parts.box("Pata | IMU 3a + 3ω",(-4,1),(44,49),(-18,-16.5),(.69,.75,.78,1))
    parts.box("Pata | kontakty sběrnice",(.5,4),(43,49),(-18,-4),PCB)
    # Enclose the FPC from its wall port through the detachable socket.
    fpc_cover=parts.box("FPC | krycí průchodka obuvi",(-29.5,-9.6),(29,43),(-19.05,-13.05),SEAL)
    cut(fpc_cover,parts.box("Nástroj | štěrbina pásku",(-31,-8),(31.2,40.8),(-17,-15),SEAL))
    opened.append(fpc_cover)
    # Heel exit and clamp stay on the foot side of the passive pivot.
    holder=parts.box("Pata | držák skříně na misce",(-25,-8.5),(39,50),(-26,-22),COVER)
    cut(holder,parts.box("Nástroj | odlehčení držáku",(-23,-14),(41,47),(-28,-20),CASE))
    path=rounded([(3,46,-4),(9,46,-4),(9,43,8),(9.5,31,16),(10,24,16),(21,24,16)],4)
    cable(parts,"Signál 01 | pata až pohyblivý vývod",path)
    race(parts,"Pata | průchod kabelu",[*path[2:-1],Vector((16.2,24,16))],opened,2.1,3.8)


def ankle_loop(parts,frame,hinge,opened,cut):
    # Two parallel legs and a movable lower half circle. Its centre compensates
    # for changing pin height and pivot angle without stretching the ideal centreline.
    data=bpy.data.curves.new("Smyčka kotníku","CURVE")
    data.dimensions="3D"; data.bevel_depth=.00135; data.bevel_resolution=3; data.use_fill_caps=True
    spline=data.splines.new("POLY")
    n=24
    spline.points.add(n+2)
    obj=bpy.data.objects.new("Signál 02 | dynamická smyčka kotníku",data)
    parts.collection.objects.link(obj); obj.parent=frame; obj.color=WIRE
    yf="(.024*cos(a)-.016*sin(a))"
    zf="(.073+(2-p)*.008+.024*sin(a)+.016*cos(a))"
    r=f"((.052-{yf})/2)"
    bottom=f"(.063+({zf}-.089)/2+1.570796327*({r}-.014))"
    for i,point in enumerate(spline.points):
        point.co=(.021,.052,.159,1)
        if i==n+2: continue
        angle=(i-1)*pi/n
        ey=yf if i==0 else f".052-{r}*(1+({cos(angle):.10f}))"
        ez=zf if i==0 else f"{bottom}-{r}*({sin(angle):.10f})"
        for axis,expr in ((1,ey),(2,ez)):
            driver=point.driver_add("co",axis).driver
            for name,target,prop in (("p",frame,'["Poloha"]'),("a",hinge,"rotation_euler[0]")):
                v=driver.variables.new();v.name=name;v.type="SINGLE_PROP"
                v.targets[0].id=target;v.targets[0].data_path=prop
            driver.expression=expr
    ports=[((14,19),(16,32),(62,114)),((17,25),(47,58),(154,165))]
    chamber=housing(parts,cut,"Kotník | kryt kompenzační smyčky",((15.8,27),(13,62),(28,163)),ports,opened)
    opened.append(chamber)
    # A thin sliding shutter overlaps the service slot and carries a true flex passage.
    shutter=parts.box("Kotník | posuvná clona s průchodkou",(15,15.7),(8,40),(35,143),SEAL)
    cut(shutter,parts.axial("Nástroj | vývod clony",(14,16.5),24,89,8.6,SEAL))
    for axis,expr in ((1,yf+"-.024"),(2,zf+"-.089")):
        driver=shutter.driver_add("location",axis).driver
        for name,target,prop in (("p",frame,'["Poloha"]'),("a",hinge,"rotation_euler[0]")):
            var=driver.variables.new();var.name=name;var.type="SINGLE_PROP"
            var.targets[0].id=target;var.targets[0].data_path=prop
        driver.expression=expr
    opened.append(shutter)
    return obj


def rounded_section(x,y,z,rx,ry):
    outline=[]
    fillet=5
    for j,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for i in range(7):
            a=(j+i/6)*pi/2
            outline.append((x+sx*(rx-fillet)+fillet*cos(a),y+sy*(ry-fillet)+fillet*sin(a),z))
    return outline


def shank_shell(parts,cut,objects,opened):
    stations=[(183.5,35,147,21,43),(186,35,173,23,43),(187,23,195,22,32),
              (196,18,253,23,32),(207,13,310,23,32),(217,10,368,24,33),
              (218,9,395,24,34),(217,12,408,25,36)]
    outer=parts.loft("Holeň | zadní díl pláště",[rounded_section(*s) for s in stations],CASE)
    inner=[rounded_section(x,y,z+(2 if i==0 else -2 if i==len(stations)-1 else 0),rx-2,ry-2)
           for i,(x,y,z,rx,ry) in enumerate(stations)]
    cut(outer,parts.loft("Nástroj | dutina holeně",inner,CASE))
    # End openings for the continuing beam, ankle receiver, conduit and loop chamber.
    for component in ("Holenní spojka X+ | koleno ke kotníku","Pouzdro | vedení lišty a objímka holeně"):
        cut(outer,objects[component],keep=True)
    cut(outer,parts.box("Nástroj | zasunutí chrániče kotníku",(192,205),(32.5,84),(143,165),CASE))
    cut(outer,parts.box("Nástroj | průchod za koleno",(223,239),(24,49),(402,412),CASE))
    # A longitudinal split along the moving beam, with matching front and rear faces.
    front=outer.copy();front.data=outer.data.copy();parts.collection.objects.link(front)
    front.name="Holeň | odnímatelné přední víko"
    cut(front,parts.box("Nástroj | zadní část",(130,260),(19.98,105),(140,415),CASE))
    cut(outer,parts.box("Nástroj | přední část",(130,260),(-70,20.02),(140,415),CASE))
    opened.extend((front,outer))
    for z in (205,305,389):
        x=190+(z-205)*.15
        parts.box(f"Holeň | úchyt drážky {z}",(x-1,x+6),(35,40),(z-3,z+3),COVER)
    return outer,front


def arc(center,x,r,start,stop,n=36):
    y,z=center
    return [Vector((x,y+r*sin(a),z-r*cos(a))) for a in
            (start+(stop-start)*i/n for i in range(n+1))]


def stored_wave(path):
    """Unconstrained axial waviness inside the wide curved joint channel."""
    return [p+Vector((5.5*sin(2*pi*i/(len(path)-1))**2,0,0)) for i,p in enumerate(path)]


def motor_guard(parts,label,center,objects,cut,opened):
    """Closed drum with an exchangeable cover and defined shaft/link penetrations."""
    x,y,z=center
    def revolved(name,profile):
        n=96
        verts=[(x+ax,y+r*cos(j*2*pi/n),z+r*sin(j*2*pi/n)) for ax,r in profile for j in range(n)]
        faces=[(i*n+j,i*n+(j+1)%n,((i+1)%len(profile))*n+(j+1)%n,((i+1)%len(profile))*n+j)
               for i in range(len(profile)) for j in range(n)]
        return parts.mesh(name,verts,faces,COVER if "víko" in name else CASE)
    drum=revolved(label+" | plný kryt pohonu",((-36.5,5),(-36.5,55.8),(-34.5,57.5),
                  (25,57.5),(25,55.5),(-34.5,55.5),(-34.5,5)))
    lid=revolved(label+" | servisní víko pohonu",((25,28),(25,57.5),(27,56.5),(27,28)))
    for solid in (drum,lid):
        names=["Stehenní spojka X+ | plynulý most a příruba kolene",
               "Obálka nosné konzoly k tuhému rámu pánve" if label=="Kyčel" else "Holenní spojka X+ | koleno ke kotníku"]
        for name in names:
            cut(solid,objects[name],keep=True)
    opened.extend((lid,drum))


def fixed_routes(parts,opened,guard,cut,objects):
    c=guard["center"]
    def thigh(z,dx,dy):
        x,y=c(z-824)
        return Vector((217+x+dx,32+y+dy,z))

    p0=FRAME+Vector((21,52,159))
    knee=arc((4,469),230,61,pi/6,pi)
    hip=arc((32,824),234,62,pi/6,pi*.70)
    anchor=thigh(537,2,22)
    shank=rounded([p0,(198,72.8,165),(191,53,183),(191,41,194),
                   (194,41,237),(211,36,320),(229,32,390),(230,35,401),
                   (230,28,412.5),knee[0]],5)
    knee_end=rounded([knee[-1],(230,-3,530),(218,-6,531),(208,2,531),(208,24,531),
                      (anchor.x,anchor.y,531),anchor],3)
    knee_path=stored_wave(knee)+knee_end[1:]
    thigh_path=rounded([anchor,thigh(548,7,27),thigh(563,8,33),
                        *[thigh(z,8,34) for z in range(570,751,6)],
                        (249,63,752),(236,54,755),(234,55,765),hip[0]],4)
    pelvis=rounded([hip[-1],(234,78,866),(242,79,876),(245,99,885),(245,115,902),
                    (236,134,913),(217,145,920),(196,145,920)],5)
    for label,route,ins,ext in (
        ("03 | vedení holeně",shank,2.4,4),
        ("04 | oblouk kolene",knee_path,3.8,6.6),
        ("05 | vedení stehna",thigh_path,2.3,3.7),
        ("06 | oblouk kyčle",stored_wave(hip),3.8,6.6),
        ("07 | přívod pánve",pelvis,2.7,4.5),
    ):
        cable(parts,"Signál "+label,route)
        if label.startswith("04"):
            race(parts,"Kanál "+label,knee_end,opened,2.4,4)
        elif not label.startswith("06"):
            race(parts,"Kanál "+label,route,opened,ins,ext)
    grommet(parts,"Průchodka | holeň",shank[0],(0,0,1),1.75,3.8)
    grommet(parts,"Průchodka | stehno",anchor,(0,0,1),1.75,3.5)
    grommet(parts,"Průchodka | pánev",(202,145,920),(1,0,0),1.75,4.8)
    # One low-profile rigid cover around the knee and hip loop. The conduit itself is
    # closed and split even where the joint covers must leave space for the link.
    for label,center,x,r,start,end in (("Koleno",(4,469),230,61,pi/6,pi),("Kyčel",(32,824),234,62,pi/6,.70*pi)):
        ring=arc(center,x,r,start,end)
        race(parts,label+" | vnější kryt oblouku",ring,opened,8.5,10.5)
    ports=[((200,206),(139.5,150.5),(914.5,925.5))]
    housing(parts,cut,"Pánev | skříň senzorového rozbočovače",
            ((157,203),(135,158),(903,943)),ports,opened,2.2)
    parts.box("Pánev | PCB senzorového rozbočovače",(162,198),(139,140.6),(909,938),PCB)
    parts.box("Pánev | zásuvka datové sběrnice",(192,200),(140.6,148),(916,924),SEAL)
    for x in (167,187):
        parts.box(f"Pánev | příruba skříně {x}",(x-3,x+3),(128,136),(909,934),COVER)


def build_sensor_system(scene,ankle,guard,routing=None):
    Parts,cut=ankle["Parts"],ankle["cut"]
    objects=scene.objects
    collection=bpy.data.collections.new("X+ | chodidlo a chráněná senzorová sběrnice")
    scene.collection.children.link(collection)
    ctrl=bpy.data.objects.new("Senzory X+ | inspekce vedení",None)
    collection.objects.link(ctrl)
    ctrl.empty_display_size=.01
    ctrl["Otevřít kryty"]=False
    ctrl.id_properties_ui("Otevřít kryty").update(description="Skryje víka drážek, botu a boční kryty. Kabeláž zůstane vidět.")
    hinge=objects["Kotník X+ | osa pasivního kloubu"]
    frame=objects["Kotník X+ | nastavení délky"]
    opened=[]
    make_insole(Parts(collection,hinge),ankle,objects["Obuv | orientační obálka"],opened)
    ankle_loop(Parts(collection,frame),frame,hinge,opened,cut)
    main=Parts(collection,ctrl)
    shank_shell(main,cut,objects,opened)
    if routing:
        routing(main,opened)
    else:
        fixed_routes(main,opened,guard,cut,objects)
        motor_guard(main,"Koleno",(185,4,469),objects,cut,opened)
        motor_guard(main,"Kyčel",(217,32,824),objects,cut,opened)
    opened.extend([objects["Plášť X+ | boční víko"],objects["Plášť X+ | vnitřní díl s okny"]])
    for obj in opened:
        for prop in ("hide_viewport","hide_render"):
            d=obj.driver_add(prop).driver
            v=d.variables.new();v.name="open";v.type="SINGLE_PROP"
            v.targets[0].id=ctrl;v.targets[0].data_path='["Otevřít kryty"]'
            d.expression="open"
    bpy.context.view_layer.update()
