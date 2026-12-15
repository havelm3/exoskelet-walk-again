"""Read back the issued models and project revised axle and nut into 210 registered shoe poses."""
from pathlib import Path
import sys,json,hashlib
import bpy,bmesh,numpy as np
from mathutils.bvhtree import BVHTree
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));sys.dont_write_bytecode=True
from katalog import *
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest().upper()
def shape(o):
    m=o.data;m.calc_loop_triangles()
    v=np.empty(3*len(m.vertices),np.float32);f=np.empty(3*len(m.loop_triangles),np.int32)
    m.vertices.foreach_get('co',v);m.loop_triangles.foreach_get('vertices',f)
    return v.reshape(-1,3).astype(float),f.reshape(-1,3)
def quality(o):
    bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges)
    rest=set(bm.verts);stack=[rest.pop()]
    while stack:
        v=stack.pop()
        for e in v.link_edges:
            n=e.other_vert(v)
            if n in rest:rest.remove(n);stack.append(n)
    assert not rest;bm.free()
stat=json.loads((HERE/'mereni.json').read_text(encoding='utf8'))['dily']
sumfiles=0
for i,k in entries():
    _,d,m=paths(i,k);prev=None
    for p in (d/'model.blend',m/'model-vyrobni.blend'):
        bpy.ops.wm.open_mainfile(filepath=str(p));s=bpy.context.scene
        assert s.unit_settings.system=='METRIC';o,=s.objects
        assert o['Artikl']==i and o['Varianta']==k and o['Konstrukce']==REV
        quality(o);v,f=shape(o);assert np.allclose(np.ptp(v*1000,axis=0),stat[i+'-'+k]['size'],atol=.0002);sumfiles+=1
        if prev is None:prev=(v,f)
        else:assert o['Výrobní revize']==MREV and all(np.array_equal(a,b) for a,b in zip(prev,(v,f)))
bpy.ops.wm.open_mainfile(filepath=str(HERE/'sestava-artiklu.blend'));s=bpy.context.scene;ctrl=next(o for o in s.objects if o.type=='EMPTY')
rv={};counts={}
for o in s.objects:
    if 'Artikl' not in o:continue
    i=o['Artikl'];counts[i]=counts.get(i,0)+1
    if i in ('007','008'):rv[(i,'X−' if 'X−' in o.name else 'X+')]=shape(o)
assert len(counts)==10 and all(n==(4 if i=='006' else 2) for i,n in counts.items())
ctrl['Rozpad']=1.;ctrl.update_tag();bpy.context.view_layer.update()
for o in s.objects:
    if o.get('Artikl') in ('006','007','008','009','010','011','012'):assert abs(o.matrix_world.translation.x)>.020
f=S08/'overit.py';ctx={'__file__':str(f)};exec(f.read_text(encoding='utf-8-sig').split('res={tag:checks')[0],ctx)
pose=ctx['pose'];wm=ctx['wm'];geo=ctx['geo'];tree=ctx['tree'];s=ctx['s'];result={}
for tag,sg in [('X+',1),('X−',-1)]:
    pick=lambda n:s.objects['S08 '+tag+' | '+n]
    rail=pick('Výsuvná lišta | 5 děr a oko kotníku');foot=pick('poloha původního nášlapu')
    pose(1,2,0,tag);base=np.linalg.inv(wm(rail));shoe,sf=geo(pick('vnější STL'),np.linalg.inv(wm(foot)));shoe_tr=tree(shoe,sf)
    sfv=shoe[sf];sx=(sg*sfv[:,:,0]).max(1);sy_lo=sfv[:,:,1].min(1);sy_hi=sfv[:,:,1].max(1);sz_lo=sfv[:,:,2].min(1);sz_hi=sfv[:,:,2].max(1)
    vals={}
    for i in ('007','008'):
        vv,ff=rv[i,tag];md=1000.;hits=0;count=0
        for index in range(5):
            for ang in range(-10,11):
                pose(1,index,ang,tag);mat=np.linalg.inv(wm(foot))@wm(rail)@base
                v=1000*(vv@mat[:3,:3].T+mat[:3,3]);lo,hi=v.min(0),v.max(0)
                hit=bool(tree(v,ff).overlap(shoe_tr));hits+=int(hit);count+=1
                mask=(sy_hi>=lo[1])&(sy_lo<=hi[1])&(sz_hi>=lo[2])&(sz_lo<=hi[2])
                if mask.any():md=min(md,float((sg*v[:,0]).min()-sx[mask].max()))
        assert hits==0 and md>0,(tag,i,hits,md)
        vals[i]={'poloh':count,'pruniku_povrchu_STL':hits,'dolni_mez_odstupu_X_mm':round(md,3)}
    result[tag]=vals
files={str(p.relative_to(ROOT)):digest(p) for p in (SRC,ROOT/'product/michal-havelec-0.1.0/sestava.blend',ROOT/'design/hlavni-model/osazena-strana.blend')}
assert list(files.values())==['020FF3E2837A8B06E59D93DA7D275E117E60AC356AD4EE3D242389673412C685','707D02BB94B050F2EAA226838BE7844FE03D6D70B5147871D11110CFB81172AE','E75333A885A45A74022A6976522A6E361B3B9F1C76CC518A3C48954F5A842DE6']
r=dict(otevrene_modely=sumfiles,ks_v_sestave=counts,cep_a_matice_proti_skenu=result,sha256=files)
(HERE/'overeni.json').write_text(json.dumps(r,indent=2,ensure_ascii=False),encoding='utf8')
print(json.dumps(r,ensure_ascii=True))

