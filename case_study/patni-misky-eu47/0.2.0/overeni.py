"""Měření obou soustav z uloženého Blenderu, milimetry a stupně."""
from pathlib import Path
from math import degrees,sin,pi
import hashlib,json,heapq,itertools
import bpy,bmesh,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

OUT=Path(__file__).resolve().parent
D=OUT.parents[2]/"design"
FILES={"hlavni-model/osazena-strana.blend":"E75333A885A45A74022A6976522A6E361B3B9F1C76CC518A3C48954F5A842DE6",
       "archiv/studie-naslapu-eu47.blend":"EBB76EF4F366B7997EEEC424AEA48A0E619DD1F5DD2529200D33B4904E17E72A",
       "archiv/studie-naslapu-eu47-bocni.blend":"BA9CFB69792DAA355D54F5446DBEBAB3E1061DD23F036F5326B72AC900E8DEA4"}
def hashes():
    return {f:hashlib.sha256((D/f).read_bytes()).hexdigest().upper() for f in FILES}
FILES["studie/studie-patni-misky-eu47.blend"]="279B9481BE0F1F7B59C76753E1C8B329169859CE83ADCEF0448B030152BB45D3"
def update(o):
    o.update_tag();bpy.context.view_layer.update()
def digest(scene):
    out={}
    for o in scene.objects:
        prefix=o.name.startswith(("CAN Motor","CAN X","Výkon","DC ","STOP","USB","LV ","Řízení | pánevní IMU","Fáze"))
        power=any(c.name=="Studie | nosná pánev a napájení" for c in o.users_collection)
        if (not prefix and not power) or "senzory" in o.name or "podložka rozbočovače" in o.name:continue
        h=hashlib.sha256(np.round(np.array(o.matrix_world),7).tobytes())
        if o.type=="MESH":
            xyz=np.empty(3*len(o.data.vertices),dtype=np.float32);o.data.vertices.foreach_get("co",xyz);h.update(xyz.tobytes())
        if o.type=="CURVE":
            for sp in o.data.splines:
                for p in list(sp.points)+list(sp.bezier_points):h.update(np.asarray(p.co).tobytes())
        out[o.name]=h.hexdigest()
    return out
class Geo:
    def __init__(self,obj,frame):
        ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh();m.calc_loop_triangles()
        mat=frame.inverted()@ev.matrix_world
        self.v=np.array([list((mat@v.co)*1000) for v in m.vertices])
        self.f=np.array([list(t.vertices) for t in m.loop_triangles]);ev.to_mesh_clear()
        self.tree=BVHTree.FromPolygons(self.v.tolist(),self.f.tolist(),all_triangles=True)
    def gap(self,b):
        if self.tree.overlap(b.tree):return 0.
        return min(min(b.tree.find_nearest(v)[3] for v in self.v),min(self.tree.find_nearest(v)[3] for v in b.v))
def topo(o):
    bm=bmesh.new();bm.from_mesh(o.data);remain=set(bm.verts);count=0
    while remain:
        count+=1;q=[remain.pop()]
        while q:
            vert=q.pop()
            for e in vert.link_edges:
                v=e.other_vert(vert)
                if v in remain:remain.remove(v);q.append(v)
    bad=sum(not e.is_manifold for e in bm.edges);bm.free()
    return count,bad

def bb_gap(a,b):
    return np.maximum(np.maximum(a[0]-b[1],b[0]-a[1]),0)
class BoxTree:
    """Triangle outer boxes give a conservative lower bound, including edge/edge approaches."""
    def __init__(self,triangles):
        self.box=(triangles.min(axis=(0,1)),triangles.max(axis=(0,1)))
        self.children=[]
        if len(triangles)>20:
            mid=triangles.mean(axis=1);axis=np.ptp(mid,axis=0).argmax()
            ids=mid[:,axis].argsort();k=len(ids)//2
            self.children=[BoxTree(triangles[ids[:k]]),BoxTree(triangles[ids[k:]])]
        else:self.facets=(triangles.min(axis=1),triangles.max(axis=1))
def bound(A,B):
    ids=itertools.count();queue=[(0,next(ids),A,B)];best=float("inf")
    while queue:
        dist,_,a,b=heapq.heappop(queue)
        if dist>=best:break
        children=[(p,b) for p in a.children] if a.children and (
            not b.children or np.linalg.norm(a.box[1]-a.box[0])>np.linalg.norm(b.box[1]-b.box[0])) else [(a,q) for q in b.children]
        if not children:
            d=bb_gap([v[:,None,:] for v in a.facets],b.facets)
            best=min(best,float(np.sqrt((d*d).sum(axis=2).min())))
        for p,q in children:
            dist=float(np.linalg.norm(bb_gap(p.box,q.box)))
            if dist<best:heapq.heappush(queue,(dist,next(ids),p,q))
    return best
