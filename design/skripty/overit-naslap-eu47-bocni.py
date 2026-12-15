"""Měření uloženého Blenderu, milimetry a stupně. Spustit na nové boční variantě."""
import hashlib,json
from math import degrees
from pathlib import Path
from runpy import run_path
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
DIR=Path(__file__).resolve().parent.parent
build=run_path(str(DIR/"skripty/studie-naslapu-eu47-bocni.py"))
s=bpy.context.scene
o=s.objects;ctrl=o[build["CONTROL"]];hinge=o["Kotník X+ | osa pasivního kloubu"]
master=o["Sestava | ovládání obou nohou"];frame=o["Kotník X+ | nastavení délky"]
group=bpy.data.collections[build["GROUP"]]
def part(stem):return next(p for p in group.objects if p.name.startswith("B47 | "+stem))
plate,fork,soft,foil,flex,base,lid,outer,inner,shoe,plug=[part(n) for n in ("vnitřní pevná","kotníková","měkká vložka","pružná senzorová","FPC přes","pevné vedení","servisní víko","límec vnější","límec vnitřní","řez podlahou","odpojitelný jazýček")]
zones=sorted((p for p in group.objects if p.name.startswith("B47 | zóna ")),key=lambda p:p["Kanál"])
fasteners=[p for p in group.objects if "ramenní šroub" in p.name]
def update(c):
    c.update_tag();bpy.context.view_layer.update()
def surface(obj,local=False):
    ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh();m.calc_loop_triangles()
    matrix=hinge.matrix_world.inverted()@ev.matrix_world if local else ev.matrix_world
    vs=[1000*(matrix@v.co) for v in m.vertices]
    fs=[tuple(t.vertices) for t in m.loop_triangles];ev.to_mesh_clear()
    return vs,BVHTree.FromPolygons(vs,fs,all_triangles=True)
def nearest(a,b):
    va,A=a;vb,B=b
    if A.overlap(B):return 0.
    def against(verts,tree):
        test=verts[0];votes=0
        for u in [(1,.137,.321),(.47,.729,-.18),(-.28,.33,.79)]:
            axis=Vector(u).normalized();p=test.copy();n=0
            while True:
                v=tree.ray_cast(p,axis)[0]
                if v is None:break
                p=v+.0005*axis;n+=1
                if n>100:raise ValueError("Degenerace")
            votes+=n%2
        val=min(tree.find_nearest(v)[3] for v in verts)
        return -val if votes>=2 else val
    return min(against(va,B),against(vb,A))
def topo(obj):
    bm=bmesh.new();bm.from_mesh(obj.data);remaining=set(bm.verts);count=0
    while remaining:
        q=[remaining.pop()];count+=1
        while q:
            for ed in q.pop().link_edges:
                for v in ed.verts:
                    if v in remaining:remaining.remove(v);q.append(v)
    bad=sum(not e.is_manifold for e in bm.edges);bm.free()
    return [count,bad]
assert [p["Kanál"] for p in zones]==list(range(1,17))
new=[p for p in group.objects if p.type=="MESH"]
g={p:surface(p,True) for p in new}
def gap(a,b):return round(nearest(g[a],g[b]),3)
report={}
report["hashes"]={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (build["MAIN"],build["OLD"])}
report["left_objects_sha256"]=build["left_signature"](s)
assert report["left_objects_sha256"][1]==s["EU47 | otisk X− ve stoji"]
report["new_mesh_count"]=len(new)
report["topology_exceptions"]={p.name:result for p in new if (result:=topo(p))!=[1,0]}
report["sections_mm"]={p.name:[[round(min(v[i] for v in g[p][0]),4),round(max(v[i] for v in g[p][0]),4)]
                        for i in range(3)] for p in [plate,soft,foil,fork,inner,outer]}
for label,pairs in [
  ("assembly_clearances_mm",[(plate,inner),(plate,outer),(plate,shoe),(flex,outer),(flex,inner),(flex,base),(flex,lid),(base,outer),(lid,outer),(soft,outer),(soft,inner),(base,soft),(lid,soft),(foil,fork),(plate,flex),(flex,fork)]),
  ("interface_contacts_mm",[(plate,fork),(base,fork),(plate,foil),(soft,zones[1])])]:
    report[label]={a.name+" / "+b.name:gap(a,b) for a,b in pairs}
report["zone_gap_mm"]=min(gap(a,b) for i,a in enumerate(zones) for b in zones[i+1:])
report["zone_to_fastener_mm"]=min(gap(a,b) for a in zones for b in fasteners)
sections=g[flex][0]
centers=[sum(sections[i:i+4],Vector())/4 for i in range(0,len(sections),4)]
def radius(a,b,c):
    ab,bc=b-a,c-b
    cross=ab.cross(bc).length
    return ab.length*bc.length*(c-a).length/(2*cross) if cross>1e-5 else float("inf")
