"""Draw the measured axial sections and render the issued article PDFs for visual QA."""
from pathlib import Path
import math,sys,io,subprocess
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import mm
from pypdf import PdfReader
D=Path(__file__).resolve().parent;ROOT=D.parents[2]
ART=ROOT/'completation/024_upevneni-krouzku-a-unasece-m5';TMP=D/'.pracovni'
data=np.load(D/'skutecne-rezy.npz')
for f,n in [('segoeui.ttf','reg'),('segoeuib.ttf','bold')]:pdfmetrics.registerFont(TTFont(n,'C:/Windows/Fonts/'+f))
def label(c,x,y,v,z=11,b=False,color='#173e44'):
    c.setFont('bold' if b else 'reg',z);c.setFillColor(color);c.drawString(x*mm,y*mm,v)
def rule(c,x,y,X,Y,color='#658287',width=.6):
    c.setLineWidth(width);c.setStrokeColor(color);c.line(x*mm,y*mm,X*mm,Y*mm)
def dim(c,x,X,y,word):
    rule(c,x,y,X,y)
    for t in (x,X):
        rule(c,t,y-1.6,t,y+1.6);rule(c,t-1,y-.9,t+1,y+.9)
    c.setFillColor('#2d5961');c.setFont('reg',10);c.drawCentredString((x+X)/2*mm,(y+1.6)*mm,word)
def section(c,r,tags,x,y,k,xmin,xmax,ymax):
    c.saveState();path=c.beginPath();path.rect((x+xmin*k)*mm,(y-k*ymax)*mm,(xmax-xmin)*k*mm,2*k*ymax*mm);c.clipPath(path,stroke=0)
    colors={'host':'#32776f','nut':'#614f87','bolt':'#ad551a'}
    for t in tags:
        c.setStrokeColor(colors[t]);c.setLineWidth(1.25 if t=='bolt' else .95);p=c.beginPath()
        for a,b in data[r+'-'+t]:
            p.moveTo((x+k*a[0])*mm,(y+k*a[1])*mm);p.lineTo((x+k*b[0])*mm,(y+k*b[1])*mm)
        c.drawPath(p)
    c.restoreState()
for r,k,L,g,h,sp,prot in [('65','vnitrni-m5x12',12,2.8,9.2,5.8,'vnitřní kroužek IKO'),('105','vnejsi-m5x16',16,9.6,6.4,2.6,'pevný nosič')]:
    p=ART/'varianty'/k;fn=p/'vykres.pdf';c=Canvas(str(fn),pagesize=(420*mm,297*mm))
    c.setTitle('ART024 • '+k+' • 0.2.0');label(c,15,279,f'ART024   M5 × {L}   |   montážní kružnice Ø{r}',22,True)
    label(c,15,266,'Konstrukční revize 0.2.0   /   ISO 4762   /   8 kusů v jednom kolenu   /   jednotky mm',12);rule(c,15,258,405,258)
    label(c,16,243,'Podélný řez skutečnou sítí šroubu',13,True);section(c,r,['bolt'],68,207,6.2,-6.5,L+1.5,5)
    dim(c,68,68+L*6.2,173,f'{L},00 pod hlavou');dim(c,68-5*6.2,68,173,'5,00')
    label(c,218,237,'Hlava a závit',12,True);label(c,218,228,'Hlava Ø8,5 × 5,0. Vnitřní šestihran 4,0, v modelu hluboký 2,50.')
    label(c,218,219,'M5 × 0,8, pravý. Jmenovitý velký průměr závitu 5,00.')
    label(c,218,210,'Náběh u špičky a výběh pod hlavou jsou modelované odhadem.')
    label(c,218,196,'Šroub je jeden uzavřený spojený díl.',11,True)
    rule(c,15,160,405,160);label(c,16,148,'Uložení v kolenu: výřez měřený v původní poloze',13,True)
    sc=5.7;X=58;Y=112;end=g+h+sp
    section(c,r,['host','nut','bolt'],X,Y,sc,-6.5,end+2,4.7)
    for z in [0,g,L,end]:rule(c,X+sc*z,81,X+sc*z,86,'#527378')
    dim(c,X,X+sc*g,82,str(g).replace('.',','));dim(c,X+sc*g,X+sc*L,82,str(h).replace('.',','));dim(c,X+sc*L,X+sc*end,82,str(sp).replace('.',','))
    label(c,218,144,'Oranžová   šroub',10,True,'#ad551a')
    label(c,218,136,'Zelená   '+('unášeč' if r=='65' else 'vnější kroužek IKO'),10,True,'#32776f')
    label(c,218,128,'Fialová   '+prot,10,True,'#614f87')
    label(c,218,113,'Svěrná vzdálenost pod hlavou   '+str(g).replace('.',',')+' mm')
    label(c,218,105,'Zasunutí šroubu do závitové oblasti   '+str(h).replace('.',',')+' mm')
    label(c,218,97,('Rezerva k výstupnímu čelu   ' if r=='65' else 'Rezerva k modelovému dnu   ')+str(sp).replace('.',',')+' mm')
    rule(c,15,67,405,67);label(c,16,56,'Výběr a omezení',11,True)
    label(c,16,47,'Předběžná volba ocel 12.9. Měřená hloubka zasunutí je geometrická. Skutečná délka plně zabírajícího závitu závisí na náběhu, sražení a výběhu.')
    label(c,16,38,'Model protikusu používá hladké jádro Ø4,2. Překrytí závitu šroubu s jádrem v řezu označuje plánované závitové spojení.')
    label(c,16,28,'Před zatížením ověřit sedlo, přístup klíče, účinnou délku závitu, materiál protikusu a předpětí na přípravku.')
    label(c,16,15,'Zdroj    P001 / S08 a měření obou stran   •   11. 12. 2026',9);c.save()
    rd=PdfReader(fn);assert len(rd.pages)==1 and 'ART024' in rd.pages[0].extract_text() and '0.2.0' in rd.pages[0].extract_text()
    subprocess.run(['pdftoppm','-scale-to','1500','-png','-singlefile',str(fn),str(TMP/('qa-'+r))],check=True)
    im=Image.new('RGB',(1400,780),'#fafbf8');pdraw=ImageDraw.Draw(im)
    def write(x,y,st,h,b=False):pdraw.text((x,y),st,font=ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib.ttf' if b else 'segoeui.ttf'),h),fill='#1d4248')
    write(40,24,f'ART024   M5 × {L}   |   Ø{r} mm',38,True);write(42,84,'V kolenu P001   /   konstrukční revize 0.2.0',21)
    for j,key in enumerate(('rastr','sroub')):
        bg=Image.open(TMP/(k+'-'+key+'.png')).convert('RGBA');bg.thumbnail((678,504));im.paste(bg,(j*700+(700-bg.width)//2,167),bg)
    write(42,632,'Osm pozic v jednom kolenu',23,True);write(730,632,'Jednodílný šroub s pravým závitem',23,True)
    write(42,703,f'Pod hlavou {str(g).replace(".",",")} mm k závitu.   Zasunutí {str(h).replace(".",",")} mm.   Rezerva {str(sp).replace(".",",")} mm.',21)
    im.save(p/'umisteni.png',optimize=True)
items=[Image.open(ART/'varianty'/k/'umisteni.png') for k in ('vnitrni-m5x12','vnejsi-m5x16')]
out=Image.new('RGB',(1120,1248),'white')
for j,x in enumerate(items):out.paste(x.resize((1120,624),Image.Resampling.LANCZOS),(0,j*624))
out.save(D/'rastry.png',optimize=True)
