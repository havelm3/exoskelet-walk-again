"""Měřítko a odhad roviny ze dvou vnějších zón podešve. Souřadnice v mm."""
import json,sys,math
from pathlib import Path
from runpy import run_path
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
OUT=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
V3=run_path(str(OUT.parent/"0.3.0"/"model.py"))
import bota
YH=16.;YB=-167.;XC=-54.;BOTTOM=-43.
def native(v,sign):
    a=np.empty_like(v,dtype=float);a[:,0]=XC+(sign*v[:,1]-bota.MID_Y)*bota.SCALE
    a[:,1]=60.-(v[:,0]-bota.HEEL_X)*bota.SCALE;a[:,2]=v[:,2]*bota.SCALE
    return a
def bvh(v,f):return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
def transverse(tree,y,z):
    a=tree.ray_cast((70.,y,z),(-1.,0.,0.))[0];b=tree.ray_cast((-165.,y,z),(1.,0.,0.))[0]
    return (a.x,b.x) if a is not None and b is not None else (None,None)
def register(tree):
    zones=[]
    for zone,band in ((YH,(36.,44.)),(YB,(18.,28.))):
        hits=[]
        for y in np.linspace(zone-7,zone+7,7):
            for x in np.linspace(XC-14,XC+14,9):
                p=tree.ray_cast((x,y,-20),(0,0,1))[0]
                if p is not None:hits.append(p.z)
        assert len(hits)==63
        floor=float(np.median(hits))
        widths={}
        for dh in np.arange(10.,56.,2.):
            width=[]
            for y in np.linspace(zone-5,zone+5,9):
                a,b=transverse(tree,y,floor+dh)
                if a is not None:width.append(a-b)
            if width:widths[str(int(dh))]=round(float(np.median(width)),2)
        # Exterior shoulders, selected by width in two explicitly assumed bands.
        # A local width maximum is visible on the mesh; assigning the bed to
        # that elevation remains an engineering hypothesis.
        profile=[(float(d),w) for d,w in widths.items() if band[0]<=float(d)<=band[1]]
        highest=max(w for d,w in profile)
        plateau=[d for d,w in profile if highest-w<=.30]
        stack=float(np.median(plateau))
        zones.append(dict(y=zone,external_tread_median=floor,external_tread_range=[min(hits),max(hits)],
                          working_stack=stack,exterior_search_band=band,plateau=plateau,
                          estimated_bed=floor+stack,sidewall_widths=widths))
    theta=math.atan((zones[0]["estimated_bed"]-zones[1]["estimated_bed"])/(YH-YB))
    c=math.cos(theta);s=math.sin(theta);R=np.array([[1.,0.,0.],[0.,c,-s],[0.,s,c]])
    T=np.eye(4);T[:3,:3]=R
    T[:3,3]=np.array([0,YH,zones[0]["estimated_bed"]])-R@np.array([0,YH,BOTTOM])
    return T,zones
if __name__=="__main__":
    data=bota.read()
    for sign in (1,-1):
        v,f=bota.indexed(data[sign*data[:,0,1]>0]);t,z=register(bvh(native(v,sign),f))
        print(sign,math.degrees(math.asin(t[2,1])),json.dumps(z,ensure_ascii=False),flush=True)
