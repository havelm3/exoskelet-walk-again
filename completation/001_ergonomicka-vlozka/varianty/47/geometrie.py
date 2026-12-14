"""Jednodílná vložka 001/47. Souřadnice v mm, pata y=0, špička y=-316."""
from math import acos, cos, exp, pi

LENGTH = 316.0
# (vzdálenost od paty, mediální a laterální okraj od patní osy)
STATIONS = [(0,0,0),(6,-16,16),(18,-29,28),(42,-35,35),(65,-34,36),
            (100,-22,35),(130,-21,38),(161,-32,45),(193,-43,52),
            (219,-52,55),(241,-53,51),(264,-50,43),(284,-42,33),
            (299,-32,17),(310,-23,1),(316,-13,-13)]
def angular(s):
    return acos(max(-1,min(1,1-2*s/LENGTH)))

def interpolate(s, side):
    """Monotonicity-preserving cubic Hermite sampled in angle for round ends."""
    xs=[angular(p[0]) for p in STATIONS]
    ys=[p[side] for p in STATIONS]
    slopes=[(b-a)/(v-u) for a,b,u,v in zip(ys,ys[1:],xs,xs[1:])]
    ms=[slopes[0]]
    for i,(l,r) in enumerate(zip(slopes,slopes[1:]),1):
        hl,hr=xs[i]-xs[i-1],xs[i+1]-xs[i]
        ms.append(0 if l*r<=0 else (3*(hl+hr))/((2*hr+hl)/l+(hr+2*hl)/r))
    ms.append(slopes[-1])
    q=angular(s)
    i=next((i for i in range(len(xs)-1) if q<=xs[i+1]),len(xs)-2)
    span=xs[i+1]-xs[i]
    t=(q-xs[i])/span
    return (2*t**3-3*t*t+1)*ys[i]+(t**3-2*t*t+t)*span*ms[i]+(-2*t**3+3*t*t)*ys[i+1]+(t**3-t*t)*span*ms[i+1]

def height(s,x):
    # Mild heel cup with a smoothly tapered rim and a broad medial crest.
    heel=4.0*exp(-((s-34)/49)**2)*(1-exp(-(x/22)**2))
    rear=3.0*exp(-(s/15)**2)
    arch=6.4*exp(-((s-110)/42)**2-((x+15)/14)**2)
    return 2.8+heel+rear+arch

def geometry():
    rows=sorted(set([0.,LENGTH,*[p[0] for p in STATIONS],
                     *[round(LENGTH*(1-cos(pi*i/144))/2,7) for i in range(1,144)]]))
    verts=[]
    faces=[]
    layers=[]
    for top in (False,True):
        grid=[]
        for s in rows:
            left,right=interpolate(s,1),interpolate(s,2)
            xx=[left] if abs(right-left)<.00001 else [left+(right-left)*i/40 for i in range(41)]
            ring=[]
            for x in xx:
                ring.append(len(verts))
                verts.append((x,-s,height(s,x) if top else 0))
            grid.append(ring)
        layers.append(grid)
        for a,b in zip(grid,grid[1:]):
            if len(a)==1: cells=[(a[0],v,u) for u,v in zip(b,b[1:])]
            elif len(b)==1: cells=[(u,v,b[0]) for u,v in zip(a,a[1:])]
            else: cells=[(u,v,q,p) for u,v,p,q in zip(a,a[1:],b,b[1:])]
            faces.extend([tuple(reversed(cell)) if top else cell for cell in cells])
    loops=[[row[0] for row in grid]+[row[-1] for row in reversed(grid[1:-1])] for grid in layers]
    bottom,top=loops
    for i in range(len(bottom)):
        j=(i+1)%len(bottom)
        faces.append((bottom[j],bottom[i],top[i],top[j]))
    return verts,faces
