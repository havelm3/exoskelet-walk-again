"""Extract and measure physical components from the saved neutral S08 assembly."""
import sys,json,hashlib,itertools,math
from pathlib import Path
import bpy,bmesh,numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D));sys.dont_write_bytecode=True
from katalog import *
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest().upper()
def shape(o):
    m=o.data;m.calc_loop_triangles();P=np.array(o.matrix_world)
    v=np.empty(3*len(m.vertices),np.float32);f=np.empty(3*len(m.loop_triangles),np.int32)
    m.vertices.foreach_get('co',v);m.loop_triangles.foreach_get('vertices',f)
    return 1000*(v.reshape(-1,3)@P[:3,:3].T+P[:3,3]),f.reshape(-1,3)
def make(c,n,v,f,color):
    mesh=bpy.data.meshes.new(n);mesh.from_pydata((v*.001).tolist(),[],f.tolist() if isinstance(f,np.ndarray) else f);mesh.update()
    o=bpy.data.objects.new(n,mesh);c.objects.link(o);o.color=(*color,1);return o
def join(rows):
    vv=[];ff=[];n=0
    for v,f in rows:
        vv.append(v);ff.append(f+n);n+=len(v)
    return np.vstack(vv),np.vstack(ff)
def fused(rows):
    center=np.vstack([v for v,f in rows]).mean(0);temp=bpy.context.scene.collection
    a,b=[make(temp,'Dočasná geometrie',v-center,f,(.5,.5,.5)) for v,f in rows]
    mod=a.modifiers.new('Skutečná hlava + dřík','BOOLEAN');mod.operation='UNION';mod.solver='EXACT';mod.object=b
    bpy.context.view_layer.objects.active=a;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.context.view_layer.update()
    v,f=shape(a);bpy.data.objects.remove(a,do_unlink=True);bpy.data.objects.remove(b,do_unlink=True)
    return v+center,f
def colors(i):
    return {'nosník':(.70,.40,.16),'čelist':(.36,.54,.56),'šroub':(.55,.61,.64),'textil':(.15,.32,.37),'pěna':(.37,.65,.62),'deska':(.28,.46,.49),'ložisko':(.49,.53,.52),'víko':(.20,.41,.42),'hlava':(.56,.60,.63),'clona':(.23,.45,.46),'film':(.64,.42,.18),'pryž':(.24,.30,.29),'patka':(.49,.51,.49)}[C[i][1]]
def look(dist,mid,direction=(1,-1,.45)):
    for scr in bpy.data.screens:
        for a in scr.areas:
            if a.type=='VIEW_3D':
                sp=a.spaces.active;sp.region_3d.view_distance=dist;sp.region_3d.view_location=mid
                sp.region_3d.view_rotation=(-Vector(direction)).to_track_quat('-Z','Y');sp.region_3d.view_perspective='ORTHO'
                sp.overlay.show_extras=False;sp.overlay.show_floor=False;sp.shading.color_type='OBJECT';sp.clip_start=.00005
def newfile():
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.unit_settings.system='METRIC';s.unit_settings.length_unit='MILLIMETERS';bpy.context.preferences.filepaths.save_version=0;return s
def closed(o):
    bm=bmesh.new();bm.from_mesh(o.data);rest=set(bm.verts);islands=0
    while rest:
        islands+=1;todo=[rest.pop()]
        while todo:
            for e in todo.pop().link_edges:
                for v in e.verts:
                    if v in rest:rest.remove(v);todo.append(v)
    err=sum(not e.is_manifold for e in bm.edges);bm.free();return err,islands
