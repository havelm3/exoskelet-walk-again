"""Dvě vedení jedné boční stojiny ve stejné registraci STL. Rozměry v mm."""
import sys,math
sys.dont_write_bytecode=True
from pathlib import Path
from runpy import run_path
import bpy,bmesh,numpy as np
from mathutils import Vector
OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(OUT))
from bota import read,indexed,registered,DESIGN
V2=run_path(str(OUT.parent/"0.2.0"/"model.py"))
C=V2["C"]
from kotnik_stavitelny import Parts,boolean,cut
SOURCE=OUT.parent/"0.2.0"/"patni-misky-eu47.blend"
TARGET=OUT/"bota-a-bocni-uchyceni.blend"
PATHS={"A":[(-45,-41.8),(-45,-37.5),(-34,-29),(-33,-23),(-33,28),(-30,37),(-4,37),(1.6,32),(1.6,5)],
       "B":[(-45,-41.8),(-45,-35),(-39,-28),(-35,-25.5),(-2.5,-25.5),(1.6,-21.3),(1.6,5)]}
COLORS={"A":(.15,.64,.65,1),"B":(.95,.43,.13,1)}
SHOE=(.50,.54,.56,1);BLUE=V2["BLUE"];METAL=V2["METAL"]
def smoothed(path):
    p=[Vector(x) for x in path];result=[p[0]]
    for a,b,c in zip(p,p[1:],p[2:]):
        d=min(3.,(a-b).length*.40,(c-b).length*.40)
        lo=b+(a-b).normalized()*d;hi=b+(c-b).normalized()*d
        result += [(1-t)**2*lo+2*t*(1-t)*b+t*t*hi for t in (j/12 for j in range(13))]
    return result+[p[-1]]
def path_y(mode,x,z):
    # Jog the upper outer return forward so it passes in front of the shin
    # receiver during plantar-flexion and back onto the shared ankle boss.
    def ease(t):
        u=max(0.,min(1.,t));return u*u*(3-2*u)
    return -26.-(6.0*ease((x+22.)/15.)*ease((z-9.)/15.) if mode=="A" else 0.)
def strap(parts,mode,clearance=0.):
    path=smoothed(PATHS[mode]);rings=[]
    profile=V2["rounded"](-6-clearance,6+clearance,-1.5-clearance,1.5+clearance,.4+clearance)
    for i,pt in enumerate(path):
        tangent=(path[min(i+1,len(path)-1)]-path[max(0,i-1)]).normalized()
        n=Vector((-tangent.y,tangent.x))
        rings.append([(pt.x+n.x*v,path_y(mode,pt.x,pt.y)+y,pt.y+n.y*v) for y,v in profile])
    return parts.loft("Stojina "+mode,rings,COLORS[mode])
def cheek(p,name,profile,xx,color):return V2["cheek"](p,name,profile,xx,color)
def vis(o,ctrl,condition):
    for k in ("hide_viewport","hide_render"):
        o.driver_remove(k)
        drv=o.driver_add(k).driver
        for var,prop in (("m","Varianta"),("cut","Řez obuvi")):
            v=drv.variables.new();v.name=var;v.targets[0].id=ctrl;v.targets[0].data_path='["'+prop+'"]'
        drv.expression="not ("+condition+")"
def section_mesh(ob,p):
    section=ob.copy();section.data=ob.data.copy();p.collection.objects.link(section);section.name=ob.name+" | řez y −28"
    bm=bmesh.new();bm.from_mesh(section.data)
    bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1.e-8,
                            plane_co=(0,-.028,0),plane_no=(0,1,0),clear_inner=True)
    bm.to_mesh(section.data);bm.free();section.data.update()
    return section
def add_shoe(p,v,f,name):
    me=bpy.data.meshes.new(name)
    me.vertices.add(len(v));me.vertices.foreach_set("co",(v*.001).astype(np.float32).reshape(-1))
    me.loops.add(3*len(f));me.loops.foreach_set("vertex_index",f.astype(np.int32).reshape(-1))
    me.polygons.add(len(f));me.polygons.foreach_set("loop_start",np.arange(0,3*len(f),3,dtype=np.int32))
    me.update(calc_edges=True);me.polygons.foreach_set("use_smooth",np.ones(len(f),bool))
    ob=bpy.data.objects.new(name,me);p.collection.objects.link(ob);ob.parent=p.parent;ob.color=SHOE
    return ob,section_mesh(ob,p)
