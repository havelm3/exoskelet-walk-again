"""Samostatná studie z aktuální osazené strany. Neutralní světové souřadnice v mm."""
from math import cos,sin,pi,radians
from pathlib import Path
from runpy import run_path
import bpy
from mathutils import Vector

DIR=Path(__file__).resolve().parent.parent
common=run_path(str(DIR/"skripty/kotnik_stavitelny.py"))
guard=run_path(str(DIR/"skripty/stehno_chranic.py"))
strap=run_path(str(DIR/"skripty/pasove_upinky.py"))
sensor=run_path(str(DIR/"skripty/senzory_vlozka.py"))
integ=run_path(str(DIR/"skripty/integrace_iko.py"))
Parts,cut,boolean=(common[k] for k in ("Parts","cut","boolean"))
STRUCT=(.71,.46,.24,1)
COVER=(.22,.37,.45,1)
ARM=(.25,.48,.56,1)
METAL=(.56,.60,.63,1)
STATIONS=(("Stehenní upínka",160.046633984,14.43924225,715),("Dolní stehenní upínka",154.328327307,4.185720497,585))
BEAM="A | stehenní nosník mezi oběma klouby"
ROOT="Chránič stehna X+ | rozložení"
FRAME="Studie stehna X+ | souřadnice"

def sy(z):
    return STATIONS[1][2]+(z-585)*(STATIONS[0][2]-STATIONS[1][2])/130

def fused(base,tool):
    boolean(base,tool,"UNION")

def bore(p,base,name,x0,x1,y,z,d):
    cut(base,p.axial(name,(x0,x1),y,z,d,METAL))

def empty(p,name):
    o=bpy.data.objects.new(name,None);p.collection.objects.link(o);o.parent=p.parent;o.empty_display_size=.005
    return o

def motion(o,index,root,key,expr):
    integ["driver"](o.driver_add("location",index),root,'["'+key+'"]',expr)

def inspection(o,ctrl):
    for prop in ("hide_viewport","hide_render"):
        integ["driver"](o.driver_add(prop),ctrl,'["Otevřít kryty"]',"q")

def bridge(p,beam):
    cut(beam,p.box("Odstranit střed původního nosníku",(150,280),(-40,85),(565.8,731.2),STRUCT))
    rail=p.loft("Přímý profil osy X220",[
        [(x,sy(z)+y,z) for x,y in ((216,-14),(224,-14),(224,14),(216,14))] for z in (567,731.6)],STRUCT)
    # End wings have a constant depth in Z. They overlap the retained joint
    # tongues and straight rail, so the offset does not taper into a thin neck.
    for section in (
       ((190.8,4,563.8),(197,4,563.8),(216.6,sy(569),569.2),(223.4,sy(569),569.2)),
       ((216.6,sy(730),730.5),(223.4,sy(730),730.5),(244,32,734),(251,32,734))):
        wing=p.loft("Koncové odsazení",[
             [(x,y+dy,z+dz) for dy,dz in ((-13,-7),(13,-7),(13,7),(-13,7))]
             for x,y,z in section],STRUCT)
        fused(rail,wing)
    fused(beam,rail)

def cuff(p,beam,root,tag,ex,ey,z):
    front,back,screws=strap["plates"](p,tag,ex,ey,z,common)
    del back["Prodloužení distanční konzoly [mm]"]
    back["Vzdálenost líce k nosníku [mm]"]=216-ex-.2
    # Constant crossbar with chamfered transverse corners.
    yz=((-5.5,-6.5),(-4,-8),(4,-8),(5.5,-6.5),(5.5,6.5),(4,8),(-4,8),(-5.5,6.5))
    bar=p.loft("Přímá příčná konzola",[
        [(x,ey+y,z+h) for y,h in yz] for x in (ex+13,216)],ARM)
    fused(back,bar)
    boltmover=empty(p,tag+" | vyjmutí kotevních M4")
    motion(boltmover,0,root,"Rozložení",".025*min(1,5*q)")
    for dz in (-4.5,4.5):
        bore(p,back,"Slepá M4",204.8,217,ey,z+dz,3.3)
        bore(p,beam,"Průchozí otvor kotvy",214,226,ey,z+dz,4.5)
        bolt=guard["socket_screw"](p,cut,tag+f" | kotva do příčky M4 {dz:+}",206,224,1,ey,z+dz,4)
        bolt.parent=boltmover
    m=empty(p,tag+" | vyjmutí konzoly")
    motion(m,0,root,"Rozložení","-.038*max(0,min(1,(q-.20)/.22))")
    motion(m,1,root,"Rozložení","-.070*max(0,min(1,(q-.42)/.23))")
    for item in (front,back,*screws):item.parent=m
    strap["open_pack"]([front,back,*screws],root,guard)

