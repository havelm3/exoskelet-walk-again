"""Měření obou znovuotevřených kotníků, v mm a ve stupních."""
import hashlib,json,math,sys
from pathlib import Path
from runpy import run_path
import bpy,bmesh,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
OUT=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
M=run_path(str(OUT/"model.py"));DESIGN=M["V3"]["DESIGN"]
from bota import intersections
FILES={M["SOURCE"]:"53C18CF71B87AA22AB027BF0718F702376826B51DE51F54B5BF542998041103D",
       DESIGN/"hlavni-model/osazena-strana.blend":"E75333A885A45A74022A6976522A6E361B3B9F1C76CC518A3C48954F5A842DE6"}
assert all(hashlib.sha256(p.read_bytes()).hexdigest().upper()==v for p,v in FILES.items())
def hashmesh(o):
    a=np.empty(3*len(o.data.vertices),np.float32);o.data.vertices.foreach_get("co",a)
    b=np.empty(len(o.data.loops),np.int32);o.data.loops.foreach_get("vertex_index",b)
    return hashlib.sha256(a.tobytes()+b.tobytes()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(M["SOURCE"]))
old={side:hashmesh(bpy.context.scene.objects["Nike "+side+" | úplné STL"]) for side in ("X+","X−")}
original_plate=bpy.context.scene.objects["Nike X+ | společná nosná miska"]
def triangles(o,tag=None):
    m=o.data;m.calc_loop_triangles()
    a=np.empty(3*len(m.vertices),np.float32);m.vertices.foreach_get("co",a)
    f=np.array([list(t.vertices) for t in m.loop_triangles if tag is None or t.material_index==tag])
    return a.reshape(-1,3).astype(float),f
def topo(o):
    mesh=bmesh.new();mesh.from_mesh(o.data);todo=set(mesh.verts);count=0
    while todo:
        count+=1;q=[todo.pop()]
        while q:
            p=q.pop()
            for e in p.link_edges:
                v=e.other_vert(p)
                if v in todo:todo.remove(v);q.append(v)
    bad=sum(not e.is_manifold for e in mesh.edges);mesh.free()
    return [count,bad]
pv,pf=triangles(original_plate)
oldtree=BVHTree.FromPolygons((pv*1000).tolist(),pf.tolist(),all_triangles=True)
bpy.ops.wm.open_mainfile(filepath=str(M["TARGET"]))
s=bpy.context.scene;o=s.objects;ctrl=o[M["CTRL"]];master=o["Sestava | ovládání obou nohou"];frame=o["Kotník X+ | nastavení délky"]
def refresh(*objects):
    for obj in objects:obj.update_tag()
    bpy.context.view_layer.update()
class Surface:
    def __init__(self,vertices,faces,mat):
        vs=1000*(vertices@mat[:3,:3].T+mat[:3,3])
        ids,inv=np.unique(faces,return_inverse=True)
        self.v=vs[ids];self.f=inv.reshape(-1,3)
        self.tree=BVHTree.FromPolygons(self.v.tolist(),self.f.tolist(),all_triangles=True)
    def in_other(self,q):
        return bool(len(intersections(self.tree,q,(.982,.147,.117),.0001))%2)
    def gap(self,b):
        if self.tree.overlap(b.tree):return 0.
        vals=[b.tree.find_nearest(v)[3] for v in self.v]
        lo=self.v.min(0)-max(2,min(vals));hi=self.v.max(0)+max(2,min(vals))
        vv=b.v[((b.v>=lo)&(b.v<=hi)).all(axis=1)]
        return min(min(vals),min((self.tree.find_nearest(v)[3] for v in vv),default=float("inf")))
    def xy_rad(self,x):
        samples=[]
        for deg in np.arange(0.,360.,7.5):
            a=math.radians(deg);direction=Vector((0,math.cos(a),math.sin(a)))
            hits=intersections(self.tree,(x,0,0),direction,.0001)
            samples.append([round(math.hypot(p.y,p.z),4) for p,_,_ in hits])
        return samples
