"""Znovuotevřená sestava, devět syntetických poloh a vysunutí zadního modulu."""
import csv
from pathlib import Path
from runpy import run_path
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent.parent
G=run_path(str(D/"skripty/zadni_baterie.py")); study=run_path(str(D/"skripty/studie-usazeni-nohy.py"))
s=bpy.context.scene;c=s.objects[study["CONTROL"]];root=s.objects[G["ROOT"]]
parts=list(bpy.data.collections[G["COL"]].objects)
def mesh(o):
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();m.calc_loop_triangles()
    vs=[e.matrix_world@v.co for v in m.vertices]
    t=BVHTree.FromPolygons(vs,[f.vertices[:] for f in m.loop_triangles],all_triangles=True);e.to_mesh_clear();return vs,t
def measure(a,b):
    v,t=a;u,w=b
    if t.overlap(w):return -1
    return min(w.find_nearest(q)[3] for q in v)*1000
def update(key,v):
    c[key]=v;c.update_tag();bpy.context.view_layer.update()
def is_web(o):return o.type=="MESH" and o.data.shape_keys
web=[o for o in parts if is_web(o)]
case=s.objects["Pack | společná vana"];moving=case.parent;body=s.objects[study["FIG"]]
cells=[o for o in parts if o.name.startswith("P45B |")]
assert all(max(v.co.z for v in o.data.vertices)<1.48 for o in web if "polstrované rameno" in o.name)
assert len(cells)==36 and {o["Sériová skupina"] for o in cells}==set(range(1,13))
assert all(sum(o["Sériová skupina"]==i for o in cells)==3 for i in range(1,13))
archive=D/"archiv/osazena-strana-oboustranna-pred-baterii.blend"
import hashlib
assert hashlib.sha256(archive.read_bytes()).hexdigest()=="bfed14f2fe8bc427e62a51af2a636907212a173898932d19472061b3af1a1289"
rows=[]
for f in np.linspace(0,1,13):
    update(G["SLIDE"],float(f));dy=moving.location.y*1000
    assert abs(dy-138*max(0,(f-.25)/.75))<.002
    # After the pins retract, runner vs channel, pack shell vs fixed components.
    if f>.25:
        for o in [o for o in parts if o.name.startswith(("Pack | vodicí žebro","Pack | pojistné oko","Pack | společná vana","Pack | patka oka"))]:
            ot=mesh(o)[1]
            for fixed in [k for k in parts if k.name.startswith(("Dok | vedení","Dok | aretační čep","Dok | pevné oko","Dok | zadní spoj oka","Nosič | zádová deska"))]:
                assert not ot.overlap(mesh(fixed)[1]),("vysunutí",float(f),o.name,fixed.name)
    rows.append(("vysunutí",round(float(f),3),round(dy,2),"","",""))
update(G["SLIDE"],0.)
update(study["BODY_POSE"],0);update(study["MECH_POSE"],0);update("Zobrazit figurínu",True)
# Evaluate interpolated torso and actual harness mesh. Root rigid displacement
# cancels in the body-relative metric; use synthetic positions relative to pelvis.
base=study["setup_points"](np.array([v.co[:] for v in body.data.vertices])*1000)
body.data.calc_loop_triangles();tris=[f.vertices[:] for f in body.data.loop_triangles]
for o in web:
    for d in o.data.shape_keys.animation_data.drivers:d.mute=True
hard=[o for o in parts if o.type=="MESH" and not is_web(o)]
pelvis=s.objects["FIT pánev | plášť s místními výřezy"]
for f in np.linspace(0,2,9):
    idx=min(1,int(f));t=f-idx;p0=np.array(study["POSES"][idx]);p1=np.array(study["POSES"][idx+1]);ha,ka,lean=p0+t*(p1-p0)
    pts=base["p"];ang=study["rotation"](lean)
    # Torso points above 855 mm follow a rigid motion in the pelvis coordinates.
    # Restrict to torso triangles because the back module sits above the hip.
    ids=[tri for tri in tris if min(pts[j,2] for j in tri)>855]
    xyz=(pts-study["P0"])@ang.T+study["P0"]
    torso=([],BVHTree.FromPolygons([Vector(q/1000) for q in xyz],ids,all_triangles=True))
    for o in web:
        keys=o.data.shape_keys.key_blocks
        keys[1].value=1-abs(f-1);keys[2].value=max(0,f-1)
    bpy.context.view_layer.update()
    wdata=[(o,mesh(o)) for o in web];hd=[(o,mesh(o)) for o in hard]
    wg=[(measure(q,torso),o.name) for o,q in wdata]
    hg=[(measure(q,torso),o.name) for o,q in hd]
    bad=[n for gap,n in wg if gap<0];print("POSE",f,"hard,web",min(hg),min(wg),"web hit",bad,flush=True)
    mid=[(a.name,b.name) for a,q in wdata for b,r in hd if b.name.startswith(("Pack | společná vana","Pack | servisní víko")) and q[1].overlap(r[1])]
    print("HARNESS/CASE",mid,flush=True)
    assert min(hg)[0]>0 and min(wg)[0]>0 and not mid,(f,hg,wg,mid)
    rows.append(("postoj",f,round(lean,2),round(min(hg)[0],2),round(min(wg)[0],2),"/".join(bad)))
pg=[(measure(mesh(o),mesh(pelvis)),o.name) for o in hard]
print("PÁNEV",min(pg),[n for d,n in pg if d<0],flush=True)
assert min(pg)[0]>0,pg
with (D/"mereni/baterie-postroj-mereni.csv").open("w",encoding="utf-8-sig",newline="") as stream:
    w=csv.writer(stream);w.writerow(("zkouška","poloha","výsuv_mm_nebo_sklon_st","pevné_tělo_mm","textil_tělo_mm","průniky_textilu"));w.writerows(rows)
