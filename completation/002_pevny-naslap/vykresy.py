"""Vektorové výkresy v mm. Obrysy a průřezy se odečítají přímo z výrobního STL."""
from pathlib import Path
import os,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
OUT=Path(__file__).resolve().parent
TMP=Path(os.environ["EXO_002_QA"])
FONT=Path("C:/Windows/Fonts");pdfmetrics.registerFont(TTFont("R",str(FONT/"segoeui.ttf")));pdfmetrics.registerFont(TTFont("B",str(FONT/"segoeuib.ttf")))
ink="#203c45";gray="#547079";teal="#007865";fill="#d8eee4";grid="#baccc9"
def cut(tri,axis,t):
    a=tri[(tri[:,:,axis].min(1)<=t)&(tri[:,:,axis].max(1)>t)];segs=[]
    for i in range(3):
        x=a[:,i];y=a[:,(i+1)%3];lo=x[:,axis];hi=y[:,axis]
        k=((lo<=t)&(hi>t))|((hi<=t)&(lo>t))
        p=x[k]+(y[k]-x[k])*((t-lo[k])/(hi[k]-lo[k]))[:,None];segs.append((np.where(k)[0],p))
    result=[[] for _ in a]
    for ids,p in segs:
        for i,pt in zip(ids,p):result[i].append(pt)
    return np.array([q for q in result if len(q)==2])