def tree(g):return BoxTree(g.v[g.f])
def refine(tris):
    """Split long triangles near the fork before bounding oblique faces by boxes."""
    completed=[]
    while len(tris):
        diff=tris-np.roll(tris,1,axis=1)
        mask=(np.linalg.norm(diff,axis=2).max(axis=1)>1.65)&(tris[:,:,2].min(axis=1)<25)
        completed.append(tris[~mask])
        a,b,c=tris[mask].transpose((1,0,2))
        ab,bc,ca=(a+b)/2,(b+c)/2,(a+c)/2
        tris=np.concatenate([np.stack(q,axis=1) for q in ((a,ab,ca),(ab,b,bc),(ca,bc,c),(ab,bc,ca))])
    return np.concatenate(completed)

def signed(v):
    a=np.asarray(v);return float(.5*(a[:,0]*np.roll(a[:,1],-1)-a[:,1]*np.roll(a[:,0],-1)).sum())

def overlap_area(a,b):
    a=a if signed(a)>0 else a[::-1]
    b=b if signed(b)>0 else b[::-1]
    for q,r in zip(b,np.roll(b,-1,axis=0)):
        if len(a)<3:return 0.
        n=r-q
        inside=n[0]*(a[:,1]-q[1])-n[1]*(a[:,0]-q[0])
        res=[]
        for i,k in enumerate(inside):
            j=(i+1)%len(a);k2=inside[j]
            if k>=0:res.append(a[i])
            if (k>0 and k2<0) or (k<0 and k2>0):
                res.append(a[i]+(a[j]-a[i])*k/(k-k2))
        a=np.array(res)
    return abs(signed(a)) if len(a)>=3 else 0.

def plane(g,x):
    triangles=g.v[g.f]
    return triangles[np.max(np.abs(triangles[:,:,0]-x),axis=1)<.00015][:,:,1:]

def ray(g,x,y,z,direction):
    point=g.tree.ray_cast(Vector((x,y,z)),Vector((direction,0,0)))[0]
    assert point is not None,(x,y,z,direction)
    return point[0]

def measured_interface(cup,fork,bolt,y,z):
    a=plane(cup,-6.5);b=plane(fork,-6.5)
    area=0.
    for t in a:
        candidates=b[(b.max(axis=1)>=t.min(axis=0)).all(axis=1)&(b.min(axis=1)<=t.max(axis=0)).all(axis=1)]
        area+=sum(overlap_area(t,p) for p in candidates)
    tip=float(bolt.v[:,0].min());end=float(bolt.v[:,0].max())
    back=ray(cup,-40,y,z,1)
    bottom=ray(cup,-6.49,y,z,-1)
    # Sampling the void under the front screw reveals the previous lower step.
    face=ray(cup,-6.0,-32,-4,-1)
    blue=ray(fork,-15,-32,-4,1)
    return {"mating_contact_area_mm2":round(area,3),"section_y_minus32_z_minus4_gap_mm":round(blue-face,3),
            "axial_screw_total_mm":round(end-tip,3),"tip_to_bore_bottom_mm":round(tip-bottom,3),
            "tip_beyond_mating_plane_mm":round(-6.5-tip,3),"bore_bottom_to_back_wall_mm":round(bottom-back,3),
            "head_above_plate_mm":round(end+1,3),"fork_foremost_y_mm":round(float(fork.v[:,1].min()),3)}

assert hashes()==FILES
bpy.ops.wm.open_mainfile(filepath=str(D/"studie/studie-patni-misky-eu47.blend"))
old=digest(bpy.context.scene)
src=bpy.context.scene.objects
bf=src["Kotník X+ | osa pasivního kloubu"].matrix_world
before=measured_interface(*[Geo(src["C47 X+ | "+n],bf) for n in ("pevná patní miska s boční stojinou",
     "kotníková vidlice","ramenní šroub M4 -40.5")],-40.5,5)
