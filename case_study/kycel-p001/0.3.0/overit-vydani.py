"""Check released physical inventory, file links, PDF pages and immutable source digests."""
import json,re,hashlib
from collections import Counter
from pathlib import Path
from pypdf import PdfReader
from PIL import Image
D=Path(__file__).resolve().parent
R=D.parents[2]
A=R/'completation/sestava-005-kycel-s08/0.3.0'
def read(p):return json.loads(p.read_text(encoding='utf8'))
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest().upper()
def main():
    report=read(D/'overeni.json');manifest=read(A/'composer.json')
    assert manifest['version']=='0.3.0' and manifest['total_quantity']==100
    rows=read(D/'soupis.json');variants=Counter((r['i'],r['k'],r['version'],r['side']) for r in rows)
    for r in manifest['components']:
        assert (A/r['model']).is_file()
        assert [variants[r['article_id'],r['variant'],r['version'],s] for s in ('X+','X−')]==[r['right'],r['left']]
    assert sum(r['quantity'] for r in manifest['components'])==100 and len(rows)==100
    for p,field in [(A/'sestava.blend','new_sha'),(A.parent/'0.2.0/sestava.blend','old_sha'),(R/'design/hlavni-model/osazena-strana.blend','main_sha'),(R/'product/michal-havelec-0.1.0/sestava.blend','personal_sha')]:
        assert digest(p)==report[field],p
    assert len(report['contacts'])==4 and len(report['wrench'])==4 and not any(x['prunik'] for x in report['wrench'])
    assert len(report['angles'])==13 and report['pairs_tested']==12766
    assert all(x['bez_pruniku'] for x in read(D/'servis.json')['demontaz'])
    changed=read(D/'dily.json'); files=[*A.glob('*.md'),*D.glob('*.md'),A.parent/'README.md',D.parent/'README.md']
    assert len(changed)==3
    for r in changed:
        p=(R/r['file']).parent;files.extend(p.glob('*.md'))
        assert {k.name for k in p.iterdir()} >= {'model.blend','vykres.pdf','umisteni.png','popis.md','zatezovy-test.md'}
        pages=PdfReader(p/'vykres.pdf').pages
        assert len(pages)==(2 if r['i']=='045' else 1) and '0.2.0' in pages[0].extract_text() and 'ART'+r['i'] in pages[0].extract_text()
        with Image.open(p/'umisteni.png') as im:im.verify()
    m=PdfReader(A/'manual.pdf');assert len(m.pages)==2
    for page in m.pages:assert '0.3.0' in page.extract_text()
    with Image.open(A/'rozpad.png') as im:im.verify()
    networks=read(D/'srovnani-siti.json');assert networks['unchanged']==164 and len(networks['removed'])==4
    tds=PdfReader(R/'docs/navody/henkel-loctite-243-tds.pdf')
    assert len(tds.pages)>1 and '243' in tds.pages[0].extract_text()
    with Image.open(D/'patka-pred-a-po.png') as im:im.verify()
    for f in files:
        for link in re.findall(r'\]\(([^)]+)\)',f.read_text(encoding='utf8')):
            if not link.startswith(('https:','http:','#')):assert (f.parent/link.split('#')[0]).exists(),(f,link)
    print('100 pozic, 2 × 50, tři výkresy a modely; manuál 2 strany; odkazy, obě původní SHA a vydaný Blender OK.')
if __name__=='__main__':main()


