from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
p=Path(__file__).resolve().parent
im=Image.new('RGB',(1490,850),'#eaf0f1');d=ImageDraw.Draw(im)
def text(x,y,t,z=21):d.text((x,y),t,font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',z),fill='#143544')
text(34,18,'Přímější holenní nosník k původnímu nášlapu 002',37);text(36,78,'P001   /   studie 0.8.0   /   boční pohled ve stejném měřítku   /   oranžová označuje nosník a lištu',20)
for i,n in enumerate(('Původní P001','Nová dráha bérce')):
    x=16+i*476;d.rounded_rectangle((x,130,x+460,821),14,fill='white');text(x+20,146,n,26)
    g=Image.open(p/f'.s08-{i}-0.png').convert('RGBA');g.thumbnail((444,603),Image.Resampling.LANCZOS);im.paste(g,(x+(460-g.width)//2,209),g)
d.rounded_rectangle((970,130,1474,821),14,fill='white');text(988,147,'Kotník a boční přípoj',25)
for i,label in enumerate(('Původní vidlice','Nová krátká vidlice nad původní přírubou')):
    text(988,201+i*296,label,18);g=Image.open(p/f'.s08-{i}-1.png').convert('RGBA');g.thumbnail((479,245),Image.Resampling.LANCZOS);im.paste(g,(985,233+i*296),g)
im.save(p/'pred-po.png',optimize=True)
for f in p.glob('.s08-*.png'):f.unlink()
