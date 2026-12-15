"""Stehenní a lýtkové upínky pro 25mm pás. Návrhové rozměry v mm."""
from math import cos,sin,pi,radians,sqrt

import bpy
from mathutils import Vector


SKIN=(.32,.53,.56,1)
BACK=(.29,.43,.48,1)
METAL=(.54,.59,.63,1)
WEB=(.16,.22,.23,1)
# Extra length of each removable backing bracket toward the midline, relative
# to the original X+ installation. The bolted junction to the beam is fixed.
SPACER_EXTENSION_MM={"Stehenní upínka":38.0,"Dolní stehenní upínka":16.0,
                     "Lýtková upínka":0.0,"Podkolenní upínka":17.5}


def rounded_plate(parts,name,ex,ey,z,x0,x1,color):
    rings=[]
    for x,inset in ((x0,1.2),(x0+.35,.35),(x0+1.2,0),(x1-1.2,0),(x1-.35,.35),(x1,1.2)):
        ring=[]
        for i,(sy,sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for k in range(9):
                a=(i+k/8)*pi/2
                ring.append((ex+x,ey+sy*8.5+(3.5-inset)*cos(a),
                             z+sz*17.5+(3.5-inset)*sin(a)))
        rings.append(ring)
    return parts.loft(name,rings,color)


def plates(parts,tag,ex,ey,z,helpers):
    cut=helpers["cut"]
    inner=rounded_plate(parts,tag+" | hladká vnitřní deska",ex,ey,z,.2,6.6,SKIN)
    backing=rounded_plate(parts,tag+" | vnější nosná deska",ex,ey,z,8,13.4,BACK)
    hardware=[]
    for dy in (-6.5,6.5):
        for dz in (-17,17):
            y,h=ey+dy,z+dz
            cut(inner,parts.axial("Slepé jádro M3",(ex+2.6,ex+7),y,h,2.5,METAL))
            cut(backing,parts.axial("Volný průchod M3",(ex+7,ex+14),y,h,3.4,METAL))
            cut(backing,parts.axial("Sedlo hlavy",(ex+10.2,ex+14),y,h,5.9,METAL))
            # Smooth envelope for the threaded segment fits the pilot in the
            # tapped insert concept. Thread flanks and preload are not represented.
            screw=parts.loft(tag+f" | M3 {dy:+} {dz:+}",[
                [(ex+x,y+r*cos(k*pi/24),h+r*sin(k*pi/24)) for k in range(48)]
                for x,r in ((3.1,1.2),(7.7,1.2),(7.8,1.5),(10.2,1.5),(10.2,2.75),(13.2,2.75))],METAL)
            cut(screw,parts.axial("Imbus 2,5",(ex+11.7,ex+13.5),y,h,2.5*2/sqrt(3),METAL,6))
            hardware.append(screw)
    for obj in (inner,backing):
        obj["Původ upínky [mm]"]=(ex,ey,z)
    backing["Prodloužení distanční konzoly [mm]"]=SPACER_EXTENSION_MM[tag]
    return inner,backing,hardware


def harness(parts,tag,ex,ey,z,rx,ry):
    """Two clamp tails and an overlapping openable section on the anterior side."""
    bx=ex+7.3
    angle=radians(37)
    def arc(a,extra=0):
        return Vector((ex-rx+(rx+extra)*cos(a),ey+(ry+extra)*sin(a)))
    def entrance(side):
        p0=Vector((bx,ey+side*15.0))
        p1=p0+Vector((0,side*7))
        p3=arc(side*angle)
        p2=p3-Vector((-rx*sin(angle),side*ry*cos(angle))).normalized()*8
        route=[(Vector((bx,ey+side*1.5)),.7),(Vector((bx,ey+side*12.3)),.7)]
        for i in range(17):
            t=i/16
            route.append(((1-t)**3*p0+3*t*(1-t)**2*p1+3*t*t*(1-t)*p2+t**3*p3,.8))
        return route
    join=1.5*pi
    paths=[entrance(1),[]]
    for i in range(101):
        a=angle+(join+radians(10)-angle)*i/100
        t=max(0,min(1,(a-join+radians(23))/radians(12)))
        if i:
            paths[0].append((arc(a,1.7*t*t*(3-2*t)),.8))
    for i in range(57):
        a=join-radians(10)+(2*pi-angle-join+radians(10))*i/56
        paths[1].append((arc(a),.8))
    paths[1].extend(reversed(entrance(-1)[:-1]))
    objects=[]
    for suffix,path in zip(("dlouhý díl","krátký díl"),paths):
        rings=[]
        for i,(p,half) in enumerate(path):
            d=(path[min(i+1,len(path)-1)][0]-path[max(i-1,0)][0]).normalized()
            normal=Vector((d.y,-d.x))
            rings.append([(*(p+sign*half*normal),z+dz)
                          for sign,dz in ((1,-12.5),(1,12.5),(-1,12.5),(-1,-12.5))])
        obj=parts.loft(tag+" | textil "+suffix,rings,WEB)
        obj["Nominální střed manžety [mm]"]=(ex-rx,ey,z)
        objects.append(obj)
    return objects


def removable_end(parts,tag,clamp,z,cx,cy,ex,ey,helpers,guard,tilt=None):
    cut,union=helpers["cut"],helpers["boolean"]
    tab_start=cx-35 if tilt is not None else cx-38
    axis=cx-30.8 if tilt is not None else cx-33.4
    tab=parts.box("Jazýček nosné objímky",(tab_start,cx-8),(cy-4,cy+4),(z-14,z+14),BACK)
    union(clamp,tab,"UNION")
    inner,backing,hardware=plates(parts,tag,ex,ey,z,helpers)
    if tilt is not None:backing.data.transform(tilt)
    ear_end=cx-26.3 if tilt is not None else cx-28
    ear=parts.box("Přípoj distanční konzoly",(tab_start,ear_end),(cy-10,cy-4),(z-12.5,z+12.5),BACK)
    extension=SPACER_EXTENSION_MM[tag]
    if extension:
        taper_end=ex+12.7+extension
        if tag=="Stehenní upínka" and guard.get("_upper_inset",0):
            taper_end=min(taper_end,cx-29)
        # A tapered rib spans the extra lever arm. Its section returns to the
        # original neck before it reaches the mounting tongue and cover.
        rings=[
            [(x,y,z+h) for y,h in ((ey-1,-half),(cy-7,-half),(cy-7,half),(ey-1,half))]
              for x,half in ((ex+12.7,8),(ex+13.8,8),(taper_end,3.8),(cx-28,3.8))]
        if tilt is not None:
            # Plate and distal rib section tilt together. The proximal rib
            # terminates on the original straight ear and its two Y-axis M4s.
            rings[:2]=[[1000*(tilt@(Vector(pt)/1000)) for pt in ring] for ring in rings[:2]]
            rings[2:]=[[(x,y,z+h) for y,h in ((cy-9.5,-3.5),(cy-6.5,-3.5),
                                                (cy-6.5,3.5),(cy-9.5,3.5))]
                       for x in (tab_start-.5,cx-28)]
        web=parts.loft("Odsazené žebro konzoly",rings,BACK)
    else:
        web=parts.box("Krček konzoly",(ex+12.7,cx-28),(ey-1,cy-7),(z-3.8,z+3.8),BACK)
    union(backing,web,"UNION")
    union(backing,ear,"UNION")
    screws=[]
    for dz in (-8,8):
        # A local X-axis cylinder rotated onto world Y.
        def drill(obj,yrange,diam):
            tool=parts.axial("Montážní otvor konzoly",yrange,0,0,diam,METAL)
            tool.rotation_euler.z=pi/2
            tool.location=Vector((axis,0,z+dz))/1000
            cut(obj,tool)
        drill(clamp,(cy-5,cy+4.1),3.3)
        drill(backing,(cy-11,cy-3),4.5)
        screw=guard["socket_screw"](parts,cut,tag+f" | přípoj M4 {dz:+}",-13,0,1,0,0,4)
        screw.rotation_euler.z=-pi/2
        screw.location=Vector((axis,cy-10,z+dz))/1000
        screws.append(screw)
    if tilt is not None:
        backing.data.transform(tilt.inverted())
        # Relief in the bottom of the ear for withdrawing the rear lower M3
        # along its tilted axis. Ø6.4 clears the nominal Ø5.5 head.
        cut(backing,parts.axial("Průchod pro hlavu šikmého M3",
                    (ex+13.31,ex+45),ey+6.5,z-17,6.4,METAL))
    return [inner,backing,*hardware],screws


def lower_end(parts,tag,clamp,shell,z,ex,ey,helpers,guard):
    cut,union=helpers["cut"],helpers["boolean"]
    inner,backing,hardware=plates(parts,tag,ex,ey,z,helpers)
    mount=ex+SPACER_EXTENSION_MM[tag]
    tab=parts.box("Distanční rameno s jazýčkem",(ex+13,mount+20.1),(ey-8,ey-3),(z-13,z+13),BACK)
    union(backing,tab,"UNION")
    land=parts.box("Materiál pod slepými M4",(mount+14.1,mount+19.7),(ey-3.1,ey+7),(z-5,z+13.5),BACK)
    union(clamp,land,"UNION")
    cut(clamp,parts.box("Lůžko jazýčku",(mount+12.6,mount+20.5),(ey-8.35,ey-3),(z-13.4,z+13.4),BACK))
    screws=[]
    for dz in (0,8.8):
        x=mount+16.65
        def drill(obj,yrange,diam):
            tool=parts.axial("Příčné vrtání upínky",yrange,0,0,diam,METAL)
            tool.rotation_euler.z=pi/2
            tool.location=Vector((x,0,z+dz))/1000
            cut(obj,tool)
        drill(backing,(ey-8.6,ey-2.8),4.5)
        drill(clamp,(ey-3.1,ey+5),3.3)
        drill(clamp,(ey-46,ey-8.15),8.4)
        drill(shell,(ey-72,ey-8.15),8.4)
        screw=guard["socket_screw"](parts,cut,tag+f" | přípoj M4 {dz:+}",-12,0,1,0,0,4)
        screw.rotation_euler.z=-pi/2
        screw.location=Vector((x,ey-8,z+dz))/1000
        screws.append(screw)
    return [inner,backing,*hardware],screws


def open_pack(pack,root,guard):
    # Once the complete unit clears the shell, back the four M3s out and
    # lift the unperforated medial face away from the contact plane.
    inner,backing,*screws=pack
    for screw in screws:
        guard["drive_motion"](screw,0,root,".016*max(0,min(1,(poloha-.65)/.18))")
    guard["drive_motion"](inner,0,root,"-.012*max(0,min(1,(poloha-.83)/.17))")


def anterior_pad(parts,ex,ey,z,rx,ry):
    rings=[]
    for i in range(49):
        t=i/48
        a=radians(216+96*t)
        crown=sin(pi*t)**2
        half=11+7*crown
        thick=2+3.5*crown
        section=((1.25,-half+1),(2,-half),(thick+.45,-half+1.5),
                 (thick+.45,half-1.5),(2,half),(1.25,half-1))
        rings.append([(ex-rx+(rx-d)*cos(a),ey+(ry-d)*sin(a),z+h) for d,h in section])
    return parts.loft("Pod kolenem | snímatelná přední výstelka",rings,(.32,.42,.42,1))


def shank_strap(scene,shin,move,helpers,guard,attach,below_knee=False):
    label="Pod kolenem" if below_knee else "Lýtko"
    tag="Podkolenní upínka" if below_knee else "Lýtková upínka"
    col=bpy.data.collections.new("X+ | podkolenní pás a objímka nosníku" if below_knee
                                 else "X+ | lýtkový pás a objímka nosníku")
    scene.collection.children.link(col)
    root=bpy.data.objects.new(label+" X+ | rozložení úchytu",None)
    col.objects.link(root)
    root.empty_display_size=.012
    attach(root,move)
    root["Rozložení"]=0.
    root.id_properties_ui("Rozložení").update(min=0,max=1)
    parts=helpers["Parts"](col,root)
    cut=helpers["cut"]
    z=355 if below_knee else 260
    verts=[1000*(shin.matrix_world@v.co) for v in shin.data.vertices]
    def centre(level):
        points=[]
        for e in shin.data.edges:
            a,b=(verts[i] for i in e.vertices)
            if min(a.z,b.z)<level<max(a.z,b.z):
                points.append(a.lerp(b,(level-a.z)/(b.z-a.z)))
        return [(min(p[k] for p in points)+max(p[k] for p in points))/2 for k in (0,1)]
    cx,beam_y=centre(z)
    cy=beam_y+10
    ex,ey=cx-47-SPACER_EXTENSION_MM[tag],cy-16.5
    jaws={}
    for side in (-1,1):
        rings=[]
        for dz in (-11,-8,8,11):
            bx,by=centre(z+dz)
            x0,x1=sorted((bx+side*.4,bx+side*10))
            half=20 if abs(dz)==11 else 22
            rear=min(by+half,beam_y+20.6) if side>0 else by+half
            rings.append([(x0,by-half,z+dz),(x1,by-half,z+dz),
                          (x1,rear,z+dz),(x0,rear,z+dz)])
        jaw=parts.loft(label+" | nosná čelist "+("vnitřní" if side<0 else "vnější"),rings,BACK)
        cut(jaw,shin,keep=True)
        jaws[side]=jaw
    for sign in (-1,1):
        y=beam_y+16.5 if sign>0 else beam_y-18
        for side in (-1,1):
            cut(jaws[side],parts.axial("Vrtání objímky",(cx-12,cx+12),y,z,3.3 if side<0 else 4.5,METAL))
        cut(jaws[1],parts.axial("Sedlo objímky",(cx+7.3,cx+13),y,z,7.4,METAL))
        guard["socket_screw"](parts,cut,f"{label} | šroub dělené objímky {sign:+}",cx-6,cx+7.3,1,y,z,4)
    pack,screws=removable_end(parts,tag,jaws[-1],z,cx,cy,ex,ey,helpers,guard)
    rx,ry=(49,52) if below_knee else (46,49)
    textiles=harness(parts,tag,ex,ey,z,rx,ry)
    if below_knee:
        textiles.append(anterior_pad(parts,ex,ey,z,rx,ry))
    for obj in textiles:
        for prop in ("hide_viewport","hide_render"):
            d=obj.driver_add(prop).driver
            v=d.variables.new();v.name="p";v.targets[0].id=root;v.targets[0].data_path='["Rozložení"]'
            d.expression="p>0"
    for label,items,expr in (("vyjmutí upínky",pack,"-.072*max(0,min(1,(poloha-.2)/.45))"),
                            ("vyjmutí M4",screws,"-.020*min(1,poloha/.2)-.072*max(0,min(1,(poloha-.2)/.45))")):
        mover=bpy.data.objects.new(root.name.split(" X+")[0]+" | "+label,None);col.objects.link(mover);mover.parent=root
        mover.empty_display_size=.005
        guard["drive_motion"](mover,1,root,expr)
        for item in items:item.parent=mover
    open_pack(pack,root,guard)
    # Open-sided port lets the rear shank cover leave in +Y while the clamp
    # remains on the beam. The front cover opens in -Y at the opposite seam.
    for name in ("Holeň | zadní díl pláště","Holeň | odnímatelné přední víko"):
        shell=scene.objects[name]
        cut(shell,parts.box("Okno pro lýtkovou konzolu",(cx-55,cx-7),
                    (min(cy-5.3,19),max(cy+5.3,21)),(z-15.5,z+15.5),BACK))
