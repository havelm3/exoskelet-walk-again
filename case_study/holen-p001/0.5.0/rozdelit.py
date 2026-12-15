"""Partition the saved 0.4.0 physical geometry by article and original cuff station."""
import json,sys,hashlib
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
D=Path(__file__).resolve().parent
sys.dont_write_bytecode=True;sys.path.insert(0,str(D.parent/'0.1.0'))
from model import digest,shape,look
from katalog import ROOT,REG,MOUNT,P001,MAIN
SRC=MOUNT/'0.4.0/sestava.blend'
SIGNATURE='10E941B28BC4E01F32BCA39584200F4D3FB1088DE0FAB4AF85CD75FC278BCEA6'
DIRS={'002':MOUNT,'003':REG/'sestava-003-podkolenni-manzeta-s08','004':REG/'sestava-004-lytkova-manzeta-s08'}
FILES={key:folder/('0.5.0' if key=='002' else '0.1.0')/'sestava.blend' for key,folder in DIRS.items()}
LABEL={'002':'Holeň a pasivní koleno','003':'Podkolenní manžeta','004':'Lýtková manžeta'}
def id_(o):return o.get('Artikl','')
def side(o):return 'X+' if 'X+' in o.name else 'X−'
def mid(o):
    p=np.asarray([o.matrix_world@Vector(b) for b in o.bound_box])*1000
    return (p.min(0)+p.max(0))/2
def assign(objects):
    centers={};rows={}
    for o in objects:
        if id_(o)=='018':
            st='003' if 'podkolenni' in o['Varianta'] else '004'
            centers[st,side(o)]=mid(o)[2]
    assert len(centers)==4
    for o in objects:
        i=id_(o);k='002';mm=mid(o)
        if '014'<=i<='022':
            tag=side(o);rank=sorted((abs(z-mm[2]),c) for (c,t),z in centers.items() if t==tag)
            assert rank[0][0]<30 and rank[1][0]>80,(o.name,rank)
            k=rank[0][1]
            if o['Varianta']!='spolecna':assert ('podkolenni' in o['Varianta'])==(k=='003')
        rows[o.name]=dict(sestava=k,art=i,strana=side(o),varianta=o.get('Varianta',''),zdroj=o.get('Zdroj',''),stred_mm=mm.round(4).tolist())
    for k in ('003','004'):
        for t in ('X+','X−'):
            per=[r['art'] for r in rows.values() if r['sestava']==k and r['strana']==t]
            assert sorted(per)==sorted(['014','015','016','016','017','017','018','019','020','021']+['022']*4)
    return rows
def build():
    if digest(SRC)!=SIGNATURE:raise ValueError('Nesouhlasí výchozí podklad 0.4.0')
    bpy.ops.wm.open_mainfile(filepath=str(SRC));rows=assign([o for o in bpy.context.scene.objects if o.type=='MESH'])
    (D/'pozice.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1),encoding='utf8')
    for key,path in FILES.items():
        bpy.ops.wm.open_mainfile(filepath=str(SRC));s=bpy.context.scene
        assert len(bpy.data.scenes)==1
        for o in list(s.objects):
            if o.type=='MESH' and rows[o.name]['sestava']!=key:bpy.data.objects.remove(o,do_unlink=True)
        for tag in ('X+','X−'):
            col=bpy.data.collections.new(tag+(' | pravá' if tag=='X+' else ' | levá'));s.collection.children.link(col)
            for item in list(s.collection.children):
                if item!=col and item.name.startswith(tag+' | '):
                    col.children.link(item);s.collection.children.unlink(item)
        for col in list(bpy.data.collections):
            if not col.objects and not col.children:bpy.data.collections.remove(col)
        bpy.data.orphans_purge(do_recursive=True)
        s.name=key+' | '+LABEL[key];s['Sestava']=key;s['Studie']='0.5.0';s['Revize montáže']='0.5.0' if key=='002' else '0.1.0'
        target=next(o for o in s.objects if 'Rozpad' in o)
        target['Pokyny']='Rozpad 0–1, Koleno ° 0–90. Obě strany mají původní osy a polohu.'
        for o in s.objects:o.select_set(False)
        target.select_set(True);bpy.context.view_layer.objects.active=target
        allv=np.vstack([np.asarray([o.matrix_world@Vector(b) for b in o.bound_box]) for o in s.objects if o.type=='MESH'])
        look(.86 if key=='002' else .68,(allv.min(0)+allv.max(0))*.5,(.63,-1.7,.64))
        bpy.context.preferences.filepaths.save_version=0;path.parent.mkdir(parents=True,exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
if __name__=='__main__':build()
