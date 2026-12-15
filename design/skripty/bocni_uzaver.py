"""Druhá stěna komory dorazu a souosá obruba na tělové straně. mm."""
from math import cos,sin,pi
TEAL=(.14,.32,.34,1);SOFT=(.17,.23,.22,1);MOV=(.67,.43,.13,1)
def annulus(p,name,outline,color,steps=160):
    verts=[];faces=[]
    for i in range(steps):
        a=2*pi*i/steps
        for x,r in outline:verts.append((x,r*sin(a),-r*cos(a)))
    k=len(outline)
    for i in range(steps):
        for j in range(k):
            faces.append((i*k+j,((i+1)%steps)*k+j,((i+1)%steps)*k+(j+1)%k,i*k+(j+1)%k))
    return p.mesh(name,verts,faces,color)
def install(c,s,ctrl,n,p,axis,pref,joint,a,sign,limit,section,Parts):
    low,high=sorted((a,a+sign*limit))
    # Smooth lips define a constant circular passage past the rotating beam.
    # OD is inside the two stationary mounting pads.
    annulus(p,n+"měkký lem čelní clony",[(2.92,60.9),(5.5,60.9),(5.7,61.12),(5.7,61.35),(5.45,61.50),(3.38,61.50),(3.38,61.66),(2.92,61.66)],SOFT)
    follow=s.objects[pref+joint+" IKO | unášeč M5 1"];pm=Parts(c,follow)
    annulus(pm,n+"rotující překryv",[(4.45,20.5),(4.45,59.55),(4.65,59.85),(5.15,59.85),(5.45,59.55),(5.45,20.5)],MOV)
    annulus(pm,n+"lepené sedlo překryvu",[(5.45,21),(5.45,26),(5.99,26),(5.99,21)],SOFT)
    # Back wall lies behind the moving finger and above the bearing OD.
    # Return towards the front around R74.1, with 1.1 mm to the old R73 lip.
    section(p,n+"zadní kapsa",low-4.1,high+4.1,[(15.1,60.55),(16.6,60.55),(16.6,75.6),(10.7,75.6),(10.7,74.1),(15.1,74.1)],TEAL)
    section(p,n+"vratný lem zadní kapsy",low-4.1,high+4.1,[(16.35,60.55),(21.5,60.55),(21.5,61.65),(16.35,61.65)],TEAL)
    for label,edge,sg in ((" A",low,-1),(" B",high,1)):
        lo,hi=sorted((edge+sg*3.4,edge+sg*14.1))
        # Dead side of each stop. The radial fence closes the tangential
        # passage inside the bearing radius. A thin return wraps the bearing OD.
        aa,bb=sorted((edge+sg*5.45,edge+sg*7.0))
        section(p,n+"přepážka zadní kapsy"+label,aa,bb,[(6.3,39.6),(13.65,39.6),(13.65,60.65),(6.3,60.65)],TEAL)
        section(p,n+"stírací břit zadní kapsy"+label,aa,bb,[(6.55,39.48),(13.35,39.48),(13.45,39.95),(6.45,39.95)],SOFT)
        aa,bb=sorted((edge+sg*4.05,edge+sg*4.495))
        section(p,n+"těsnění zadní kapsy"+label,aa,bb,[(15.22,60.85),(16.47,60.85),(16.47,69.48),(15.22,69.48)],SOFT)
        aa,bb=sorted((edge+sg*3.55,edge+sg*7.0))
        section(p,n+"spoj přepážky zadní kapsy"+label,aa,bb,[(13.45,60.3),(16.4,60.3),(16.4,60.7),(13.45,60.7)],TEAL)
        aa,bb=sorted((edge+sg*5.45,edge+sg*12.65))
        section(p,n+"sedlo přepážky zadní kapsy"+label,aa,bb,[(6.85,58.8),(13.5,58.8),(13.5,60.65),(6.85,60.65)],TEAL)
        section(p,n+"vnitřní film zadní kapsy"+label,aa,bb,[(6.85,60.65),(13.5,60.65),(13.5,60.89),(6.85,60.89)],SOFT)
        if abs(edge)>60:
            aa,bb=sorted((edge+sg*5.45,edge+sg*17.0))
            section(p,n+"měkká pata zadní kapsy"+label,aa,bb,[(6.4,39.6),(13.5,39.6),(13.5,41.25),(6.4,41.25)],SOFT)
        # Bridge over the existing jaw, bonded only to its outer cylindrical face.
        section(p,n+"patka zadní kapsy"+label,lo,hi,[(15.75,69.75),(18.45,69.75),(18.45,74.7),(15.75,74.7)],TEAL)
        lo,hi=sorted((edge+sg*4.85,edge+sg*13.9))
        section(p,n+"film zadní kapsy"+label,lo,hi,[(16.7,69.53),(18.45,69.53),(18.45,69.75),(16.7,69.75)],SOFT)
