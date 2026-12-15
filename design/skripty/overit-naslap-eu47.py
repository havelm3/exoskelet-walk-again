"""Měření znovuotevřené studie. Vygeneruje JSON vedle .blend."""
from math import degrees
from pathlib import Path
import hashlib,json
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
DIR=Path(__file__).resolve().parent.parent
sc=bpy.context.scene
ob=sc.objects
hinge=ob["Kotník X+ | osa pasivního kloubu"]
ctrl=ob["EU47 | ovládání rozebrání"]
frame=ob["Kotník X+ | nastavení délky"]
frame_ctrl=ob["Sestava | ovládání obou nohou"]
def exact(stem):return next(o for o in ob if o.name.startswith("47 | "+stem))
deck,boot,soft,key,guide,pin,foil,flex,channel,lid=[exact(n) for n in
    ("nosná","podešev","tvarovaná","pevná vložená","protikus","výsuvný","pružný nosič","FPC od","ochranný","snímatelné víko")]
zones=sorted((o for o in ob if o.name.startswith("47 | zóna ")),key=lambda o:o["Kanál"])
new=[o for o in ob if o.name.startswith("47 | ")]
def update(c):
    c.update_tag();bpy.context.view_layer.update()
def solid(o):
    ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh();m.calc_loop_triangles()
    vs=[1000*(ev.matrix_world@v.co) for v in m.vertices]
    fs=[tuple(t.vertices) for t in m.loop_triangles]
    ev.to_mesh_clear()
    return vs,BVHTree.FromPolygons(vs,fs,all_triangles=True)
def edges(o):
    b=bmesh.new();b.from_mesh(o.data)
    n=sum(not e.is_manifold for e in b.edges)
    todo=set(b.verts);groups=0
    while todo:
        groups+=1; q=[todo.pop()]
        while q:
            for e in q.pop().link_edges:
                # both endpoints are cheap to test and share the same connected set
                for v in e.verts:
                    if v in todo:todo.remove(v);q.append(v)
    b.free();return [n,groups]
def clearance(a,b):
    va,A=a;vb,B=b
    if A.overlap(B):return 0.
    # Signed nearest tests reject enclosed surfaces. Vertex-to-triangle sampling
    # gives an estimate; edge-to-edge minima between vertices can be smaller.
    def gap(vs,tree):
        p=vs[0];votes=0
        for vec in [(1,.137,.321),(.47,.729,-.18),(-.28,.33,.79)]:
            axis=Vector(vec).normalized();start=p.copy();crossings=0
            while True:
                pt=tree.ray_cast(start,axis)[0]
                if pt is None:break
                crossings+=1;start=pt+axis*.0005
                if crossings>100:raise ValueError("Degenerovaný průchod")
            votes+=crossings%2
        sign=-1 if votes>=2 else 1
        return sign*min(tree.find_nearest(v)[3] for v in vs)
    return min(gap(va,B),gap(vb,A))
def local_bounds(o):
    vs,_=solid(o);inv=hinge.matrix_world.inverted()
    local=[1000*(inv@(v/1000)) for v in vs]
    return [[round(min(p[i] for p in local),3),round(max(p[i] for p in local),3)] for i in range(3)]
report={"main_sha256":hashlib.sha256((DIR/"hlavni-model/osazena-strana.blend").read_bytes()).hexdigest()}
from runpy import run_path
left=run_path(str(DIR/"skripty/studie-naslapu-eu47.py"))["left_signature"](sc)
report["left_objects_sha256"]=left
assert left[1]==sc["EU47 | otisk X− ve stoji"]
assert report["main_sha256"].startswith("fc02590c")
report["mesh_bad_edges_components"]={o.name:edges(o) for o in new}
report["bounds_mm"]={o.name:local_bounds(o) for o in (deck,boot,soft,key,guide,foil,pin)}
report["problem_meshes"]={k:v for k,v in report["mesh_bad_edges_components"].items() if v!=[0,1]}
assert [z["Kanál"] for z in zones]==list(range(1,17))
world={o.name:solid(o) for o in new}
def dist(o,p):return round(clearance(world[o.name],world[p.name]),4)
report["assembly_mm"]={o.name+" / "+p.name:dist(o,p) for o,p in [(key,guide),(key,pin),(soft,guide),
    (flex,channel),(flex,lid),(foil,guide),(soft,pin),(key,foil),(flex,key),(flex,guide),(channel,soft),(lid,soft),(boot,guide),(boot,flex)]}
