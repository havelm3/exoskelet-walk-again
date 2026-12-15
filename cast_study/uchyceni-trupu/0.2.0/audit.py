"""Source audit of original closed geometry and paired strap-opening motion."""
from pathlib import Path
import sys
D=Path(__file__).resolve().parent
PRE=D.parent/'0.1.0';sys.path.insert(0,str(PRE))
from sestavit import geom,center,read,dump,bpy,np,R,A as BASE,DEFAULTS
D=Path(__file__).resolve().parent;A=BASE.parent/'0.2.0'
from mathutils.bvhtree import BVHTree
def tree(v,f):return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
def unit(v):return np.array(v)/np.linalg.norm(v)
def ray(t,p,n):
    p=np.asarray(p);n=unit(n);q=p.copy();out=[]
    for j in range(24):
        hit=t.ray_cast(q,n,550)[0]
        if hit is None:break
        v=np.array(hit);out.append(float((v-p)@n));q=v+.005*n
    return out
def move(o,s,v):o[s]=v;o.update_tag();bpy.context.view_layer.update()
def calc():
    bpy.ops.wm.open_mainfile(filepath=str(BASE/'sestava.blend'));sc=bpy.context.scene
    objs={o['Pozice']:o for o in sc.objects if 'Pozice' in o}
    ctl=sc.objects['006 | ovládání montáže']; move(ctl,DEFAULTS[0],1)
    opened={k:geom(o)[0] for k,o in objs.items()};move(ctl,DEFAULTS[0],0)
    solids={k:geom(o) for k,o in objs.items()};bt={k:tree(*g) for k,g in solids.items()}
    def diff(j,point):
        v,f=solids[j];hit=bt[j].find_nearest(point);face=f[hit[2]];a,b,c=v[face];q=np.linalg.lstsq(np.array([b-a,c-a]).T,np.array(hit[0])-a,rcond=None)[0];return np.array([1-q.sum(),*q])@(opened[j][face]-v[face])
    data={'pads':[],'clamps':[],'rollers':[]}
    for sg,pad in [(1,78),(-1,79)]:
        for zz,j in [(1144,84 if sg>0 else 85),(1205,86 if sg>0 else 87)]:
            candidates=[]
            for deg in np.arange(124,159,1):
                a=np.radians(deg);n=unit([sg*np.sin(a),np.cos(a),0])
                # Cast from inside the trunk outward, retaining intervals of all three layers.
                p=np.array([4.,0.,zz]);hits=[ray(bt[id],p,n) for id in (pad,j+4,j)]
                if sg==1 and zz==1144 and deg in (125,135,145,155):print('D',deg,hits,flush=True)
                if any(len(h)<2 for h in hits):continue
                if any(len(h)!=2 for h in hits[:2]):continue
                # Avoid the edges of the pad and of the free return of the textile.
                if any(any(len(ray(bt[id],p+dz*np.array([0,0,1.]),n))!=2 for id in (pad,j+4)) for dz in [-4,4]):continue
                disp=[diff(id,p+n*np.mean(h)) for id,h in zip([pad,j+4],hits[:2])]
                slip=max(np.linalg.norm(disp[0]-d) for d in disp[1:])
                candidates.append((slip,deg,n,p,hits))
            assert candidates,(sg,zz)
            slip,deg,n,p,h=min(candidates,key=lambda k:k[0])
            data['pads'].append(dict(pad=pad,web=j,foam=j+4,sg=sg,z=zz,n=n.tolist(),p=p.tolist(),deg=float(deg),old=h,slip_mm=float(slip)))
    for k,j in [(12,14),(13,15)]:
        for z in [974,998]:
            x=center(solids[k][0])[0];p=np.array([x,202,z]);n=np.array([0.,-1.,0.])
            h=[ray(bt[j],p-n*5+[2.9,0,0],n),ray(bt[k],p-n*5+[2.9,0,0],n)]
            data['clamps'].append(dict(front=k,rear=j,p=p.tolist(),source_material_ranges_mm=[[round(d-5,3) for d in line] for line in h],holes=[ray(bt[o],p-n*5,n) for o in [k,j]]))
    for k in range(122,126):
        v=solids[k][0];p=center(v);sg=1 if p[0]>0 else -1
        data['rollers'].append(dict(pin=k,roller=k-4,sg=sg,center=p.tolist(),cheeks=[114,115] if sg>0 else [116,117]))
    dump(D/'podklad.json',data)
    print('AUDIT',[(p['pad'],p['deg'],p['slip_mm'],p['old']) for p in data['pads']],data['clamps'][:1],flush=True)
if __name__=='__main__':calc()
