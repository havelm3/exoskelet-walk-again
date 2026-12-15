"""Zpětné polopřímky z volného prostoru těsně před hranami mechanického dorazu."""
from pathlib import Path
from runpy import run_path
from math import sin,cos,radians
import bpy
import numpy as np
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent.parent
qa=run_path(str(D/"skripty/overit-bocni-uzaver.py"));s=qa["s"];c=qa["c"];get=qa["get"]
def merged(parts,inv):
 v=[];f=[]
 for ob in parts:
  vv,ff=get(ob,inv@ob.matrix_world);n=len(v);v.extend(vv);f.extend([[n+i for i in tri] for tri in ff])
 return BVHTree.FromPolygons(v,f,all_triangles=True)
def run():
 for pref,side in (("","P"),("FIT X− | ","L")):
  for joint,a,sg,L in (("Kyčel",88,-1,60),("Koleno",-118,1,90)):
   ax=s.objects[pref+joint+" IKO | pevná osa"];inv=ax.matrix_world.inverted()
   nn=f'{joint} {side} | ';stat=[];move=[]
   n0,n1=("A | napojení na tuhou pánevní výztuhu","A | stehenní nosník mezi oběma klouby") if joint=="Kyčel" else ("A | stehenní nosník mezi oběma klouby","Holenní spojka X+ | koleno ke kotníku" if not pref else "Holenní spojka | koleno ke kotníku")
   stat.extend([s.objects[pref+n0],s.objects[pref+joint+" IKO | IKO pevný vnější kroužek"]]);move.append(s.objects[pref+n1])
   for o in s.objects:
    if o.type=="MESH" and o.name.startswith(nn):
     (move if qa["moving"](o) else stat).append(o)
   fixed=merged(stat,inv);rotating=merged(move,inv)
   passed={};total=0
   alphas=range(0,181,15)
   angles=[(al,az,Vector((-cos(radians(al)),sin(radians(al))*cos(radians(az)),sin(radians(al))*sin(radians(az))))) for al in alphas for az in (range(0,360,15) if 0<al<180 else [0])]
   for q in range(L+1):
    back=Matrix.Rotation(radians(-sg*q),3,'X')
    for edge in (-1,1):
     if (q==0 and edge==-sg) or (q==L and edge==sg):continue  # u této hrany je již tvrdý kontakt
     th=radians(a+sg*q+edge*4.85)
     for r in (61.2,65.,68.4):
      for x in (6.7,9.5,12.5):
       p=Vector((x,r*sin(th),-r*cos(th)))*.001;pm=back@p
       for al,az,vec in angles:
        total+=1
        if fixed.ray_cast(p,vec,.110)[0] is not None or rotating.ray_cast(pm,back@vec,.110)[0] is not None:continue
        passed.setdefault(al,[]).append((q,edge,r,x,az))
   if s.objects.get(nn+"rotující překryv"):assert not passed,(joint,side,passed)
   print('PŘÍSTUP',joint,side,'paprsků',total,'volné',[(al,len(vals),vals[0]) for al,vals in passed.items()],flush=True)
if __name__=="__main__":run()