def shells(p,beam,root,ctrl):
    # Outer U opens to the limb. Two concentric rounded bends retain the
    # nominal wall thickness through its two longitudinal corners.
    def u(w):
        result=[(202,-22+w)]
        for cy,first in ((-18,-90),(26,0)):
            for k in range(9):
                a=radians(first+k*90/8)
                result.append((232+(4-w)*cos(a),cy+(4-w)*sin(a)))
        result.append((202,30-w))
        return result
    outline=u(0)+u(2.2)[::-1]
    outer=p.loft("Plášť X+ | boční víko",[[(x,sy(z)+y,z) for x,y in outline] for z in (577.8,722.2)],COVER)
    inner=p.loft("Plášť X+ | vnitřní díl s okny",[
        [(x,sy(z)+y,z) for x,y in ((199,-22),(201.3,-22),(201.3,30),(199,30))] for z in (577.8,722.2)],COVER)
    for tag,ex,ey,z in STATIONS:
        cut(inner,p.box("Otevřený výřez příčky",(198,202),(ey-38,ey+6.6),(z-11.5,z+11.5),COVER))
        for dz in (-4.5,4.5):
            bore(p,outer,"Přístup ke kotevním M4",231,238,ey,z+dz,8.6)
    for side,cover in ((-1,inner),(1,outer)):
        mover=empty(p,"Panel | "+("vnitřní" if side<0 else "vnější"))
        cover.parent=mover
        key="Víka"
        motion(mover,1 if side<0 else 0,root,key,
               (".075" if side<0 else ".085")+"*max(0,min(1,(q-.30)/.70))")
        if side<0:motion(mover,0,root,key,"-.0012*max(0,min(1,(q-.20)/.10))")
        inspection(cover,ctrl)
        for z in (612,687):
            y=sy(z)
            if side<0:
                face,seat,tip=201.3,200.3,207.8
                stem=(201.7,216.7)
            else:
                face,seat,tip=233.8,234.7,227.2
                stem=(223.3,233.4)
            fused(beam,p.axial("Podpěra panelu",stem,y,z,10,COVER))
            gasket_range=sorted((face,face-side*.4))
            gasket=p.axial(f"Panel | sedlová podložka {side} {z}",gasket_range,y,z,9.5,COVER)
            bore(p,gasket,"Průchod podložkou",gasket_range[0]-1,gasket_range[1]+1,y,z,3.8)
            gasket.parent=mover;inspection(gasket,ctrl)
            bore(p,beam,"Jádro závitu M3",min(face,tip)-.65,max(face,tip)+.65,y,z,2.5)
            bore(p,cover,"Otvor pro M3",min(face,seat)-5,max(face,seat)+5,y,z,3.4)
            # DIN-style low head is represented as an envelope. Its 1.0 mm
            # height fits the recess while leaving a bearing land under it.
            end=seat+side
            bore(p,cover,"Zahloubení hlavy",min(seat,seat+side*5),max(seat,seat+side*5),y,z,5.9)
            head=p.loft("Panel | šroub M3 "+str(side)+" "+str(z),[
                [(x,y+r*cos(k*pi/24),z+r*sin(k*pi/24)) for k in range(48)] for x,r in
                ((tip,1.2),(face-side*.05,1.2),(seat,1.5),(seat,2.75),(end,2.75))],METAL)
            tool=p.axial("Klíč",(min(end+side*.3,seat+side*.35),max(end+side*.3,seat+side*.35)),y,z,2.1,METAL,6)
            cut(head,tool)
            # Remove fasteners first. The inner screw clears its stationary
            # support before the panel's sideways service motion.
            head.parent=mover
            motion(head,0,root,key,str(side*.012)+"*min(1,q/.20)")
            inspection(head,ctrl)
        edge=cover.modifiers.new("Zaoblení volných hran 0,5 mm","BEVEL")
        edge.width=.0005;edge.segments=3;edge.limit_method="ANGLE"
        bpy.context.view_layer.objects.active=cover
        bpy.ops.object.modifier_apply(modifier=edge.name)
    return inner,outer

