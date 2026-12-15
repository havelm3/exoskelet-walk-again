"""Dvě tvarované kazety bérce, rozměry v neutrální sestavě v mm."""
from pathlib import Path
from runpy import run_path

import bpy
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree

common=run_path(str(Path(__file__).with_name("manzety_fit.py")))
SWITCH="Tvarované manžety bérce"
COL="Studie | tvarované manžety bérce X+"
TAGS=("Podkolenní upínka","Lýtková upínka")
MOUNTS=("Pod kolenem","Lýtko")
JAW="FIT držák lýtka | nosná čelist s kratším jazýčkem"
SHIFT=6.5
class Cuff(common["Cuff"]):
    labels=("podkolenní","lýtková")
    prefix="FIT bérec | "
    stations=((101.91,-2.459,151.8,355.,182.006,4.041,10.041,(347.,363.)),
              (99.47,7.558,150.5,260.,159.074+SHIFT,14.058,20.058,(252.,268.)))
    branch_end=14.

def copy_part(src,name,col):
    obj=src.copy();obj.data=src.data.copy();obj.name=name;col.objects.link(obj)
    return obj

def calf_interface(scene,col,ctrl):
    original=scene.objects["Lýtko | nosná čelist vnitřní"]
    jaw=copy_part(original,JAW,col)
    # Shorten only the cantilever tab. The beam bore and clamping screw seats
    # belong to the unchanged proximal portion of this same jaw.
    x_end=154.474+SHIFT
    cut=common["bridge"]("Zkrácení jazýčku",[[Vector((x,y,z)) for y,z in ((-10,230),(40,230),(40,290),(-10,290))]
                                      for x in (135,x_end)],col,common["OUTER"])
    common["boolean"](jaw,cut,"DIFFERENCE")
    ax=Cuff.stations[1][4]
    for z in Cuff.stations[1][-1]:
        drill=common["cylinder"]("Jádro závitu M4",Vector((ax,18,z)),Vector((ax,30,z)),1.65,col,common["FIX"])
        common["boolean"](jaw,drill,"DIFFERENCE")
    common["visibility"](original,ctrl,True,SWITCH);common["visibility"](jaw,ctrl,False,SWITCH)
    for o in list(scene.objects):
        if o.name.startswith("Lýtková upínka | přípoj M4"):
            copy=copy_part(o,"FIT držák lýtka | "+o.name.split(" | ")[1],col)
            delta=o.matrix_world.to_3x3().inverted()@Vector((SHIFT/1000,0,0))
            copy.data.transform(Matrix.Translation(delta))
            common["visibility"](o,ctrl,True,SWITCH);common["visibility"](copy,ctrl,False,SWITCH)

def install(scene,ctrl,body):
    col=bpy.data.collections.new(COL);scene.collection.children.link(col)
    ctrl[SWITCH]=True;ctrl.id_properties_ui(SWITCH).update(description="Přepíná oba úchyty bérce mezi původní a přizpůsobenou geometrií.")
    tree=BVHTree.FromObject(body,bpy.context.evaluated_depsgraph_get())
    for i,tag in enumerate(TAGS):
        old=[o for o in scene.objects if o.name.startswith(tag+" | ") and "přípoj M4" not in o.name]
        if i==0:old.append(scene.objects["Pod kolenem | snímatelná přední výstelka"])
        cuff=Cuff(i,0,tree,col);parts=cuff.make()
        common["foam_control"](ctrl,cuff,parts["výstelka"])
        parent=scene.objects[MOUNTS[i]+" | vyjmutí upínky"]
        for obj in parts.values():
            common["parent_world"](obj,parent);common["visibility"](obj,ctrl,False,SWITCH)
        for obj in old:common["visibility"](obj,ctrl,True,SWITCH)
    calf_interface(scene,col,ctrl)