report["fpc_static_centerline_mm"]={"length":round(sum((a-b).length for a,b in zip(centers,centers[1:])),3),
    "smallest_local_radius":round(min(radius(a,b,c) for a,b,c in zip(centers,centers[1:],centers[2:])),3)}
report["shoulder_screws_mm"]=[{"name":bolt.name,"to_blind_bore":gap(bolt,plate),
                            "head_contact_on_fork":gap(bolt,fork)} for bolt in fasteners]
report["snap_xy_clearance_to_zones_mm"]=min(
    # Exact distance in the planar projection; the ring has 1.85 mm radius.
    zone[1].find_nearest(Vector((x,y,-40.30)))[3]-1.85 for x,y in build["SNAPS"] for zone in [g[z] for z in zones])
# Check the upper laces opening instead of modelling an individual shoe or predicting pressure.
report["service_samples"]=[]
for e in [0,.08,.19,.203,.212,.23,.32,.43,.50,.52,.55,.57,.62,.74,.85,1.]:
    ctrl["Rozpad"]=float(e);update(ctrl)
    gr={p:surface(p,True) for p in [plate,fork,soft,foil,flex,base,lid,outer,inner,shoe,*fasteners]}
    report["service_samples"].append(dict(e=e,
        plate_to_fork=round(nearest(gr[plate],gr[fork]),3),
        cable_to_collar=round(nearest(gr[flex],gr[outer]),3),
        cable_to_base=round(nearest(gr[flex],gr[base]),3),
        cable_to_lid=round(nearest(gr[flex],gr[lid]),3),
        cover_to_collar=round(nearest(gr[lid],gr[outer]),3),
        base_to_collar=round(nearest(gr[base],gr[outer]),3),
        foil_to_inner=round(nearest(gr[foil],gr[inner]),3),
        foil_to_outer=round(nearest(gr[foil],gr[outer]),3),
        screw_to_plate=round(min(nearest(gr[p],gr[plate]) for p in fasteners),3),
        rigid_to_collar=round(nearest(gr[plate],gr[outer]),3),
        soft_to_rigid=round(nearest(gr[soft],gr[plate]),3),
        terminal_x_mm=round(1000*plug.location.x,2),snap_lift_mm=round(soft.location.z*1000,2)))
ctrl["Rozpad"]=0.;update(ctrl)
static=[o[n] for n in ("Výsuvná lišta | 5 děr a oko kotníku","Pouzdro | vedení lišty a objímka holeně",
                        "Kotník | kryt kompenzační smyčky | vana","Kotník | posuvná clona s průchodkou")]
lines=[o[n] for n in ("Signál 01 | pata až pohyblivý vývod","Signál 02 | dynamická smyčka kotníku")]
minima={};which={};poses=[]
def record(k,d,entry):
    if k not in minima or d<minima[k]:minima[k]=d;which[k]=entry
for idx in range(5):
    frame["Poloha"]=idx;update(frame)
    for ang in (-10,-5,0,5,10):
        master["Kotník ručně °"]=float(ang);update(master)
        actual=degrees(hinge.rotation_euler.x)
        assert abs(actual-ang)<.05
        poses.append((idx,round(actual,2)))
        # All geometry that shares the foot hinge moves rigidly; recompute relative to hinge.
        fixed={p:surface(p,True) for p in [*static,*lines]}
        for p in [plate,flex,base,lid,*fasteners,outer]:
            for q in static:
                record("shank",nearest(g[p],fixed[q]),[idx,ang,p.name,q.name])
            for q in lines:
                record(q.name,nearest(g[p],fixed[q]),[idx,ang,p.name,q.name])
        record("fork_to_slider",nearest(g[fork],fixed[static[0]]),[idx,ang])
report["poses"]=poses;report["motion_min_mm"]={k:round(v,3) for k,v in minima.items()};report["motion_pairs"]=which
path=DIR/"mereni/studie-naslapu-eu47-bocni-mereni.json";path.write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
print("TOPO",report["topology_exceptions"],"ASSEMBLY",report["assembly_clearances_mm"],"MOTION",report["motion_min_mm"])
assert not report["topology_exceptions"]
assert all(p["to_blind_bore"]>.02 and p["head_contact_on_fork"]<.001 for p in report["shoulder_screws_mm"])
assert all(v>0.1 for k,v in report["assembly_clearances_mm"].items() if "řez podlahou" not in k)
assert report["assembly_clearances_mm"][plate.name+" / "+shoe.name]<.001
assert report["zone_gap_mm"]>1 and report["snap_xy_clearance_to_zones_mm"]>2 and min(minima.values())>.1
for sample in report["service_samples"]:
    assert min(sample[k] for k in ("base_to_collar","foil_to_inner","foil_to_outer",
        "cable_to_collar","cable_to_base","cable_to_lid","cover_to_collar","rigid_to_collar"))>.10,sample
    assert sample["soft_to_rigid"]>.015,sample
