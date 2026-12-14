"""Render all design and production PDFs via Poppler and verify identification and page extent."""
import json,subprocess,tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
from pypdf import PdfReader
from katalog import *
pairs=[(i,k,t,(paths(i,k)[2]/'vykres-vyrobni.pdf') if t else (paths(i,k)[1]/'vykres.pdf')) for i,k in entries() for t in (0,1)]
def check(v):
    i,k,t,p=v;sheet=PdfReader(p);assert len(sheet.pages)==1
    text=sheet.pages[0].extract_text();assert 'ART'+i in text and k in text and (MREV if t else REV) in text and 'mm' in text
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'r';subprocess.run(['pdftoppm','-scale-to','1300','-png','-singlefile',str(p),str(path)],check=True,capture_output=True)
        im=Image.open(path.with_suffix('.png')).convert('RGB');im.load()
    return im
with ThreadPoolExecutor(max_workers=4) as q:results=list(q.map(check,pairs))
out=Image.new('RGB',(1400,1494),'white')
for n,a in enumerate(results[::2]):
    a.thumbnail((350,248));out.paste(a,((n%4)*350,(n//4)*248))
    path=paths(pairs[n*2][0],pairs[n*2][1])[1]/'umisteni.png';p=Image.open(path);p.thumbnail((350,194));out.paste(p,((n%4)*350,754+(n//4)*246))
out.save(HERE/'.nahledy-pracovni/kontrola.png')
print('PDF',len(results),'PNG',len(results)//2)
