"""Section through the same X+ lower mounting screw before and after the standoff update."""
from pathlib import Path
import json
from PIL import Image,ImageDraw,ImageFont
D=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_text(encoding='utf8'))
def font(n,b=False):return ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib.ttf' if b else 'segoeui.ttf'),n)
image=Image.new('RGB',(1490,893),'#f1f5f4');draw=ImageDraw.Draw(image)
colors={'045':'#a9b8c2','048':'#cbdcde','029':'#eebb45','028':'#ba4982','030':'#126ba6'}
def text(x,y,s,n=23,b=False,fill='#1d4445'):draw.text((x,y),s,font=font(n,b),fill=fill)
text(37,18,'Patka 028 se šroubuje do nosiče 045',42,True)
text(39,81,'Pravá kyčel P001  /  řez stejnou montážní osou při složené cloně  /  rozměry v mm',23)
for j,(version,title,path,shift) in enumerate([('0.2.0','Hladký pilot a lepicí film',D.parent/'0.2.0/.pracovni/rez-sroubem.json',-.88),('0.3.0','Dvě pravé šroubovice',D/'.pracovni/rez.json',0)]):
    data=read(path);left=25+j*729
    draw.rounded_rectangle((left,140,left+710,672),radius=15,fill='white',outline='#c6d5d1',width=2)
    text(left+22,155,version+'    '+title,26,True)
    cx,cy=left+95,405;scale=45.
    def pt(x,y):return int(cx+scale*x),int(cy-scale*y)
    for i in ('045','048','029','028','030'):
        for y,spans in data.get(i,[]):
            for a,b in spans:
                a+=shift;b+=shift
                if a>12.85:continue
                draw.line([pt(a,y),pt(min(b,12.85),y)],width=2,fill=colors[i])
    y=618
    text(left+22,y,'Zasunutí šroubu 2,10. Film 0,25.' if j==0 else 'Zasunutí 030 do 028  2,09. Svorník 028 do 045  5,00.',20,True)
    if j:
        for a,b,off,cap in [(4.5,9.5,-2.38,'5,00'),(9.5,11.,2.15,'1,50')]:
            x0,y0=pt(a,off);x1,y1=pt(b,off);draw.line((x0,y0,x1,y1),fill='#273e3c',width=2)
            for x in (x0,x1):draw.line((x,y0-7,x,y0+7),fill='#273e3c',width=2)
            bb=draw.textbbox((0,0),cap,font=font(18,True));xx=(x0+x1-bb[2])/2
            draw.rectangle((xx-2,y0+3,xx+bb[2]+2,y0+26),fill='white');text(xx,y0+2,cap,18,True)
for j,(i,s) in enumerate([('030','030  šroub M2,5'),('048','048  clona'),('028','028  patka'),('045','045  nosič'),('029','029  původní film')]):
    x=40+j*291;draw.rounded_rectangle((x,710,x+19,729),radius=4,fill=colors[i]);text(x+27,703,s,21,True)
text(39,762,'Patka má šestihran pro klíč 6 mm. Krajní dosedací plochy jsou v řezu v kontaktu.',22)
text(39,801,'Volná délka ke dnu je 0,80 mm u M2,5 a 1,50 mm u M4. Únosnost, předpětí a servisní momenty vyžadují vzorek.',20)
text(39,851,'Sestava 005   •   měřeno na uložených sítích   •   11. 12. 2026',17,False,'#4c6461')
image.save(D/'patka-pred-a-po.png')