def drawing(path,tag,side,sign,tri,mfg):
    c=canvas.Canvas(str(path),pagesize=(420*mm,297*mm));ver="0.1.0.1" if mfg else "0.1.0"
    c.setTitle("002 / "+tag+" / "+ver+" | Pevný nášlap")
    def tx(x,y,t,size=9,col=ink,b=False):
        c.setFillColor(HexColor(col));c.setFont("B" if b else "R",size);c.drawString(x*mm,(297-y)*mm,t)
    def ln(x,y,u,v,col=ink,w=.28):
        c.setStrokeColor(HexColor(col));c.setLineWidth(w*mm);c.line(x*mm,(297-y)*mm,u*mm,(297-v)*mm)
    def poly(pts,color=fill):
        p=c.beginPath()
        for i,(x,y) in enumerate(pts):
            (p.moveTo if i==0 else p.lineTo)(x*mm,(297-y)*mm)
        p.close();c.setFillColor(HexColor(color));c.setStrokeColor(HexColor(ink));c.setLineWidth(.3*mm);c.drawPath(p,fill=1)
    def dim(x,y,u,v,label,dx=0,dy=-1.8):
        ln(x,y,u,v,teal,.22);d=math.hypot(u-x,v-y);a,b=(u-x)/d,(v-y)/d
        for xx,yy,sg in ((x,y,1),(u,v,-1)):
            for h in (-.6,.6):ln(xx,yy,xx+2.3*a*sg-h*b,yy+2.3*b*sg+h*a,teal,.22)
        tx((x+u)/2+dx,(y+v)/2+dy,label,9,teal,True)
    def header(page,title):
        tx(14,13,"EXOSKELET   /   KOMPONENTA 002   /   "+tag.upper(),11,teal,True)
        tx(14,27,title,23,ink,True);tx(280,14,("Výrobní podklad" if mfg else "Návrhový výkres")+"   |   "+ver,11,ink,True)
        tx(280,24,"11. 12. 2026   •   mm   •   list "+str(page)+" / 2",10,gray);ln(14,33,406,33)
    def footnote():
        ln(14,273,406,273,grid);tx(14,282,"002 / "+tag+"   •   "+ver+"   •   1 kus   •   prostorová zkouška v obuvi EU 47",10,ink,True)
        tx(14,290,"Model definuje volné plochy. Výrobní tolerance a nosné upevnění vyžadují doplnění.",9,gray)
        tx(309,283,"Tisk listu A3 při 100 %",8,gray);ln(336,289,386,289);ln(336,287,336,291);ln(386,287,386,291);tx(351,287,"50 mm",8)
    centers=np.linspace(.0002,315.999,420);lo=[];hi=[];bottom=[];top=[]
    for st in centers:
        seg=cut(tri,1,48-st)
        lo.append(seg[:,:,0].min());hi.append(seg[:,:,0].max());bottom.append(seg[:,:,2].min());top.append(seg[:,:,2].max())
    header(1,"Pevný nášlap se stojinou  •  "+side)
    tx(15,46,"Půdorys od paty ke špičce   /   1 : 1,4",12,ink,True)
    k=1/1.4;x0=27;y0=104
    plan=lambda u,x:(x0+u*k,y0-(x+53*sign)*k)
    poly([plan(t,p) for t,p in zip(centers,hi)]+[plan(t,p) for t,p in zip(centers[::-1],lo[::-1])])
    for st,name in ((74,"A"),(225,"B")):
        x=x0+st*k;ln(x,61,x,145,gray,.14);tx(x-1,59,name,10,gray,True)
    end=x0+316*k;ln(x0,147,x0,156,gray);ln(end,147,end,156,gray);dim(x0,154,end,154,"316",dx=-3)
    topY=y0-54*k;lowY=y0+54*k;ln(253,topY,266,topY,gray);ln(253,lowY,266,lowY,gray);dim(265,topY,265,lowY,"108",dx=2.2,dy=2)
    tx(15,171,"Boční obrys   /   nejnižší plocha A0 jako výšková reference",11,ink,True)
    sideproj=lambda u,z:(x0+u*k,235-(z+43)*k)
    poly([sideproj(t,p) for t,p in zip(centers,top)]+[sideproj(t,p) for t,p in zip(centers[::-1],bottom[::-1])])
    yy=235-53.2*k;ln(87,yy,267,yy,grid,.14);ln(247,235,267,235,grid,.14);dim(265,yy,265,235,"53,2",dx=2.2,dy=1)
    tx(25,249,"PATA",8,gray,True);tx(232,249,"ŠPIČKA",8,gray,True)
    tx(292,50,"Řez A-A  •  74 mm od paty",11,ink,True)
    tx(292,58,"Skořepina a integrovaná stojina",9,gray)
    def draw_section(st,xo,yo,scale):
        for a,b in cut(tri,1,48-st+.017):
            ln(xo+(a[0]+53*sign)*scale,yo-(a[2]+43)*scale,xo+(b[0]+53*sign)*scale,yo-(b[2]+43)*scale,teal,.26)
    draw_section(74,346,107,.8)
    tx(292,130,"Řez B-B  •  225 mm od paty",11,ink,True);draw_section(225,346,153,.8)
    tx(292,165,"Tloušťka základny svisle 2,40 mm.",9)
    tx(292,179,"Podpatek i okraje se stáčejí ve dvou",9);tx(292,185,"směrech. Úplný tvar udává 3D model.",9)
    tx(292,211,"Materiál vzorku",12,ink,True);tx(292,220,"SLS PA12, referenčně EOS PA 2200",9)
    tx(292,228,"Objem 61,90 cm³   •   hmotnost cca 57,6 g",9)
    tx(292,245,"Čelo stojiny míří ven na stranu "+("X+." if sign>0 else "X−."),9)
    footnote();c.showPage()
    header(2,"Montážní čelo a slepá kapsa")
    tx(15,48,"Čelo stojiny   /   prostorová obálka rozhraní",12,ink,True)
    # Face profile in its tangent plane. Rear of flange at the left of the enlargement.
    scale=5.0;fx=42.;fy=153.
    def pt(s,z):return (fx+s*scale,fy-z*scale)
    def roundrect(x,y,w,h,r,fillcol):
        c.setFillColor(HexColor(fillcol));c.setStrokeColor(HexColor(ink));c.setLineWidth(.35*mm)
        c.roundRect(x*mm,(297-y-h)*mm,w*mm,h*mm,r*mm,fill=1)
    roundrect(fx,fy-15.7*scale,23.4*scale,15.7*scale,2.4*scale,fill)
    for s0 in (5.5,17.5):
        x,y=pt(s0,9.5);c.setFillColor(HexColor("#ffffff"));c.circle(x*mm,(297-y)*mm,2.07*scale*mm,stroke=1,fill=1)
        ln(x-12,y,x+12,y,gray,.13);ln(x,y-12,x,y+12,gray,.13)
    xx,yy=pt(7.8,5.55);roundrect(xx,yy,7.4*scale,3.4*scale,1.05*scale,"#ffffff")
    x1,x2=pt(5.5,0)[0],pt(17.5,0)[0];ln(x1,91,x1,65,gray,.15);ln(x2,91,x2,65,gray,.15)
    dim(x1,66,x2,66,"12,00",dx=-4);dim(fx,164,fx+23.4*scale,164,"23,40",dx=-4);ln(fx,153,fx,166,gray,.14);ln(fx+23.4*scale,153,fx+23.4*scale,166,gray,.14)
    dim(28,fy-15.7*scale,28,fy,"15,70",dx=-10);ln(28,fy,42,fy,gray,.14);ln(28,fy-15.7*scale,42,fy-15.7*scale,gray,.14)
    tx(22,180,"Obě osy jsou 47,00 mm nad A0 a 68,00 / 80,00 mm od nejzadnější hrany paty.",9)
    tx(22,189,"Od zadní hrany čela je první osa 5,50 mm. Rohy čela R2,40.",9)
    tx(22,208,"Souřadnice vůči ose kotníku při přímé záměně",12,ink,True)
    tx(22,222,"Osy otvorů   Y −20 / −32 mm,   Z +4 mm.",10)
    tx(22,232,"Rovina čela   X "+("−6,50" if sign>0 else "+6,50")+" mm.   Osa kotníku je v počátku lokální soustavy.",10)
    tx(22,242,"Střed kapsy   Y −26,00 mm,   Z −1,65 mm.",10)
    tx(211,50,"Detail rozhraní",13,ink,True)
    details=[("2× slepá obálka pro M4","Ø4,14 × 7,50 hluboko od roviny čela."),
             ("Kapsa pro smykový klíč","7,40 × 3,40 mm, rohy R1,05, hloubka 2,55 mm."),
             ("Tloušťka stojiny u čela","9,25 mm; za dnem slepých obálek zůstává 1,75 mm."),
             ("Geometrie protikusu","Klíč vyčnívá 2,20 mm; vůle 0,20 mm na bok, 0,35 mm u dna."),
             ("Montážní šrouby","M4 jsou součástí protikusu. Špička zasahuje 6,70 mm za čelo."),
             ("Výrobní revize 0.1.0.1","Přesný rozměrový vzorek s hladkými otvory. Ø4,14 neposkytne"),
             ("","podklad pro přímé vyříznutí závitu M4. Nosné přichycení vyžaduje"),
             ("","zvláštní výrobní revizi s definovaným závitem nebo vložkou.")]
    yy=66
    for title,desc in details:
        if title:tx(211,yy,title,10,teal,True);yy+=7
        tx(211,yy,desc,10);yy+=8
    tx(211,224,"Přejímka prostorového vzorku",12,ink,True)
    tx(211,235,"Změřit čelo, polohy a hloubky otvorů i kapsy. S původní vidlicí",10)
    tx(211,242,"ověřit dosednutí a snímatelnost v pracovním okně bočnice.",10)
    tx(211,252,"Použití na člověku a únosnost této geometrie nebyly ověřeny.",10,gray)
    footnote();c.showPage();c.save()
