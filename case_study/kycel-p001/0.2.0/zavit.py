"""Compatible right-handed M4×0.7 screw and threaded steel keeper plate in millimetres."""
import math
import numpy as np

PITCH=.7
def thread(x,angle):
    p=(x/PITCH-angle/math.tau)%1
    return 2.-np.clip((np.minimum(p,1.-p)-.0625)*PITCH*math.sqrt(3),0,.429)

def screw():
    t=np.arange(72)*math.tau/72;rows=[]
    def ring(x,r):
        rows.append(np.column_stack([np.full(len(t),x),r*np.cos(t),r*np.sin(t)]))
    for x in np.linspace(16,.12,320):
        r=2.-(2.-thread(x,t))*np.clip((x-.12)/.65,0,1)
        ring(x,np.minimum(r,1.56+16.-x))
    for x,r in [(.06,2.025),(.02,2.09),(0,2.16),(0,3.38),(-.12,3.5),(-3.8,3.5),(-4.,3.3)]:ring(x,r)
    hx=1.5/np.cos((t+math.pi/6)%(math.pi/3)-math.pi/6)
    ring(-4.,hx);ring(-2.,hx);n=len(t);faces=[]
    for j in range(len(rows)-1):
        for i in range(n):
            ii=(i+1)%n;faces.append((j*n+i,j*n+ii,(j+1)*n+ii,(j+1)*n+i))
    faces.extend((tuple(reversed(range(n))),tuple(range((len(rows)-1)*n,len(rows)*n))))
    return np.vstack(rows),faces

def plate():
    # x=0 on the underside of the screw head; the plate starts after the measured 12 mm stack.
    angles=np.unique(np.round(np.r_[np.arange(72)*math.tau/72,
        [math.atan2(z,y)%math.tau for z in (-5,5) for y in (-7,7)]],10))
    xx=np.linspace(12,17.5,114);vertices=[];index={};faces=[]
    def vertex(x,y,z):
        key=tuple(np.round([x,y,z],7))
        if key not in index:index[key]=len(vertices);vertices.append(key)
        return index[key]
    for cy,cz in [(y,z) for y in (-7.,7.) for z in (-5.,5.)]:
        rings=[]
        for x in xx:
            # 0.075 radial running clearance in phase. Short lead-in and exit bevels.
            radii=np.maximum.reduce([thread(x,angles)+.075,np.full(len(angles),2.10-(x-12)),np.full(len(angles),2.10-(17.5-x))])
            rings.append([vertex(x,cy+r*math.cos(a),cz+r*math.sin(a)) for a,r in zip(angles,radii)])
        outer={}
        for x in (xx[0],xx[-1]):
            outer[x]=[]
            for a in angles:
                co,si=math.cos(a),math.sin(a)
                distance=min(7/max(abs(co),1e-12),5/max(abs(si),1e-12))
                outer[x].append(vertex(x,cy+distance*co,cz+distance*si))
        n=len(angles)
        for i in range(n):
            h=(i+1)%n
            for l,r in zip(rings,rings[1:]):faces.append((l[i],r[i],r[h],l[h]))
            lo,hi=outer[xx[0]],outer[xx[-1]]
            faces.extend(((lo[i],rings[0][i],rings[0][h],lo[h]),(hi[h],rings[-1][h],rings[-1][i],hi[i])))
            midpoint=(np.array(vertices[lo[i]])+vertices[lo[h]])/2
            if abs(abs(midpoint[1])-14)<1e-6 or abs(abs(midpoint[2])-10)<1e-6:
                faces.append((lo[h],hi[h],hi[i],lo[i]))
    return np.array(vertices),faces
