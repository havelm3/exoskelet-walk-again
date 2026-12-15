"""Read-only lateral clearance sweep, independent of source study trial DX. Writes exploratory criteria."""
from pathlib import Path
import math,sys,json
import numpy as np,bpy
from mathutils.bvhtree import BVHTree
OUT=Path(__file__).resolve().parent
exec((OUT/'overit.py').read_text(encoding='utf-8-sig').split('res={tag:checks')[0],globals())
rows={}
for side,sg in [('X+',1),('X−',-1)]:
    new=lambda n:s.objects['S08 '+side+' | '+n];pfoot=new('poloha původního nášlapu');shoe=new('vnější STL');panel=new('místní panel 0.6')
    pose(1,2,0,side);P=np.linalg.inv(wm(pfoot));outer=tree(*geo(shoe,P));wall=tree(*geo(panel,P))
    obs=[new(n) for n in ('Výsuvná lišta | 5 děr a oko kotníku','Pouzdro | vedení lišty a objímka holeně','Kotník | opěrná hlava na vnitřní straně','Kotník | průběžný čep Ø8')]
    res=[]
    for dx in (0,2,4,6,8,10,12,14,16,18):
        bad=np.zeros(4,dtype=int)
        for i in (0,2,4):
            for q in (-10,-7,-4,0,4,7,10):
                pose(1,i,q,side);P=np.linalg.inv(wm(pfoot))
                for j,o in enumerate(obs):
                    v,f=geo(o,P);v[:,0]+=sg*(dx-M['DX'])
                    bad[j]+=bool(tree(v,f).overlap(outer))
        res.append([dx,*bad.tolist()]);print(side, res[-1],flush=True)
    rows[side]=res
(OUT/'hledani-odsazeni.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1),encoding='utf8')
