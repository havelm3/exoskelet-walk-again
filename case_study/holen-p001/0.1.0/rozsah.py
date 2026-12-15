import bpy,sys,numpy as np,json
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent;ROOT=D.parents[2]
src=ROOT/'case_study/patni-misky-eu47/0.8.0/prima-holen-p001.blend';bpy.ops.wm.open_mainfile(filepath=str(src))
rows=[]
for o in bpy.context.scene.objects:
    if o.type!='MESH' or o.hide_render: continue
    pts=np.array([o.matrix_world@Vector(v) for v in o.bound_box])*1000
    z=.5*(pts.max(0)[2]+pts.min(0)[2]);x=pts.mean(0)[0]
    if 140<z<580 and abs(x)>50: rows.append([o.users_collection[0].name,o.name,*np.round(pts.mean(0),3),*np.round(np.ptp(pts,axis=0),3),len(o.data.vertices)])
(D/'rozsah-zdroje.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1,default=float),encoding='utf8')

