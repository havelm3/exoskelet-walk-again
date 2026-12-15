"""Check the issued set, local references and PDF text; render every page using Poppler."""
from pathlib import Path
import shutil,re,hashlib,subprocess
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageOps
from pypdf import PdfReader
import sys
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from dily_trupu import *
def verify():
    doc=read(A/'composer.json');rows=read(D/'pozice.json');qa=read(D/'overeni.json')
    assert sum(c['quantity'] for c in doc['components'])==doc['total_quantity']==len(rows)==145
    assert len({c['article_id'] for c in doc['components']})==45 and len({(c['article_id'],c['variant']) for c in doc['components']})==103
    targets=list(A.rglob('*.md'))+list(D.glob('*.md'))
    files=[A/'manual.pdf']
    for c in doc['components']:
        path=(A/c['model']).resolve().parent;assert (path/'model.blend').is_file()
        assert c['quantity']==sum(r['id']==c['article_id'] and r['variant']==c['variant'] for r in rows)==c['right']+c['left']+c['center']
        targets.extend(path.glob('*.md'));files.append(path/'vykres.pdf')
        assert (path/'umisteni.png').is_file()
    for path in targets:
        for target in re.findall(r'\]\(([^)#]+)\)',path.read_text('utf-8-sig')):
            if not target.startswith('http'):assert (path.parent/target).exists(),(path,target)
    for src in read(D/'inventar-zdroju.json').values():
        assert hashlib.sha256((R/src['file']).read_bytes()).hexdigest().upper()==src['sha256']
    assert hashlib.sha256((A/'sestava.blend').read_bytes()).hexdigest().upper()==qa['sha256']
    exe=shutil.which('pdftoppm') or str(Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/native/poppler/Library/bin/pdftoppm.exe')
    directory=D/'.pracovni/pdf';directory.mkdir(exist_ok=True,parents=True)
    jobs=[]
    for i,p in enumerate(files):
        pages=PdfReader(str(p)).pages;assert len(pages)==(3 if i==0 else 1)
        for j,pg in enumerate(pages):
            text=pg.extract_text();assert '0.1.0' in text and len(text)>300
            if i:assert 'Obálka X × Y × Z' in text and 'mm' in text
            jobs.append((i,j,p))
    def render(job):
        i,j,p=job;prefix=directory/f'p{i:03}-{j+1}'
        subprocess.run([exe,'-r','60','-png','-f',str(j+1),'-l',str(j+1),'-singlefile',str(p),str(prefix)],check=True,stdout=subprocess.DEVNULL)
        im=Image.open(prefix.with_suffix('.png')).convert('RGB');bounds=ImageOps.invert(im).getbbox()
        assert bounds and bounds[0]>8 and bounds[1]>8 and bounds[2]<im.width-6 and bounds[3]<im.height-6,(p,bounds,im.size)
        im.thumbnail((348,244));return im
    with ThreadPoolExecutor(max_workers=5) as pool:imgs=list(pool.map(render,jobs))
    for k in range(0,len(imgs),16):
        batch=imgs[k:k+16];im=Image.new('RGB',(1416,1024),'#dbe1e3')
        for q,pic in enumerate(batch):
            x=4+q%4*353;y=4+q//4*255;im.paste(pic,(x+(348-pic.width)//2,y))
        im.save(directory/f'rejstrik-{k//16:02}.png')
    dump(D/'overeni-vydani.json',dict(articly=len(files)-1,pdf=len(files),stranky=len(jobs),modely=qa['variants']+1,pozice=qa['positions'],kontrolovane_markdown=len(set(targets)),sha256_sestavy=qa['sha256']))
    print(len(jobs),'stran PDF; vsechny odkazy, mnozstvi a zdroje overeny.')
if __name__=='__main__':verify()
