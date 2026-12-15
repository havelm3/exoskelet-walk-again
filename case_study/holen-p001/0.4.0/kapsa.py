"""Single continuous rigid pocket and keyed elastomer inserts on a common cylindrical grid, mm."""
import sys,math,numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from podklad import *
def pieces(tag):
    cells=[]
    def box(n,u,r,a):cells.append((n,*[sorted(x) for x in (u,r,a)]))
    arc=(-122.1,-23.9)
    box('034',(15.1,16.6),(60.55,75.6),arc);box('034',(10.7,15.1),(74.1,75.6),arc);box('034',(16.6,21.5),(60.55,61.65),arc)
    for end,sign,k in [(-118,-1,'A'),(-28,1,'B')]:
        def b(n,u,r,a):box(n,u,r,[end+sign*d for d in a])
        b('034',(6.3,13.65),(39.6,60.65),(5.45,7))
        b('034',(13.45,16.4),(60.3,60.7),(3.55,7))
        b('034',(6.85,13.5),(58.8,60.65),(5.45,12.65))
        b('034',(15.75,18.45),(69.75,74.7),(3.4,14.1))
        # Widen short polymer rib to 1.10 radial wall. Still outside bearing OD by ≥0.30.
        b('034',(13.45,16.4),(60.3,61.4),(3.55,7))
        b('037'+k,(6.55,13.35),(39.48,39.95),(5.45,7))
        b('037'+k,(8.6,11.3),(39.9,40.31),(5.65,6.8))
        b('037'+k,(8.0,11.9),(40.31,40.85),(5.55,6.9))
        b('038'+k,(15.22,16.47),(60.85,69.48),(4.05,4.495))
        b('038'+k,(15.53,16.17),(64.3,65.9),(3.60,4.1))
        b('038'+k,(15.36,16.34),(63.85,66.35),(3.05,3.60))
        if k=='A':
            b('042A',(6.4,13.5),(39.6,41.25),(7,17))
            b('042A',(8.65,11.3),(40.99,41.25),(6.58,7))
            b('042A',(8.0,11.95),(40.97,41.6),(6.15,6.58))
    grid=[sorted(set(p for cell in cells for p in cell[d])) for d in (1,2,3)]
    ang=grid[2];grid[2]=sorted(set(round(float(z),9) for x,y in zip(ang,ang[1:]) for z in np.linspace(x,y,max(2,math.ceil((y-x)/.8)+1))))
    grid=list(map(np.array,grid));mids=[(g[:-1]+g[1:])/2 for g in grid]
    ids=['','034','037A','037B','038A','038B','042A'];labels=np.zeros(tuple(map(len,mids)),dtype=np.int8)
    for nm,*ranges in sorted(cells,key=lambda x:ids.index(x[0])):
        labels[np.ix_(*[(m>lo)&(m<hi) for m,(lo,hi) in zip(mids,ranges)])]=ids.index(nm)
    sg=1 if tag=='X+' else -1;origin=axis(tag)
    outs={}
    for n,key in enumerate(ids[1:],1):
        active=labels==n;faces=[];vv=[];index={}
        def vert(ijk):
            ijk=tuple(ijk)
            if ijk not in index:
                i,j,k=ijk;u,r,t=grid[0][i],grid[1][j],np.deg2rad(grid[2][k])
                index[ijk]=len(vv);vv.append(origin+[sg*u,r*np.sin(t),-r*np.cos(t)])
            return index[ijk]
        for ax in range(3):
            b,c=(ax+1)%3,(ax+2)%3
            for sign in (-1,1):
                adj=np.roll(active,-sign,axis=ax);sl=[slice(None)]*3;sl[ax]=0 if sign==-1 else -1;adj[tuple(sl)]=False
                for cell in np.argwhere(active & ~adj):
                    pt=cell.copy();pt[ax]+=int(sign==1)
                    pts=[]
                    for dy,dz in ((0,0),(1,0),(1,1),(0,1)):
                        p=pt.copy();p[b]+=dy;p[c]+=dz;pts.append(vert(p))
                    faces.append(pts if sign*sg>0 else list(reversed(pts)))
        outs[key]=(np.array(vv),faces)
    return outs
