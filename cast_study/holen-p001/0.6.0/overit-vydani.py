"""Verify release references, quantities and hashes, render every issued PDF page."""
from pathlib import Path
import hashlib,json,re,shutil,subprocess
from PIL import Image,ImageOps,ImageDraw
from pypdf import PdfReader
D=Path(__file__).resolve().parent
R=D.parents[2]
A=R/'completation/sestava-002-holen-s08/0.6.0'
def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def check():
    doc=read(A/'composer.json');test=read(D/'overeni.json');service=read(D/'servis.json')
    assert all(sum(c[k] for c in doc['components'])==val for k,val in [('quantity',90),('right',45),('left',45)])
    for c in doc['components']:
        assert c['article_id']!='029' and (A/c['model']).is_file()
    pad,=[c for c in doc['components'] if c['article_id']=='028']
    assert pad['variant']=='kycel-svornik-m4' and pad['version']=='0.2.0' and pad['quantity']==4 and digest(A/pad['model'])==service['sha_art028']
    assert all((A/c['model']).is_file() for c in doc['external_interfaces'])
    assert test['new_sha']==digest(A/'sestava.blend') and test['old_sha']==digest(A.parent/'0.5.0/sestava.blend')
    assert test['main_sha']==digest(R/'design/hlavni-model/osazena-strana.blend') and test['personal_sha']==digest(R/'product/michal-havelec-0.1.0/sestava.blend')
    assert test['angles']==list(range(0,91,5)) and test['pairs_tested']==19912 and len(test['contacts'])==4
    assert {v[0] for v in test['contacts']}=={0,90}
    assert service['nezmenene_site']==158 and service['max_chyba_komponenty_mm']<.0002 and service['shodna_triangulace']
    assert len(service['vysun_clony'])==60 and len(service['pristup_k_nastrojum'])==24
    assert all(not row[-1] for row in service['pristup_k_nastrojum']+service['vysun_clony'])
    for file in list(A.rglob('*.md'))+list(D.glob('*.md')):
        for target in re.findall(r'\]\(([^)#]+)\)',file.read_text('utf-8-sig')):
            if not target.startswith('http'):assert (file.parent/target).exists(),(file,target)
    exe=shutil.which('pdftoppm') or str(Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/native/poppler/Library/bin/pdftoppm.exe')
    pdfs=sorted(A.rglob('*.pdf'));assert len(pdfs)==3
    work=D/'.pracovni';work.mkdir(exist_ok=True)
    imgs=[]
    for i,pdf in enumerate(pdfs):
        pages=PdfReader(str(pdf)).pages;assert len(pages)==(2 if pdf.name=='manual.pdf' else 1)
        for j,page in enumerate(pages):
            contents=page.extract_text()
            assert '0.6.0' in contents and len(contents)>280
            if pdf.name=='vykres.pdf':assert all(text in contents for text in ['6,50','21,10','M4','2,24'])
            prefix=work/f'qa-{i}-{j}'
            subprocess.run([exe,'-r','95','-png','-f',str(j+1),'-l',str(j+1),'-singlefile',str(pdf),str(prefix)],check=True)
            img=Image.open(prefix.with_suffix('.png')).convert('RGB');assert ImageOps.invert(img).getbbox()
            img.thumbnail((750,515));imgs.append(img)
    sheet=Image.new('RGB',(1540,1080),'#d7e1e2')
    for j,img in enumerate(imgs):
        x=15+(j%2)*770;y=14+(j//2)*535
        sheet.paste(img,(x+(750-img.width)//2,y))
    sheet.save(work/'qa-pdf.png')
    print('90 kusů, 4 pozice, 19 912 dvojic, 60 servisních pozic, 24 přístupů, 4 stránky PDF; zdrojová SHA a odkazy ověřeny.')
if __name__=='__main__':check()
