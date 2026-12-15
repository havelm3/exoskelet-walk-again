"""Independently verify version pins, drawings, quantities, paths and source file digests."""
from pathlib import Path
import sys,hashlib,subprocess,re,shutil
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageOps
from pypdf import PdfReader
D=Path(__file__).resolve().parent;P=D.parent/'0.1.0';sys.path.insert(0,str(P))
from dily_trupu import read,dump,R,A as BASE
A=BASE.parent/'0.2.0'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def main():
    before=read(P/'inventar-zdroju.json');report=read(D/'overeni.json');ser=read(D/'servis-kladek.json');refs=read(D/'artikly.json');bom=read(A/'composer.json');positions=read(D/'pozice.json')
    assert all(sha(R/v['file'])==v['sha256'] for v in before.values())
    assert sha(BASE/'sestava.blend')==read(P/'overeni.json')['sha256'] and sha(A/'sestava.blend')==report['model_sha']
    assert len(positions)==149 and sum(x['quantity'] for x in bom['components'])==149 and len({r['position'] for r in positions})==149
    assert len(read(D/'audit-pozic.json'))==149 and all(r['hits']==[] for r in report['servis'] if 'hits' in r)
    assert len(report['prubeh_uvolneni'])==88 and len(report['prezky'])==15 and not ser.get('otevrene_hrany')
    assert all(len(r[1])==0 for r in ser['kotvy_mimo_urcene_protikusy'])
    assert all(not r['hits'] for r in ser['servis_kladky'] if r['kind']=='pojistka' or r['slide_mm']<=16)
    assert len(ser['bocni_vyjmuti'])==4 and all(r['free_directions'] for r in ser['bocni_vyjmuti'])
    md=list(D.glob('*.md'))+list(A.glob('*.md'));files=[A/'manual.pdf']
    for c in bom['components']:
        path=(A/c['model']).resolve().parent;assert (path/'model.blend').is_file()
        assert c['quantity']==sum((r['id'],r['variant'],r['version'])==(c['article_id'],c['variant'],c['version']) for r in positions)
        if c['version']=='0.2.0':
            files.append(path/'vykres.pdf');md+=list(path.glob('*.md'))
            assert path.name=='0.2.0' and (path/'umisteni.png').is_file()
    assert len(files)==1+len(refs)
    for p in md:
        for target in re.findall(r'\]\(([^)#]+)\)',p.read_text('utf-8-sig')):
            if not target.startswith('http') and (p.parent/target).resolve()!=D/'vydani.json':
                assert (p.parent/target).exists(),(p,target)
    exe=shutil.which('pdftoppm') or str(Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/native/poppler/Library/bin/pdftoppm.exe')
    directory=D/'.pracovni/pdf';directory.mkdir(exist_ok=True,parents=True);jobs=[]
    for i,p in enumerate(files):
        pages=PdfReader(str(p)).pages;assert len(pages)==(1 if i else 4)
        for j,page in enumerate(pages):
            s=page.extract_text();assert '0.2.0' in s and len(s)>250
            if i:assert 'Obálka X × Y × Z' in s and 'mm' in s
            jobs.append((i,j,p))
    def render(job):
        i,j,p=job;prefix=directory/f'p{i:03}-{j+1}'
        subprocess.run([exe,'-r','70','-png','-f',str(j+1),'-l',str(j+1),'-singlefile',str(p),str(prefix)],check=True,stdout=subprocess.DEVNULL)
        img=Image.open(prefix.with_suffix('.png')).convert('RGB');bounds=ImageOps.invert(img).getbbox()
        assert bounds and bounds[0]>8 and bounds[1]>8 and bounds[2]<img.width-6 and bounds[3]<img.height-6,(p,bounds)
        img.thumbnail((348,245));return img
    with ThreadPoolExecutor(max_workers=5) as pool:imgs=list(pool.map(render,jobs))
    for k in range(0,len(imgs),16):
        sheet=Image.new('RGB',(1416,1024),'#dbe1e3')
        for q,pic in enumerate(imgs[k:k+16]):
            sheet.paste(pic,(4+q%4*353+(348-pic.width)//2,4+q//4*255))
        sheet.save(directory/f'rejstrik-{k//16:02}.png')
    result=dict(vydane_modely=len(refs),pdf=len(files),stranky=len(jobs),pocet_pozic=149,verze_zdroju_beze_zmeny=True,sha=report['model_sha'])
    dump(D/'vydani.json',result);print(result)
if __name__=='__main__':main()
