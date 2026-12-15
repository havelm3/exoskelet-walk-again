"""Extract the neutral physical assembly and independent, source-sampled service configurations."""
from pathlib import Path
import sys,math,re,hashlib
from collections import defaultdict
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D));sys.dont_write_bytecode=True
from dily_trupu import *
FLAGS=['Rozepnout trupové pásy','Rozepnout bederní pás','Sejmout zádové výstelky']
DEFAULTS=['Trup otevřít','Bederní pás otevřít','Vyjmout bederní výstelky']
def geom(o):
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh()
    arr=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',arr);a=arr.reshape((-1,3))
    mat=np.array(e.matrix_world);v=(a@mat[:3,:3].T+mat[:3,3])*1000
    m.calc_loop_triangles();ff=np.empty(3*len(m.loop_triangles),np.int32);m.loop_triangles.foreach_get('vertices',ff);e.to_mesh_clear()
    return v,ff.reshape(-1,3)
def center(v):return (v.min(0)+v.max(0))/2
def ray_x(v,f,y,z):
    tree=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True);x=float(v[:,0].min())-2
    pts=[]
    for j in range(18):
        p=tree.ray_cast(Vector((x,y,z)),Vector((1,0,0)),800)[0]
        if p is None:break
        pts.append(float(p.x));x=float(p.x)+.004
    return pts
def obj(name,v,f,col,shade):
    me=bpy.data.meshes.new(name);me.from_pydata((v/1000).tolist(),[],f.tolist());me.update()
    o=bpy.data.objects.new(name,me);col.objects.link(o);o.color=shade
    return o
def env(sc,name):
    v=bpy.data.objects.new(name,None);sc.collection.objects.link(v);v.empty_display_type='PLAIN_AXES';v.empty_display_size=.01
    return v
def drive(target,channel,ctl,key,amount=1.,axis=-1):
    f=target.driver_add(channel,axis) if axis>=0 else target.driver_add(channel)
    var=f.driver.variables.new();var.name='p';var.targets[0].id=ctl;var.targets[0].data_path='["'+key+'"]';f.driver.expression=f'p*{amount:.8f}'
def rgb(i):
    if i in (58,66,73,76,87):return (.24,.65,.60,1)
    if i in (59,75,77,88,90,91,92,93):return (.31,.39,.45,1)
    if i in (49,55,56,57,65,68,81,86):return (.19,.32,.38,1)
    if i in (51,52,54,63,72,79,80,85):return (.87,.61,.27,1)
    return (.53,.62,.65,1)
