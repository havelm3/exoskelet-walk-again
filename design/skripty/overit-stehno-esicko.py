"""Měření obou projekcí na skutečných sítích kanonické nohy a studie."""
from pathlib import Path
from runpy import run_path
from math import atan,degrees
import bpy
import hashlib,struct

DIR=Path(__file__).resolve().parent.parent
profile=run_path(str(DIR/"skripty/stehno-esicko.py"))
Z0,Y0=profile["LOWER"];Z1,Y1=profile["UPPER"]
def chord(z):return Y0+(Y1-Y0)*(z-Z0)/(Z1-Z0)

def sample(obj,zs):
    vs=[1000*(obj.matrix_world@v.co) for v in obj.data.vertices]
    edges=[(vs[e.vertices[0]],vs[e.vertices[1]]) for e in obj.data.edges]
    rows=[]
    for z in zs:
        pts=[a.lerp(b,(z-a.z)/(b.z-a.z)) for a,b in edges if min(a.z,b.z)<z<max(a.z,b.z)]
        assert pts,(obj.name,z)
        rows.append((min(p.x for p in pts),max(p.x for p in pts),min(p.y for p in pts),max(p.y for p in pts)))
    return rows

def audit(zs,include_upper=True):
    s=bpy.context.scene
    beam=s.objects["A | stehenní nosník mezi oběma klouby"]
    h=hashlib.sha256()
    for o in sorted(s.objects,key=lambda a:a.name):
        if not include_upper and (o.name.startswith("Stehenní upínka | textil") or o.name=="Polstrování pásu | horní"):
            continue
        if not (o.name.startswith(("Kyčel IKO","Koleno IKO","Lýtko","Lýtková","Podkolenní","Pod kolenem","Polstrování pásu"))
                or " | textil " in o.name or o in list(bpy.data.collections["Strana X−"].objects)):continue
        h.update(o.name.encode());h.update(struct.pack("16f",*(v for row in o.matrix_world for v in row)))
        if o.type=="MESH":
            for v in o.data.vertices:h.update(struct.pack("3f",*v.co))
            for f in o.data.polygons:h.update(struct.pack(f"{len(f.vertices)}I",*f.vertices))
    return sample(beam,zs),h.hexdigest()

def run():
    assert bpy.context.scene.get("Přímý boční průběh stehna X+")
    study=bpy.data.filepath
    zs=[Z0+.031+i*.25 for i in range(676)]
    new,h=audit(zs)
    bpy.ops.wm.open_mainfile(filepath=str(DIR/"archiv/osazena-strana-pred-zkracenim.blend"))
    old,ref=audit(zs)
    bpy.ops.wm.open_mainfile(filepath=study)
    assert h==ref
    dx=max(abs(a[i]-b[i]) for a,b in zip(old,new) for i in (0,1))
    cy=lambda row:(row[2]+row[3])/2
    errors=[abs(cy(v)-chord(z)) for v,z in zip(new,zs)]
    central=[e for z,e in zip(zs,errors) if Z0+profile["END_BLEND"]<z<Z1-profile["END_BLEND"]]
    calc=max(abs(cy(v)-profile["sagittal_y"](z)) for v,z in zip(new,zs))
    before=max(abs(cy(v)-chord(z)) for v,z in zip(old,zs))
    delta=max(abs(cy(a)-cy(b)) for a,b in zip(old,new))
    print("676 řezů: X/Z",dx,"odchylka Y proti tětivě před/po",before,max(errors),"přímý střed",max(central),"síť vs křivka",calc,"největší změna Y",delta)
    # Sixteen flat mesh spans per curved end approximate the smooth law
    # to within 0.004 mm; the central span follows the chord directly.
    assert dx<.002 and max(central)<.002 and calc<.004 and max(errors)<.35
    print("Délka přímého úseku",Z1-Z0-2*profile["END_BLEND"],"svisle, sklon",degrees(atan((Y1-Y0)/(Z1-Z0))))
    for z in (575,585,610,650,690,715,720):
        i=min(range(len(zs)),key=lambda i:abs(zs[i]-z))
        print("Řez",zs[i],(new[i][0]+new[i][1])/2, cy(old[i]),cy(new[i]))
if __name__=="__main__":run()