def minmax(v):
    v=list(v);return [round(float(min(v)),4),round(float(max(v)),4)]
def assertions(r):
    assert all(v==[1,0] for v in r["manifold_components"].values()),r["manifold_components"]
    assert all(v["pairs"]==0 and v["sample_inside"]==0 for v in r["shoe_check"].values()),r["shoe_check"]
    assert r["liner_to_rib_mm"]>.05,r["liner_to_rib_mm"]
    assert not r["motion_intersections"],r["motion_intersections"][:3]
    assert not r["service_intersections"],r["service_intersections"][:3]
R={"source_sha256":{p.name:v for p,v in FILES.items()},"sides":{}}
for side in ("X+","X−"):
    pre="Přímo "+side+" | ";l="FIT X− | " if side=="X−" else ""
    h=o["FIT X− | Kotník | osa pasivního kloubu" if l else "Kotník X+ | osa pasivního kloubu"]
    shoe,sole,liner,bush,nut,pin=[o[pre+n] for n in ("neporušená bota","miska se stojinou a okem","měkká stélka",
               "přírubové kluzné pouzdro","zapuštěná závitová vložka","vyjímatelný osazený čep")]
    rail=o[l+"Výsuvná lišta | 5 děr a oko kotníku"];housing=o[l+"Pouzdro | vedení lišty a objímka holeně"]
    base=o[pre+"střed původní osy"];foot=o[pre+"uvolněná noha"]
    cache={}
    def geo(obj,tag=None):
        if (obj,tag) not in cache:cache[obj,tag]=triangles(obj,tag)
        return Surface(*cache[obj,tag],np.array(h.matrix_world.inverted()@obj.matrix_world))
    ctrl["Demontáž čepu"]=0.;master["Póza rámu"]=-1;master["Kotník ručně °"]=0.;frame["Poloha"]=2
    refresh(master,frame,ctrl);assert hashmesh(shoe)==old[side]
    r={"manifold_components":{q.name:topo(q) for q in (sole,liner,bush,nut,pin,rail)},
       "shoe_mesh_unchanged":True,"shoe_check":{},"motion_intersections":[],"service_intersections":[]}
    S=geo(shoe);A=geo(sole,1);P=geo(sole,0);B=geo(bush);L=geo(liner)
    for n,q in (("rameno a původní osa",A),("pouzdro",B),("vložka lišty",geo(nut)),("čep",geo(pin))):
        ids=np.linspace(0,len(q.v)-1,min(len(q.v),240)).astype(int)
        r["shoe_check"][n]={"pairs":len(q.tree.overlap(S.tree)),"vertex_gap_mm":round(q.gap(S),3),
                              "sample_inside":sum(S.in_other(q.v[i]) for i in ids)}
    r["old_plate_surface_max_deviation_mm"]=round(max(oldtree.find_nearest(v)[3] for v in P.v),4)
    r["unchanged_plate_shoe_triangle_pairs"]=len(P.tree.overlap(S.tree))
    r["liner_to_rib_mm"]=round(A.gap(L),3)
    r["radial_samples_mm"]={}
    for n,surf,x in (("eye_inside",A,6.65),("bush_inside",B,6.95),("rail_inside",geo(rail),0.)):
        hits=surf.xy_rad(x);assert all(t for t in hits),(n,hits)
        r["radial_samples_mm"][n]=minmax(t[0] for t in hits)
    n=geo(nut);shaft=geo(pin)
    # Real shaft, head, sleeve and insert seating planes in the X axis of the ankle.
    r["shaft_x_extents"]=minmax(shaft.v[:,0]);r["bushing_x_extents"]=minmax(B.v[:,0]);r["insert_x_extents"]=minmax(n.v[:,0])
    head_lower=min(v[0] for v in shaft.v if math.hypot(v[1],v[2])>6.0)
    insert_front=n.v[:,0].max()
    r["end_float_nominal_mm"]=round(float(head_lower-insert_front-np.ptp(B.v[:,0])),3)
    r["thread_tip_recess_mm"]=round(float(shaft.v[:,0].min()-n.v[:,0].min()),3)
    radial_journal=[math.hypot(v[1],v[2]) for v in shaft.v if abs(v[0]-3.50)<.0002]
    r["journal_diameter_mm"]=round(2*max(radial_journal),3)
    assert abs(r["end_float_nominal_mm"]-.35)<.005 and abs(r["journal_diameter_mm"]-8)<.001
    assert all(abs(q-z)<.015 for n,z in (("eye_inside",5.),("bush_inside",4.05),("rail_inside",4.10))
               for q in r["radial_samples_mm"][n]),r["radial_samples_mm"]
    axis_err=0.;ang_err=0.;pose_count=0;worst_angle=0.
    for level in range(5):
        frame["Poloha"]=level;frame.update_tag()
        for angle in range(-10,11):
            master["Kotník ručně °"]=float(angle);refresh(master)
            m=h.matrix_world.inverted()@base.matrix_world
            axis_err=max(axis_err,1000*m.translation.length)
            direction=m.to_3x3()@Vector((1,0,0))
            ang_err=max(ang_err,math.degrees(direction.angle(Vector((1,0,0)))))
            rotated=m.to_3x3()@Vector((0,1,0))
            worst_angle=max(worst_angle,abs(math.degrees(math.atan2(rotated.z,rotated.y))+angle))
            roll=geo(rail);house=geo(housing);N=geo(nut);Pin=geo(pin)
            for na,a,nb,b in (("rameno",A,"lišta",roll),("rameno",A,"pouzdro lišty",house),
                ("rameno",A,"čep",Pin),("rameno",A,"vložka",N),("bota",S,"lišta",roll),
                ("bota",S,"pouzdro lišty",house),("bota",S,"čep",Pin),("bota",S,"vložka",N),
                ("kluzné pouzdro",B,"lišta",roll),("kluzné pouzdro",B,"čep",Pin)):
                if a.tree.overlap(b.tree):r["motion_intersections"].append([level,angle,na,nb])
            pose_count+=1
    r["measured_motion"]={"tested_poses":pose_count,"max_axis_origin_mm":round(axis_err,5),
                           "max_axis_direction_deg":round(ang_err,5),"max_pose_error_deg":round(worst_angle,5)}
    assert axis_err<.0005 and ang_err<.01 and worst_angle<.01,r["measured_motion"]
    master["Kotník ručně °"]=0.;frame["Poloha"]=2;refresh(master,frame)
    r["service_positions"]=[]
    # Foot-local surfaces are rigid; move the small fixed obstacles into foot-local
    # coordinates instead of rebuilding both 150k-face shoes for every service step.
    for e in sorted(set([0.,.26,.51,.52,.57,.58,.59,.65,.8,1.,*np.linspace(0,1,21)])):
        ctrl["Demontáž čepu"]=float(e);refresh(ctrl);dz=1000*foot.location.z
        mat=foot.matrix_world.inverted()
        def fixed_in_foot(q):
            return Surface(*cache[q,None],np.array(mat@q.matrix_world))
        for part in (rail,housing,nut,pin):
            obs=fixed_in_foot(part)
            for nm,model in (("rameno",A),("bota",S),("pouzdro",B)):
                if model.tree.overlap(obs.tree):r["service_intersections"].append([round(e,4),nm,part.name])
        r["service_positions"].append([round(float(e),4),round(1000*pin.location.x,3),round(dz,3)])
    r["service_final_pin_mm"]=round(pin.location.x*1000,3)
    ctrl["Demontáž čepu"]=0.;refresh(ctrl)
    print(side,r["shoe_check"],"motion",r["motion_intersections"][:3],"service",r["service_intersections"][:3],flush=True)
    R["sides"][side]=r
(OUT/"mereni.json").write_text(json.dumps(R,indent=2,ensure_ascii=False),encoding="utf-8")
for r in R["sides"].values():assertions(r)
assert not any("společná závitová příruba" in q.name or "vnější nosná vidlice" in q.name or
               "zápustný šroub M4 přední" in q.name or "FPC" in q.name or " | zóna " in q.name for q in o)
print("PASS",flush=True)
