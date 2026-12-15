"""Měření obou načtených bot a obou skutečných stojin ve standalone studii."""
import hashlib,json,sys
sys.dont_write_bytecode=True
from pathlib import Path
from runpy import run_path
import bpy,bmesh,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(OUT))
from bota import DESIGN,STL,SHA,side_hits,intersections
M=run_path(str(OUT/"model.py"))
checks={M["SOURCE"]:"341AFA9C721EBC456BA333220CC0F9003D81B9ABA522F265E522693D765DFFED",
        DESIGN/"hlavni-model/osazena-strana.blend":"E75333A885A45A74022A6976522A6E361B3B9F1C76CC518A3C48954F5A842DE6",STL:SHA}
assert all(hashlib.sha256(k.read_bytes()).hexdigest().upper()==v for k,v in checks.items())
bpy.ops.wm.open_mainfile(filepath=str(M["TARGET"]))
s=bpy.context.scene
class Geo:
    def __init__(self,obj,frame,external=False):
        ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh();m.calc_loop_triangles()
        xyz=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get("co",xyz)
        # Hidden comparison objects may have unevaluated world matrices. Every
        # local object measured here is directly parented to the same ankle.
        if external:mat=np.array(frame.inverted()@ev.matrix_world)
        else:
            assert obj.parent is not None and "osa pasivního kloubu" in obj.parent.name
            mat=np.array(obj.matrix_parent_inverse@obj.matrix_basis)
        self.v=(xyz.reshape(-1,3)@mat[:3,:3].T+mat[:3,3])*1000
        self.f=np.array([list(t.vertices) for t in m.loop_triangles]);ev.to_mesh_clear()
        self.bvh=BVHTree.FromPolygons(self.v.tolist(),self.f.tolist(),all_triangles=True)
    def inside(self,q):
        axis=(.982,.147,.117)
        return len(intersections(self.bvh,q,axis,.0001))%2==1
    def section(self,y):
        edges=[]
        tri=self.v[self.f];T=tri[(tri[:,:,1].min(axis=1)<=y)&(tri[:,:,1].max(axis=1)>y)]
        for t in T:
            p=[]
            for a,b in zip(t,np.roll(t,-1,axis=0)):
                if (a[1]<=y<b[1]) or (b[1]<=y<a[1]):
                    q=a+(b-a)*((y-a[1])/(b[1]-a[1]));p.append([round(float(q[0]),4),round(float(q[2]),4)])
            if len(p)==2:edges.append(p)
        return edges
def metrics(shoe,part):
    overlap=shoe.bvh.overlap(part.bvh)
    # All part vertices and all nearby shoe vertices. This distance is an estimate,
    # whereas the surface-intersection test uses all evaluated triangles.
    lo,hi=part.v.min(axis=0)-10,part.v.max(axis=0)+10
    local=shoe.v[((shoe.v>=lo)&(shoe.v<=hi)).all(axis=1)]
    ds=[shoe.bvh.find_nearest(v)[3] for v in part.v]
    d=min(ds)
    if len(local):d=min(d,min(part.bvh.find_nearest(v)[3] for v in local))
    picks=np.linspace(0,len(part.v)-1,min(len(part.v),750)).astype(int)
    embed=[(ds[i],part.v[i]) for i in picks if ds[i]>.0001 and shoe.inside(part.v[i])]
    worst=max(embed,key=lambda item:item[0],default=None)
    return {"triangle_pairs_crossing":len(overlap),"vertex_surface_mm":round(float(d),3),
            "inside_vertices_in_sample":len(embed),"vertices_sampled":len(picks),
            "max_sampled_depth_mm":round(worst[0],3) if worst else 0,
            "deepest_sample_local_xyz_mm":np.round(worst[1],2).tolist() if worst else None}
def trace(g,mode):
    pts=[Vector((p.x,M["path_y"](mode,p.x,p.y),p.y)) for p in M["smoothed"](M["PATHS"][mode])]
    length=inside=0.;marks=[]
    for a,b in zip(pts,pts[1:]):
        d=b-a;seg=d.length
        if seg<1.e-6:continue
        axis=d.normalized()
        hits=intersections(g.bvh,a,axis,.0001)
        ts=[0.,*[float((p-a).dot(axis)) for p,_,_ in hits if .0001<(p-a).dot(axis)<seg-.0001],seg]
        for u,w in zip(ts,ts[1:]):
            if g.inside(a+.5*(u+w)*axis):
                inside+=w-u
                marks.extend([list(a+u*axis),list(a+w*axis)])
        length+=seg
    return {"centreline_mm":round(length,3),"centreline_inside_stl_mm":round(inside,3),
            "first_last_inside_xz_mm":[[round(marks[j][i],2) for i in (0,2)] for j in (0,-1)] if marks else []}
def closed(obj):
    bm=bmesh.new();bm.from_mesh(obj.data);bad=sum(not e.is_manifold for e in bm.edges);bm.free();return bad
