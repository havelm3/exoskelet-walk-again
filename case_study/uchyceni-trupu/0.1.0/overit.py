"""Reopen all catalog shapes and compare assembly poses and interface against the source scene."""
import sys
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from sestavit import *
def setctl(c,key,v):
    c[key]=v;c.update_tag();bpy.context.view_layer.update()
def run():
    audit=read(D/'inventar-zdroju.json');rows=read(D/'pozice.json');art=read(D/'artikly.json')
    for src in audit.values():assert hashlib.sha256((R/src['file']).read_bytes()).hexdigest().upper()==src['sha256']
    for k,p in art.items():
        bpy.ops.wm.open_mainfile(filepath=str(R/p['model']));sc=bpy.context.scene
        assert sc.unit_settings.length_unit=='MILLIMETERS'
        o,=[o for o in sc.objects if o.type=='MESH']
        v,f=geom(o);assert o['Artikl']==p['id'] and o['Varianta']==p['variant']
        assert np.allclose(p['dimensions'],np.ptp(v,axis=0),atol=.0002),(k,np.ptp(v,axis=0))
    bpy.ops.wm.open_mainfile(filepath=str(R/audit['main']['file']));sc=bpy.context.scene;src=next(o for o in sc.objects if FLAGS[0] in o)
    for k in FLAGS:setctl(src,k,0)
    expected={}
    for k in ['neutral']+FLAGS:
        if k!='neutral':setctl(src,k,1)
        for r in rows:
            expected[k,r['position']]=np.vstack([geom(sc.objects[name])[0] for name in r['source']])
        if k!='neutral':setctl(src,k,0)
    bpy.ops.wm.open_mainfile(filepath=str(A/'sestava.blend'));sc=bpy.context.scene;c=sc.objects['006 | ovládání montáže']
    assert all(c[k]==0 for k in ['Rozpad']+DEFAULTS)
    solids=[o for o in sc.objects if 'Artikl' in o];refs=[o for o in sc.objects if 'Reference 005' in o]
    assert len(solids)==len(rows)==145 and len(refs)==12 and len([o for o in sc.objects if o.type=='MESH'])==157
    assert not bpy.data.libraries and all('telefon' not in o.name.lower() for o in sc.objects)
    bounds=[];measures={};matches={};pairs={}
    def buckles(group):
        objs=[o for o in solids if int(o['Artikl'])==group]
        lower=sorted(objs,key=lambda o:o['Zdroj'])
        from itertools import combinations
        result={}
        for a,b in combinations(lower,2):
            va,fa=geom(a);vb,fb=geom(b)
            if abs(center(va)[2]-center(vb)[2])>30:continue
            t=BVHTree.FromPolygons(vb.tolist(),fb.tolist(),all_triangles=True);u=BVHTree.FromPolygons(va.tolist(),fa.tolist(),all_triangles=True)
            result[a.name+' / '+b.name]=round(min([t.find_nearest(v)[3] for v in va]+[u.find_nearest(v)[3] for v in vb]),3)
        return result
    for k in ['neutral']+FLAGS:
        if k!='neutral':setctl(c,DEFAULTS[FLAGS.index(k)],1)
        max_err=0
        for r in rows:
            o=sc.objects[r['object']];v,f=geom(o)
            max_err=max(max_err,float(abs(v-expected[k,r['position']]).max()))
            if k=='neutral':bounds.append([v.min(0),v.max(0)])
        assert max_err<.0004,(k,max_err);matches[k]=max_err
        pairs[k]={str(i):buckles(i) for i in [77,93]}
        if k!='neutral':setctl(c,DEFAULTS[FLAGS.index(k)],0)
    setctl(c,'Rozpad',1);displacements=[float(np.linalg.norm(center(geom(sc.objects[r['object']])[0])-center(expected['neutral',r['position']]))) for r in rows]
    assert min(displacements)>20
    limits=[np.min(np.array(bounds)[:,0,:],axis=0).tolist(),np.max(np.array(bounds)[:,1,:],axis=0).tolist()]
    output=dict(positions=len(rows),variants=len(art),distinct_ids=len({r['id'] for r in rows}),refs=len(refs),bounds_mm=limits,pose_error_mm=matches,buckle_nearest_vertices_mm=pairs,exploded_min_max_mm=[min(displacements),max(displacements)],sha256=hashlib.sha256((A/'sestava.blend').read_bytes()).hexdigest().upper())
    dump(D/'overeni.json',output)
    print('KONTROLA',len(art),matches,limits,flush=True)
if __name__=='__main__':run()