def preview(base,tag,side):
    im=Image.new("RGB",(1480,750),"#eef2ed");d=ImageDraw.Draw(im)
    def txt(x,y,t,sz,b=False,col=ink):d.text((x,y),t,font=ImageFont.truetype(str(FONT/("segoeuib.ttf" if b else "segoeui.ttf")),sz),fill=col)
    txt(30,18,"002  /  "+side+"  /  EU 47",19,True,teal);txt(29,55,"Pevný nášlap v pracovní sestavě",38,True)
    for i in range(2):
        pic=Image.open(TMP/(tag+"-"+str(i)+".png")).convert("RGB");pic.thumbnail((695,435))
        im.paste(pic,(30+i*725,135))
    txt(30,587,"Nášlap uvnitř obuvi",23,True);txt(755,587,"Boční spoj s vidlicí kotníku",23,True)
    txt(30,630,"Zelený je celý jeden díl včetně stojiny. Vidlice a šrouby jsou šedé, místní pracovní bočnice zlatá.",21)
    txt(30,682,"Poloha podle studie 0.6.0. Výstelka je pro tento pohled skrytá.",18,False,gray)
    im.save(base/"umisteni.png")
for tag,side,sg in (("47-prava","pravá X+",1),("47-leva","levá X−",-1)):
    b=OUT/"varianty"/tag;p=OUT/"manufactory/varianty"/tag/"0.1.0.1"
    arr=np.frombuffer(next(p.glob("*.stl")).read_bytes(),dtype=np.dtype([("n","<f4",3),("v","<f4",(3,3)),("a","<u2")]),offset=84)["v"].astype(float)
    drawing(b/"vykres.pdf",tag,side,sg,arr,False);drawing(p/"vykres-vyrobni.pdf",tag,side,sg,arr,True);preview(b,tag,side)
