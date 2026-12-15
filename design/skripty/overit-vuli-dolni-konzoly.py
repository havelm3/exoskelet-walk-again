"""Vůle mezi úplnými triangulovanými povrchy. Výsledky v mm."""
import csv
import hashlib
import json
from pathlib import Path
from runpy import run_path

import bpy
import bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

DIR=Path(__file__).resolve().parent.parent
fit=run_path(str(DIR/"skripty/overit-manzety-fit.py"));cfg=fit["cfg"];study=fit["study"]
metrics=fit["metrics"]
BRACKET="FIT manžeta | dolní | vnější destička s nosným přípojem"
COVERS=(cfg["ORIGINAL_COVER"],cfg["FITTED_COVER"])

def edges(obj):
    tri=np.array([p.vertices[:] for p in obj.data.loop_triangles],dtype=np.int32)
    return np.unique(np.sort(np.vstack((tri[:,(0,1)],tri[:,(1,2)],tri[:,(2,0)])),axis=1),axis=0)

def gap(a,b):
    """For disjoint triangles a minimum occurs at vertex/face or edge/edge."""
    va,ta=fit["part"](a);vb,tb=fit["part"](b)
    assert not ta.overlap(tb),(a.name,b.name)
    best=float("inf");pair=None
    for vs,t,reverse in ((va,tb,False),(vb,ta,True)):
        for p in vs:
            q,_,_,d=t.find_nearest(p);d*=1000
            if d<best:
                pp=np.array(p)*1000;qq=np.array(q)*1000
                pair=(qq,pp) if reverse else (pp,qq);best=d
    vertex_distance=best
    ee=np.asarray(va,dtype=np.float64)*1000;ff=np.asarray(vb,dtype=np.float64)*1000
    ea=ee[edges(a)];eb=ff[edges(b)]
    lo,hi=ea.min(axis=(0,1))-best,ea.max(axis=(0,1))+best
    eb=eb[((eb.max(axis=1)>=lo)&(eb.min(axis=1)<=hi)).all(axis=1)]
    lo,hi=eb.min(axis=1),eb.max(axis=1)
    for p,q in ea:
        ix=((hi>=np.minimum(p,q)-best)&(lo<=np.maximum(p,q)+best)).all(axis=1)
        if not ix.any():continue
        r=eb[ix,0];v=eb[ix,1]-r;u=q-p;w=p-r
        aa=u@u;bb=v@u;cc=np.einsum("ij,ij->i",v,v);dd=w@u;ee=np.einsum("ij,ij->i",v,w)
        det=aa*cc-bb*bb;valid=det>1e-12*aa*cc
        det=np.where(valid,det,1.)
        s=(bb*ee-cc*dd)/det;t=(aa*ee-bb*dd)/det
        mask=valid&(s>0)&(s<1)&(t>0)&(t<1)
        if mask.any():
            p1=p+s[mask,None]*u;p2=r[mask]+t[mask,None]*v[mask]
            d=np.linalg.norm(p1-p2,axis=1);idx=d.argmin()
            if d[idx]<best:best=d[idx];pair=(p1[idx],p2[idx])
    return best,vertex_distance,pair

def volume(obj):
    bm=bmesh.new();bm.from_mesh(obj.data);out=abs(bm.calc_volume(signed=True))*1e9;bm.free()
    return out

