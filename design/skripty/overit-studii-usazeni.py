"""Měření uložené studie na vyhodnocené síti těla, vzdálenosti v mm."""
import csv
import hashlib
from array import array
from math import cos,sin,tau,radians
from pathlib import Path
from runpy import run_path

import bpy
from mathutils import Vector,Quaternion
from mathutils.bvhtree import BVHTree

DIR=Path(__file__).resolve().parent.parent
cfg=run_path(str(DIR/"skripty/studie-usazeni-nohy.py"))
TAGS=("Stehenní upínka","Dolní stehenní upínka","Podkolenní upínka","Lýtková upínka")
STATIONS=((101.495,14.44,671.065),(106.33,4.19,585),(101.91,-2.46,355),(99.47,7.56,260))
HARD=("A | napojení na tuhou pánevní výztuhu","A | stehenní nosník mezi oběma klouby","Holenní spojka X+ | koleno ke kotníku",
      "Holeň | zadní díl pláště","Holeň | odnímatelné přední víko","Plášť X+ | vnitřní díl s okny","Plášť X+ | boční víko")
CASES=(("stoj",0,0,{}),("mezifáze",1,1,{}),("hlubší",2,2,{}),("bérec +20",2,2,{1:20}),
       ("stehno +20",2,2,{0:20}),("posun tibie 10",2,2,{7:10}),("horní obvod -50",0,0,{3:-50}),
       ("širší pánev +20",2,2,{2:20}),("odlišné pózy",1,2,{}))

def evaluated_body(obj):
    dg=bpy.context.evaluated_depsgraph_get()
    assert obj.matrix_world.is_identity
    return BVHTree.FromObject(obj,dg)

def surface(tree,pts):
    signed=[]
    for p in pts:
        nearest,n,_,d=tree.find_nearest(p)
        signed.append(d*1000*(-1 if (p-nearest).dot(n)<0 else 1))
    return min(signed),sum(v<0 for v in signed),len(signed)

def section(tree,station):
    centre=Vector(station)/1000
    ring=[]
    for i in range(240):
        direction=Vector((cos(tau*i/240),sin(tau*i/240),0))
        p=tree.ray_cast(centre,direction,.22)[0]
        assert p is not None,station
        ring.append(1000*p)
    return (sum((p-ring[i-1]).length for i,p in enumerate(ring)),
            max(p.x for p in ring)-min(p.x for p in ring),max(p.y for p in ring)-min(p.y for p in ring))

def world_bvh(obj,pts):
    mesh=obj.data;mesh.calc_loop_triangles()
    return BVHTree.FromPolygons(pts,[t.vertices[:] for t in mesh.loop_triangles],all_triangles=True)

def original_geometry():
    """Neutral world transforms and local meshes, curves and library instances."""
    data={}
    for obj in bpy.context.scene.objects:
        if obj.name.startswith("FIT"):continue
        h=hashlib.sha256()
        def field(items,key,size,kind):
            buf=array(kind,[0])*(size*len(items));items.foreach_get(key,buf);h.update(buf.tobytes())
        if obj.type=="MESH":
            mesh=obj.data
            for items,key,size,kind in ((mesh.vertices,"co",3,"f"),(mesh.edges,"vertices",2,"i"),(mesh.loops,"vertex_index",1,"i"),(mesh.polygons,"loop_total",1,"i")):
                field(items,key,size,kind)
        if obj.type=="CURVE":
            for spline in obj.data.splines:
                field(spline.points,"co",4,"f");field(spline.bezier_points,"co",3,"f")
        if obj.instance_collection:h.update(obj.instance_collection.name.encode())
        data[obj.name]=(h.digest(),tuple(x for row in obj.matrix_world for x in row))
    return data

