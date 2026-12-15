"""Studie společného pevného nosiče a vnořené spojky, v mm."""
from math import cos, sin, tau
from pathlib import Path
from runpy import run_path

import bpy
from mathutils import Matrix

DIR=Path(__file__).resolve().parent.parent


def direct_carrier(tag,p,groups,base,distal_inset=0):
    # Keep the actual comparison motor, output adapter, all six output screws
    # and floating disk. Their relative positions and original CAD orientation
    # are identical; the entire drive moves 25 mm towards its independent bearing.
    for obj in groups[3]+groups[4]:
        obj.data.transform(Matrix.Translation((-.025,0,0)))
    groups[6][0].location.x-=.025
    # Rotate the bearing through 180 degrees about the local Y axis. The new
    # interval is X14..29, with the outer-ring screw heads on the inner side.
    flip=Matrix.Diagonal((-1,1,-1,1))
    flip.translation=(.041,0,0)
    for obj in groups[1]:
        obj.data.transform(flip)
    for i in (0,2,5):
        for obj in groups[i]:
            bpy.data.objects.remove(obj,do_unlink=True)
        groups[i].clear()
    stationary,moving,metal=base["FIXED"],base["MOVING"],base["STEEL"]
    ring,fuse,holes,cut=(base[k] for k in ("annulus","fuse","holes","cut"))
    def web(name,stations,half,color):
        return p.loft(name,[[(x0,-half,z),(x1,-half,z),(x1,half,z),(x0,half,z)]
                            for z,x0,x1 in stations],color)
    # Two distinct load-bearing faces on a single stationary component:
    # external IKO ring at X29 and motor housing face at X39.
    stat=ring(p,tag+"deska vnějšího kroužku",29,33.2,46,63,stationary)
    fuse(p,stat,ring(p,"Čelo pro skříň motoru",33,39,30,63,stationary))
    fuse(p,stat,web("Krček směrem k proximálnímu článku",
                    [(54,33,39),(62,33,39),(68,31,37),(77,23,29),(87,8,14),(91,6,12),(95,6,12)],
                    14,stationary))
    holes(p,stat,28,38,52.5,4.2,8)
    holes(p,stat,32,40,36.75,4.5,8)
    holes(p,stat,32,35.5,36.75,7.5,8)
    for i in range(8):
        a=i*tau/8
        h=base["fastener"](p,tag+f"skříň M4 {i+1}",35.5,-1,36.75*cos(a),36.75*sin(a),4,7,4)
        groups[5].append(h)
    groups[0].append(stat)
    # Maintain a common body-side envelope at X6, even over bolt heads.
    out=base["drum"](p,tag+"unášeč vnitřního kroužku a výstupní rameno",6,14,39.2,moving)
    neck=[(-91,27,34),(-87,27,34),(-81,23,30),(-73,14,21),
          (-65,7,13),(-61,6,12),(-52,6,12),(-28,6,12)]
    if distal_inset:
        # Keep the hub seat and root through radius 61. Reduce the dogleg
        # at the free end, before it joins the standing thigh beam.
        neck=[]
        for z in (-91,-87,-85,-83,-81,-79,-77,-75,-73,-71,-69,-67,-65,-63,-61,-52,-28):
            t=max(0,min(1,(-61-z)/26))
            u=t*t*(3-2*t)
            centre=9+(21.5-distal_inset)*u
            half=3+.5*u
            neck.append((z,centre-half,centre+half))
    fuse(p,out,web("Krček směrem k distálnímu článku",neck,13.5,moving))
    holes(p,out,5,15,32.5,5.5,8)
    holes(p,out,5,11.2,32.5,9,8)
    for i in range(8):
        a=i*tau/8
        groups[2].append(base["fastener"](p,tag+f"unášeč M5 {i+1}",11.2,-1,
                                          32.5*cos(a),32.5*sin(a),5,8.5,5))
    # The driven lug reaches the disk from the inboard beam through the IKO
    # aperture. It does not impose a second radial location on the motor shaft.
    fuse(p,out,base["drum"](p,"Hnaný náboj",13.8,17,17.5,moving))
    fuse(p,out,p.box("Kámen hnaného náboje",(16.8,21),(-3,3),(-13,13),moving))
    groups[2].append(out)


if __name__=="__main__":
    run_path(str(DIR/"skripty/osazena-strana.py"))["build"](low_profile=True,output_path=DIR/"archiv/iko-nizkoprofilovy.blend")
