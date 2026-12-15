"""Section each hip hole on its own source mesh, measured along the actual fastener axis."""
import sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from spolecne import *
import bpy,numpy as np
sys.path.insert(0,str(KNEE/'0.2.0'))
from merit import tree,intersects
from model import shape,digest

def read():
    assert digest(SRC)==SRC_SHA
    bpy.ops.wm.open_mainfile(filepath=str(SRC))
    sc=bpy.context.scene
    result=[]
    for tag,sg in [('X+',1),('X−',-1)]:
        axis=np.array(sc.objects[tag+' | osa Kyčel'].matrix_world.translation)*1000
        parts={}
        for obj in sc.objects:
            if obj.type!='MESH':continue
            n=obj.name
            ident=art_id(n,obj.users_collection[0].name)
            if ident is None or (np.mean(shape(obj)[0][:,0])>0)!=(sg==1):continue
            parts.setdefault(ident,[]).append(obj)
        hosts={'pevny':parts['045'][0],'pohyblivy':parts['REF-STEHNO'][0],'viko':parts['025'][0]}
        hosts['vnejsi']=next(o for o in parts['023'] if 'IKO pevný' in o.name)
        hosts['vnitrni']=next(o for o in parts['023'] if 'IKO otočný' in o.name)
        trees={key:tree(o) for key,o in hosts.items()}
        for obj in parts['024']+parts['026']:
            v,_=shape(obj);center=(v.min(0)+v.max(0))/2;u=max((v[:,0]-axis[0])*sg)
            radial=center-axis;radial[0]=0;pcd=np.linalg.norm(radial)*2;radial/=pcd/2
            key=min((65,73.5,105),key=lambda d:abs(pcd-d));assert abs(pcd-key)<.003
            link={65:('pohyblivy','vnitrni'),105:('vnejsi','pevny'),73.5:('pevny','viko')}[key]
            def trace(which,r):
                start=np.array([axis[0]-sg*10,center[1],center[2]])+radial*r
                return [round(float((v[0]-axis[0])*sg),3) for v in intersects(trees[which],start,[sg,0,0])]
            rad=2.4 if key==73.5 else 3.55
            profile={k:{str(r):trace(k,r) for r in (0.,rad)} for k in link}
            positions=[profile[k][str(rad)] for k in link]
            # Select the material interval adjacent to the screw; the pelvic carrier may have more branches.
            shell=next((x for x in zip(positions[0][::2],positions[0][1::2]) if abs(x[0]-u)<.008),None)
            assert shell is not None,(tag,key,positions,u)
            mate=next(x for x in zip(positions[1][::2],positions[1][1::2]) if abs(x[0]-shell[1])<.009)
            end=mate[1]
            for edge in profile[link[1]]['0.0']:
                if mate[0]+.02<edge<end:end=edge
            length={65:12.,105:16.,73.5:8.}[key]
            engagement=u+length-mate[0];margin=end-(u+length)
            assert engagement>0 and margin>.45,(tag,key,positions,margin)
            result.append(dict(name=obj.name,side=tag,pitcheddiameter=key,axis=axis.tolist(),seat=[float(axis[0]+sg*u),float(center[1]),float(center[2])],profiles=profile,stack=round(float(shell[1]-u),3),engagement=round(float(engagement),3),reserve=round(float(margin),3),length=length))
    assert len(result)==48
    dump(D/'rastry.json',result)
    for k in [65,105,73.5]:
        r=next(r for r in result if r['pitcheddiameter']==k)
        print(k,r['stack'],r['engagement'],r['reserve'])
if __name__=='__main__':read()
