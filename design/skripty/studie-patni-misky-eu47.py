"""Obě patní misky EU47 s čistou spodní plochou. Rozměry v mm v soustavě čepu."""
from functools import lru_cache
from math import exp
from pathlib import Path
from runpy import run_path
import bpy
from mathutils import Vector

DIR = Path(__file__).resolve().parent.parent
B = run_path(str(DIR / "skripty/studie-naslapu-eu47-bocni.py"))
from geometrie import geometry, interpolate
from kotnik_stavitelny import Parts, cut, boolean
from leva_noha_fit import visible, SWITCH
SOURCE = B["TARGET"]
TARGET = DIR / "studie/studie-patni-misky-eu47.blend"
PREFIX = "C47"
WHITE = (.80, .83, .78, 1)
BLUE = (.19, .37, .49, 1)
SOFT = (.18, .57, .51, 1)

@lru_cache(maxsize=16384)
def edges(s):
    return interpolate(s, 1), interpolate(s, 2)

def inside(s, x):
    left, right = edges(s)
    distance = min(abs(x-left), abs(x-right))
    side = exp(-(distance/6.4)**2) * max(0, 1-max(0,s-70)/70)**2
    rear = exp(-(s/14)**2)
    return -40.6 + 13.0*(rear+(1-rear)*side) + 2.8*(max(0,s-254)/62)**2

def rigid_layer(parts):
    vv, ff = geometry()
    vertices = []
    for x, y, z in vv:
        s = -y
        floor = inside(s, x)
        if not z:
            floor -= 2.4
        vertices.append((x-54,48-s,floor))
    obj = parts.mesh("C47 X+ | pevná patní miska s boční stojinou",vertices,ff,WHITE)
    for face in obj.data.polygons:
        face.use_smooth = abs(face.normal.z)>.1
    return obj

def fitted_liner(parts,cup):
    """Exact triangular bedding on the cup, inset at the perimeter and liftable through the collar."""
    m=cup.data;m.calc_loop_triangles()
    vertices={};bottom=[];faces=[];outline={}
    for tri in m.loop_triangles:
        if tri.normal.z<.05:continue
        indices=list(tri.vertices);points=[m.vertices[i].co*1000 for i in indices]
        def accepted(point):
            x=point.x+54;s=48-point.y
            if not 2.5<s<313.5:return False
            left,right=edges(s);t=(x-left)/(right-left)
            return .074<t<.926 and abs(point.z-inside(s,x))<.003
        if not all(accepted(p) for p in points):continue
        row=[]
        for i,v in zip(indices,points):
            if i not in vertices:
                vertices[i]=len(bottom);bottom.append(tuple(v))
            row.append(vertices[i])
        faces.append(row)
        for a,b in zip(row,row[1:]+row[:1]):
            key=tuple(sorted((a,b)))
            if key in outline:del outline[key]
            else:outline[key]=(a,b)
    n=len(bottom)
    top=[(x,y,z+2.8+2.7*exp(-((48-y-110)/42)**2-((x+54+15)/14)**2)) for x,y,z in bottom]
    skin=[tuple(reversed(f)) for f in faces]+[tuple(i+n for i in f) for f in faces]
    skin.extend((a,b,b+n,a+n) for a,b in outline.values())
    obj=parts.mesh("C47 X+ | vyjímatelná měkká stélka",bottom+top,skin,SOFT)
    for f in obj.data.polygons:f.use_smooth=abs(f.normal.z)>.1
    return obj

def cleanup(scene, old, keep):
    originals = next(c for c in bpy.data.collections if c.name.startswith("EU47 | původní"))
    old_names = {o.name for o in originals.objects}
    doomed = set(originals.objects) | (set(old.objects)-keep)
    for o in scene.objects:
        n = o.name.removeprefix("FIT X− | ")
        if o.get("Původ X+", "") in old_names or n.startswith("podložka rozbočovače"):
            doomed.add(o)
        if any(c.name.endswith("chodidlo a chráněná senzorová sběrnice") for c in o.users_collection):
            if not n.startswith(("Kyčel IKO |","Koleno IKO |","Senzory X+ | inspekce","Senzory | inspekce",
                                 "Holeň | zadní díl pláště","Holeň | odnímatelné přední víko")):
                doomed.add(o)
        if n.startswith("CAN Senzor |") or (n.startswith("CAN X") and
                ("senzory až" in n or "průchod senzory" in n)):
            doomed.add(o)
        if n=="Řízení | CAN transceiver.001":
            doomed.add(o)
    # Reserve the controller opening; remove the electrical port and its second external CAN channel.
    port=scene.objects["Port | CAN senzory"]
    port.name="Kryt řízení | záslepka otvoru druhé CAN větve"
    port.color=(.18,.21,.23,1)
    for o in doomed:
        bpy.data.objects.remove(o, do_unlink=True)

