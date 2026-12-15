"""Binární STL a průsečíky obuvi. Soubor neudává jednotku ani skutečnou velikost."""
import hashlib,json
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
OUT=Path(__file__).resolve().parent
DESIGN=OUT.parents[2]/"design"
STL=DESIGN/"dily"/"Nike_Air_Max_95_Sneakers.stl"
SHA="C4C535362DA87F1D7E7FCAEE8FD3EC187A416D3A015EBAE402D97B3A502A8476"
# Dimensions hereafter in the foot-local axes of 0.2.0 (mm). A single working
# scale, the mean raw lengths of the two shoes and common heel registration.
SCALE=340./1.009934
HEEL_X=-.4598336
MID_Y=.190
FLOOR_Z=.14222
def registered(v,sign):
    p=np.empty_like(v,dtype=float)
    p[:,0]=-54.+(sign*v[:,1]-MID_Y)*SCALE
    p[:,1]=60.-(v[:,0]-HEEL_X)*SCALE
    p[:,2]=-43.+(v[:,2]-FLOOR_Z)*SCALE
    return p
def side_hits(tree,y,z):
    return [float(v.x) for v,_,_ in intersections(tree,(55.,y,z),(-1,0,0),.001)]
def mapped_sections():
    tr=read();results={}
    for sign in [1,-1]:
        v,f=indexed(tr[sign*tr[:,0,1]>0])
        tree=BVHTree.FromPolygons(registered(v,sign).tolist(),f.tolist(),all_triangles=True)
        R={}
        for y in [-35,-32,-26,-20,-17,0]:
            R[str(y)]={str(z):[round(x,2) for x in side_hits(tree,y,z)] for z in (-42,-38,-34,-30,-24,-16,-8,0,4,10,14,18,22,26,30,34,38)}
        R["centreline"]={str(y):[round(float(a.z),2) for a,_,_ in intersections(tree,(-54.,y,130.),(0,0,-1),.001)]
                         for y in (40,25,10,0,-10,-20,-30,-45,-55,-70,-90,-110,-145,-200,-235,-260)}
        results[str(sign)]=R
    (OUT/"rezy.json").write_text(json.dumps(results,indent=2),encoding="utf-8")
def read():
    assert hashlib.sha256(STL.read_bytes()).hexdigest().upper()==SHA
    data=np.fromfile(STL,dtype=np.dtype([("n","<f4",3),("v","<f4",(3,3)),("attr","<u2")]),offset=84)
    tr=data["v"]
    assert (tr[:,:,1].min(axis=1)*tr[:,:,1].max(axis=1)>0).all()
    return tr
def indexed(tr):
    v,f=np.unique(tr.reshape(-1,3),axis=0,return_inverse=True)
    return v,f.reshape(-1,3)
def intersections(tree,origin,axis,eps=.000002):
    point=Vector(origin);axis=Vector(axis).normalized();hits=[]
    for _ in range(100):
        v,normal,i,dist=tree.ray_cast(point,axis)
        if v is None:return hits
        hits.append((v.copy(),normal.copy(),i));point=v+eps*axis
    raise RuntimeError("Příliš mnoho průsečíků")
def elevations(tree,x,y):
    return [round(float(v.z),5) for v,_,_ in intersections(tree,(x,y,1.),(0,0,-1))]
def raw_summary():
    tr=read();report={}
    for name,sign in (("plus",1),("minus",-1)):
        v,f=indexed(tr[sign*tr[:,0,1]>0])
        tree=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
        edges=np.sort(np.vstack((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]])),axis=1)
        e,count=np.unique(edges,axis=0,return_counts=True)
        parents=np.arange(len(v))
        def find(i):
            while parents[i]!=i:parents[i]=parents[parents[i]];i=parents[i]
            return i
        for a,b in e:
            a=find(a);b=find(b)
            if a!=b:parents[a]=b
        _,sizes=np.unique([find(i) for i in range(len(v))],return_counts=True)
        y=sign*.211
        report[name]={"verts":len(v),"triangles":len(f),"range":[v.min(axis=0).tolist(),v.max(axis=0).tolist()],
                      "boundary_edges":int((count==1).sum()),"edges_more_than_two":int((count>2).sum()),
                      "connected_components_vertices":sorted(map(int,sizes),reverse=True),
                      "heel_centre_z_raw":{str(x):elevations(tree,x,y) for x in (-.38,-.32,-.27,-.23,-.17,-.1,.05,.31)},
                      "lateral_xraw_minus_023":{str(z):[round(float(a.y),5) for a,_,_ in
                       intersections(tree,(-.23,sign*.55,z),(0,-sign,0))] for z in (.07,.10,.15,.22,.30,.37,.45)}}
    print(json.dumps(report,indent=2),flush=True)
    (OUT/"analyza-stl.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
if __name__=="__main__":raw_summary();mapped_sections()
