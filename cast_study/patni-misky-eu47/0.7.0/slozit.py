from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import json
p=Path(__file__).resolve().parent
def font(s):return ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',s)
im=Image.new('RGB',(1490,780),'#eef3f4');d=ImageDraw.Draw(im)
def text(pt,t,size=21,col='#173240'):d.text(pt,t,font=font(size),fill=col)
text((34,20),'Kotníková opora P001',42);text((36,81),'Studie 0.7.0   /   místní přenos svislé reakce z nášlapu do vidlice',23)
for i,(t,cap) in enumerate((('01    Původní přípoj','Klíč přenáší reakci před osou čepu.'),('02    Nové spodní sedlo','Vidlice se opírá spodkem přímo o misku.'),('03    Příčný řez novým spojem','Pohled v ose boty, řez středem čepu.'))):
    x=18+490*i;d.rounded_rectangle((x,137,x+475,706),14,fill='white')
    text((x+15,157),t,26);text((x+15,205),cap,17)
    if i<2:
        g=Image.open(p/f'.pohled-{i}.png').convert('RGBA');g.thumbnail((465,416),Image.Resampling.LANCZOS);im.paste(g,(x+(475-g.width)//2,238),g)
        text((x+18,650),('Rameno v neutrálu    27,09 mm','Rameno v neutrálu    ≈ 0,03 mm')[i],22)
    else:
        draw=json.loads((p/'.rez.json').read_text(encoding='utf8'))
        pix=lambda a:(round(x+331+6.6*a[0]),round(353-6.6*a[1]))
        limit=(x+7,251,x+468,621)
        layer=Image.new('RGB',(475,372),'white');ld=ImageDraw.Draw(layer)
        colors={'miska':'#bb6524','vidlice':'#296285','lišta':'#61836d','čep':'#242f39','výstelka':'#779a8d'}
        for name,rows in draw.items():
            for pair in rows:
                pts=[(pix(v)[0]-x,pix(v)[1]-250) for v in pair];ld.line(pts,fill=colors[name],width=3)
        im.paste(layer,(x,250))
        text((x+13,654),'Lícnice 4,5  /  oko 7  /  lícnice 4,5 mm',20)
text((33,735),'Oranžová  nášlap a sedlo      •      Modrá  vidlice      •      Rozměry jsou nominální, zatížení a skutečná obuv čekají na ověření.',20)
im.save(p/'pred-po.png',optimize=True)
for f in ('.pohled-0.png','.pohled-1.png','.rez.json'):(p/f).unlink()