def run():
    assert Path(bpy.data.filepath).name=="studie-usazeni-nohy.blend"
    scene=bpy.context.scene;objs=scene.objects;ctrl=objs[cfg["CONTROL"]];body=objs[cfg["FIG"]]
    if "Tvarované manžety" in ctrl:
        ctrl["Tvarované manžety"]=False;ctrl.update_tag();bpy.context.view_layer.update()
    if "Tvarované manžety bérce" in ctrl:
        ctrl["Tvarované manžety bérce"]=False;ctrl.update_tag();bpy.context.view_layer.update()
    neutral_sha=hashlib.sha256((DIR/"archiv/osazena-strana-jednostranna-archiv.blend").read_bytes()).hexdigest()
    assert neutral_sha=="166170e83781e6e5a20a82c41db1a84f8005dd8bc771df569e47615313fa04fc"
    def pose(b,m,params):
        ctrl[cfg["BODY_POSE"]]=b;ctrl[cfg["MECH_POSE"]]=m
        for j,(prop,_) in enumerate(cfg["PARAMS"]):ctrl[prop]=params.get(j,0.)
        ctrl.update_tag();bpy.context.view_layer.update()
    for f,expected in ((1,0),(19,0),(20,1),(39,1),(40,2),(60,1),(80,0)):
        scene.frame_set(f)
        assert objs["Koleno IKO | pevná osa"]["Úhel"]==cfg["POSES"][expected][1]
    scene.frame_set(1)
    results=[];sections=[];nominal=None
    for case,b,m,params in CASES:
        pose(b,m,params)
        tree=evaluated_body(body)
        assert all(f.driver.is_valid for block in (ctrl,*[o for o in objs if o.name.startswith("FIT")],body.data.shape_keys)
                   if block.animation_data for f in block.animation_data.drivers)
        ankle=objs["Kotník X+ | osa pasivního kloubu"]
        assert (ankle.matrix_world.translation*1000-Vector((177,20.817,73))).length<.003
        assert max(abs(ankle.matrix_world.to_euler()[i]) for i in range(3))<1e-5
        def diff(a,c):
            v=(objs[a].matrix_world.translation-objs[c].matrix_world.translation)*1000
            return (v.y,v.z,(v.y*v.y+v.z*v.z)**.5)
        knee=diff("FIT | koleno figuríny","FIT | mechanické koleno v rovině figuríny")
        hip=diff("FIT | kyčel figuríny","FIT | mechanická kyčel v rovině figuríny")
        if case in ("stoj","mezifáze","hlubší","horní obvod -50","širší pánev +20"):assert max(knee[2],hip[2])<.002
        if case=="bérec +20":assert abs(knee[2]-20)<.002
        if case=="stehno +20":assert knee[2]<.002 and abs(hip[2]-20)<.002
        if case=="posun tibie 10":assert abs(knee[2]-10)<.002
        def row(group,obj,vals,cross=""):
            results.append((case,b,m,*[round(v,3) for v in (*knee,*hip)],group,obj,round(vals[0],3),*vals[1:],cross))
        for tag in TAGS:
            parts=[o for o in objs if o.name.startswith(tag+" | textil ")]
            assert len(parts)==2
            def cloth_points(scale=1.):
                pts=[]
                for o in parts:
                    c=Vector(o["Nominální střed manžety [mm]"])/1000
                    for v in o.data.vertices:
                        p=v.co-c;p.x*=scale;p.y*=scale
                        pts.append(o.matrix_world@(p+c))
                return pts
            vals=surface(tree,cloth_points());row("textil",tag,vals)
            if case=="stoj" and tag==TAGS[0]:assert abs(vals[0]+31.32)<.1,vals
            if tag==TAGS[0]:
                row("virtuální 1.12× v rovině pásu",tag,surface(tree,cloth_points(1.12)))
                # Translate along the original thigh frame axis, not the tilted belt's axis.
                thigh=objs["A | stehenní nosník mezi oběma klouby"]
                shift=thigh.matrix_world.to_quaternion()@Vector((0,0,-.020))
                row("virtuální posun o 20 mm dolů po stehně",tag,surface(tree,[p+shift for p in cloth_points()]))
                row("virtuální posun ven +10 mm X",tag,surface(tree,[p+Vector((.010,0,0)) for p in cloth_points()]))
                plate=objs[tag+" | hladká vnitřní deska"]
                orig=plate.matrix_world@(Vector(plate["Původ upínky [mm]"])/1000)
                axis=thigh.matrix_world.to_quaternion()@Vector((0,1,0))
                rot=Quaternion(axis,radians(9))
                row("virtuální sklon 20° kolem úchytu",tag,surface(tree,[orig+rot@(p-orig) for p in cloth_points()]))
        for name in (*[t+" | hladká vnitřní deska" for t in TAGS],*HARD):
            o=objs[name];pts=[o.matrix_world@v.co for v in o.data.vertices]
            row("pevný díl",name,surface(tree,pts),int(bool(tree.overlap(world_bvh(o,pts)))))
            if name=="Plášť X+ | boční víko" and case in ("hlubší","stehno +20"):
                hit,_,face,_=min((tree.find_nearest(p) for p in pts),key=lambda info:info[3])
                ids=body.data.polygons[face].vertices
                rest=sum((body.data.vertices[i].co for i in ids),Vector())*(1000/len(ids))
                print("Nejbližší povrch těla u bočního víka, výchozí XYZ mm",case,rest[:])
        if case=="stoj":
            nominal=[section(tree,p) for p in STATIONS]
            sections.extend((TAGS[i],"výchozí",*[round(v,2) for v in sec]) for i,sec in enumerate(nominal))
        print(case,"koleno YZ:",knee,"kyčel YZ:",hip,flush=True)
    for i in range(4):
        pose(0,0,{3+i:20});sec=section(evaluated_body(body),STATIONS[i])
        assert 14<sec[0]-nominal[i][0]<27,(i,sec,nominal[i])
        sections.append((TAGS[i],"obvod +20",*[round(v,2) for v in sec]))
    def save(name,headers,rows):
        with (DIR/name).open("w",encoding="utf-8-sig",newline="") as stream:
            writer=csv.writer(stream,delimiter=";");writer.writerow(headers);writer.writerows(rows)
    save("mereni/studie-usazeni-vysledky.csv",("scénář","póza těla","póza rámu","koleno ΔY mm","koleno ΔZ mm","koleno ΔYZ mm",
         "kyčel ΔY mm","kyčel ΔZ mm","kyčel ΔYZ mm","druh","díl","nejmenší vzorek mm","vrcholy pod povrchem","vrcholy celkem","křížení trojúhelníků"),results)
    save("mereni/studie-usazeni-prurezy.csv",("stanice","varianta","obvod mm","šířka mm","hloubka mm"),sections)
    bpy.data.collections["Strana X−"].hide_viewport=False
    pose(0,0,{})
    if "Levá strana X−" in ctrl:
        ctrl["Levá strana X−"]=2;ctrl.update_tag();bpy.context.view_layer.update()
    if "Pánev před úpravou" in ctrl:
        ctrl["Pánev před úpravou"]=True;ctrl.update_tag();bpy.context.view_layer.update()
    held=original_geometry()
    bpy.ops.wm.open_mainfile(filepath=str(DIR/"archiv/osazena-strana-jednostranna-archiv.blend"))
    source=original_geometry()
    assert held.keys()==source.keys() and len(source)==337
    for name,(digest,matrix) in source.items():
        assert held[name][0]==digest and max(abs(a-b) for a,b in zip(matrix,held[name][1]))<2e-6,name
    print("Ověřeno",len(results),"porovnání,",len(sections),"řezů,",len(source),"původních objektů, vstupní SHA-256",neutral_sha)

if __name__=="__main__":run()
