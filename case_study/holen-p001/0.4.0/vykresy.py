import sys,json,textwrap,subprocess,math
from pathlib import Path
import numpy as np
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from PIL import Image,ImageDraw,ImageFont
from pypdf import PdfReader
D=Path(__file__).resolve().parent;sys.dont_write_bytecode=True;sys.path[:0]=[str(D),str(D.parent/'0.1.0')]
from katalog import ROOT,C
from materialy import T
from vazby import ROWS
TMP=D/'.pracovni';tt=np.load(D/'rezy.npz');recs=json.loads((D/'artikly.json').read_text(encoding='utf8'))
for w,n in [('segoeui.ttf','reg'),('segoeuib.ttf','bold')]:pdfmetrics.registerFont(TTFont(n,'C:/Windows/Fonts/'+w))
def fmt(x):return f'{x:.2f}'.replace('.',',')
def ptext(c,x,y,v,z=11,b=False):
    c.setFillColor('#21464c');c.setFont('bold' if b else 'reg',z);c.drawString(x*mm,y*mm,v)
def rule(c,x,y,X,Y):
    c.setStrokeColor('#647d80');c.setLineWidth(.65);c.line(x*mm,y*mm,X*mm,Y*mm)
def imtext(dr,xy,t,h=24,b=False):
    dr.text(xy,t,fill='#1d4248',font=ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib.ttf' if b else 'segoeui.ttf'),h))
def img(key):
    a=Image.open(TMP/(key+'.png')).convert('RGBA');return a
def white(a):
    w=Image.new('RGB',a.size,'#fafbf8');w.paste(a,(0,0),a);return w
def mat(i):
    return {'019':'Tvarovaný pružný elastomer s integrálními čepy, tvrdost a poddajnost otevřené.','018':'Oboustranný kontaktní textil, rubové háčky a lícové smyčky. Plošná hmotnost otevřená.','022':'Korozivzdorná ocel A2-70, rozměrový kandidát ISO 4762 M2×4.','030':'Ocel, zakázková nízká hlava. Tepelné zpracování otevřené.'}.get(i,T[C[i][1]][0])
def run():
    for r in recs:
        i,k=r['i'],r['k'];dir=ROOT/r['path'];key=i+'-'+k;p=dir/'vykres.pdf';host,behavior,serv=ROWS[i]
        a=img(key+'-mist');b=img(key+'-vrstva');a.alpha_composite(b);piece=img(key+'-dil')
        pic=Image.new('RGB',(1400,740),'#fafbf8');dr=ImageDraw.Draw(pic)
        imtext(dr,(34,18),'ART'+i+'   |   '+C[i][0],34,True);imtext(dr,(36,72),k+'   /   konstrukce 0.2.0   /   pasivní sestava P001',21)
        for j,x in enumerate((a,piece)):
            x.thumbnail((664,440));pic.paste(x,(j*700+(700-x.width)//2,130),x)
        imtext(dr,(35,597),'Vazba v montáži',23,True);imtext(dr,(724,597),'Samostatný díl',23,True);imtext(dr,(36,650),host,23)
        pic.save(dir/'umisteni.png',optimize=True)
        c=Canvas(str(p),pagesize=(420*mm,297*mm));c.setTitle('ART'+i+' · '+k+' · 0.2.0')
        ptext(c,15,279,'ART'+i+'   |   '+C[i][0],21,True);ptext(c,15,265,k+'    /    revize 0.2.0    /    mm    /    11. 12. 2026',12);rule(c,15,258,405,258)
        ptext(c,15,246,'Model součástky',14,True);c.drawImage(ImageReader(white(piece)),15*mm,153*mm,167*mm,88*mm,preserveAspectRatio=True)
        ptext(c,208,246,'Středový řez a skutečný rozsah řezu',14,True)
        rows=tt[key]; 
        if len(rows):
            trycuts=[rows[rows[:,0]==j,1:].reshape(-1,2,2) for j in range(3)]
            seg=max(trycuts,key=lambda x:np.prod(np.maximum(.001,np.ptp(x.reshape(-1,2),axis=0))) if len(x) else 0)
            lo=seg.reshape(-1,2).min(0);hi=seg.reshape(-1,2).max(0);size=hi-lo;k0=min(150/max(.001,size[0]),63/max(.001,size[1]));cx,cy=302,207
            qq=(seg-(lo+hi)/2)*k0+[cx,cy];draw=c.beginPath()
            for a0,b0 in qq:
                draw.moveTo(*(a0*mm));draw.lineTo(*(b0*mm))
            c.setStrokeColor('#2c6e71');c.setLineWidth(.7);c.drawPath(draw)
            left,right=cx-size[0]*k0/2,cx+size[0]*k0/2;rule(c,left,163,right,163)
            for x in [left,right]:rule(c,x,161,x,165)
            c.setFont('reg',10);c.setFillColor('#264f53');c.drawCentredString(cx*mm,165*mm,fmt(size[0])+' mm')
        rule(c,15,151,405,151);ptext(c,15,139,'Montážní rozhraní',13,True);ptext(c,15,129,host,11,True)
        for j,st in enumerate(textwrap.wrap(behavior,width=125)):ptext(c,15,117-7*j,st,11)
        ptext(c,15,88,'Obálka X × Y × Z v neutrální sestavě   '+' × '.join(fmt(z) for z in r['size_mm'])+' mm',12,True)
        ptext(c,15,78,mat(i),11);rule(c,15,69,405,69)
        ptext(c,15,58,'Servis a ověření',12,True)
        for j,st in enumerate(textwrap.wrap(serv,width=125)):ptext(c,15,47-7*j,st,11)
        ptext(c,15,17,'Studie holeně 0.4.0 • rozměrová zástavba • výrobní tolerance a chování při zatížení vyžadují vzorek.',10)
        c.save();rd=PdfReader(p);assert len(rd.pages)==1 and ('ART'+i) in rd.pages[0].extract_text() and k in rd.pages[0].extract_text()
        subprocess.run(['pdftoppm','-png','-scale-to','1100','-singlefile',str(p),str(TMP/('qa-'+key))],check=True)
    for begin in range(0,len(recs),7):
        group=recs[begin:begin+7];im=Image.new('RGB',(1040,math.ceil(len(group)/2)*367),'white')
        for j,r in enumerate(group):
            page=img('qa-'+r['i']+'-'+r['k']);page.thumbnail((516,363));im.paste(page,(j%2*520,j//2*367))
        im.save(TMP/('kontrola-'+str(begin)+'.png'))
    im=Image.new('RGB',(1440,880),'#fafbf8');dr=ImageDraw.Draw(im);imtext(dr,(36,20),'Jak jsou díly holeně připevněné',40,True);imtext(dr,(38,86),'Pasivní koleno P001   /   konstrukční studie 0.4.0',24)
    for j,key in enumerate(('celek','kapsa','019-podkolenni-prava-dil','018-podkolenni-prava-dil')):
        a=img(key);a.thumbnail((340,400));im.paste(a,(j*360+(360-a.width)//2,155+(400-a.height)//2),a)
    for j,(title,lines) in enumerate([('Rozpad sestavy',['75 účtovaných dílů na nohu.','Kotníkový svěr je reference.']),('Jednodílná kapsa',['Lem i čelní přepážky jsou','součástí tuhé stěny.']),('Výstelka',['Dva pružné knoflíky','se zaklapnou do pásu.']),('Uzavření manžety',['Překrytí přibližně 36,6 mm.','Střední otvor přijímá kolík.'])]):
        imtext(dr,(j*360+20,555),title,25,True)
        for i,st in enumerate(lines):imtext(dr,(j*360+20,623+i*42),st,19)
    imtext(dr,(37,797),'Pevnost lepených patek, pružných zámků i celého nosníku vyžaduje zkoušku na přípravku.',24)
    im.save(D/'rozpad.png',optimize=True)
if __name__=='__main__':run()
