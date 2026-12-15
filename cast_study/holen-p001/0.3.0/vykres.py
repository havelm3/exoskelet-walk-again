from pathlib import Path
import numpy as np,subprocess
from PIL import Image,ImageDraw,ImageFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import mm
from pypdf import PdfReader
D=Path(__file__).resolve().parent
A=next((D.parents[2]/'completation').glob('026_*'));tmp=D/'.pracovni';data=np.load(D/'skutecny-rez.npz')
for f,n in [('segoeui.ttf','reg'),('segoeuib.ttf','bold')]:pdfmetrics.registerFont(TTFont(n,'C:/Windows/Fonts/'+f))
c=Canvas(str(A/'vykres.pdf'),pagesize=(420*mm,297*mm));c.setTitle('ART026 | M4 × 8 | 0.2.0')
def label(x,y,t,z=11,b=False,color='#173e44'):
    c.setFont('bold' if b else 'reg',z);c.setFillColor(color);c.drawString(x*mm,y*mm,t)
def line(x,y,X,Y):
    c.setStrokeColor('#66858b');c.setLineWidth(.7);c.line(x*mm,y*mm,X*mm,Y*mm)
def dim(x,X,y,t):
    line(x,y,X,y)
    for n in (x,X):
        line(n,y-1.6,n,y+1.6);line(n-1,y-.9,n+1,y+.9)
    c.setFillColor('#25474d');c.setFont('reg',10);c.drawCentredString((x+X)/2*mm,(y+1.8)*mm,t)
def section(keys,x,y,k,xmin,xmax,ymax):
    c.saveState();cp=c.beginPath();cp.rect((x+xmin*k)*mm,(y-ymax*k)*mm,(xmax-xmin)*k*mm,2*ymax*k*mm);c.clipPath(cp,stroke=0)
    for key in keys:
        c.setStrokeColor({'sroub':'#ad551a','nosic':'#2e8275','viko':'#614f87'}[key]);c.setLineWidth(1.0);path=c.beginPath()
        for a,b in data[key]:
            path.moveTo((x+k*a[0])*mm,(y+k*a[1])*mm);path.lineTo((x+k*b[0])*mm,(y+k*b[1])*mm)
        c.drawPath(path)
    c.restoreState()
label(15,279,'ART026   |   Šroub vnějšího víka kolena M4 × 8',22,True)
label(15,265,'Společná varianta • konstrukce 0.2.0 • ISO 4762 • ocel 12.9 • rozměry v mm • 11. 12. 2026',12);line(15,258,405,258)
label(16,246,'Podélný řez modelem šroubu',13,True);section(['sroub'],72,206,7.7,-5,9,3.8)
dim(72-4*7.7,72,172,'4,0');dim(72,72+8*7.7,172,'8,0 pod hlavou')
label(210,239,'Jeden fyzický kus',13,True);label(210,228,'Hlava Ø7 × 4, plochá dosedací plocha.');label(210,218,'Imbus 3, v modelu hloubka 2. Pravý závit M4 × 0,7.')
label(210,208,'Náběh a výběh závitu jsou modelované odhadem.');label(210,192,'Osm pozic na Ø73,5 na každém koleni.');label(210,182,'Zasunout od těla ven přes pevný nosič do víka.')
line(15,160,405,160);label(16,148,'Řez skutečnou montáží • čelo víka napravo',13,True)
section(['nosic','viko','sroub'],72,111,8,-6.5,9,4.0)
dim(72,100,74,'3,5');dim(100,136,74,'4,5');line(136,71,136,81);line(140,72,140,83);line(140,72,151,72);label(152,71,'0,5',10)
label(210,142,'Oranžová   šroub M4 × 8',11,True,'#ad551a');label(210,133,'Zelená   pevný nosič (průchod Ø4,5)',11,True,'#2e8275')
label(210,124,'Fialová   víko ART025, průchozí pilot Ø3,3',11,True,'#614f87')
label(210,110,'Hlava v Ø7,5 hl. 2,5. Přesah hlavy 1,5 na straně ložiska.');label(210,100,'Špička končí 0,5 pod vnějším čelem. Víko je silné 5,0.')
label(210,90,'Zasunutí 4,5 zahrnuje neúplné závity. Plný záběr změřit.')
line(15,62,405,62);label(16,51,'Servis a výroba',12,True)
label(16,41,'V sestaveném kolenu překáží za ústím imbusu ve vzdálenosti 2,5 vnitřní kroužek IKO. Víko upevnit k nosiči před montáží ložiska.')
label(16,31,'Závit v modelu víka představuje hladký pilot. Prototyp vyžaduje průchozí M4 × 0,7, kontrolu sražení, výběhu, předpětí a materiálu víka.')
label(16,16,'Podklad   montáž S08 0.2.0 • studie holeně 0.3.0 • měřeno na obou nohách • rozměrový list Bossard BN 3',9);c.save()
assert 'ART026' in PdfReader(A/'vykres.pdf').pages[0].extract_text()
subprocess.run(['pdftoppm','-scale-to','1300','-png','-singlefile',str(A/'vykres.pdf'),str(tmp/'qa')],check=True)
im=Image.new('RGB',(1500,790),'#fafbf8');draw=ImageDraw.Draw(im)
def text(x,y,t,h,b=False):
    draw.text((x,y),t,font=ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib.ttf' if b else 'segoeui.ttf'),h),fill='#1d4248')
text(42,22,'ART026   |   Šroub vnějšího víka kolena',37,True);text(43,82,'M4 × 8   /   Ø73,5 mm   /   osm kusů na každém kolenu',23)
for j,(key,title) in enumerate([('rastr','Poloha na nosiči'),('rozklad','Rozpad bez ložiska'),('kus','Jeden šroub M4 × 8')]):
    x=Image.open(tmp/(key+'.png')).convert('RGBA');x.thumbnail((488,450));im.paste(x,(j*500+(500-x.width)//2,168),x);text(j*500+35,535,title,24,True)
text(44,635,'Z tělové strany prochází 3,5 mm nosičem a zasahuje 4,5 mm do víka.',25)
text(44,698,'Přímý přístup k imbusu po montáži uzavírá ložisko IKO. Hlava od něj má v ose 2,5 mm.',22)
im.save(A/'umisteni.png',optimize=True);im.save(D/'rozpad.png',optimize=True)