def build():
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE))
    scene=bpy.context.scene
    group=bpy.data.collections[B["GROUP"]]
    h=scene.objects["Kotník X+ | osa pasivního kloubu"]
    hl=scene.objects["FIT X− | Kotník | osa pasivního kloubu"]
    ctrl=scene.objects[B["CONTROL"]]
    switch=next(o for o in scene.objects if SWITCH in o)
    refs=[o for o in group.objects if o.name.startswith(("B47 | límec","B47 | řez podlahou","B47 | ramenní šroub"))]
    fork=next(o for o in group.objects if o.name.startswith("B47 | kotníková"))
    oldlug=next(o for o in group.objects if o.name.startswith("B47 | vnitřní pevná"))
    for o in [*refs,fork,oldlug]:
        o.animation_data_clear()
        o.location=(0,0,0)
    cleanup(scene,group,{*refs,ctrl,fork,oldlug})
    group.name="C47 | pravá patní miska X+"
    left=bpy.data.collections.new("C47 | levá patní miska X−")
    scene.collection.children.link(left)
    parts=Parts(group,h)
    cup=rigid_layer(parts)
    cut(oldlug,parts.box("ořez staré plošky",(-150,50),(-300,80),(-80,-23.8),WHITE))
    # Thicken only the outside of the shell. The cheek meets the blind-bored ankle interface above the collar.
    ledge=parts.loft("lokální žebro na okraji",[
        [(a,c,z),(b,c,z),(b,d,z),(a,d,z)] for z,a,b,c,d in [
            (-31.3,-20.3,-17.4,-44,-21),(-29.5,-20.6,-16.3,-45,-20),
            (-26.5,-19.5,-16.2,-46,-19),(-23.3,-18.6,-16.2,-46,-19)]],WHITE)
    boolean(cup,ledge,"UNION")
    boolean(cup,oldlug,"UNION")
    soft=fitted_liner(parts,cup)
    cut(fork,parts.box("ořez patky převodníku",(-24,17),(12.05,60),(-32,-12),BLUE))
    fork.name="C47 X+ | kotníková vidlice"
    fork.color=BLUE
    for o in refs:
        o.name=o.name.replace("B47 |","C47 X+ |")
    def drive(obj,idx,expr):
        d=obj.driver_add("location",idx).driver
        v=d.variables.new();v.name="e";v.targets[0].id=ctrl;v.targets[0].data_path='["Rozpad"]'
        d.expression=expr
    for o in [cup,soft,*refs]:
        if "ramenní šroub" in o.name:
            drive(o,0,"0.023*min(1,e/0.25)")
        else:
            drive(o,0,"-0.016*max(0,(e-0.72)/0.28)")
            dz="-0.013*max(0,(e-0.72)/0.28)"
            if o==soft:dz+="+0.075*min(1,max(0,(e-0.25)/0.47))"
            drive(o,2,dz)
        if "límec" in o.name or "podlahou" in o.name:
            for key in ("hide_render","hide_viewport"):
                d=o.driver_add(key).driver
                v=d.variables.new();v.name="shoe";v.targets[0].id=ctrl;v.targets[0].data_path='["Řez obuvi"]'
                d.expression="not shoe"
    for o in list(group.objects):
        if o==ctrl:continue
        dupe=o.copy();left.objects.link(dupe);dupe.name=o.name.replace("X+","X−");dupe.parent=hl
        # Both module spaces have the same local coordinates. The original left pivot supplies the handed frame.
        for key in ("hide_render","hide_viewport"):
            dupe.driver_remove(key)
        visible(dupe,switch,1,o)
    ctrl["List"]="Obě patní misky. Rozpad vysune vnější M4, zvedne stélky a oddělí boty od vidlic."
    ctrl["Rozpad"]=0.;ctrl["Řez obuvi"]=False
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                view=area.spaces.active
                view.region_3d.view_rotation=Vector((-.38,.80,-.62)).to_track_quat("-Z","Y")
                view.region_3d.view_location=(.004,-.055,.091)
                view.region_3d.view_distance=.86
                view.region_3d.view_perspective="ORTHO"
                view.shading.color_type="OBJECT"
    scene["EU47 | verze"]="C – obě patní misky s bočním uchycením, bez elektroniky v chodidle"
    if "EU47 | otisk X− ve stoji" in scene:del scene["EU47 | otisk X− ve stoji"]
    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(TARGET),compress=True)

if __name__=="__main__":build()
