"""Kontrola lokální bočnice na obou nohách a export dat grafického řezu."""
import sys,hashlib,json
from pathlib import Path
import bpy,numpy as np
OUT=Path(__file__).resolve().parent;sys.dont_write_bytecode=True;sys.path.insert(0,str(OUT))
from model import OLD,SRC,DST,CTRL,NAMES,raw,bvh,skin,patch,geometry,service,merge,overlaps,supported_wall
from mathutils import Vector
def checksum(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def digest(g):
    a,f=raw(g);return hashlib.sha256(a.tobytes()+f.tobytes()+np.round(np.array(g.matrix_world),7).tobytes()).hexdigest()
def section(tris,y):
    out=[]
    for tri in tris[(tris[:,:,1].min(1)<=y)&(tris[:,:,1].max(1)>y)]:
        pts=[]
        for a,b in zip(tri,np.roll(tri,-1,axis=0)):
            if a[1]<=y<b[1] or b[1]<=y<a[1]:
                pp=a+(b-a)*((y-a[1])/(b[1]-a[1]));pts.append([round(float(pp[j]),4) for j in (0,2)])
        if len(pts)==2:out.append(pts)
    return out
def hits(tree,y,z):
    x=65.;points=[]
    while True:
        q=tree.ray_cast((x,y,z),(-1,0,0))[0]
        if q is None:break
        x=q.x-.0001;points.append(q.x)
    return points
def intervals(zs):
    result=[]
    for z in zs:
        if not result or z-result[-1][1]>.11:result.append([z,z])
        else:result[-1][1]=z
    return np.round(result,2).tolist()
checks={SRC:"D2870C15879567D6E299F9BAB7F6D845A1B3FFEBCCF726F291678EFEC507D0F3",
        OLD.parents[2]/"design"/"hlavni-model/osazena-strana.blend":"E75333A885A45A74022A6976522A6E361B3B9F1C76CC518A3C48954F5A842DE6",
        OUT.parent/"0.2.0"/"patni-misky-eu47.blend":"341AFA9C721EBC456BA333220CC0F9003D81B9ABA522F265E522693D765DFFED"}
assert all(checksum(p)==h for p,h in checks.items())
def components():
    return {q.name:digest(q) for q in bpy.context.scene.objects if q.type=="MESH" and q.name.startswith(("C47 X+ |","C47 X− |"))}
bpy.ops.wm.open_mainfile(filepath=str(SRC));baseline=components();bpy.ops.wm.open_mainfile(filepath=str(DST));assert baseline==components()
s=bpy.context.scene;c=s.objects[CTRL];assert c["Stěna"]==3
rows={};graph={};Y=-28.013
F=["bočnice bez otvoru","zkušební otvor","přechod u podešve a servisní okno"]
for side in ("X+","X−"):
    root,tree,parts=geometry(side);records={};curves={}
    panel=skin(tree);gt=bvh(*parts[NAMES[0]])
    for label,geom in [("nakres",panel),("prechod",supported_wall(panel))]:
        v,f=patch(geom);surfaces=bvh(v,f);zs=[];vol=[];profile=[]
        for z in np.arange(18.053,100.96,.1):
            xs=hits(surfaces,Y,z);pieces=hits(gt,Y,z)
            if len(xs)!=2:continue
            a,b=xs;profile.append([a,z])
            if any(lo<=a<=hi for hi,lo in zip(pieces[::2],pieces[1::2])):zs.append(z)
            if any(min(a,hi)>=max(b,lo) for hi,lo in zip(pieces[::2],pieces[1::2])):vol.append(z)
        records[label]={"prunik_vnejsiho_lice_v_rezu_z_mm":intervals(zs),"prunik_vrstvy_5_mm_v_rezu_z_mm":intervals(vol)}
        curves[label]=np.round(profile,3).tolist()
    tags={}
    for i,tag in enumerate(F):
        ob=s.objects["Šipka "+side+" | "+tag];v,f=raw(ob);wall=bvh(v,f)
        steps={}
        for dz in ((0.,) if i<2 else (-4.,0.,4.)):
            states={}
            for name in NAMES:
                # Test 29 discrete positions at nominal, initial pose only for sensitivity.
                allbounds=[]
                for d,p,q in service(parts,name):
                    if d and i<2:break
                    b=overlaps(p+[0,0,dz],q,v,f,wall);allbounds.append(b)
                states[name]={"intersecting_positions":sum(x is not None for x in allbounds),"tested":len(allbounds),"bounds":merge(allbounds)}
            steps[str(int(dz))]=states
        tags[tag]=steps
        if i==2:
            assert list(ob["Okno Y/Z (mm)"])==[-47,8,46,99]
            assert all(q["intersecting_positions"]==0 and q["tested"]==29 for q in steps["0"].values())
            curves["skutecny_rez_oknem"]=section(v[f],Y)
        if i in (0,1):assert steps["0"][NAMES[0]]["intersecting_positions"]==1
    records["panely"]=tags
    for mode in range(4):
        c["Stěna"]=mode;c.update_tag();bpy.context.view_layer.update()
        for i,tag in enumerate(F):assert s.objects["Šipka "+side+" | "+tag].hide_viewport==(mode!=i+1)
    c["Stěna"]=3;c.update_tag();bpy.context.view_layer.update()
    rows[side]=records
    if side=="X+":
        curves["skutecne_dily"]={n:section(v[f],Y) for n,(v,f) in parts.items()};graph=curves
    print(side,records["nakres"],records["prechod"],tags[F[1]]["0"][NAMES[0]],flush=True)
r={"source_sha":{p.name:h for p,h in checks.items()},"original_components":len(baseline),"sides":rows}
(OUT/"mereni.json").write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding="utf-8")
(OUT/"rez.json").write_text(json.dumps(graph,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
print("PASS",flush=True)
