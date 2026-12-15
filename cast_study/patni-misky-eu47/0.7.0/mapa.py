"""Map the local shoe-wall bounds in native shoe Y/Z, from reopened meshes."""
import json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
p=Path(__file__).resolve().parent
r=json.loads((p/'mereni.json').read_text(encoding='utf8'))
im=Image.new('RGB',(1080,655),'#f8faf9');d=ImageDraw.Draw(im)
def text(x,y,msg,size=20,color='#143140'):
    d.text((x,y),msg,font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',size),fill=color)
def xy(y,z):return (126+(y+60)*5.45,560-(z-28)*5.45)
def box(b,fill=None,outline=None,w=3):
    left,bottom=xy(b[0],b[2]);right,top=xy(b[1],b[3]);d.rectangle((left,top,right,bottom),fill=fill,outline=outline,width=w)
text(35,21,'Bočnice boty a prostor pro levou lištu',35)
text(37,76,'Pohled do roviny Y/Z   ·   obálky změřených průniků a servisních poloh',19)
for z in range(30,106,10):
    xx,yy=xy(-60,z);d.line((xx,yy,xy(28,z)[0],yy),fill='#dbe4e5');text(xx-53,yy-12,str(z),16)
for y in range(-60,29,10):
    xx,yy=xy(y,28);d.line((xx,yy,xx,xy(y,105)[1]),fill='#dbe4e5');text(xx-14,yy+9,str(y).replace('-','−'),16)
a=r['X−']['obalky_zasahu_plneho_panelu_v_souradnicich_obuvi_mm']
box([a[0][1],a[1][1],a[0][2],a[1][2]],'#c5e1df','#70aaa7',1)
box([-47,8,46,99],outline='#899995');box([-35,20,39,77],outline='#087c7b',w=4)
bounds=next(x['plny_neorezany_STL_vs_lista_a_pouzdro'][0] for x in r['X−']['pohyb'] if x['plny_neorezany_STL_vs_lista_a_pouzdro'][0])
box([bounds[0][1],bounds[1][1],bounds[0][2],bounds[1][2]],'#dd754f','#9a3828',2)
text(16,123,'Z [mm]',16);text(265,602,'Podélná poloha Y v botě [mm]',18)
for i,(c,t1,t2) in enumerate((('#899995','Okno 0.6.0','55 × 53 mm.'),('#087c7b','Nové okno','55 × 38 mm, spodní okraj Z = 39 mm.'),('#70aaa7','Obsazená část panelu','Obálka misky, vidlice a šroubů při servisu.'),('#dd754f','Průnik do původního pláště','Levá lišta při −9° a −10°, výše u límce.'))):
    y=153+i*96;d.rounded_rectangle((655,y+8,680,y+26),4,fill=c);text(697,y,t1,22);text(697,y+36,t2,16)
text(656,557,'Barevné plochy jsou obálky v projekci.',17)
im.save(p/'bocnice.png',optimize=True)
