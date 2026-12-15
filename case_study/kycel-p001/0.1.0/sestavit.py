"""Publish the paired passive hip and classify actual source pieces against the existing catalogue."""
import json,sys,math,re,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from spolecne import *
import bpy,bmesh,numpy as np
from mathutils.kdtree import KDTree
from model import make,shape,closed,newfile,look,spread,join,fused,equiv,digest

def center(v):
    return (v.max(0)+v.min(0))/2

def catalogue_geometry(path):
    with bpy.data.libraries.load(str(path),link=False) as (contents,target):
        target.objects=contents.objects
    ob,=[o for o in target.objects if o.type=='MESH']
    v,f=shape(ob)
    row={'points':v,'faces':f,'path':path,'variant':ob.get('Varianta','spolecna'),'version':ob.get('Revize',ob.get('Konstrukce','0.1.0'))}
    for obj in target.objects:bpy.data.objects.remove(obj,do_unlink=True)
    return row

def congruent(a,b):
    if len(a)!=len(b):return False
    if abs(np.ptp(a[:,0])-np.ptp(b[:,0]))>.002:return False
    if equiv(a,b):return True
    # All catalogue parts use X as the bolt/joint axis. Test proper rotations for circular and sector parts
    # whose starting angle in the mesh differs, including an end-for-end installation in the other leg.
    a=a-a.mean(0);b=b-b.mean(0)
    ra=np.linalg.norm(a[:,1:],axis=1);rb=np.linalg.norm(b[:,1:],axis=1)
    if np.max(abs(np.sort(ra)-np.sort(rb)))>.015:return False
    idx=int(ra.argmax());target=KDTree(len(b))
    for j,p in enumerate(b):target.insert(p,j)
    target.balance()
    for sign in (-1,1):
        c=a*np.array([sign,sign,1]);angles=np.arctan2(c[:,2],c[:,1])
        ids=np.where((abs(rb-ra[idx])<.010)&(abs(b[:,0]-c[idx,0])<.010))[0]
        for angle in set(np.round(np.arctan2(b[ids,2],b[ids,1])-angles[idx],6)):
            u,w=math.cos(angle),math.sin(angle);v=c@np.array([[1,0,0],[0,u,w],[0,-w,u]])
            if max(target.find(p)[2] for p in v[::max(1,len(v)//16)])>.012:continue
            if max(target.find(p)[2] for p in v)<.012:return True
    return False

def cut_ref(v,f,z=None,y=None):
    obj=make(bpy.context.scene.collection,'Řez protikusu',v,f,(.3,.3,.3))
    bm=bmesh.new();bm.from_mesh(obj.data)
    normal=(0,0,-1) if z is not None else (0,1,0)
    point=(0,0,z*.001) if z is not None else (0,y*.001,0)
    cut=bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-8,plane_co=point,plane_no=normal,clear_outer=True)
    edges=[e for e in cut['geom_cut'] if isinstance(e,bmesh.types.BMEdge) and e.is_valid and e.is_boundary]
    if edges:bmesh.ops.holes_fill(bm,edges=edges,sides=0)
    bm.to_mesh(obj.data);bm.free();result=shape(obj);bpy.data.objects.remove(obj,do_unlink=True)
    return result

def source():
    assert digest(SRC)==SRC_SHA and digest(MAIN)==MAIN_SHA
    bpy.ops.wm.open_mainfile(filepath=str(SRC));s=bpy.context.scene
    axis={tag:np.array(s.objects[tag+' | osa Kyčel'].matrix_world.translation)*1000 for tag in ('X+','X−')}
    groups={}
    for obj in s.objects:
        if obj.type!='MESH' or obj.hide_render:continue
        n=obj.name;i=art_id(n,obj.users_collection[0].name)
        if not i:continue
        v,f=shape(obj);side='X+' if v[:,0].mean()>0 else 'X−'
        if i=='REF-STEHNO':v,f=cut_ref(v,f,z=axis[side][2]-88)
        if i=='REF-PANEV':v,f=cut_ref(v,f,y=100)
        key=n
        if i=='023':key='IKO'
        if i=='030':key='patka B' if '.001' in n else 'patka A'
        if i=='047':key=n.split()[-1]
        groups.setdefault((i,side,key),[]).append((n,v,f,obj.get('Článek pohybu',''),tuple(obj.color[:3])))
    ctrl=next(o for o in s.objects if o.name.startswith('P001 | ruční'))
    for side in axis:ctrl[side+' Kyčel °']=30.
    ctrl.update_tag();bpy.context.view_layer.update()
    motion={}
    for group in groups.values():
        for n,v,f,b,c in group:
            if n not in motion:
                # The parent transform is decisive even for the two cropped mesh references.
                ob=s.objects[n];origin=ob.parent.name if ob.parent else ''
                motion[n]=origin.endswith('osa Kyčel')
                if 'REF' not in (art_id(n,ob.users_collection[0].name) or ''):
                    now=shape(ob)[0]
                    assert motion[n]==(np.linalg.norm(now-v,axis=1).max()>.01),(n,origin)
    return groups,axis,motion

def install():
    groups,axis,motion=source()
    from komora import pocket
    for side in axis:
        hard=[k for k in groups if k[1]==side and k[0] in ('034','035','036','039','040','043')]
        key=next(k for k in hard if k[0]=='034')
        groups[key]=groups[key]+[g for k in hard if k!=key for g in groups.pop(k)]
    print('SOURCE',[(i,sum(1 for x,t,n in groups if i==x and t=='X+')) for i in sorted(set(i for i,s,n in groups))],flush=True)
    rasters={r['name']:r for r in json.loads((D/'rastry.json').read_text(encoding='utf8'))}
    samples={};catalogue={};physical=[];geometry={};newrows={};triangles={};sourcecheck=[]
    for i in sorted(set(k[0] for k in groups)):
        if i in NEW or i.startswith('REF'):continue
        options=[]
        for path in folder(i).rglob('model.blend'):
            if any(w in ('manufactory','kycel-prava','kycel-leva') or w.startswith('kycel-') for w in path.parts):continue
            r=catalogue_geometry(path);options.append(r)
        catalogue[i]=sorted(options,key=lambda r:('archiv' in r['path'].parts,len(r['path'].parts)))
    for (i,side,key),group in sorted(groups.items(),key=lambda x:(x[0][0],x[0][1]!='X+',x[0][2])):
        names=[g[0] for g in group];sg=1 if side=='X+' else -1
        source_id=i
        if i=='023':
            v,f=join([(v,f) for n,v,f,b,c in group]);r=next(o for o in catalogue[i] if o['variant']=='spolecna')
            assert abs(np.ptp(v[:,0])-15)<.02 and abs(np.ptp(v[:,1])-120)<.05 and len(group)==34
        elif i=='030':
            r=next(it for it in catalogue[i] if it['version']=='0.2.0')
            head=next(v for n,v,f,b,c in group if 'hlava' in n)
            u=r['points'].copy()
            # Local part zero is bbox centre. Orient the head toward the wearer.
            rad=np.linalg.norm(u[:,1:]-center(u)[1:],axis=1)
            if u[rad>2.05,0].mean()>0:u*=np.array([-1,-1,1])
            local_seat=max(u[rad>2.05,0])
            seat=sg*(axis[side][0]+sg*1.9)
            v=(u-np.array([local_seat,0,0]))*np.array([sg,sg,1])+np.array([seat*sg,*center(head)[1:]])
            f=r['faces']
        elif i in ('024','026'):
            row=rasters[names[0]];k={105:'vnejsi-m5x16',65:'vnitrni-m5x12',73.5:'spolecna'}[row['pitcheddiameter']]
            r=next(o for o in catalogue[i] if o['variant']==k and o['version']=='0.2.0')
            v=r['points']*np.array([sg,sg,1])+row['seat'];f=r['faces']
        elif i.startswith('REF'):
            n,v,f,b,c=group[0];r=None
        else:
            if i=='034':
                v,f=pocket(axis[side],sg)
            elif len(group)==1:n,v,f,b,c=group[0]
            else:
                assert i in ('047','030') and len(group)==2,(i,key)
                v,f=fused([(v,f) for n,v,f,b,c in group])
            if i=='045':
                # The triangulator emits an opposing pair of coincident zero-area triangles at a collinear edge.
                # Removing both restores two incident faces while leaving the surface and screw seats in place.
                _,index,count=np.unique(np.sort(f,axis=1),axis=0,return_inverse=True,return_counts=True)
                doubled=count[index]>1
                if doubled.any():
                    tri=v[f[doubled]]
                    assert np.max(np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1))<.001
                    f=f[~doubled]
                    used,rev=np.unique(f,return_inverse=True);f=rev.reshape(f.shape);v=v[used]
            r=next((it for it in catalogue.get(i,[]) if congruent(v,it['points'])),None)
            if r is None:
                if i=='027':
                    i='048';NEW[i]=('Čelní clona kyčelního dorazu','clona','Tělová clona se dvěma sedly pro šrouby do nalepených patek. Před vyjmutím povolit obě kotevní pozice.')
                if i=='032':
                    i='049';NEW[i]=('Rotující překryv kyčle','clona','Rotující část kuželového zakrytí usazená na prstencovém filmu na stehenním unášeči.')
                r=next((it for it in samples.get(i,[]) if congruent(v,it['points'])),None)
                if i in ('046','047') and samples.get(i):
                    r=samples[i][0]
                    expected=r['points']*np.array([sg,sg,1])
                    assert np.max(abs(np.ptp(v,axis=0)-np.ptp(expected,axis=0)))<.003
                    if i=='046':
                        # The rectangular plate and its four through-holes are invariant under a half-turn.
                        for sy in (-7,7):
                            for sz in (-5,5):
                                radius=np.linalg.norm((v-center(v))[:,1:]-[sy,sz],axis=1)
                                assert sum(abs(radius-2)<.005)>=12
                    v=expected+center(v);f=r['faces']
                if r is None:
                    station=('a' if key.endswith(' A') else 'b' if key.endswith(' B') else '')
                    k='-'.join(q for q in ['kycel',station,'prava' if sg==1 else 'leva'] if q)
                    if i in ('046','047'):k='spolecna'
                    if i=='034':k='kycel-60'
                    if any(rr['variant']==k for rr in samples.get(i,[])):raise ValueError((i,k,key))
                    path=(folder(i) if k=='spolecna' else folder(i)/'varianty'/k)/'model.blend';points=v-center(v)
                    r={'variant':k,'path':path,'points':points,'faces':f,'version':'0.1.0','new':True}
                    samples.setdefault(i,[]).append(r)
                    rr=points[f];volume=abs(float(np.einsum('ij,ij->i',rr[:,0],np.cross(rr[:,1],rr[:,2])).sum()/6000))
                    local=points-axis[side]+center(v)
                    theta=np.degrees(np.arctan2(local[:,1],-local[:,2]))
                    newrows[i,k]=dict(i=i,k=k,file=str(path.relative_to(ROOT)).replace(chr(92),'/'),size=np.ptp(points,axis=0).tolist(),vol_cm3=volume,example=names,center=center(v).tolist(),side=side,origin=axis[side].tolist(),u_minmax=sorted([float(local[:,0].min()*sg),float(local[:,0].max()*sg)]),r_minmax=[float(np.linalg.norm(local[:,1:],axis=1).min()),float(np.linalg.norm(local[:,1:],axis=1).max())],name=describe(i)[0],role=describe(i)[1],info=describe(i)[2])
                    triangles[i+'-'+k]=rr.astype(np.float32)
        if r:
            physical.append(dict(i=i,k=r['variant'],name=describe(i)[0],version=r['version'],path=str(r['path'].relative_to(ROOT)).replace(chr(92),'/'),side=side,source=names))
        var=r['variant'] if r else 'reference'
        if i=='023':
            pieces=[(n,w,ff,motion[n],c) for n,w,ff,b,c in group]
        else:
            pieces=[(names[0],v,f,motion[names[0]],group[0][-1])]
        for n,v,f,moving,color in pieces:
            geometry[n]=(i,var,side,v,f,moving,color)
    # Publish only genuinely new geometry. Earlier articles and source files stay byte-identical.
    for (i,k),record in newrows.items():
        r=next(r for r in samples[i] if r['variant']==k)
        path=r['path'];path.parent.mkdir(parents=True,exist_ok=True)
        s=newfile();obj=make(s.collection,'ART'+i+' | '+record['name'],r['points'],r['faces'],(.21,.46,.47))
        obj['Artikl']=i;obj['Varianta']=k;obj['Revize']=r['version']
        quality=closed(obj);assert quality==(0,1),(i,k,quality)
        look(max(record['size'])*.0022,(0,0,0));obj.select_set(True);bpy.context.view_layer.objects.active=obj
        bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
    s=newfile();s.name='005 | Pasivní kyčle P001'
    master=bpy.data.objects.new('Ovládání | úhel a rozpad kyčle',None);s.collection.objects.link(master)
    for prop,end in [('Rozpad',1.),('Kyčel °',60.)]:master[prop]=0.;master.id_properties_ui(prop).update(min=0.,max=end)
    def drive(obj,prop,index,key,formula):
        d=obj.driver_add(prop,index).driver;var=d.variables.new();var.name='v';var.targets[0].id=master;var.targets[0].data_path='["'+key+'"]';d.expression=formula
    bones={}
    for side,p in axis.items():
        obj=bpy.data.objects.new(side+' | osa Kyčel',None);s.collection.objects.link(obj);obj.location=p*.001
        drive(obj,'rotation_euler',0,'Kyčel °','-min(60,max(0,v))*0.017453292519943295');bones[side]=obj
    for n,(i,k,side,v,f,moving,col) in geometry.items():
        sg=1 if side=='X+' else -1
        label=side+' | '+('Protikusy' if i.startswith('REF') else 'Nosné díly' if i in ('023','024','025','026','045','046','047') else 'Kryty dorazů')
        collection=bpy.data.collections.get(label)
        if not collection:collection=bpy.data.collections.new(label);s.collection.children.link(collection)
        mid=center(v);o=make(collection,n,v-mid,f,col);o['Artikl']=i;o['Varianta']=k;o['Strana']=side;o['Zdroj']=n
        o['Pohyblivý']=moving
        if moving:o.parent=bones[side]
        location=(mid-(axis[side] if moving else 0))*.001;o.location=location
        special={'045':(0,0,0),'046':(-45*sg,0,22),'047':(85*sg,0,22),'048':(-124*sg,0,0),'049':(-69*sg,0,0),'REF-STEHNO':(0,0,-42),'REF-PANEV':(0,22,32)}
        off=special[i] if i in special else spread(i,n,sg,mid,axis[side])
        for j,delta in enumerate(off):
            if delta:drive(o,'location',j,'Rozpad',f'{location[j]:.12f}+min(1,max(0,v))*{delta*.001:.9f}')
    master.select_set(True);bpy.context.view_layer.objects.active=master
    look(.92,(.004,.032,.93),(.8,-1.7,.45))
    bpy.ops.wm.save_as_mainfile(filepath=str(MOUNT/'sestava.blend'),compress=True)
    dump(D/'dily.json',list(newrows.values()));dump(D/'soupis.json',physical)
    np.savez_compressed(D/'rezy.npz',**triangles)
    print('NEW',[(r['i'],r['k']) for r in newrows.values()],'positions',len(physical),flush=True)
if __name__=='__main__':install()
