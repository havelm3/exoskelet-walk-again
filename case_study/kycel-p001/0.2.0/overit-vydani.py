"""Check released physical inventory, file links, PDF pages and immutable source digests."""
import json,re,hashlib
from collections import Counter
from pathlib import Path
from pypdf import PdfReader
from PIL import Image
D=Path(__file__).resolve().parent
R=D.parents[2]
A=R/'completation/sestava-005-kycel-s08/0.2.0'
def read(p):return json.loads(p.read_text(encoding='utf8'))
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest().upper()
def main():
    report=read(D/'overeni.json');manifest=read(A/'composer.json')
    assert manifest['version']=='0.2.0' and manifest['total_quantity']==104
    rows=read(D/'soupis.json');variants=Counter((r['i'],r['k'],r['version'],r['side']) for r in rows)
    for r in manifest['components']:
        assert (A/r['model']).is_file()
        assert [variants[r['article_id'],r['variant'],r['version'],s] for s in ('X+','X−')]==[r['right'],r['left']]
    assert sum(r['quantity'] for r in manifest['components'])==104 and len(rows)==104
    for p,field in [(A/'sestava.blend','new_sha'),(A.parent/'0.1.0/sestava.blend','old_sha'),(R/'design/hlavni-model/osazena-strana.blend','main_sha'),(R/'product/michal-havelec-0.1.0/sestava.blend','personal_sha')]:
        assert digest(p)==report[field],p
    assert len(report['contacts'])==4 and len(report['tools'])==60 and not any(x[-1] for x in report['tools'])
    assert len(report['angles'])==13 and report['checks']==13390
    assert all(x['bez_pruniku'] for x in read(D/'servis.json')['demontaz'])
    changed=read(D/'dily.json'); files=[*A.glob('*.md'),*D.glob('*.md'),A.parent/'README.md',D.parent/'README.md']
    assert len(changed)==6
    for r in changed:
        p=(R/r['file']).parent;files.extend(p.glob('*.md'))
        assert {k.name for k in p.iterdir()} >= {'model.blend','vykres.pdf','umisteni.png','popis.md','zatezovy-test.md'}
        pages=PdfReader(p/'vykres.pdf').pages
        assert len(pages)==1 and '0.2.0' in pages[0].extract_text() and 'ART'+r['i'] in pages[0].extract_text()
        with Image.open(p/'umisteni.png') as im:im.verify()
    m=PdfReader(A/'manual.pdf');assert len(m.pages)==2
    for page in m.pages:assert '0.2.0' in page.extract_text()
    with Image.open(A/'rozpad.png') as im:im.verify()
    for f in files:
        for link in re.findall(r'\]\(([^)]+)\)',f.read_text(encoding='utf8')):
            if not link.startswith(('https:','http:','#')):assert (f.parent/link.split('#')[0]).exists(),(f,link)
    print('104 pozic, 2 × 52, šest výkresů a modelů; manuál 2 strany; odkazy, obě původní SHA a vydaný Blender OK.')
if __name__=='__main__':main()