def wire(p,scene,beam,ctrl):
    prefix="05 | vedení stehna"
    old=scene.objects["Signál "+prefix]
    col=old.users_collection[0]
    for name in ("Signál "+prefix,"Kanál "+prefix+" | základ","Kanál "+prefix+" | víko"):
        bpy.data.objects.remove(scene.objects[name],do_unlink=True)
    ph=Vector((217,32,824));kn=Vector((185,4,469))
    r=integ["radial"]
    feed=integ["FEED_ANGLE"]
    fixed=[kn+r(x,rr,radians(150)) for x,rr in ((87.6,59),(72,59),(50,72),(37,86))]
    moving=[ph+r(x,rr,feed) for x,rr in ((32,85),(43,81),(60,73),(81,73),(87.6,72),(87.6,35))]
    middle=[(214,47,547),(221,34,562),(226,sy(573)+22,573),(226,sy(726)+22,726),(237,55,739)]
    path=sensor["rounded"]([*fixed,*middle,*moving],4)
    data=Parts(col,p.parent)
    wire=sensor["cable"](data,"Signál "+prefix,path)
    duct=path[:]
    duct[0]=kn+r(84.1,59,radians(150));duct[-1]=ph+r(87.6,68,feed)
    items=[]
    sensor["race"](data,"Kanál "+prefix,duct,items,2.4,3.7)
    for item in items:inspection(item,ctrl)
    for z in (631,667):
        y=sy(z)+22
        axis=Vector((0,sy(z+1)-sy(z),1)).normalized()
        clip=sensor["grommet"](p,"Uložení drážky",Vector((226,y,z)),axis,4.05,5.45)
        cut(clip,p.box("Boční vstup drážky",(228,236),(y-3.1,y+3.1),(z-4,z+4),COVER))
        foot=p.box("Patka drážky",(221,225),(sy(z)+13.4,y-4.1),(z-1.6,z+1.6),COVER)
        fused(clip,foot);fused(beam,clip)
    return wire

def build():
    scene=bpy.context.scene
    assert scene.get("Fyzické dorazy X+") and scene.objects.get("Pod kolenem X+ | rozložení úchytu")
    root=scene.objects[ROOT];col=root.users_collection[0]
    for o in list(col.objects):
        if o==root or o.name.startswith("Polstrování pásu |") or " | textil " in o.name:continue
        bpy.data.objects.remove(o,do_unlink=True)
    frame=bpy.data.objects.new(FRAME,None);col.objects.link(frame);frame.empty_display_size=.009
    integ["attach"](frame,root)
    p=Parts(col,frame)
    root["Víka"]=0.;root.id_properties_ui("Víka").update(min=0,max=1,description="Nezávislé sejmutí obou panelů")
    root["Rozložení"]=0.;root.id_properties_ui("Rozložení").update(min=0,max=1,description="Vyjmutí příčných konzol a rozložení desek")
    beam=scene.objects[BEAM]
    bridge(p,beam)
    for station in STATIONS:cuff(p,beam,root,*station)
    ctrl=scene.objects["Senzory X+ | inspekce vedení"]
    shells(p,beam,root,ctrl)
    wire(p,scene,beam,ctrl)
    scene.name="Studie | rovné stehno X+"
    scene["Přepracované stehno X+"]=True
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                view=area.spaces.active.region_3d
                view.view_location=(.18,.014,.647)
                view.view_distance=.82
                view.view_rotation=Vector((.20,2,-.10)).to_track_quat("-Z","Y")
                view.view_perspective="ORTHO"
    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(DIR/"archiv/stehno-redesign.blend"))

if __name__=="__main__":
    build()