results={"source_sha256":{k.name:v for k,v in checks.items()},"sides":{}}
sections={}
ctrl=s.objects["Studie obuvi | varianta a řez"]
for side in ("X+","X−"):
    pre="Nike "+side+" | ";o=s.objects
    h=o["Kotník X+ | osa pasivního kloubu" if side=="X+" else "FIT X− | Kotník | osa pasivního kloubu"]
    def geo(n):return Geo(o[pre+n],h.matrix_world)
    original=geo("úplné STL");opened=geo("STL s průchodem")
    gp={n:geo(n) for n in ("stojina A","stojina B","společná závitová příruba","vnější nosná vidlice","společná nosná miska")}
    R={"interval_sizing":{},"component_to_intact_shoe":{},"after_side_opening":{},"traces":{},
       "mesh_nonmanifold":{n:closed(o[pre+n]) for n in ("úplné STL","STL s průchodem",*gp)}}
    for n,v in gp.items():R["component_to_intact_shoe"][n]=metrics(original,v)
    for n in ("stojina B","společná závitová příruba","vnější nosná vidlice"):
        R["after_side_opening"][n]=metrics(opened,gp[n])
    for n in ("pevná patní miska s boční stojinou","kotníková vidlice","zápustný šroub M4 přední","zápustný šroub M4 zadní"):
        R["component_to_intact_shoe"]["0.2.0 "+n]=metrics(original,Geo(o["C47 "+side+" | "+n],h.matrix_world))
    for mode in ("A","B"):
        R["traces"][mode+" intact"]=trace(original,mode)
    R["traces"]["B with opening"]=trace(opened,"B")
    for z in (-38.,-25.5,4.,20.):
        hits=side_hits(original.bvh,-26.,z)
        R["interval_sizing"][str(z)]={"outer_x":round(hits[0],3),"inner_x":round(hits[1],3),
                                      "wall_x_mm":round(hits[0]-hits[1],3)}
    lateral=original.v[(original.v[:,0]>-37)&(original.v[:,0]<0)&(original.v[:,1]>=-32)&(original.v[:,1]<=-20)]
    R["local_collar_highest_vertex_z"]=round(float(lateral[:,2].max()),3)
    for n in ("stojina A","stojina B"):
        R[n+"_bounds"]=np.round([gp[n].v.min(axis=0),gp[n].v.max(axis=0)],3).tolist()
    frame=o["Kotník X+ | nastavení délky"];master=o["Sestava | ovládání obou nohou"];master["Póza rámu"]=-1
    travel={}
    for level in range(5):
        frame["Poloha"]=level;frame.update_tag()
        for angle in (-10,0,10):
            master["Kotník ručně °"]=float(angle);master.update_tag();bpy.context.view_layer.update()
            hit=[]
            for name in ("Výsuvná lišta | 5 děr a oko kotníku","Pouzdro | vedení lišty a objímka holeně"):
                static=Geo(o[("FIT X− | " if side=="X−" else "")+name],h.matrix_world,external=True)
                for n,q in {"bota":original,**gp}.items():
                    if static.bvh.overlap(q.bvh):hit.append(n+" / "+name)
            travel[f"{level} / {angle}"]=hit
    R["sampled_rail_housing_intersections"]=travel
    frame["Poloha"]=2;master["Kotník ručně °"]=0.;master.update_tag();frame.update_tag();bpy.context.view_layer.update()
    for state in (0,1,2):
        for cut in (False,True):
            ctrl["Varianta"]=state;ctrl["Řez obuvi"]=cut;ctrl.update_tag();bpy.context.view_layer.update()
            label=("STL s průchodem" if state==2 else "úplné STL")+(" | řez y −28" if cut else "")
            assert not o[pre+label].hide_viewport
            for n,flag in (("stojina A",state==1),("stojina B",state==2)):
                assert o[pre+n].hide_viewport!=flag
    if side=="X+":
        sections={n:g.section(-28.013) for n,g in {"STL":original,"STL_otvor":opened,**gp}.items()}
    results["sides"][side]=R
assert not any("FPC" in obj.name or " | zóna " in obj.name or "ADC" in obj.name for obj in s.objects)
(OUT/"mereni.json").write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding="utf-8")
(OUT/"rez-pro-nahled.json").write_text(json.dumps(sections,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
for side,r in results["sides"].items():
    print(side,r["traces"],r["mesh_nonmanifold"],r["component_to_intact_shoe"]["stojina A"],r["after_side_opening"]["stojina B"],flush=True)
assert all(not any(r["mesh_nonmanifold"].values()) for r in results["sides"].values())
for r in results["sides"].values():
    assert r["component_to_intact_shoe"]["stojina A"]["triangle_pairs_crossing"]==0
    assert r["traces"]["B intact"]["centreline_inside_stl_mm"]>10
    assert r["after_side_opening"]["stojina B"]["triangle_pairs_crossing"]==0