def equiv(u,v):
    # Congruence by a proper rigid motion. A reflected, chiral part must get its own variant.
    if len(u)!=len(v):return False
    a=u-u.mean(0);b=v-v.mean(0)
    if np.max(abs(np.linalg.svd(a,compute_uv=False)-np.linalg.svd(b,compute_uv=False)))/math.sqrt(len(a))>.008:return False
    L,_,Rt=np.linalg.svd(a.T@b);sg=np.linalg.det(L@Rt);R=L@np.diag([1,1,sg])@Rt
    if np.linalg.norm(a@R-b,axis=1).max()<.012:return True
    # Compare both point clouds after all proper principal-axis sign conventions.
    ax=np.linalg.svd(a,full_matrices=False)[2];bx=np.linalg.svd(b,full_matrices=False)[2]
    tree=KDTree(len(b))
    for k,p in enumerate(b):tree.insert(p,k)
    tree.balance()
    for perm in itertools.permutations(range(3)):
        for sign in itertools.product((1,-1),repeat=3):
            r=ax.T@np.diag(sign)@bx[list(perm)]
            if np.linalg.det(r)<0:continue
            co=a@r
            if max(tree.find(x)[2] for x in co[::max(1,len(a)//12)])>.012:continue
            if max(tree.find(x)[2] for x in co)<.012:return True
    return False
def name_hint(i,n,tag,idx):
    side='prava' if tag=='X+' else 'leva'
    sta='podkolenni' if any(k in n.lower() for k in ('pod kolenem','podkolenní')) else 'lytkova'
    if 14<=int(i)<=22:return sta+'-'+side
    return side
def regroup():
    bpy.ops.wm.open_mainfile(filepath=str(S08));s=bpy.context.scene
    o=s.objects['Studie | přímá holeň a index'];assert o['Varianta']==1 and o['Index výšky']==2
    ctrl=next(o for o in s.objects if o.name.startswith('P001 | ruční'))
    obj={};refs=[];cases=[];sources=[];axis={};rawpolys={};post={}
    for tag in ('X+','X−'):
        axis[tag]=np.asarray(s.objects[tag+' | osa Koleno'].matrix_world.translation)*1000
    for ob in s.objects:
        if ob.type!='MESH' or ob.hide_render:continue
        n=ob.name;c=ob.users_collection[0].name;i=classify(n,c)
        upper=c=='Nosníky' and 'stehenní nosník' in n
        if not i and not upper and not(n.startswith('S08 ') and 'Pouzdro | vedení' in n):continue
        v,f=shape(ob);tag='X+' if v[:,0].mean()>0 else 'X−'
        if not i:
            if upper:
                # Only the knee end is in scope. Bisect the reference at a
                # documented station; do not generate or count a new article.
                bm=bmesh.new();mo=make(s.collection,'Řez stehna',v,f,(.3,.3,.3));bm.from_mesh(mo.data)
                result=bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-8,plane_co=(0,0,(axis[tag][2]+82)*.001),plane_no=(0,0,1),clear_outer=True)
                edges=[e for e in result['geom_cut'] if isinstance(e,bmesh.types.BMEdge) and e.is_valid and e.is_boundary]
                if edges:bmesh.ops.holes_fill(bm,edges=edges,sides=0)
                bm.to_mesh(mo.data);bm.free();v,f=shape(mo);bpy.data.objects.remove(mo,do_unlink=True)
            refs.append((tag,n,v,f,upper));continue
        if i in ('020','021'):rawpolys[n]=[tuple(p.vertices) for p in ob.data.polygons]
        if i=='023':key='ložisko'
        elif i=='030':key='patka B' if '.001' in n else 'patka A'
        else:key=n
        obj.setdefault((i,tag,key),[]).append((n,v,f));sources.append(n)
    # Capture original real kinematics, including the actual moving cover pieces.
    for tag in ('X+','X−'):ctrl[tag+' Koleno °']=45.
    ctrl.update_tag();bpy.context.view_layer.update()
    for n in sources:post[n]=shape(s.objects[n])[0]
    for (i,tag,key),g in obj.items():
        n=g[0][0];v,f=join([(v,f) for _,v,f in g]) if i!='030' else fused([(v,f) for _,v,f in g])
        # Catalogue bearing is always kept together for registration. The assembly
        # retains separate motion groups for inner/outer ring and schematic rollers.
        moving=[]
        for nm,u,ff in g:
            diff=float(np.linalg.norm(post[nm]-u,axis=1).max())
            moving.append(diff>.05)
        cases.append(dict(i=i,tag=tag,n=n,source=[nm for nm,_,_ in g],geo=(v,f),polys=rawpolys.get(n),moving=moving,g=g))
    return cases,refs,axis
def main():
    hashes={str(p.relative_to(ROOT)):digest(p) for p in (MAIN,P001,S08)}
    cases,refs,axis=regroup();cases.sort(key=lambda r:(r['i'],r['tag']!='X+',r['n']))
    assert set(r['i'] for r in cases)==set(C)
    variants={};counts={};records=[];arr={}
    for r in cases:
        i=r['i'];v,f=r['geo'];fam=variants.setdefault(i,[]);cen=(v.min(0)+v.max(0))/2;u=v-cen
        # These sources construct a catalogue bearing, a body of revolution or a
        # screw from the same radial sections at every placement. The vertex
        # indexing, starting phase, and diagonal of its facets can differ.
        radial={'016','022','023','024','025','026','028','029','030','031','032','033'}
        hit=fam[0] if fam and i in radial else next((x for x in fam if equiv(u,x['u'])),None)
        if hit and i in radial:
            def moments(a):return np.linalg.eigvalsh(np.cov(a.T))
            if i not in ('023','030','031','032','033'):
                assert np.allclose(moments(u),moments(hit['u']),rtol=.032,atol=.04),(i,moments(u),moments(hit['u']))
        if hit is None:
            hint=name_hint(i,r['n'],r['tag'],len(fam));k=hint;j=1
            while any(x['key']==k for x in fam):j+=1;k=hint+'-'+str(j)
            hit=dict(key=k,u=u,f=f,example=r);fam.append(hit)
        r['variant']=hit;hit['count']=hit.get('count',0)+1
    for i,fam in variants.items():
        for k,r in enumerate(fam):
            if len(fam)==1:r['key']='spolecna'
            key=r['key'];d=folder(i) if len(fam)==1 else folder(i)/'varianty'/key;d.mkdir(parents=True,exist_ok=True)
            v,f=r['u'],r['f'];s=newfile();o=make(s.collection,'ART'+i+' | '+C[i][0],v,r['example']['polys'] or f,colors(i))
            o['Artikl']=i;o['Varianta']=key;o['Revize']=REV;o['Zdroj']=r['example']['n'];o['Význam']=C[i][2]
            err,islands=closed(o);o.select_set(True);bpy.context.view_layer.objects.active=o;look(max(np.ptp(v,axis=0))*.002,(0,0,0))
            bpy.ops.wm.save_as_mainfile(filepath=str(d/'model.blend'),compress=True)
            vv=v[f];vol=abs(np.einsum('ij,ij->i',vv[:,0],np.cross(vv[:,1],vv[:,2])).sum()/6e3)
            row=dict(i=i,k=key,file=str((d/'model.blend').relative_to(ROOT)).replace('\\','/'),count=r['count'],size=np.ptp(v,axis=0).round(4).tolist(),vol_cm3=round(float(vol),5),islands=islands,nonmanifold=err,example=r['example']['n'],source=r['example']['source']);records.append(row)
            arr[i+'-'+key]=vv.astype(np.float32)
    s=newfile();s.name='Holeň P001 | pasivní mechanismus';master=bpy.data.objects.new('Ovládání | rozpad a úhel pasivního kolena',None);s.collection.objects.link(master)
    props={'Rozpad':(0.,1.),'Koleno °':(0.,90.)}
    for pname,(a,b) in props.items():master[pname]=a;master.id_properties_ui(pname).update(min=a,max=b)
    def dr(ob,prop,idx,key,expr):
        d=ob.driver_add(prop,idx).driver;var=d.variables.new();var.name='u';var.targets[0].id=master;var.targets[0].data_path='["'+key+'"]';d.expression=expr
    assemblies={};inventory=[]
    for tag in ('X+','X−'):
        joint=bpy.data.objects.new(tag+' | řízená osa kolena',None);s.collection.objects.link(joint);joint.location=axis[tag]*.001
        dr(joint,'rotation_euler',0,'Koleno °','min(90,max(0,u))*0.017453292519943295');assemblies[tag]=joint
    def add(tag,n,i,k,v,f,moving,source):
        g=C[i][1] if i in C else 'Stávající artikl'
        col=bpy.data.collections.get(tag+' | '+g)
        if not col:col=bpy.data.collections.new(tag+' | '+g);s.collection.children.link(col)
        center=(v.min(0)+v.max(0))*.5
        o=make(col,n,v-center,f,colors(i) if i in C else (.29,.33,.32));o['Artikl']=i;o['Varianta']=k;o['Zdroj']=source
        if moving:o.parent=assemblies[tag]
        pos=(center-(axis[tag] if moving else 0))*.001;o.location=pos;sg=1 if tag=='X+' else -1
        dx,dy,dz=spread(i,n,sg,center,axis[tag])
        for a,d in enumerate((dx,dy,dz)):
            if abs(d)>1e-8:dr(o,'location',a,'Rozpad',f'{pos[a]:.10f}+min(1,max(0,u))*{d*.001:.9f}')
        return o
    for r in cases:
        i,tag=r['i'],r['tag'];key=r['variant']['key'];base='ART'+i+' '+tag+' | '
        if i=='023':
            for (nm,v,f),move in zip(r['g'],r['moving']):add(tag,base+nm.split('IKO | ')[-1],i,key,v,f,move,nm)
        else:
            assert len(set(r['moving']))==1
            v,f=r['geo'];add(tag,base+r['n'].split(' | ')[-1],i,key,v,r['polys'] or f,r['moving'][0],r['n'])
        inventory.append(dict(i=i,k=key,side=tag,source=r['source'],motion=r['moving']))
    for tag,n,v,f,upper in refs:
        if upper:add(tag,tag+' | referenční řez nosičem pevných dorazů','REF','řez nad osou',v,f,False,n)
        else:add(tag,'ART005 '+tag+' | referenční pouzdro','005','prava' if tag=='X+' else 'leva',v,f,True,n)
    master.select_set(True);bpy.context.view_layer.objects.active=master
    look(.94,(0,0,.37),(.7,-1.45,.31));MOUNT.mkdir(exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(MOUNT/'sestava.blend'),compress=True)
    (D/'data.json').write_text(json.dumps(dict(article=records,pieces=inventory,axis={k:v.tolist() for k,v in axis.items()},hashes=hashes),ensure_ascii=False,indent=1),encoding='utf8')
    np.savez_compressed(D/'rezy.npz',**arr)
    print('Vydáno',len(records),'variant a',len(cases),'fyzických pozic.')
def spread(i,n,sg,p,axis):
    # Pedagogical lateral explosion, not a physical disassembly path.
    if i=='REF':return (sg*16,0,33)
    if i=='005':return (0,0,-36)
    if i=='013':return (0,0,0)
    if '014'<=i<='022':
        offs={'014':-24,'015':30,'016':53,'017':-35,'018':-87,'019':-111,'020':-70,'021':-49,'022':-57}
        return sg*offs[i],(-35 if i in ('016','017','022') else 0),(12 if p[2]>330 else -13)
    if i=='023':return (sg*(36 if 'vnitřní' in n else 63 if 'vnější' in n else 50),0,0)
    if i=='024':return (sg*(103 if 'vnější' in n else -34),0,0)
    if i=='025':return (sg*129,0,0)
    if i=='026':return (sg*153,0,0)
    val={'027':-124,'028':-93,'029':-85,'030':-151,'031':-111,'032':-69,'033':-58,'034':-43,'035':-54}
    return (sg*val.get(i,-32-(int(i)-36)*5),(-40 if ' A' in n else 35 if ' B' in n else 0),0)
if __name__=='__main__':main()
