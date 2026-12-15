import bpy,json,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent
R=D.parents[2]
files={'main':'design/hlavni-model/osazena-strana.blend','p001':'product/michal-havelec-0.1.0/sestava.blend','kycle':'completation/sestava-005-kycel-s08/0.3.0/sestava.blend'}
def inspect():
    report={}
    for tag,name in files.items():
        p=R/name;bpy.ops.wm.open_mainfile(filepath=str(p))
        report[tag]={'file':name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest().upper(),'collections':{}}
        for c in bpy.data.collections:
            names=[o.name for o in c.objects if o.type in ('MESH','CURVE') and not o.hide_render]
            if names:report[tag]['collections'][c.name]=names
    (D/'inventar-zdroju.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),'utf8')
if __name__=='__main__':inspect()
