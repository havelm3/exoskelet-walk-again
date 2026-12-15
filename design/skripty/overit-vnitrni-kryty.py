"""Zkouška mediálních krytů v pohybu, skutečná geometrie po načtení."""
from math import sin,cos,radians
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
s=bpy.context.scene;c=s.objects["Sestava | ovládání obou nohou"];dg=bpy.context.evaluated_depsgraph_get()
def tree(o,mat):
    ev=o.evaluated_get(dg);mesh=ev.to_mesh();mesh.calc_loop_triangles()
    t=BVHTree.FromPolygons([mat@v.co for v in mesh.vertices],[tr.vertices[:] for tr in mesh.loop_triangles],all_triangles=True);ev.to_mesh_clear();return t
def box(o,mat):
    v=np.array([mat@Vector(p) for p in o.bound_box]);return v.min(axis=0),v.max(axis=0)
def pose(h,k):
    c["Kyčel ručně °"]=float(h);c["Koleno ručně °"]=float(k);c.update_tag();bpy.context.view_layer.update()
panels=[o for o in s.objects if o.get("Mediální chránič") and "vnitřní clona" in o.name];assert len(panels)==4
full=[o for o in s.objects if o.type in ("MESH","CURVE") and not o.hide_viewport and not o.hide_get() and not o.get("Mediální chránič") and not o.get("Zadní modul") and not o.name.startswith("FIT |") and o.name!="Figurína | tělo 1700 mm"]
states=[];holes=0;hits={};cache={}
for o in panels:
    ax=o.parent;inv=ax.matrix_world.inverted()
    t=tree(o,inv@o.matrix_world);b=box(o,inv@o.matrix_world)
    heads=[tree(j,inv@j.matrix_world) for j in panels[0].users_collection[0].objects if j.name.startswith(o.name.split(" | ")[0]+" | zapuštěná hlava")]
    a,sgn,lim=(88,-1,60) if "Kyčel" in o.name else (-118,1,90)
    for ang in np.arange(min(a,a+sgn*lim)-14.5,max(a,a+sgn*lim)+14.51,.5):
        for r in np.arange(37.5,69.51,1.):
            ray=Vector((-.006,r*.001*sin(radians(ang)),-r*.001*cos(radians(ang))))
            if not any(t0.ray_cast(ray,Vector((1,0,0)),.011)[0] is not None for t0 in [t,*heads]):
                near=ray+Vector((.007,0,0))
                assert min(t0.find_nearest(near)[3] for t0 in [t,*heads])<.0002,(o.name,ang,r);holes+=1
    states.append((o,t,b,set()))
poses=[(min(q,60),q) for q in range(91)]+[(0,90),(60,0)]
for h,k in poses[::10]+poses[-2:]:
    pose(h,k)
    for o,t,(lo,hi),items in states:
        inv=o.parent.matrix_world.inverted()
        for j in full:
            l,r=box(j,inv@j.matrix_world)
            if np.all(r>lo-.025) and np.all(l<hi+.025):items.add(j)
for h,k in poses:
    pose(h,k)
    for o,t,(lo,hi),items in states:
        inv=o.parent.matrix_world.inverted()
        for j in items:
            m=inv@j.matrix_world;l,r=box(j,m)
            if np.any(r<lo) or np.any(l>hi):continue
            ky=(j.name,tuple(np.round(np.array(m).ravel(),6))) if j.type=="MESH" and not j.data.shape_keys else None
            if ky and ky in cache:tt=cache[ky]
            else:
                tt=tree(j,m)
                if ky:cache[ky]=tt
            if t.overlap(tt):hits.setdefault((o.name,j.name),[]).append((h,k))
    if k in (0,30,60,90):print("POLOHA",h,k,"průniky",list(hits),flush=True)
    if len(cache)>600:cache.clear()
print("PRŮNIKY",[(n,len(q),q[0],q[-1]) for n,q in hits.items()],"paprsky mezikruží šroubů",holes,flush=True)
for j in range(3):
    c["Póza rámu"]=j;c["Póza těla"]=j;c["Zobrazit figurínu"]=True;c.update_tag();bpy.context.view_layer.update()
    body=s.objects["Figurína | tělo 1700 mm"]
    for o,t,bb,it in states:
        tb=tree(body,o.parent.matrix_world.inverted()@body.matrix_world)
        assert not t.overlap(tb),(o.name,j,"figurína")
assert not hits,list(hits)
