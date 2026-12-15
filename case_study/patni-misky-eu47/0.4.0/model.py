"""Přímá vnější stojina na původní ose kotníku. Jednotky konstrukce mm."""
import math,sys
from pathlib import Path
from runpy import run_path
import bpy
from mathutils import Vector
OUT=Path(__file__).resolve().parent
OLD=OUT.parent/"0.3.0"
sys.dont_write_bytecode=True
V3=run_path(str(OLD/"model.py"));V2=V3["V2"];C=V3["C"]
from kotnik_stavitelny import Parts,boolean,cut
SOURCE=V3["TARGET"];TARGET=OUT/"primy-kotnik.blend"
BLUE=(.13,.53,.57,1);METAL=(.68,.74,.77,1);BRONZE=(.81,.50,.20,1);DARK=(.31,.37,.40,1)
FILM="Miska";ARM="Nosná stojina"
CTRL="Přímý kotník | řez a demontáž"
def tags(obj,tag):
    for n,color in ((FILM,(.77,.79,.74,1)),(ARM,BLUE)):
        m=bpy.data.materials.get("Kotník 0.4 | "+n) or bpy.data.materials.new("Kotník 0.4 | "+n)
        m.diffuse_color=color;obj.data.materials.append(m)
    for face in obj.data.polygons:face.material_index=int(tag==ARM)
def dr(o,prop,index,ctrl,key,expr):
    f=o.driver_add(prop) if index is None else o.driver_add(prop,index)
    v=f.driver.variables.new();v.name="v";v.targets[0].id=ctrl;v.targets[0].data_path='["'+key+'"]'
    f.driver.expression=expr
def grp(name,sc):
    col=bpy.data.collections.new(name);sc.collection.children.link(col);return col
def move(obj,col):
    for c in list(obj.users_collection):c.objects.unlink(obj)
    col.objects.link(obj)
