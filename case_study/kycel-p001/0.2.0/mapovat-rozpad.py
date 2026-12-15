"""Project actual mesh triangle IDs using the *published* exploded camera; no changes to the saved scene."""
from pathlib import Path
import math,sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from overit import *
from mathutils import Vector
from mathutils.bvhtree import BVHTree
W,H=720,555
def main():
    report=read(D/'overeni.json');assert digest(OUT/'sestava.blend')==report['new_sha']
    bpy.ops.wm.open_mainfile(filepath=str(OUT/'sestava.blend'))
    sc=bpy.context.scene
    objs=[o for o in sc.objects if o.type=='MESH' and o['Strana']=='X+']
    ids={o.name:i for i,o in enumerate(objs,1)}
    control=next(o for o in sc.objects if 'Rozpad' in o)
    maps={}
    def capture(label,items,direction,frame=None):
        frame=frame or items
        eye=Vector(direction).normalized();rot=(-eye).to_track_quat('-Z','Y')
        vv=np.vstack([[o.matrix_world@Vector(b) for b in o.bound_box] for o in frame])
        R=np.array(rot.to_matrix());local=vv@R;center=R@((local.min(0)+local.max(0))/2)
        width=max(np.ptp(local[:,0]),np.ptp(local[:,1])*W/H)*1.13
        # Cast against a single BVH of only the displayed X+ geometry, with one real object ID per triangle.
        pts=[];faces=[];owners=[];nv=0
        for o in items:
            v,f=geom(o);v=v*.001
            pts.append(v);faces.append(f+nv);owners.extend([ids[o.name]]*len(f));nv+=len(v)
        owner=np.array(owners,dtype=np.uint16)
        bv=BVHTree.FromPolygons(np.vstack(pts).tolist(),np.vstack(faces).tolist(),all_triangles=True)
        a=np.zeros((H,W),dtype='uint16');right,up,back=R.T
        start=center+back+width*(-.5+.5/W)*right+width*(H/2-.5)/W*up
        rv=Vector(width/W*right);uv=Vector(-width/W*up);base=Vector(start);dr=-eye
        for y in range(H):
            p=base+y*uv
            for x in range(W):
                z=bv.ray_cast(p,dr,3.)[2]
                if z is not None:a[y,x]=owner[z]
                p+=rv
        maps[label]=a
    control['Rozpad']=1.;control.update_tag();bpy.context.view_layer.update()
    capture('rozpad',objs,(.48,-1.64,.52))
    control['Rozpad']=0.;control.update_tag();bpy.context.view_layer.update()
    def subset(nums):return [o for o in objs if o['Artikl'] in nums]
    capture('clona',subset({'048','028','029','030','031'}),(-.32,-1.52,.40))
    capture('kapsa',subset({'034','037','038','041','042','044'}),(-1,-.60,.32))
    capture('panev',subset({'045','046','047','REF-PANEV'}),(.26,-1.64,.52),subset({'046','047'}))
    np.savez_compressed(D/'.pracovni/objekty-rozpadu.npz',**maps)
    detail=[]
    for o in objs:
        row={'id':ids[o.name],'object':o.name,'article':o['Artikl'],'variant':o['Varianta']}
        for view,img in maps.items():
            yy,xx=np.where(img==ids[o.name])
            if not len(xx):continue
            mid=np.array([xx.mean(),yy.mean()]);j=np.argmin((xx-mid[0])**2+(yy-mid[1])**2)
            row[view]={'px':len(xx),'bod':[int(xx[j]),int(yy[j])],'box':[int(xx.min()),int(yy.min()),int(xx.max()),int(yy.max())]}
        detail.append(row)
    dump(D/'objekty-rozpadu.json',{'sha256':report['new_sha'],'raster':[W,H],'objects':detail})
    assert digest(OUT/'sestava.blend')==report['new_sha']
if __name__=='__main__':main()
