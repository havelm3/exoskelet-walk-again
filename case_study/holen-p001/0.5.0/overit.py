import bpy,sys,numpy as np,hashlib,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));sys.dont_write_bytecode=True
from rozdelit import D,SRC,FILES,MAIN,P001,SIGNATURE,id_,side,digest
def snapshot(path):
    bpy.ops.wm.open_mainfile(filepath=str(path));s=bpy.context.scene
    control=next(o for o in s.objects if 'Rozpad' in o);assert control['Rozpad']==control['Koleno °']==0
    objs={o.name:o for o in s.objects if o.type=='MESH'};local={};states={}
    for name,obj in objs.items():
        m=obj.data
        v=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',v)
        loops=np.empty(len(m.loops),np.int32);m.loops.foreach_get('vertex_index',loops);counts=np.empty(len(m.polygons),np.int32);m.polygons.foreach_get('loop_total',counts)
        local[name]=(id_(obj),obj.get('Varianta'),obj.get('Zdroj'),hashlib.sha256(v.tobytes()+loops.tobytes()+counts.tobytes()).hexdigest())
    for q,r in [(q,0.) for q in range(0,91,5)]+[(0,.5),(0,1.),(45,.5),(90,1.)]:
        control['Koleno °']=float(q);control['Rozpad']=r;control.update_tag();bpy.context.view_layer.update()
        for name,obj in objs.items():states[(name,q,r)]=np.array(obj.matrix_world)
    return local,states
ref,refstates=snapshot(SRC);allitems=set();result={}
for key,path in FILES.items():
    local,states=snapshot(path);assert not allitems.intersection(local);allitems.update(local)
    assert len(bpy.data.meshes)==len({o.data for o in bpy.context.scene.objects if o.type=='MESH'})
    for name,(article,var,orig,h) in local.items():
        assert local[name]==ref[name]
        if key=='002':assert not '014'<=article<='022',name
        else:
            assert '014'<=article<='022'
            if var!='spolecna':assert ('podkolenni' if key=='003' else 'lytkova') in var,(name,var)
            o=bpy.context.scene.objects[name]
            assert o.parent and 'řízená osa kolena' in o.parent.name,(name,o.parent)
    err=max(float(abs(m-refstates[k]).max()) for k,m in states.items());assert err<1e-8,err
    result[key]=dict(site=len(local),poloh=23,porovnane_transformace=len(states),max_abs_odchylka_matice=err,sha256=digest(path))
assert allitems==set(ref)
assert digest(SRC)==SIGNATURE and digest(MAIN)=='FC02590C1718942B1A1F0EDF4CA1B76BDFC56373FD4B540E9644AA4B32F0CF92' and digest(P001)=='707D02BB94B050F2EAA226838BE7844FE03D6D70B5147871D11110CFB81172AE'
result['vstup']=dict(site=len(ref),sha256=SIGNATURE,hlavni_sha256=digest(MAIN),osobni_sha256=digest(P001))
(D/'overeni.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8');print(result)