def build():
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE));s=bpy.context.scene
    ctrl=bpy.data.objects.new("Studie obuvi | varianta a řez",None);s.collection.objects.link(ctrl)
    ctrl.empty_display_size=.01;ctrl["Varianta"]=1
    ctrl.id_properties_ui("Varianta").update(min=0,max=2,description="0 původní 0.2.0, 1 vnitřní trasa A přes límec, 2 boční průchod B")
    ctrl["Řez obuvi"]=True;ctrl["Měřítko"]="Společná pracovní délka vnější podešve 340 mm. Rovina řezu 28 mm před osou kotníku."
    raw=read()
    rounded=V2["rounded"];axial_profile=V2["axial_profile"]
    for sign,side in ((1,"X+"),(-1,"X−")):
        group=bpy.data.collections.new("Nike | "+side+" | varianty stojiny");s.collection.children.link(group)
        h=s.objects["Kotník X+ | osa pasivního kloubu" if sign==1 else "FIT X− | Kotník | osa pasivního kloubu"]
        p=Parts(group,h)
        for o in list(s.objects):
            if o.name.startswith("C47 "+side+" |"):
                if "límec" in o.name or "podlahou" in o.name:vis(o,ctrl,"False")
                elif "stélka" not in o.name:vis(o,ctrl,"m==0")
        srcv,f=indexed(raw[sign*raw[:,0,1]>0]);v=registered(srcv,sign)
        # Local native mesh uses X=raw +Y for plus (proper rotation), and X=raw −Y
        # for minus (flip once here); the linked left ankle has its own mirrored datum.
        if sign==-1:f=f[:,::-1]
        whole,section=add_shoe(p,v,f,"Nike "+side+" | úplné STL")
        window=whole.copy();window.data=whole.data.copy();group.objects.link(window);window.name="Nike "+side+" | STL s průchodem"
        opening=strap(p,"B",1.)
        boolean(opening,p.box("Lokální boční okno",(-32,4),(-35,-17),(-32,-18),METAL),"INTERSECT")
        cut(window,opening)
        cutaway=section_mesh(window,p)
        vis(whole,ctrl,"m!=2 and not cut");vis(section,ctrl,"m!=2 and cut")
        vis(window,ctrl,"m==2 and not cut");vis(cutaway,ctrl,"m==2 and cut")
        bare=C["rigid_layer"](p);bare.name="Nike "+side+" | společná nosná miska";vis(bare,ctrl,"m>0")
        profile=rounded(-37.9,-14.5,-5.5,10.2,2.4)
        lug=cheek(p,"Nike "+side+" | společná závitová příruba",profile,(-.75,8.5),(.79,.80,.76,1))
        pocket=rounded(-29.7,-22.3,-3.35,.05,1.05)
        cut(lug,cheek(p,"Kapsa klíče",pocket,(5.95,8.75),METAL))
        for y in (-32.,-20.):cut(lug,p.axial("Obálka závitu",(1.,8.8),y,4.,4.14,METAL))
        vis(lug,ctrl,"m>0")
        for mode,state in (("A",1),("B",2)):
            path=strap(p,mode)
            cut(path,cheek(p,"Zarovnání stojiny na nosnou přírubu",profile,(-.75,8.5),METAL))
            path.name="Nike "+side+" | stojina "+mode;vis(path,ctrl,"m=="+str(state))
        ring=[(-12,-27),(12,-27),(11,0)]+[(11*math.cos(math.pi*i/32),11*math.sin(math.pi*i/32)) for i in range(1,33)]
        fork=cheek(p,"Nike "+side+" | vnější nosná vidlice",ring,(-8.5,8.5),BLUE)
        cut(fork,p.box("Drážka pro lištu",(-4,4),(-14,14),(-17,13),BLUE))
        web=[]
        for points in [
            [(-27,8.5),(-15,8.3),(-7,10),(-1,9.5)],[(-1,9.5),(7,8),(9,-8),(5,-24)],
            [(5,-24),(-8,-25),(-10,-16),(-18,-10)],[(-18,-10),(-24,-5.3),(-31,-5),(-33,-4.1)],
            [(-33,-4.1),(-36,1),(-34,8.3),(-27,8.5)]]:web+=V2["cubic"](points)
        # Only the lateral part of the web may overlap the shoe-side threaded lug.
        # Its forward face remains on or outboard of x=8.5.
        arm=cheek(p,"Oblá výztuha",web,(5.2,10.88),BLUE)
        cut(arm,cheek(p,"Prostor zadní příruby",profile,(-3,8.501),METAL))
        boolean(fork,arm,"UNION")
        boolean(fork,cheek(p,"Čelní příruba",profile,(8.5,14.),BLUE),"UNION")
        boolean(fork,cheek(p,"Smykový klíč",rounded(-29.5,-22.5,-3.15,-.15,.85),(6.3,8.70),BLUE),"UNION")
        cut(fork,p.axial("Otvor čepu",(-10,16),0,0,8.2,BLUE))
        for y,when in ((-32.,"přední"),(-20.,"zadní")):
            cut(fork,axial_profile(p,"Průchod a sedlo",y,4.,[(8.2,2.18),(11.98,2.18),(14.17,4.37)],BLUE))
            orig=s.objects["C47 "+side+" | zápustný šroub M4 "+when]
            bolt=bpy.data.objects.new("Nike "+side+" | M4 "+when,orig.data);group.objects.link(bolt)
            bolt.parent=h;bolt.location=(.015,0,0);bolt.color=METAL;vis(bolt,ctrl,"m>0")
        vis(fork,ctrl,"m>0")
    s["EU47 | verze"]="Studie obuvi 0.3.0 / obě trasy a originální STL"
    bpy.ops.object.select_all(action="DESELECT");ctrl.select_set(True);bpy.context.view_layer.objects.active=ctrl
    bpy.context.view_layer.update();bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(TARGET),compress=True,relative_remap=True)
if __name__=="__main__":build()