report["min_zone_clearance_hardware_mm"]=min(dist(z,o) for z in zones for o in [key,guide,pin])
report["zone_pair_gap_estimate_mm"]=min(dist(a,b) for i,a in enumerate(zones) for b in zones[i+1:])
# Orthogonal projection. The rear anchor tongue must sit outside each active electrode's footprint.
def xy(o):
    vs,tree=solid(o); inv=hinge.matrix_world.inverted()
    return [1000*(inv@(p/1000)) for p in vs]
def polygon(o,threshold=None):
    coords=xy(o)
    ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh();m.calc_loop_triangles()
    fs=[tuple(t.vertices) for t in m.loop_triangles if abs(t.normal.z)>.1]
    ev.to_mesh_clear()
    return BVHTree.FromPolygons([Vector((v.x,v.y,0)) for v in coords],fs,all_triangles=True,epsilon=.001)
report["overlap_hardware_xy_channels"]=[z["Kanál"] for z in zones if polygon(z).overlap(polygon(key))]
shank=[ob[n] for n in ("Pouzdro | vedení lišty a objímka holeně","Výsuvná lišta | 5 děr a oko kotníku",
                         "Kotník | kryt kompenzační smyčky | vana","Kotník | posuvná clona s průchodkou")]
moving=[deck,key,guide,flex,channel,lid,boot]
curves=[ob[n] for n in ("Signál 01 | pata až pohyblivý vývod","Signál 02 | dynamická smyčka kotníku")]
minimum=1e6; involved=None;poses=[];loop_min=1e6;loop_join=0.;sensor_surface_min=1e6
for index in range(5):
    frame["Poloha"]=index;update(frame)
    for angle in (-10,-5,0,5,10):
        frame_ctrl["Kotník ručně °"]=float(angle);update(frame_ctrl)
        actual=degrees(hinge.rotation_euler.x)
        poses.append((index,round(actual,2)))
        assert abs(actual-angle)<.03,(angle,actual)
        fixed={o.name:solid(o) for o in shank}
        foot_cable,loop=[solid(o) for o in curves]
        ends=[]
        for obj in curves:
            ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
            ends.append([1000*(ev.matrix_world@pt.co.xyz) for pt in ev.data.splines[0].points])
        loop_join=max(loop_join,(ends[0][-1]-ends[1][0]).length)
        for mo in moving:
            vm=solid(mo)
            loop_min=min(loop_min,clearance(vm,loop))
            sensor_surface_min=min(sensor_surface_min,clearance(vm,foot_cable))
            for other in shank:
                d=clearance(vm,fixed[other.name])
                if d<minimum:minimum=d;involved=(index,angle,mo.name,other.name)
report.update(pose_count=len(poses),poses=poses,ankle_estimated_clearance_mm=round(minimum,3),ankle_pair=involved)
report.update(dynamic_loop_clearance_mm=round(loop_min,3),foot_signal_clearance_mm=round(sensor_surface_min,3),signal_01_02_endpoint_gap_mm=round(loop_join,4))
frame["Poloha"]=2;update(frame);frame_ctrl["Kotník ručně °"]=0;update(frame_ctrl)
# Verify withdrawal of the captive shoulder screw, key and sensor by moving real driver geometry.
steps=[]
for e in (0,.12,.25,.34,.45,.6,.74,.85,1.):
    ctrl["Rozpad"]=e;update(ctrl)
    vals={o.name:solid(o) for o in (soft,key,pin,guide,flex,lid,channel,boot)}
    steps.append(dict(e=e,key_guide=round(clearance(vals[key.name],vals[guide.name]),3),
           flex_channel=round(clearance(vals[flex.name],vals[channel.name]),3),
           flex_shoe=round(clearance(vals[flex.name],vals[boot.name]),3),
           key_shoe=round(clearance(vals[key.name],vals[boot.name]),3),
           pin_shift_mm=round(pin.location.x*1000,1),key_lift_mm=round(key.location.z*1000,1)))
report["service_samples"]=steps
(DIR/"mereni/studie-naslapu-eu47-mereni.json").write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
print("RESULT",report["problem_meshes"],report["assembly_mm"],report["overlap_hardware_xy_channels"],
      report["ankle_pair"],report["ankle_estimated_clearance_mm"],steps)
assert not report["problem_meshes"]
assert all(value>.1 for value in report["assembly_mm"].values()),report["assembly_mm"]
assert not report["overlap_hardware_xy_channels"] and report["zone_pair_gap_estimate_mm"]>1
assert minimum>0 and loop_min>0 and sensor_surface_min>0 and loop_join<.002
assert min(min(p[k] for k in ("key_guide","key_shoe","flex_channel","flex_shoe")) for p in steps)>.1