def rib(p):
    # Keep the verified inner rise and crown from 0.3.0. Outside the shoe the
    # strip progressively widens and turns in Y directly toward the pin.
    arc=V3["smoothed"](V3["PATHS"]["A"][:-2]+[(6.95,33),(6.95,23)])
    points=[Vector((q.x,V3["path_y"]("A",q.x,q.y),q.y)) for q in arc]
    points[-1]=Vector((6.95,-32.,23.))
    for ctrl in [
        [(6.95,-32,23),(6.95,-32,16),(6.95,-25,11),(6.95,-19,8)],
        [(6.95,-19,8),(6.95,-14,5.5),(6.95,-8,2.4),(6.95,-3,.9)]]:
        a,b,c,d=map(Vector,ctrl)
        points.extend((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d for t in (i/20 for i in range(1,21)))
    rings=[]
    for i,pt in enumerate(points):
        tangent=(points[min(i+1,len(points)-1)]-points[max(0,i-1)]).normalized()
        if pt.x>6.94 and pt.z<34:
            normal=(Vector((1,0,0))-tangent*tangent.x).normalized()
        else:
            normal=Vector((-tangent.z,0,tangent.x)).normalized()
        width=normal.cross(tangent).normalized()
        f=max(0,min(1,(pt.y+30)/19)) if pt.x>6.94 and pt.z<24 else 0
        f=f*f*(3-2*f)
        section=V2["rounded"](-6-f,6+f,-1.5-f,1.5+f,.55)
        rings.append([pt+width*u+normal*w for u,w in section])
    return p.loft("Plynulá stojina",rings,BLUE)
def axle(p,name,levels,col):
    return V2["axial_profile"](p,name,0,0,levels,col,96)
def build():
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE));s=bpy.context.scene
    ctrl=bpy.data.objects.new(CTRL,None);s.collection.objects.link(ctrl);ctrl.empty_display_size=.01
    ctrl["Řez obuvi"]=False;ctrl["Demontáž čepu"]=0.
    ctrl.id_properties_ui("Demontáž čepu").update(min=0.,max=1.,description="Vysunout čep ven a spustit celý nášlap s botou.")
    objs=s.objects;rails=[objs["Výsuvná lišta | 5 děr a oko kotníku"],objs["FIT X− | Výsuvná lišta | 5 děr a oko kotníku"]]
    active=grp("Přímý kotník | pevné a pohyblivé díly",s)
    # Only the existing slider's inner face is counterbored. Its original 8.2 mm axis stays.
    rails[0].data=rails[0].data.copy()
    rp=Parts(active,rails[0])
    cut(rails[0],rp.axial("Zahloubení šestihranu",(-4.,-1.76),0,73,10.65/math.cos(math.pi/6),METAL,6))
    rails[1].data=rails[0].data
    for side,rail in zip(("X+","X−"),rails):
        old="Nike "+side+" | ";prefix="Přímo "+side+" | ";cg=grp("Přímý kotník "+side,s)
        h=objs["Kotník X+ | osa pasivního kloubu" if side=="X+" else "FIT X− | Kotník | osa pasivního kloubu"]
        holder=bpy.data.objects.new(prefix+"střed původní osy",None);cg.objects.link(holder);holder.parent=rail
        holder.location.z=.073;holder.empty_display_size=.003
        foot=bpy.data.objects.new(prefix+"uvolněná noha",None);cg.objects.link(foot);foot.parent=h;foot.empty_display_size=.002
        dr(foot,"location",2,ctrl,"Demontáž čepu","-.046*min(1,max(0,(v-.58)/.42))")
        for obj in list(objs):
            if obj.name.startswith(old):
                if obj.name.startswith(old+"úplné STL"):
                    obj.animation_data_clear();obj.hide_viewport=False;obj.hide_render=False;move(obj,cg);obj.parent=foot
                    is_cut="řez" in obj.name;obj.name=prefix+("řez boty" if is_cut else "neporušená bota")
                    for attr in ("hide_viewport","hide_render"):dr(obj,attr,None,ctrl,"Řez obuvi","not v" if is_cut else "v")
                else:bpy.data.objects.remove(obj,do_unlink=True)
            elif obj.name.startswith("C47 "+side+" |"):
                if "vyjímatelná měkká stélka" in obj.name:
                    obj.animation_data_clear();obj.hide_viewport=False;obj.hide_render=False;obj.location=(0,0,0)
                    obj.name=prefix+"měkká stélka";obj.parent=foot;move(obj,cg);obj.data=obj.data.copy()
                else:bpy.data.objects.remove(obj,do_unlink=True)
        # Preserve the actual shoe mesh. The previous long pin and its two modelled
        # end pieces are superseded by the fixed threaded insert and outer shoulder screw.
        for n in ("Kotník | průběžný čep Ø8","Kotník | hlava čepu","Kotník | opěrná hlava na vnitřní straně"):
            bpy.data.objects.remove(objs[("FIT X− | " if side=="X−" else "")+n],do_unlink=True)
        p=Parts(cg,foot);fixed=Parts(cg,holder)
        cup=C["rigid_layer"](p);cup.name=prefix+"miska se stojinou a okem";tags(cup,FILM);cup.color=BLUE
        arm=rib(p);tags(arm,ARM)
        eye=p.axial("Přímé oko",(4.45,9.45),0,0,21.,BLUE,96);tags(eye,ARM)
        boolean(arm,eye,"UNION")
        hole=p.axial("Sedlo pouzdra",(3.9,10.),0,0,10.,BLUE,96);tags(hole,ARM);cut(arm,hole)
        boolean(cup,arm,"UNION")
        # The liner can be lifted past the stationary root through an open outer notch.
        profile=V2["rounded"](-48.3,1.,-33.8,-18.2,2.)
        notch=p.loft("Lokální výřez stélky",[[(x,y,z) for x,y in profile] for z in (-44,-24)],METAL)
        cut(objs[prefix+"měkká stélka"],notch)
        bush=axle(p,prefix+"přírubové kluzné pouzdro",[(3.67,6.70),(4.45,6.70),(4.45,5.),(9.57,5.)],BRONZE)
        cut(bush,p.axial("Otvor Ø8,10",(3.55,9.9),0,0,8.10,BRONZE,96))
        nut=fixed.axial(prefix+"zapuštěná závitová vložka",(-3.39,-1.80),0,0,10.5/math.cos(math.pi/6),METAL,6)
        # Flush with the rail so the broad bushing flange bears on the rail face.
        boolean(nut,fixed.axial("Lisovaný dřík",(-1.85,3.50),0,0,8.21,METAL,96),"UNION")
        cut(nut,fixed.axial("Montážní obálka vnitřního M6",(-3.55,3.85),0,0,6.10,METAL,96))
        screw=axle(fixed,prefix+"vyjímatelný osazený čep",[
            (-2.80,2.68),(-2.51,2.96),(3.20,2.96),(3.22,2.83),(3.50,2.83),
            (3.50,4.),(9.75,4.),(9.75,6.5),(12.48,6.5),(12.75,6.22)],DARK)
        cut(screw,fixed.axial("Vnitřní šestihran",(10.1,13.),0,0,4./math.cos(math.pi/6),DARK,6))
        dr(screw,"location",0,ctrl,"Demontáž čepu",".034*min(1,max(0,v/.52))")
    for n in ("Studie obuvi | varianta a řez","EU47 | ovládání rozebrání"):
        if n in objs:bpy.data.objects.remove(objs[n],do_unlink=True)
    for c in list(bpy.data.collections):
        if c.name.startswith(("Nike | ","C47 | ")) and not c.objects and not c.children:bpy.data.collections.remove(c)
    s["EU47 | verze"]="0.4.0 / přímá stojina kolem límce na původním čepu"
    bpy.ops.object.select_all(action="DESELECT");ctrl.select_set(True);bpy.context.view_layer.objects.active=ctrl
    bpy.context.view_layer.update();bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(TARGET),compress=True,relative_remap=True)
if __name__=="__main__":build()
