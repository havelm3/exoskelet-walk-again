"""Vektorový výkres a porovnání projekcí Blenderu. Viz popis.md."""
import json
import struct
import sys
from pathlib import Path
from math import hypot
from PIL import Image,ImageDraw,ImageFilter,ImageChops,ImageFont
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from geometrie import LENGTH,interpolate,height

HERE=Path(__file__).resolve().parent
BUILD=HERE.parents[1]/"manufactory/varianty/47/0.1.0.1"
ROOT=HERE.parents[3]
FONT=Path("C:/Windows/Fonts")
REG,BOLD=FONT/"arial.ttf",FONT/"arialbd.ttf"
for n,p in [("A",REG),("AB",BOLD)]: pdfmetrics.registerFont(TTFont(n,str(p)))

def section(s):
    """Top boundary of the actual exported triangles, sampled by an exact Y plane."""
    data=(BUILD/"001-47-0.1.0.1-mm.stl").read_bytes()
    points={}
    for rec in struct.iter_unpack("<12fH",data[84:]):
        v=[rec[i:i+3] for i in (3,6,9)]
        for a,b in zip(v,v[1:]+v[:1]):
            if a[1]==b[1] or not min(a[1],b[1])<=-s<=max(a[1],b[1]): continue
            t=(-s-a[1])/(b[1]-a[1])
            x=round(a[0]+t*(b[0]-a[0]),5)
            z=a[2]+t*(b[2]-a[2])
            if z>0: points[x]=max(z,points.get(x,0))
    return sorted(points.items())

def drawing(path,version):
    c=canvas.Canvas(str(path),pagesize=(420*mm,297*mm))
    c.setTitle("001 / 47 | Ergonomická vložka | "+version)
    dark="#19313A"
    teal="#006D64"
    def line(x,y,u,v,col=dark,w=.23):
        c.setStrokeColor(HexColor(col)); c.setLineWidth(w*mm)
        c.line(x*mm,(297-y)*mm,u*mm,(297-v)*mm)
    def words(x,y,s,size=8,bold=False,col=dark):
        c.setFillColor(HexColor(col)); c.setFont("AB" if bold else "A",size)
        c.drawString(x*mm,(297-y)*mm,s)
    def poly(pts,fill):
        p=c.beginPath()
        p.moveTo(pts[0][0]*mm,(297-pts[0][1])*mm)
        for x,y in pts[1:]: p.lineTo(x*mm,(297-y)*mm)
        p.close()
        c.setFillColor(HexColor(fill)); c.setStrokeColor(HexColor(dark)); c.setLineWidth(.3*mm)
        c.drawPath(p,fill=1,stroke=1)
    def double(x,y,u,v):
        line(x,y,u,v)
        l=hypot(u-x,v-y); a,b=(u-x)/l,(v-y)/l
        for p,q,sgn in [(x,y,1),(u,v,-1)]:
            for h in [-.8,.8]: line(p,q,p+sgn*3*a-h*b,q+sgn*3*b+h*a)
    words(15,13,"EXOSKELET   /   KOMPONENTA 001",10,True,teal)
    words(15,27,"Ergonomická vložka pro obuv EU 47",24,True)
    words(304,15,"STRANA X+     /     LIST 1 Z 1",10,True)
    words(304,25,"Revize "+version+"     |     11. 12. 2026",10)
    line(15,32,405,32)
    words(15,40,"PŮDORYS   /   od paty ke špičce",10,True)
    words(165,40,"Mediální okraj ve výkresu nahoře. Datum A tvoří rovná spodní plocha.",8)
    x0,y0=37,110
    seq=[LENGTH*i/500 for i in range(501)]
    poly([(x0+s,y0+interpolate(s,1)) for s in seq]+[(x0+s,y0+interpolate(s,2)) for s in reversed(seq)],"#D9EEE8")
    for s,tag in [(42,"A"),(110,"B"),(219,"C")]:
        x=x0+s
        line(x,y0+interpolate(s,1)-3,x,y0+interpolate(s,2)+3,teal,.18)
        words(x-1,y0+interpolate(s,2)+8,tag,9,True,teal)
    for x,y in [(x0,y0),(x0+316,y0-13)]: line(x,49,x,y-2,"#718689",.15)
    double(x0,51,x0+316,51)
    words(x0+145,49,"316,0",10,True)
    for x,y in [(x0+241,y0-53),(x0+219,y0+55)]: line(x+1,y,374,y,"#718689",.13)
    double(372,y0-53,372,y0+55)
    words(376,109,"108,0",10,True)
    words(376,115,"obálka",8)
    words(16,182,"PŘÍČNÉ ŘEZY   /   pohled od paty, mediální okraj vlevo",11,True)
    words(249,182,"Všechny pohledy 1 : 1 na A3 při tisku 100 %.",9)
    line(15,186,405,186)
    for cx,s,tag,title in [(65,42,"A","Pata"),(184,110,"B","Klenba"),(322,219,"C","Přednoží")]:
        l,r=interpolate(s,1),interpolate(s,2)
        base=226
        words(cx-42,198,tag+"–"+tag+"     "+title,12,True,teal)
        words(cx-42,204,f"Řez {s} mm od paty",9)
        contour=section(s)
        l,r=contour[0][0],contour[-1][0]
        poly([(cx+l,base),(cx+r,base)]+[(cx+x,base-z) for x,z in reversed(contour)],"#95C9BA")
        for x in (cx+l,cx+r): line(x,base+1,x,base+11,"#718689",.15)
        double(cx+l,base+9,cx+r,base+9)
        words(cx-7,base+15,("{:.1f}".format(r-l)).replace(".",","),9,True)
        peak=max(z for x,z in contour)
        words(cx-40,251,f"Výška v řezu   {peak:.2f} mm".replace(".",","),9)
    line(15,258,405,258)
    words(15,267,"MATERIÁL",8,True,teal); words(15,274,"Prusament TPU 95A • FFF",10)
    words(113,267,"TLOUŠŤKA OD DATUM A",8,True,teal); words(113,274,"2,80 až 9,32 mm",10)
    words(228,267,"VÝROBNÍ DEFINICE",8,True,teal); words(228,274,"Editovatelný model a STL v mm",10)
    line(351,272,401,272); line(351,270,351,274); line(401,270,401,274); words(368,268,"50 mm",8)
    words(15,287,"Návrhové kóty v mm. Tolerance obrysu, výšky a povrchu vyžadují vzorek, fyzickou obuv a dohodu s výrobcem.",9)
    c.showPage(); c.save()