def run(sample_callback=None):
    assert Path(bpy.data.filepath).name in ("studie-usazeni-nohy.blend","osazena-strana.blend")
    s=bpy.context.scene;objs=s.objects;ctrl=objs[study["CONTROL"]];body=objs[study["FIG"]]
    carrier=objs[BRACKET];src,cover=(objs[n] for n in COVERS)
    assert hashlib.sha256((DIR/"archiv/osazena-strana-jednostranna-archiv.blend").read_bytes()).hexdigest()=="166170e83781e6e5a20a82c41db1a84f8005dd8bc771df569e47615313fa04fc"
    # Evaluate each object at the saved neutral pose even if hidden by the variant.
    for variant,checked,other in ((False,src,cover),(True,cover,src)):
        ctrl[cfg["SELECTION"]]=variant;ctrl.update_tag();bpy.context.view_layer.update()
        assert not checked.hide_viewport and other.hide_viewport
    assert fit["closed"](cover)==(0,1)
    before,after=(gap(carrier,c) for c in (src,cover))
    print("Přesné minimum / vzorky / svědčící dvojice",before,after,flush=True)
    assert before[0]<.77 and after[0]>3.0
    start=(cover.matrix_world.inverted()@carrier.matrix_world).copy()
    old_volume,new_volume=volume(src),volume(cover)
    section=fit["part"](cover)[1]
    # Front ligament on the lower aperture centre strip, measured in projection
    # along Y. All angles use mm and the Boolean cutter depth range.
    widths=[]
    for z in np.arange(577,597.001,.25):
        y=-25.05
        while y>-45 and section.ray_cast(Vector((.160,y/1000,z/1000)),Vector((1,0,0)),.0258)[0] is not None:y-=.05
        widths.append(-25-y)
    wall=[];original_wall=fit["part"](src)[1]
    for z in (578,582,586,590,594,596):
        p=Vector((.160,-.026,z*.001));v=section.ray_cast(p,Vector((1,0,0)),.0258)[0]
        if v:
            w=section.ray_cast(v+Vector((.00001,0,0)),Vector((1,0,0)),.010)[0]
            if w:
                v0=original_wall.ray_cast(p,Vector((1,0,0)),.0258)[0]
                w0=original_wall.ray_cast(v0+Vector((.00001,0,0)),Vector((1,0,0)),.010)[0]
                wall.append((w.x-v.x)*1000)
                assert abs(wall[-1]-(w0.x-v0.x)*1000)<.01
    print("Zbylé čelo okna po Y / tloušťky X",min(widths),wall,flush=True)
    assert min(widths)>3.5 and len(wall)==6 and min(wall)>1.7
    # Mechanical hole centres use the exact same bracket mesh in both cases.
    meshes=[objs["FIT manžeta | dolní | "+n] for n in ("výstelka s měkkým lemem","textilní nosný pás","hladká přítlačná destička")]
    pose_controls=[objs["Kyčel IKO | pevná osa"],objs["Koleno IKO | pevná osa"]]
    root=objs["FIT X+ | posun rámu vůči stojné noze"];hinge=objs["Kotník X+ | osa pasivního kloubu"]
    for o in (*pose_controls,root,hinge):
        for f in o.animation_data.drivers:
            if f.data_path in ('["Úhel"]','location','rotation_euler'):f.mute=True
    neutral=np.zeros(len(body.data.vertices)*3,np.float32);body.data.vertices.foreach_get("co",neutral)
    base=study["setup_points"](neutral.reshape((-1,3))*1000)
    synth=study["body_points"];params=study["POSES"]
    h=np.array((217.,32.,824.));k=np.array((185.,4.,469.));ank=np.array((177.,20.817,73.))
    tmp=bpy.data.objects.new("Dočasný měřicí povrch",body.data.copy());s.collection.objects.link(tmp);tmp.shape_key_clear()
    rows=[];min_channel=1e9
    for frac in np.linspace(2,0,9):
        idx=min(1,int(frac));t=frac-idx
        ha,ka,lean=np.array(params[idx])*(1-t)+np.array(params[idx+1])*t
        ha,ka,lean=map(float,(ha,ka,lean))
        pose_controls[0]["Úhel"]=ha;pose_controls[1]["Úhel"]=ka
        for o in pose_controls:o.update_tag()
        hinge.rotation_euler.x=np.radians(ha-ka)
        root.location=Vector((ank-(h+study["rotation"](-ha)@(k-h)+study["rotation"](ka-ha)@(ank-k)))/1000)
        synth.__globals__["POSES"]=(params[0],(ha,ka,lean),params[2])
        xyz=synth(base,1,np.zeros(8))/1000
        tmp.data.vertices.foreach_set("co",np.asarray(xyz,dtype=np.float32).ravel());tmp.data.update()
        bpy.context.view_layer.update()
        assert abs(pose_controls[0]["Úhel"]-ha)<.001 and abs(pose_controls[1]["Úhel"]-ka)<.001
        assert (1000*hinge.matrix_world.translation-Vector(ank)).length<.005
        rel=cover.matrix_world.inverted()@carrier.matrix_world
        assert max(abs(p-q) for rp,rq in zip(start,rel) for p,q in zip(rp,rq))<.000002
        bt=BVHTree.FromObject(tmp,bpy.context.evaluated_depsgraph_get())
        if sample_callback:sample_callback(ha,ka,bt)
        bv=fit["part"](cover);cv=fit["part"](carrier)
        val,hit=fit["shell_distance"](bv,cv);assert not hit and abs(val-after[1])<.001
        flesh=[]
        for o in [*meshes,carrier]:
            pts,tree=fit["part"](o)
            assert not bt.overlap(tree)
            flesh.append(metrics["surface"](bt,pts)[0])
        dg=bpy.context.evaluated_depsgraph_get()
        canal=[objs[n] for n in ("Kanál 05 | vedení stehna | základ","Kanál 05 | vedení stehna | víko","Signál 05 | vedení stehna")]
        gaps=[]
        for item in canal:
            ev=item.evaluated_get(dg);mesh=ev.to_mesh();mesh.calc_loop_triangles()
            wp=[ev.matrix_world@v.co for v in mesh.vertices]
            tree=BVHTree.FromPolygons(wp,[tri.vertices[:] for tri in mesh.loop_triangles],all_triangles=True)
            distance,cross=fit["shell_distance"](cv,(wp,tree));assert not cross;gaps.append(distance)
            # The removed material cannot produce a new intersection with routing.
            ev.to_mesh_clear()
        min_channel=min(min_channel,*gaps)
        rows.append((ha,ka,lean,after[0],val,*flesh,*gaps))
    synth.__globals__["POSES"]=params
    with (DIR/"mereni/dolni-konzola-vule.csv").open("w",encoding="utf-8-sig",newline="") as stream:
        out=csv.writer(stream,delimiter=";");out.writerow(("kyčel °","koleno °","trup °","vůle celé sítě mm","měřený vzorek mm",
            "výstelka–tělo mm","pás–tělo mm","vnitřní destička–tělo mm","konzola–tělo mm","konzola–základ kanálu mm","konzola–víko kanálu mm","konzola–kabel mm"))
        out.writerows(tuple(round(v,3) for v in row) for row in rows)
    print("Objem krytu před / po mm3, šířka pásu před oknem Y min., vzorky tloušťky X, kabel minimum",
          old_volume,new_volume,min(widths),wall,min_channel,"pózy",len(rows),flush=True)
    # Section figures can be reproduced from the two witnesses in neutral world coordinates.
    for label,result in zip(("původní","nové"),(before,after)):
        print(label,"konzola XYZ / kryt XYZ mm",json.dumps([v.tolist() for v in result[2]]))

if __name__=="__main__":run()
