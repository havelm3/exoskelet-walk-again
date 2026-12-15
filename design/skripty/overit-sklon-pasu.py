"""Měření obou stehenních pásů a kolizí kolem šikmé upínky v uložené scéně."""
from math import atan,degrees,cos,sin,tau
from pathlib import Path
from runpy import run_path

import bpy
import numpy as np
from mathutils import Vector

DIR=Path(__file__).resolve().parent.parent
geo=run_path(str(DIR/"skripty/overit-senzorovou-vlozku.py"))


def points(obj):
    return [1000*(obj.matrix_world@v.co) for v in obj.data.vertices]


def run():
    s=bpy.context.scene
    objs=s.objects
    # Estimate the upper rim of the irregular source scan in 10 mm bins
    # using the 98th percentile. Lower cuff vertices share the same mesh.
    ref=np.array([list(v) for v in points(objs["Stehenní manžety | X−"])])
    xs=np.arange(-145,-15,10)
    zs=[np.percentile(ref[(ref[:,0]>=x-5)&(ref[:,0]<x+5),2],98) for x in xs]
    print("Sklon horní hrany reference v X/Z",degrees(atan(np.polyfit(xs,zs,1)[0])))
    cloth=[o for o in objs if o.name.startswith("Stehenní upínka | textil")]
    lining=objs["Polstrování pásu | horní"]
    # Actual Ø5.5 head must pass the rear corner of the ear when the inclined
    # cassette is removed; the M3 driver test also checks neighbouring parts.
    plate=objs["Stehenní upínka | vnější nosná deska"]
    plate_tree=geo["geometry"](plate,objs["Sklon horní stehenní upínky"].matrix_world.inverted()@plate.matrix_world)
    ex,ey,z=plate["Původ upínky [mm]"]
    for i in range(24):
        a=i*tau/24
        start=Vector((ex+13.45,ey+6.5+2.8*cos(a),z-17+2.8*sin(a)))
        assert plate_tree.ray_cast(start,Vector((1,0,0)),23)[0] is None,"průchod hlavy zadního dolního M3"
    # The harness loft uses four vertices per transverse section. Midpoints
    # cancel width/thickness without introducing a fit to upper or lower rims.
    xyz=np.concatenate([np.array([list(v) for v in points(o)]).reshape(-1,4,3).mean(axis=1) for o in cloth])
    slope,base=np.polyfit(xyz[:,0],xyz[:,2],1)
    print("Střednice ve scéně: X/Z rozmezí",xyz[:,[0,2]].min(axis=0),xyz[:,[0,2]].max(axis=0),
          "úhel",degrees(atan(slope)),"pokles",np.ptp(xyz[:,2]))
    assert abs(degrees(atan(slope))-29)<.01 and max(abs(xyz[:,2]-(base+slope*xyz[:,0])))<.002
    casing=[o for o in objs if o.type=="MESH" and o.name.startswith(("Plášť X+ |","Kanál 05 |","Objímka stehna |"))]
    lower=[o for o in objs if o.type=="MESH" and (o.name.startswith("Dolní stehenní upínka |") or o.name=="Polstrování pásu | dolní")]
    upper=[o for o in objs if o.type=="MESH" and (o.name.startswith("Stehenní upínka |") or o==lining)]
    difference=min(p.z for o in [*cloth,lining] for p in points(o))-max(p.z for o in lower if "textil" in o.name or "Polstrování" in o.name for p in points(o))
    print("Svislá mezera mezi pásy včetně obou výstelek",difference)
    assert difference>15
    hip=objs["Kyčel IKO | pevná osa"]
    pelvis=[objs["Pánev"],objs["Kontrolní obálka | Pánev"]]
    labels=["horní pás / dolní pás","horní pás / pánev sken","horní pás / pánev obálka","textil / obálka stehna"]
    minimum={key:1e6 for key in labels}
    for angle in range(0,61,5):
        hip["Úhel"]=angle;hip.update_tag();bpy.context.view_layer.update()
        cached={}
        def surface(obj):
            if obj not in cached:
                # All triangles participate in intersection and distance queries.
                # Decimate only the query points on the high-density pelvis scan.
                vertices=points(obj)
                cached[obj]=geo["geometry"](obj),vertices[::12] if obj==pelvis[0] else vertices
            return cached[obj]
        def verify(a,b,key):
            (ta,va),(tb,vb)=surface(a),surface(b)
            assert not ta.overlap(tb),(angle,a.name,b.name)
            if key:
                # Vertex / surface sample in both directions. The original
                # pelvis scan is a surface reference, not a closed body.
                value=min(min(tb.find_nearest(v)[3] for v in va),min(ta.find_nearest(v)[3] for v in vb))
                minimum[key]=min(minimum[key],value)
        for o in upper:
            for other in pelvis:verify(o,other,labels[1+pelvis.index(other)])
        if angle==0:
            for o in [*cloth,lining]:
                for other in lower:verify(o,other,labels[0])
                for other in casing:verify(o,other,None)
                verify(o,objs["Kontrolní obálka | Stehno"],labels[3])
    print("Nejbližší vzorky v mm",minimum)
    hip["Úhel"]=0;hip.update_tag();bpy.context.view_layer.update()


if __name__=="__main__":run()
