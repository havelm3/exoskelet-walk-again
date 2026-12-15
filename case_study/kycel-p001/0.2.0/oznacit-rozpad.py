"""Render a labeled exploded/assembled figure from registered part pixels and measured mesh sections."""
from pathlib import Path
import json
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageColor
D=Path(__file__).resolve().parent
P=D/'.pracovni'
def read(p):return json.loads(p.read_text(encoding='utf8'))
def font(n,b=False):return ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib.ttf' if b else 'segoeui.ttf'),n)
rows=read(D/'objekty-rozpadu.json')['objects']
maps=np.load(P/'objekty-rozpadu.npz')
raw=Image.open(P/'rozpad.png').convert('RGBA')
c={'024':'#5f7387','028':'#a14483','029':'#caa534','030':'#076cbb','034':'#87a8a9','037':'#146b8e','038':'#933b79','041':'#e78624','042':'#9b4d25','044':'#339762','045':'#7e919d','046':'#347472','047':'#236baa','048':'#c5d4d7'}
ink='#183c42'
page=Image.new('RGB',(1740,1240),'#edf3f1')
draw=ImageDraw.Draw(page)
def label(xy,msg,n=22,b=False,fill=ink):
    draw.text(xy,msg,font=font(n,b),fill=fill)
def card(box):
    draw.rounded_rectangle(box,radius=16,fill='#ffffff',outline='#cad7d4',width=2)
def rgb(code):return ImageColor.getrgb(c.get(code,'#6b8387'))
def render(view,color_ids,base=False):
    arr=maps[view]
    if base:
        canvas=Image.new('RGBA',raw.size,'white');canvas.alpha_composite(raw);out=np.array(canvas.convert('RGB'))
    else:out=np.full((*arr.shape,3),255,np.uint8)
    for r in rows:
        mask=arr==r['id'];i=r['article']
        if i in color_ids:out[mask]=rgb(i)
        elif not base:out[mask]=(192,207,207)
    return Image.fromarray(out)
def place(im,crop,rect):
    x,y,x1,y1=rect;w,h=x1-x,y1-y
    sn=im.crop(crop);sf=min(w/sn.width,h/sn.height);sz=(round(sn.width*sf),round(sn.height*sf))
    sn=sn.resize(sz,Image.Resampling.LANCZOS);x+=(w-sn.width)//2;y+=(h-sn.height)//2;page.paste(sn,(x,y))
    return lambda pt: (round(x+(pt[0]-crop[0]+.5)*sf),round(y+(pt[1]-crop[1]+.5)*sf))
def tag(pt,where,text,i):
    x,y=where;p=pt
    sz=draw.textbbox((0,0),text,font=font(18,True));w=sz[2]+16; h=30
    color=c.get(i,'#536766')
    draw.line([p,(x+w//2,y+h//2)],fill=color,width=3)
    draw.ellipse((p[0]-3,p[1]-3,p[0]+3,p[1]+3),fill=color)
    draw.rounded_rectangle((x,y,x+w,y+h),radius=5,fill='white',outline=color,width=2)
    draw.text((x+8,y+2),text,font=font(18,True),fill=color)
def bullet(x,y,i,txt):
    draw.rounded_rectangle((x,y+3,x+15,y+18),3,fill=c[i])
    label((x+23,y-2),txt,19)
label((34,18),'Co drží drobné díly pravé kyčle',43,True)
label((36,82),'P001   /   S08   /   sestava 005, revize 0.2.0   •   poloha ve snímku byla určena první zasaženou plochou skutečné sítě',22)
card((25,136,844,630));card((862,136,1715,630));card((25,649,844,1185));card((862,649,1715,1185))
label((49,154),'Rozpad 1  /  orientace podle původního panelu',26,True)
tr=place(render('rozpad',[],True),(110,23,606,524),(214,203,771,611))
def pos(i,view='rozpad'):return next(r[view]['bod'] for r in rows if r['id']==i)
for i,w,s,art in [(61,(56,238),'046  příložka','046'),(65,(601,232),'047  čtyři M4','047'),(72,(49,418),'030  šroub','030'),(68,(49,469),'028  patka','028'),(81,(45,529),'041 a 044  filmy','041'),(9,(592,510),'024  řada M5','024')]:
    target=pos(i) if i!=9 else next(r['rozpad']['bod'] for r in rows if r['article']=='024' and 'unášeč' in r['object'])
    tag(tr(target),w,s,art)
label((885,154),'Rozpad 1  /  zvětšená část kolem komory',26,True)
tr=place(render('rozpad',{'037','038','041','042','044','030','028'},True),(117,253,327,430),(908,228,1650,576))
for i,w,s,art in [(85,(1258,214),'044-B','044'),(82,(1366,214),'041-B','041'),(83,(1080,217),'042-B','042'),(80,(1573,273),'038-B','038'),(78,(1559,324),'037-B','037'),(77,(1428,465),'037-A','037'),(79,(1428,540),'038-A','038'),(81,(1237,574),'041-A','041'),(84,(1110,574),'044-A','044'),(68,(901,495),'028','028'),(72,(900,417),'030','030')]:
    tag(tr(pos(i)),w,s,art)
label((49,666),'Rozpad 0  /  osový řez malým šroubem',26,True)
label((49,706),'Patka 028 a film 029 jsou za clonou 048.',20)
data=read(P/'rez-sroubem.json')
scale=39;x0,y0=75,921;xm=8
def point(x,y):return (int(x0+scale*x),int(y0-scale*y))
for i in ('045','048','029','028','030'):
    for y,spans in data[i]:
        for lo,hi in spans:
            if lo>=xm:continue
            draw.line([point(lo,y),point(min(hi,xm),y)],width=2,fill=c[i])
for j,(i,s) in enumerate([('030','030  šroub M2,5 × 0,45'),('048','048  čelní clona'),('028','028  závitová patka'),('029','029  lepicí film 0,25 mm'),('045','045  nosný protikus')]):
    bullet(421,779+j*42,i,s)
label((49,1101),'Hlava dosedá. Zasunutí 2,10 mm, ke dnu zbývá 0,80 mm.',20,True)
label((49,1134),'Síť patky zobrazuje pilot Ø2,08–2,10 mm. Vnitřní závit se musí vyřezat.',18)
label((885,666),'Rozpad 0  /  sestavená zadní komora 034',26,True)
label((885,706),'Nosič 045 je skrytý, aby byly vidět obě lepicí plochy.',20)
tr=place(render('kapsa',{'034','037','038','041','042','044'}),(209,28,508,518),(945,752,1214,1153))
for j,(i,s) in enumerate([('034','034  pevná komora'),('037','037  stírací břit v podříznutí'),('038','038  těsnění v podříznutí'),('042','042  měkká pata na konci B'),('041','041  vnitřní film na nosič 045'),('044','044  vnější film na nosič 045')]):
    bullet(1245,775+j*48,i,s)
tag(tr(pos(84,'kapsa')),(1135,1137),'A','044')
tag(tr(pos(85,'kapsa')),(900,754),'B','044')
label((35,1199),'V obou stavech značí stejná barva stejný artikl. Rozměry vycházejí z CAD, adheze a pevnost potřebují zkoušku.',19)
a=np.array(raw)[:,:,3]>=128;b=maps['rozpad']!=0
iou=float((a&b).sum()/(a|b).sum())
assert iou>.99
print('Shoda masky s publikovaným renderem',iou)
page.save(D/'drobne-dily-rozpad-a-slozeno.png')

