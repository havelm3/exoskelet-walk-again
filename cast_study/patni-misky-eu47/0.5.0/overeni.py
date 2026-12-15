"""Měření proti první vnější vrstvě bočnice. Vnitřní triangulace obuvi se k testu nepoužívá."""
import hashlib,json,math,sys
from pathlib import Path
from runpy import run_path
import bpy,numpy as np
from mathutils import Vector
OUT=Path(__file__).resolve().parent;sys.dont_write_bytecode=True
M=run_path(str(OUT/"model.py"));from usazeni import bvh,bota,register,transverse,XC,YH,YB
FILES={M["SOURCE"]:"341AFA9C721EBC456BA333220CC0F9003D81B9ABA522F265E522693D765DFFED",
       bota.DESIGN/"hlavni-model/osazena-strana.blend":"E75333A885A45A74022A6976522A6E361B3B9F1C76CC518A3C48954F5A842DE6",bota.STL:bota.SHA}
assert all(hashlib.sha256(p.read_bytes()).hexdigest().upper()==v for p,v in FILES.items())
names=("pevná patní miska s boční stojinou","měkká stélka","kotníková vidlice","zápustný šroub M4 přední","zápustný šroub M4 zadní")
def parts(side):
    pre="C47 "+side+" | ";o=bpy.context.scene.objects
    return [o[pre+("vyjímatelná měkká stélka" if n=="měkká stélka" else n)] for n in names]
def fingerprint(obj):
    m=obj.data
    vv=np.empty(3*len(m.vertices),np.float32);m.vertices.foreach_get("co",vv)
    ii=np.empty(len(m.loops),np.int32);m.loops.foreach_get("vertex_index",ii)
    jj=np.empty(len(m.polygons),np.int32);m.polygons.foreach_get("loop_start",jj)
    h=hashlib.sha256(vv.tobytes()+ii.tobytes()+jj.tobytes())
    return {"vertices":len(m.vertices),"faces":len(m.polygons),"sha256":h.hexdigest().upper(),
            "pose":np.round(np.array(obj.matrix_world),7).tolist()}
def raw(obj):
    m=obj.data;m.calc_loop_triangles()
    v=np.empty(3*len(m.vertices),np.float32);m.vertices.foreach_get("co",v)
    return v.reshape(-1,3).astype(float)*1000,np.array([list(t.vertices) for t in m.loop_triangles])
def matrix(rel):
    m=np.array(rel);m[:3,3]*=1000;return m
def xf(v,m):return v@m[:3,:3].T+m[:3,3]
def exterior(v,f,tree):
    cen=v[f].mean(axis=1)
    ids=np.where((cen[:,0]>-46)&(cen[:,1]>-70)&(cen[:,1]<27)&(cen[:,2]>0)&(cen[:,2]<170))[0]
    keep=[]
    for i in ids:
        x,y,z=cen[i];hit=tree.ray_cast((75,y,z),(-1,0,0))[0]
        if hit is not None and abs(hit.x-x)<.015:keep.append(i)
    return f[keep]
def section(tris,index,at):
    out=[]
    for t in tris[(tris[:,:,index].min(1)<=at)&(tris[:,:,index].max(1)>at)]:
        pts=[]
        for a,b in zip(t,np.roll(t,-1,axis=0)):
            if a[index]<=at<b[index] or b[index]<=at<a[index]:
                pp=a+(b-a)*((at-a[index])/(b[index]-a[index]))
                pts.append([round(float(pp[j]),4) for j in range(3) if j!=index])
        if len(pts)==2:out.append(pts)
    return out
def clip(t,other):
    # Intersect edges of one triangle with the other triangle's plane and finite barycentric domain.
    u=other[1]-other[0];v=other[2]-other[0];n=np.cross(u,v);n2=n@n
    if n2<1.e-14:return []
    d=(t-other[0])@n;res=[]
    for j,k in ((0,1),(1,2),(2,0)):
        if d[j]*d[k]>0 or abs(d[j]-d[k])<1.e-13:continue
        p=t[j]+(t[k]-t[j])*d[j]/(d[j]-d[k]);w=p-other[0]
        a=np.cross(w,v)@n/n2;b=np.cross(u,w)@n/n2
        if a>=-.00001 and b>=-.00001 and a+b<=1.00001:res.append(p)
    return res
def collisions(v,ff,wall_v,wall_f,wall_tree,lines=None):
    st=bvh(v,ff);pairs=st.overlap(wall_tree);pts=[]
    for i,j in pairs:
        a=v[ff[i]];b=wall_v[wall_f[j]]
        edge=clip(a,b)+clip(b,a);pts+=edge
        if lines is not None and len(edge)>=2:
            p,q=max(((p,q) for p in edge for q in edge),key=lambda ab:np.linalg.norm(ab[0]-ab[1]))
            lines.append([np.round(p[1:],4).tolist(),np.round(q[1:],4).tolist()])
    return {"pairs":len(pairs),"points":len(pts),"shoe_xyz_bounds_mm":np.round([np.min(pts,0),np.max(pts,0)],3).tolist() if pts else None}
def outer_x(tree,y,z):
    h=tree.ray_cast((75.,y,z),(-1,0,0))[0]
    return h.x if h is not None and h.x>-46 else None
def toe_centerline(cup_tree,shoe_tree):
    probes=[]
    for y in np.arange(-275.,-170.,.25):
        foot=cup_tree.ray_cast((XC,y,-30.),(0,0,1))[0]
        sole=shoe_tree.ray_cast((XC,y,-30.),(0,0,1))[0]
        if foot is not None and sole is not None:
            probes.append((float(y),float(foot.z-sole.z)))
    assert probes
    ymin,dmin=min(probes,key=lambda item:item[1])
    below=[60-y for y,d in probes if d<0]
    return {"minimum_above_external_tread_mm":round(dmin,3),"at_mm_forward_from_heel":round(60-ymin,2),
            "negative_range_from_heel_mm":[min(below),max(below)] if below else None,"samples":len(probes)}
