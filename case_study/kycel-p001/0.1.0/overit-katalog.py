"""Verify the revision-pinned Blender model paths, bilateral BOM, article cards and local links."""
import json,re,sys
from pathlib import Path
from pypdf import PdfReader
from spolecne import *

composer=json.loads((MOUNT/'composer.json').read_text(encoding='utf8'))
rows=composer['components']
assert sum(r['quantity'] for r in rows)==composer['total_quantity']==104
assert len({(r['article_id'],r['variant']) for r in rows})==len(rows)
assert {sum(r[k] for r in rows) for k in ('left','right')}=={52}
new=json.loads((D/'dily.json').read_text(encoding='utf8'))
bom=(MOUNT/'kusovnik.md').read_text(encoding='utf8')
mds=[MOUNT/'README.md',MOUNT.parent/'README.md',D/'README.md',D.parent/'README.md',MOUNT/'kusovnik.md',MOUNT/'manual.md']
for r in rows:
    path=MOUNT/r['model']
    assert path.is_file() and r['quantity']==r['left']+r['right']
    assert f"| {r['article_id']} | [{r['name']}]({r['model']}) | {r['variant']} | {r['version']} | {r['right']} | {r['left']} | {r['quantity']} |" in bom
for r in new:
    f=(ROOT/r['file']).parent
    for name in ('model.blend','vykres.pdf','umisteni.png','popis.md','zatezovy-test.md'):assert (f/name).stat().st_size>100
    assert len(PdfReader(f/'vykres.pdf').pages)==1
    mds.extend([f/'popis.md',f/'zatezovy-test.md'])
assert len(PdfReader(MOUNT/'manual.pdf').pages)==2
count=0
for f in mds:
    for link in re.findall(r'\]\(([^)#]+)\)',f.read_text(encoding='utf8')):
        if link.startswith('http'):continue
        assert (f.parent/link).exists(),(str(f),link)
        count+=1
print(f'{len(rows)} přesně určených variant, {len(new)} kótovaných výkresů, {count} místních odkazů.')
