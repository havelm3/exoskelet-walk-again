"""Poppler raster QA for every issued page, identification checks and local link validation."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tempfile,subprocess,re,json
from PIL import Image,ImageDraw
from pypdf import PdfReader
from katalog import *
data=json.loads((DIR/'data.json').read_text(encoding='utf8'));r=data['article'];tmp=DIR/'.pracovni';tmp.mkdir(exist_ok=True)
def verify(a):
    f=(ROOT/a['file']).with_name('vykres.pdf');doc=PdfReader(f);assert len(doc.pages)==(2 if a['i']=='013' else 1);imgs=[]
    for j,page in enumerate(doc.pages):
        txt=page.extract_text()
        assert 'ART'+a['i'] in txt and a['k'] in txt and REV in txt and 'mm' in txt
        with tempfile.TemporaryDirectory() as loc:
            name=Path(loc)/'strana';subprocess.run(['pdftoppm','-f',str(j+1),'-l',str(j+1),'-scale-to','1250','-png','-singlefile',str(f),str(name)],check=True,capture_output=True)
            pic=Image.open(name.with_suffix('.png')).convert('RGB');pic.load()
        assert pic.width>1200 and pic.getextrema()[0][0]<50;imgs.append(pic)
    return imgs
with ThreadPoolExecutor(max_workers=5) as pool:out=list(pool.map(verify,r))
imgs=[img for pages in out for img in pages];assert len(imgs)==54
for b in range(0,len(imgs),12):
    sheet=Image.new('RGB',(1400,1050),'white')
    for j,p in enumerate(imgs[b:b+12]):
        p.thumbnail((350,260));sheet.paste(p,((j%4)*350,(j//4)*340))
    sheet.save(tmp/f'kontrola-{b:02}.png')
for a in r:
    d=(ROOT/a['file']).parent;assert all((d/k).is_file() for k in ('model.blend','vykres.pdf','umisteni.png','popis.md','zatezovy-test.md'))
    im=Image.open(d/'umisteni.png');assert im.size==(1400,800)
files=[DIR/'README.md',DIR.parent/'README.md',MOUNT/'README.md']+[p for i in C for p in folder(i).rglob('*.md')]
broken=[]
for p in files:
    for m in re.finditer(r'\[[^\]]+\]\(([^)]+)\)',p.read_text(encoding='utf8')):
        url=m.group(1).split('#')[0]
        if url and not url.startswith(('http://','https://')) and not (p.parent/url).is_file():broken.append((str(p),url))
assert not broken,broken
print('52 PDF / 54 pages rendered; 52 placement images; resolved documents',len(files))