def native_axis(tree,T,y):
    p=xf(np.array([[-6.50,y,4.0]]),T)[0]
    x=outer_x(tree,p[1],p[2])
    return {"shoe_yz":np.round(p[1:],3).tolist(),"outer_x":round(x,3) if x is not None else None,
            "outer_minus_mating_face":round(x+6.5,3) if x is not None else None,
            "screw_head_minus_outer":round(-1.22-x,3) if x is not None else None}
def face_grid(v,f):
    tree=bvh(v,f);pts=[]
    for y in np.arange(-37.82,-14.5,.65):
        for z in np.arange(-5.43,10.2,.65):
            point=tree.ray_cast((-6.485,y,z),(-1,0,0))[0]
            if point is not None and abs(point.x+6.5)<.004:pts.append([-6.5,y,z])
    return np.array(pts)
bpy.ops.wm.open_mainfile(filepath=str(M["SOURCE"]))
before={side:[fingerprint(q) for q in parts(side)] for side in ("X+","X−")}
bpy.ops.wm.open_mainfile(filepath=str(M["TARGET"]))
s=bpy.context.scene;o=s.objects;ctrl=o[M["CTRL"]];ctrl[M["CUT"]]=False;ctrl.update_tag();bpy.context.view_layer.update()
r={"source_sha256":{p.name:v for p,v in FILES.items()},"sides":{}};preview={}
for side in ("X+","X−"):
    sourceparts=parts(side);sigs=[fingerprint(q) for q in sourceparts];assert before[side]==sigs
    shoe=o["Bota "+side+" | původní STL"];root=shoe.parent;hinge=root.parent
    v,f=raw(shoe);tree=bvh(v,f);wall_f=exterior(v,f,tree);wall=bvh(v,wall_f)
    reg,zones=register(tree);bounds=np.round([v.min(0),v.max(0)],3).tolist()
    data={n:raw(q) for n,q in zip(names,sourceparts)}
    vv,ff=data[names[0]];cen=vv[ff].mean(axis=1)
    output=ff[(cen[:,0]>-28)&(cen[:,1]>-48)&(cen[:,1]<8)&(cen[:,2]>-38)]
    grid=face_grid(vv,ff)
    profile,medial=M["outline"](tree,M["YS"])
    rec={"part_signatures":dict(zip(names,sigs)),"external_shoe_xyz_bounds":bounds,"alignment_stations":zones,
         "inclination_deg":round(math.degrees(math.asin(reg[2,1])),4),"exterior_candidate_facets":len(wall_f),
         "face_samples":len(grid),"sensitivity":{}}
    for dz in (-8.,-4.,0.,4.,8.):
        ctrl[M["HEIGHT"]]=dz;ctrl.update_tag();bpy.context.view_layer.update()
        T=matrix(root.matrix_world.inverted()@hinge.matrix_world)
        expected=reg.copy();expected[2,3]+=dz
        assert np.allclose(T,expected,rtol=0.,atol=.00005),(T,expected)
        results={}
        for n in (names[0],*names[2:]):
            vx,fx=data[n];use=output if n==names[0] else fx
            lines=[] if side=="X+" and dz==0 else None
            results[n]=collisions(xf(vx,T),use,v,wall_f,wall,lines)
            if lines is not None:preview.setdefault("wall_crossing_yz",{})[n]=lines
        sample=xf(grid,T);d=[]
        for x,y,z in sample:
            p=outer_x(tree,y,z)
            if p is not None:d.append(p-x)
        res={"native_ankle_axis":np.round(T[:3,3],3).tolist(),
             "axis_front":native_axis(tree,T,-32.),"axis_rear":native_axis(tree,T,-20.),
             "face_behind_external_x_range":np.round([min(d),max(d)],3).tolist(),"face_covered_samples":len(d),
             "surface_crossings":results,"toe_centerline":toe_centerline(bvh(xf(vv,T),ff),tree)}
        rec["sensitivity"][str(int(dz))]=res
        if side=="X+" and dz==0:
            X=M["YS"]-.013
            preview["transverse"]={n:section(xf(vx,T)[fx],1,X) for n,(vx,fx) in data.items()}
            preview["outer_right"]=profile;preview["outer_left"]=medial
            preview["bed_at_section"]=zones[0]["estimated_bed"]+(X-YH)*T[2,1]/T[1,1]
            preview["sag_plate"]=section(xf(vv,T)[ff],0,XC+.013)
            preview["sag_liner"]=section(xf(data[names[1]][0],T)[data[names[1]][1]],0,XC+.013)
            outsole=[]
            for y in np.arange(-278.,60.,.75):
                q=tree.ray_cast((XC,y,-20),(0,0,1))[0]
                if q is not None:outsole.append([float(y),q.z])
            preview["outsole"]=outsole;preview["zones"]=zones
            assert len(profile)>150 and len(medial)>150
    r["sides"][side]=rec
    print(side,rec["inclination_deg"],[(k,x["surface_crossings"][names[0]]["pairs"],x["face_behind_external_x_range"],
        x["axis_front"]["outer_minus_mating_face"],x["axis_rear"]["outer_minus_mating_face"]) for k,x in rec["sensitivity"].items()],flush=True)
(OUT/"mereni.json").write_text(json.dumps(r,indent=2,ensure_ascii=False),encoding="utf-8")
(OUT/"rez-pro-nahled.json").write_text(json.dumps(preview,separators=(",",":"),ensure_ascii=False,default=float),encoding="utf-8")
print("PASS",flush=True)
