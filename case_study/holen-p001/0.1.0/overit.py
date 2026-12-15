"""Independent read-back of components, source coordinates, motion and selected rigid clearances."""
import bpy,bmesh,numpy as np,sys,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D));sys.dont_write_bytecode=True
from katalog import *
from model import closed,shape,digest
meta=json.loads((D/'data.json').read_text(encoding='utf8'));tested=[]
for a in meta['article']:
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/a['file']));ob,=bpy.context.scene.objects;i=a['i']
    assert ob['Artikl']==i and ob['Varianta']==a['k'] and ob['Revize']==REV
    v,f=shape(ob);assert np.allclose(np.ptp(v,axis=0),a['size'],atol=.0002);assert closed(ob)==(0,34 if i=='023' else 1),(i,a['k'],closed(ob));tested.append(a['file'])
def setprop(o,key,v):
    o[key]=v;o.update_tag();bpy.context.view_layer.update()
angles=(0,45,90);source={};diff={};meta030={p['source'][0]:p['source'] for p in meta['pieces'] if p['i']=='030'}
bpy.ops.wm.open_mainfile(filepath=str(S08));s=bpy.context.scene;c=next(o for o in s.objects if o.name.startswith('P001 | ruční'))
for q in angles:
    for side in ('X+','X−'):setprop(c,side+' Koleno °',float(q))
    for p in meta['pieces']:
        for nm in p['source']:source[q,nm]=shape(s.objects[nm])[0]
    for o in s.objects:
        if o.name.startswith('S08 ') and 'Pouzdro | vedení' in o.name:source[q,o.name]=shape(o)[0]
bpy.ops.wm.open_mainfile(filepath=str(MOUNT/'sestava.blend'));s=bpy.context.scene;ctrl=next(o for o in s.objects if 'Rozpad' in o)
obs=[o for o in s.objects if o.type=='MESH'];assert len(obs)==238,(len(obs),168+2*33+4)
for q in angles:
    setprop(ctrl,'Koleno °',float(q));ds=[];bounds=[]
    for o in obs:
        i=o['Artikl'];nm=o['Zdroj'];v,_=shape(o)
        if i=='REF':continue
        if i=='030':
            uv=np.vstack([source[q,n] for n in meta030[nm]]);bounds.append(max(np.abs(v.min(0)-uv.min(0)).max(),np.abs(v.max(0)-uv.max(0)).max()))
        else:ds.append(np.linalg.norm(v-source[q,nm],axis=1).max())
    diff[str(q)]={'primy_rozdil_vrcholu_max_mm':round(float(max(ds)),6),'sroub_clony_rozdil_obalky_max_mm':round(float(max(bounds)),6)}
    assert max(ds)<.002 and max(bounds)<.005,(q,max(ds),max(bounds))
setprop(ctrl,'Koleno °',0.);base={o.name:shape(o)[0].mean(0) for o in obs};setprop(ctrl,'Rozpad',1.)
dis={o.name:round(float(np.linalg.norm(shape(o)[0].mean(0)-base[o.name])),3) for o in obs}
assert all(d>.05 or s.objects[n]['Artikl']=='013' for n,d in dis.items())
setprop(ctrl,'Rozpad',0.)
def tree(o):
    v,f=shape(o);return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
checks={}
for side in ('X+','X−'):
    def ob(i,token=None):return next(o for o in obs if o['Artikl']==i and side in o.name and (token is None or token in o.name))
    pairs=[('nosník–clona',ob('013'),ob('027')),('nosník–lem čela',ob('013'),ob('031')),('nosník–vratný lem',ob('013'),ob('035')),('nosník–vnější kroužek',ob('013'),ob('023','vnější')),('překryv–lem',ob('032'),ob('031')),('překryv–clona',ob('032'),ob('027')),('překryv–zadní kapsa',ob('032'),ob('034')),('nosník–pevný protikus včetně dorazů',ob('013'),ob('REF'))]
    checks[side]={n:[] for n,a,b in pairs}
    for ang in range(0,91,5):
        setprop(ctrl,'Koleno °',float(ang));trees={o.name:tree(o) for _,a,b in pairs for o in (a,b)}
        for n,a,b in pairs:
            hits=trees[a.name].overlap(trees[b.name])
            if hits:checks[side][n].append({'stupne':ang,'pocet_dvojic_trojuhelniku':len(hits)})
hashes={str(p.relative_to(ROOT)):digest(p) for p in (MAIN,P001,S08)}
assert hashes==meta['hashes']
assert list(hashes.values())==['FC02590C1718942B1A1F0EDF4CA1B76BDFC56373FD4B540E9644AA4B32F0CF92','707D02BB94B050F2EAA226838BE7844FE03D6D70B5147871D11110CFB81172AE','020FF3E2837A8B06E59D93DA7D275E117E60AC356AD4EE3D242389673412C685']
res=dict(otevrene_varianty=len(tested),objekty_montaze=len(obs),polohy_shoda=diff,rozpad_max_mm=max(dis.values()),pruseciky_vybranych_dvojic=checks,sha256=hashes)
(D/'overeni.json').write_text(json.dumps(res,ensure_ascii=False,indent=1),encoding='utf8')
print(json.dumps(res,ensure_ascii=True))