def study():
    from mathutils import Matrix
    (D/'.pracovni').mkdir(parents=True,exist_ok=True)
    audit=read(D/'inventar-zdroju.json')
    for src in audit.values():assert hashlib.sha256((R/src['file']).read_bytes()).hexdigest().upper()==src['sha256']
    hip=audit['kycle'];bpy.ops.wm.open_mainfile(filepath=str(R/hip['file']))
    refs={};ha={}
    for o in bpy.context.scene.objects:
        side='X+' if 'X+' in o.name else 'X−'
        if o.get('Artikl')=='REF-PANEV':ha[side]=geom(o)
        if o.get('Artikl') in ('045','046','047'):refs[o.name]=(o['Artikl'],side,*geom(o))
    bpy.ops.wm.open_mainfile(filepath=str(R/audit['main']['file']))
    sc=bpy.context.scene
    ctl=next(o for o in sc.objects if 'Rozepnout trupové pásy' in o)
    for k in FLAGS:
        assert k in ctl;ctl[k]=0
    ctl.update_tag();bpy.context.view_layer.update()
    grouped=defaultdict(list)
    for o in sc.objects:
        if o.type not in ('MESH','CURVE') or o.hide_render:continue
        matched=classify(o.name)
        if matched:grouped[matched].append(o.name)
    records=[];states={}
    for (i,key),ns in sorted(grouped.items()):
        arr=[];fs=[];n=0
        for name in ns:
            vv,ff=geom(sc.objects[name]);arr.append(vv);fs.append(ff+n);n+=len(vv)
        v=np.vstack(arr);f=np.vstack(fs)
        records.append(dict(i=str(i),key=key,names=ns,v=v,f=f,c=center(v),poses={}))
    corrections={};holes=[]
    for rr in (r for r in records if r['i']=='49'):
        side='X+' if 'X+' in rr['key'] else 'X−';sg=1 if side=='X+' else -1
        for y in (25.,39.):
            for z in (923.,933.):
                mc=ray_x(rr['v'],rr['f'],y,z);hc=ray_x(*ha[side],y,z+106.)
                mt=ray_x(rr['v'],rr['f'],y+3,z);ht=ray_x(*ha[side],y+3,z+106.)
                assert len(mt)==len(ht)==2 and not mc and not hc,(side,y,z,mt,ht,mc,hc)
                offset=np.array(mt)-ht
                assert abs(offset[0]-offset[1])<.001
                x=float(np.mean(offset));corrections[side]=np.array([x,0.,-106.])
                assert abs(mt[1]-mt[0]-6)<.002
                holes.append(dict(side=side,y=y,z=z,os_pruchozi=True,tloustka_mm=round(mt[1]-mt[0],4),posun_005_mm=corrections[side].tolist()))
    for flag in FLAGS:
        ctl[flag]=1.;ctl.update_tag();bpy.context.view_layer.update()
        for rr in records:
            pose=np.vstack([geom(sc.objects[name])[0] for name in rr['names']]);delta=np.abs(pose-rr['v']).max()
            if delta>.004:rr['poses'][flag]=pose
        ctl[flag]=0.;ctl.update_tag();bpy.context.view_layer.update()
    # Group only congruent, same-index parts, preserving chirality; variants can coexist.
    byid=defaultdict(list)
    for rr in records:
        i=rr['i'];v=rr['v'];f=rr['f'];local=v-rr['c']
        ref=None
        for pr in byid[i]:
            uv=pr['v']-pr['c']
            if uv.shape!=local.shape or not np.array_equal(f,pr['f']):continue
            u,s,w=np.linalg.svd((uv-uv.mean(0)).T@(local-local.mean(0)));rot=u@w
            if np.linalg.det(rot)<0:u[:,-1]*=-1;rot=u@w
            if np.max(abs((uv-uv.mean(0))@rot-(local-local.mean(0))))<.003:ref=pr;break
        if ref is None:
            rr['variant']='tvar-'+str(len(byid[i])+1).zfill(2);byid[i].append(rr);ref=rr
        rr['variant']=ref['variant']
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.unit_settings.system='METRIC'
    sc.unit_settings.length_unit='MILLIMETERS';bpy.context.preferences.filepaths.save_version=0
    ctl=env(sc,'006 | ovládání montáže')
    for key in ['Rozpad']+DEFAULTS:
        ctl[key]=0.;ctl.id_properties_ui(key).update(min=0.,max=1.,soft_min=0.,soft_max=1.)
    groups={};exports={};rows=[];tri={};master_positions={};states={};tosave=[]
    for idx,rr in enumerate(records):
        i=rr['i'];n,g,host,fix,state=T[i];cid=i.zfill(3)
        if g not in groups:groups[g]=bpy.data.collections.new(g);sc.collection.children.link(groups[g])
        path=R/'completation'/(cid+'_'+slug(n))
        variant=rr['variant'] if len(byid[i])>1 else 'spolecna'
        if len(byid[i])>1:path=path/'varianty'/variant
        p=rr['c'];v=rr['v'];f=rr['f'];ident=f'ART{cid} / {idx+1:03} / {n}'
        ob=obj(ident,v-p,f,groups[g],rgb(int(i)));ob.location=Vector(p)/1000
        ob['Artikl']=cid;ob['Varianta']=variant;ob['Revize']='0.1.0';ob['Pozice']=idx+1
        ob['Zdroj']=' + '.join(rr['names']);ob['Stav']=state
        node=env(sc,'Rozpad '+str(idx+1));ob.parent=node
        sgn=-1 if p[0]<4 else 1
        amount={'Pánev':(sgn*35,16,-75),'Rám':(sgn*43,120,0),'Štít':(sgn*36,76,85),'Opěrka':(sgn*42,0,30),'Trupové pásy':(sgn*85,-72,35),'Bederní pás':(sgn*78,-45,-20)}[g]
        if int(i) in (51,52,54,63,72,79,80,85):amount=tuple(np.array(amount)+[sgn*20,28,8])
        for a,val in enumerate(amount):
            if val:drive(node,'location',ctl,'Rozpad',val/1000,a)
        if rr['poses']:
            ob.shape_key_add(name='Složeno')
            for flag,pose in rr['poses'].items():
                label=DEFAULTS[FLAGS.index(flag)];k=ob.shape_key_add(name=label)
                k.data.foreach_set('co',((pose-p)/1000).astype(np.float32).ravel());drive(k,'value',ctl,label)
        tag=cid+'-'+variant
        dir=path
        if tag not in exports:
            dir.mkdir(exist_ok=True,parents=True);tosave.append((dir,cid,n,v-p,f,variant))
            tri[tag]=(v-p)[f].astype(np.float32)
            exports[tag]=dict(id=cid,variant=variant,model=(dir/'model.blend').relative_to(R).as_posix(),dimensions=np.ptp(v,axis=0).tolist(),names=rr['names'],world=p.tolist())
        zone='střed' if abs(p[0]-4)<6 else ('X−' if sgn<0 else 'X+')
        rows.append(dict(position=idx+1,id=cid,variant=variant,name=n,strana=zone,source=rr['names'],center_mm=p.tolist(),size_mm=np.ptp(v,axis=0).tolist(),open_states=[DEFAULTS[FLAGS.index(k)] for k in rr['poses']],object=ident))
        master_positions[str(idx+1)]=v[f].astype(np.float32)
        for k,pos in rr['poses'].items():states[str(idx+1)+'-'+str(FLAGS.index(k))]=pos.astype(np.float32)
    col=bpy.data.collections.new('REF | obě rozhraní sestavy 005');sc.collection.children.link(col)
    for name,(i,side,v,f) in refs.items():
        v=v+corrections[side];p=center(v);ob=obj('REF '+i+' '+name,v-p,f,col,(.45,.52,.57,1));ob.location=Vector(p)/1000;ob['Reference 005']=True
    col.hide_render=True;col.hide_viewport=True
    for ob in sc.objects:ob.select_set(False)
    ctl.select_set(True);bpy.context.view_layer.objects.active=ctl
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                sp=area.spaces.active;sp.region_3d.view_distance=1.05;sp.region_3d.view_location=(.004,.07,1.15);sp.clip_start=.0001
                sp.region_3d.view_rotation=Vector((-.5,.95,-.22)).to_track_quat('-Z','Y');sp.shading.color_type='OBJECT';sp.overlay.show_overlays=False
    A.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(A/'sestava.blend'),compress=True)
    np.savez_compressed(D/'geometrie-pro-vykresy.npz',**tri);np.savez_compressed(D/'.pracovni'/'pozice.npz',**master_positions)
    np.savez_compressed(D/'.pracovni'/'servis.npz',**states)
    dump(D/'artikly.json',exports);dump(D/'pozice.json',rows);dump(D/'rozhrani-005.json',holes)
    for dr,cid,name,v,f,k in tosave:
        bpy.ops.wm.read_factory_settings(use_empty=True);ss=bpy.context.scene
        ss.unit_settings.system='METRIC';ss.unit_settings.length_unit='MILLIMETERS'
        single=obj('ART'+cid+' '+name,v,f,ss.collection,rgb(int(cid)))
        single['Artikl']=cid;single['Varianta']=k;single['Revize']='0.1.0'
        single.select_set(True);bpy.context.view_layer.objects.active=single
        for screen in bpy.data.screens:
            for area in screen.areas:
                if area.type=='VIEW_3D':
                    sp=area.spaces.active;sp.region_3d.view_distance=max(.01,np.ptp(v,axis=0).max()*.0023)
                    sp.region_3d.view_location=(0,0,0);sp.clip_start=.00005;sp.shading.color_type='OBJECT';sp.overlay.show_overlays=False
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(dr/'model.blend'),compress=True)
    print('VYDANO',len(records),len(byid),len(exports),holes[:1],holes[-1:],flush=True)
if __name__=='__main__':study()