bpy.ops.wm.open_mainfile(filepath=str(OUT/"patni-misky-eu47.blend"))
s=bpy.context.scene;o=s.objects
assert old==digest(s)
ctrl=o["EU47 | ovládání rozebrání"];master=o["Sestava | ovládání obou nohou"];frame=o["Kotník X+ | nastavení délky"]
h=o["Kotník X+ | osa pasivního kloubu"];left_h=o["FIT X− | Kotník | osa pasivního kloubu"]
p={n:o["C47 X+ | "+n] for n in ("pevná patní miska s boční stojinou","vyjímatelná měkká stélka","kotníková vidlice","límec vnější","límec vnitřní","řez podlahou boty","zápustný šroub M4 přední","zápustný šroub M4 zadní")}
cup,soft,fork,outer,inner,floor,bolt1,bolt2=p.values()
report={"protected_source_hashes":FILES,"retained_electrical_signatures":len(old),"topology":{k:topo(v) for k,v in p.items()}}
assert all(v==(1,0) for v in report["topology"].values()),report["topology"]
assert not any("FPC" in obj.name or "ADC" in obj.name or " | zóna " in obj.name or "Signál 0" in obj.name or ("IMU" in obj.name and "pánevní IMU" not in obj.name) for obj in o)
assert "Řízení | pánevní IMU" in o
ctrl["Řez obuvi"]=True;update(ctrl)
g={obj:Geo(obj,h.matrix_world) for obj in p.values()}
report["before"]=before
report["after"]=measured_interface(g[cup],g[fork],g[bolt1],-32.,4.)
assert report["after"]["section_y_minus32_z_minus4_gap_mm"]<.01 and report["after"]["mating_contact_area_mm2"]>250,report["after"]
assert report["after"]["tip_to_bore_bottom_mm"]>.4 and report["after"]["bore_bottom_to_back_wall_mm"]>1.,report["after"]
print("Dosedací plochy",before,report["after"],flush=True)
report["key_depth_mm"]=round(-6.5-ray(g[fork],-35,-26,-1.65,1),3)
report["pocket_depth_mm"]=round(-6.5-ray(g[cup],-6.49,-26,-1.65,-1),3)
assert abs(report["key_depth_mm"]-2.2)<.005 and abs(report["pocket_depth_mm"]-2.55)<.005
report["screw_seat_x_error_mm"]={}
for bolt,y in ((bolt1,-32.),(bolt2,-20.)):
    # Each cone is reached from inside its clearance bore. A radial sample away from
    # the Allen socket checks that the head can actually draw down onto the fork.
    sample=[]
    for radius in (2.5,3.,3.5,3.8):
        x_screw=ray(g[bolt],-25.,y+radius,4.,1)
        x_seat=ray(g[fork],-.65,y+radius,4.,-1)
        sample.append(abs(x_screw-x_seat))
    report["screw_seat_x_error_mm"][bolt.name]=round(max(sample),5)
assert max(report["screw_seat_x_error_mm"].values())<.005,report["screw_seat_x_error_mm"]
# Through ray across the entire bore, additional edge rays check the Ø8 pin envelope.
for j in range(72):
    a=j*np.pi/36
    assert g[fork].tree.ray_cast(Vector((-21,4.0*np.cos(a),4.0*np.sin(a))),Vector((1,0,0)))[0] is None
report["assembly_mm"]={k:round(g[a].gap(g[b]),3) for k,a,b in [
    ("cup_to_outer_collar",cup,outer),("cup_to_inner_collar",cup,inner),("liner_to_cup",soft,cup),
    ("liner_to_outer",soft,outer),("liner_to_inner",soft,inner),("cup_to_floor",cup,floor),("cup_to_fork",cup,fork)]}
report["outboard_collar_lower_bound_mm"]=round(bound(tree(g[cup]),tree(g[outer])),3)
report["inboard_collar_lower_bound_mm"]=round(bound(tree(g[cup]),tree(g[inner])),3)
assert min(report["assembly_mm"][k] for k in ("cup_to_outer_collar","cup_to_inner_collar","liner_to_outer","liner_to_inner"))>.02,report
count=len(g[soft].v)//2
report["liner_bedding_mm"]={
    "bottom_vertices":count,
    "max_distance_to_shell":max(g[cup].tree.find_nearest(v)[3] for v in g[soft].v[:count]),
    "min_thickness_z":float((g[soft].v[count:,2]-g[soft].v[:count,2]).min()),
    "max_thickness_z":float((g[soft].v[count:,2]-g[soft].v[:count,2]).max())}
assert report["liner_bedding_mm"]["max_distance_to_shell"]<.001
report["service_samples"]=[]
for e in [0,.125,.25,.35,.55,.72,.735,.75,.759,.77,.79,.81,.85,1.]:
    ctrl["Rozpad"]=float(e);update(ctrl)
    E={q:Geo(q,h.matrix_world) for q in p.values()}
    d={k:round(E[a].gap(E[b]),3) for k,a,b in [("soft_rigid",soft,cup),("soft_outer",soft,outer),
       ("rigid_fork",cup,fork),("bolt_rigid",bolt1,cup),("rigid_outer",cup,outer)]}
    report["service_samples"].append([e,d]);assert (e<=.25 or d["soft_rigid"]>.01) and d["soft_outer"]>.1,(e,d)
    if .72<e:assert d["rigid_fork"]>.03,(e,d)