def preview(data):
    green="#008976"; blue="#496778"; amber="#C2591D"; dark="#142D38"; bg="#F6F7F1"
    im=Image.new("RGB",(1560,970),bg)
    dr=ImageDraw.Draw(im)
    def text(x,y,s,sz,b=False,col=dark):
        dr.text((x,y),s,font=ImageFont.truetype(str(BOLD if b else REG),sz),fill=col)
    text(55,32,"001   /   VLOŽKA   /   EU 47",22,True,green)
    text(52,70,"Kam dosáhne špička v současné sestavě?",48,True)
    text(55,139,"Otevřený hlavní model • strana X+ • společná zadní hrana vložek • pohled shora",24)
    # Actual source triangles projected into sensor-local plan, in shared metric scale.
    def project(p):
        x,y,z=p
        return (int(225+(48-y)*3.02),int(422+(x+54)*3.02))
    for key,color,fill in [("new",green,"#CAE7DC"),("sole",blue,"#CFDADD"),("sensor",amber,"#F7D6AE")]:
        vertices,fs=data[key]
        points=list(map(project,vertices))
        mask=Image.new("L",im.size,0)
        ink=ImageDraw.Draw(mask)
        for f in fs: ink.polygon([points[i] for i in f],fill=255)
        im.paste(fill,mask=mask)
        edge=ImageChops.subtract(mask,mask.filter(ImageFilter.MinFilter(5)))
        im.paste(color,mask=edge)
        if key=="new": new_edge=edge
    im.paste(green,mask=new_edge)
    text(55,220,"PATA",19,True)
    text(1080,220,"ŠPIČKA",19,True)
    for k,color,title,y in [("sensor",amber,"Senzorová vložka",625),("sole",blue,"Nosná opora",672),("new",green,"Ergonomická EU 47",719)]:
        p,fs=data[k]
        lo=min(v[1] for v in p); hi=max(v[1] for v in p)
        start,end=project((0,hi,0))[0],project((0,lo,0))[0]
        dr.line((start,y,end,y),fill=color,width=3)
        for x in (start,end): dr.line((x,y-6,x,y+6),fill=color,width=3)
        text(55,y-25,title,17,True,color); text(end+12,y-11,f"{hi-lo:.0f} mm",19,True,color)
    front=Image.open(ROOT/"design/nahledy/osazena-strana.png").convert("RGB")
    front=front.crop((0,61,front.width//2,front.height))
    front.thumbnail((289,355),Image.Resampling.LANCZOS)
    im.paste(front,(1225,230))
    dr.ellipse((1370,528,1431,558),outline="#75FFE1",width=4)
    text(1224,604,"X+ v hlavní sestavě",19,True)
    text(1224,640,"Obuv a elektronika",17)
    text(1224,665,"jsou pro přehlednost",17)
    text(1224,690,"v půdorysu skryté.",17)
    dr.line((55,793,1498,793),fill="#A0B1AE",width=2)
    text(55,820,"+78 mm před nosnou oporou",31,True,green)
    text(55,870,"Při této poloze přesahuje špička také pracovní obuv o 84 mm a původní senzor o 90 mm.",22)
    text(55,908,"Kontrola povrchů našla průnik s pracovní botou, nosnou oporou i vývodem FPC.",22)
    im.save(HERE/"umisteni.png")

if __name__=="__main__":
    drawing(HERE/"vykres.pdf","0.1.0")
    drawing(BUILD/"vykres-vyrobni.pdf","0.1.0.1")
    preview(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")))
