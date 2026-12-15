"""Exposed faces of the union of the measured axial/radial/angular hip pocket sections, mm."""
import math
import numpy as np

def pocket(axis,side):
    cells=[]
    def add(u,r,a): cells.append((u,r,sorted(a)))
    lower,upper=28.,88.
    arc=(lower-4.1,upper+4.1)
    add((15.1,16.6),(60.55,75.6),arc)
    add((10.7,15.1),(74.1,75.6),arc)
    add((16.6,21.5),(60.55,61.65),arc)
    for angle,sign in [(lower,-1),(upper,1)]:
        def part(u,r,a):add(u,r,[angle+sign*x for x in a])
        part((6.3,13.65),(39.6,60.65),(5.45,7))
        part((13.45,16.4),(60.3,61.4),(3.55,7))
        part((6.85,13.5),(58.8,60.65),(5.45,12.65))
        part((15.75,18.45),(69.75,74.7),(3.4,14.1))
    edges=[np.array(sorted({val for c in cells for val in c[n]})) for n in range(3)]
    angles=edges[2]
    edges[2]=np.unique(np.concatenate([np.linspace(a,b,math.ceil((b-a)/.8)+1) for a,b in zip(angles,angles[1:])]))
    mids=[(e[:-1]+e[1:])/2 for e in edges]
    filled=np.zeros(tuple(map(len,mids)),dtype=bool)
    for cell in cells:filled[np.ix_(*[(m>lo)&(m<hi) for m,(lo,hi) in zip(mids,cell)])]=True
    vertices={};points=[];faces=[]
    def vertex(index):
        key=tuple(index)
        if key not in vertices:
            u,r,a=(edges[d][index[d]] for d in range(3))
            a=math.radians(a);vertices[key]=len(points)
            points.append(axis+[side*u,r*math.sin(a),-r*math.cos(a)])
        return vertices[key]
    for d in range(3):
        j,k=(d+1)%3,(d+2)%3
        for outward in (-1,1):
            neighbor=np.roll(filled,-outward,axis=d);sl=[slice(None)]*3;sl[d]=0 if outward==-1 else -1;neighbor[tuple(sl)]=False
            for block in np.argwhere(filled&~neighbor):
                block[d]+=int(outward==1);quad=[]
                for dy,dz in ((0,0),(1,0),(1,1),(0,1)):
                    p=block.copy();p[j]+=dy;p[k]+=dz;quad.append(vertex(p))
                if outward*side<0:quad.reverse()
                faces.extend((quad[:3],[quad[0],quad[2],quad[3]]))
    return np.array(points),np.array(faces)