assert d["rigid_fork"]>10 and d["bolt_rigid"]>15,d
ctrl["Rozpad"]=0.;update(ctrl)
master["Póza rámu"]=-1;update(master)
static=[o[n] for n in ("Výsuvná lišta | 5 děr a oko kotníku","Pouzdro | vedení lišty a objímka holeně",
                        "Kotník | průběžný čep Ø8","Kotník | hlava čepu","Kotník | opěrná hlava na vnitřní straně")]
mat=np.diag([-1.,1.,1.,1.]);mat[0,3]=.008
mirror_error=0.;static_mirror_error=0.;slider_by_pos=[]
for i in range(5):
    frame["Poloha"]=i;update(frame)
    for a in (-10,0,10):
        master["Kotník ručně °"]=float(a);update(master)
        assert abs(degrees(h.rotation_euler.x)-a)<.01
        for right in [*p.values(),*static]:
            left=o[right.name.replace("C47 X+","C47 X−")] if right in p.values() else o["FIT X− | "+right.name]
            assert right.data==left.data
            mirror_error=max(mirror_error,np.max(np.abs(np.asarray(left.matrix_world)-mat@np.asarray(right.matrix_world))))
    master["Kotník ručně °"]=0.;update(master)
    slider_by_pos.append([Geo(q,h.matrix_world) for q in static])
assert mirror_error<.00001,mirror_error
report["bilateral_max_transform_error"]=float(mirror_error)
# Group vertices by swept radius, so the far toe cannot penalize distance at the ankle.
# Rigid local geometry is paired with all five evaluated static slide configurations.
best={q.name:float("inf") for q in [cup,soft,bolt1,bolt2]}
stat_trees=[[tree(st) for st in ls] for ls in slider_by_pos]
for q in [cup,soft,bolt1,bolt2]:
    tri=g[q].v[g[q].f]
    radius=np.linalg.norm(tri[:,:,1:],axis=-1).max(axis=1)
    for limit in (55,110,220,400):
        lo={55:0,110:55,220:110,400:220}[limit]
        tr=tri[(radius>lo)&(radius<=limit)]
        if not len(tr):continue
        # Bound entire continuous interval at once where possible, split only when too coarse.
        def segment(a,b,geos):
            rad=(a+b)*pi/360;cs=np.cos(rad);sn=np.sin(rad)
            rot=np.array([[1,0,0],[0,cs,-sn],[0,sn,cs]])
            T=BoxTree(tr@rot.T)
            lb=min(bound(T,S) for S in geos)-2*float(radius[(radius>lo)&(radius<=limit)].max())*sin((b-a)*pi/720)
            if lb>1.0 or b-a<=.5:return lb
            mid=(a+b)/2
            return min(segment(a,mid,geos),segment(mid,b,geos))
        S=[t for ls in stat_trees for t in ls]
        best[q.name]=min(best[q.name],segment(-10,10,S))
# Keep the invariant X coordinate exact for the lateral ear/slider gap.
tri=refine(g[fork].v[g[fork].f])
radius=np.linalg.norm(tri[:,:,1:],axis=-1).max(axis=1)
expansion=2*radius[:,None]*sin(.5*pi/720)*np.array([[0,1,1]])
fork_lb=float("inf")
for deg in np.arange(-9.75,10,.5):
    a=deg*pi/180;cs=np.cos(a);sn=np.sin(a);rot=np.array([[1,0,0],[0,cs,-sn],[0,sn,cs]])
    swept=tri@rot.T
    bounds=(swept.min(axis=1)-expansion,swept.max(axis=1)+expansion)
    for ls in stat_trees:
        for st in ls[:2]:
            # Eight boxes suffice for the slider and stationary receiver.
            nodes=[st]
            for _ in range(3):nodes=[c for n in nodes for c in (n.children or [n])]
            for n in nodes:
                v=bb_gap(bounds,n.box)
                fork_lb=min(fork_lb,float(np.linalg.norm(v,axis=1).min()))
best[fork.name]=fork_lb
report["continuous_shank_clearance_lower_bound_mm"]={k:round(v,3) for k,v in best.items()}
assert min(best.values())>0,best
report["observation"]="Trojúhelníkové AABB, intervalové krytí −10 až +10°, pět poloh a ověřené zrcadlení. Vidlice a čep tvoří zamýšlený rotační spoj."
(OUT/"mereni.json").write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
print("PASS",report["assembly_mm"],best)
