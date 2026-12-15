"""Typeset the release manual from its editable Markdown source and render drawings for QA."""
import json,shutil,subprocess,re,sys
from xml.sax.saxutils import escape
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph
from PIL import Image,ImageDraw
from pypdf import PdfReader
from vydat import D,OUT as MOUNT,ROOT,old
caption,font=old.caption,old.font

def block(c,x,y,width,content,size=10.6):
    p=Paragraph(escape(content),ParagraphStyle('odstavec',fontName='Text',fontSize=size,leading=size*1.43,textColor=colors.HexColor('#244a47')))
    _,h=p.wrap(width*mm,600);p.drawOn(c,x*mm,y*mm-h)
    return y-h/mm-5

def manual():
    pdf=MOUNT/'manual.pdf';c=Canvas(str(pdf),pagesize=A4);c.setTitle('Montáž pasivní kyčle 005')
    src=(MOUNT/'manual.md').read_text(encoding='utf8')
    sections=re.findall(r'^\d+\. \*\*(.*?)\*\* (.+)$',src,re.M)
    final=re.search(r'^Pro demontáž.+$',src,re.M).group()
    intro=src.split('\n\n')[1]
    for ix,(title,steps) in enumerate([('Pánev a ložisko',sections[:3]),('Unášeč, kryty a servis',sections[3:])]):
        caption(c,15,278,'005   /   '+title,21,True);caption(c,15,266,'Pasivní kyčel P001    •    verze 0.3.0    •    montáž na přípravku',10)
        if ix==0:
            y=block(c,15,255,180,intro)
            image=Image.open(D/'.pracovni/rozpad.png').convert('RGBA');image=image.crop(image.getchannel('A').getbbox())
            box=Image.new('RGB',image.size,'white');box.paste(image,(0,0),image)
            c.drawImage(ImageReader(box),30*mm,(y-70)*mm,150*mm,66*mm,preserveAspectRatio=True,anchor='c')
            y-=76
        else:y=250
        for j,(label,body) in enumerate(steps):
            caption(c,15,y,f'{1+j+ix*3}.  '+label,12.5,True)
            y=block(c,15,y-6,179,body)-4
        if ix:
            caption(c,15,y,'Demontáž',12.5,True);y=block(c,15,y-6,179,final)
        assert y>=19,(ix,y)
        caption(c,15,12,'S08   /   11. 12. 2026',9);caption(c,177,12,f'{ix+1} / 2',9)
        c.showPage()
    c.save()

def qa():
    paths=[(ROOT/r['file']).parent/'vykres.pdf' for r in json.loads((D/'dily.json').read_text(encoding='utf8'))]+[MOUNT/'manual.pdf']
    cache=D/'.pracovni';cache.mkdir(exist_ok=True)
    poppler=shutil.which('pdftoppm') or str(Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/native/poppler/Library/bin/pdftoppm.exe')
    pages=[]
    for n,p in enumerate(paths):
        prefix=cache/f'pdf{n}'
        subprocess.run([poppler,'-r','87','-png',str(p),str(prefix)],check=True)
        for j,page in enumerate(PdfReader(p).pages,1):
            txt=page.extract_text()
            assert len(txt)>400 and 'P001' in txt,(n,j)
            pages.append((p.parent.name+' / '+str(j),str(prefix)+f'-{j}.png'))
    out=Image.new('RGB',(1400,945),'#d9e3e3');draw=ImageDraw.Draw(out)
    for j,(label,p) in enumerate(pages):
        image=Image.open(p).convert('RGB');image.thumbnail((450,279))
        x=6+(j%3)*464;y=5+(j//3)*312
        out.paste(image,(x+(454-image.width)//2,y))
        draw.text((x+4,y+282),label,font=font(14),fill='#2c4442')
    out.save(cache/'kontrola-pdf.png')
if __name__=='__main__':manual();qa()


