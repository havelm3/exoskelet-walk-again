"""Vysází popisky ke snímkům z nahled-naslap-eu47.py. Vstupní adresář za názvem skriptu."""
from pathlib import Path
import sys
from PIL import Image,ImageDraw,ImageFont
DIR=Path(__file__).resolve().parent.parent
source=Path(sys.argv[1])
def sheet(name,title,subtitle,panels,foot):
    rows=len(panels)//2
    w,h=1560,152+rows*485+72
    im=Image.new("RGB",(w,h),"#f2f4ef");draw=ImageDraw.Draw(im)
    def label(x,y,msg,px,bold=False,col="#19333c"):
        face=Path("C:/Windows/Fonts")/("arialbd.ttf" if bold else "arial.ttf")
        draw.text((x,y),msg,font=ImageFont.truetype(str(face),px),fill=col)
    label(45,28,title,44,True)
    label(47,93,subtitle,23)
    for pos,(idx,head,caption) in enumerate(panels):
        x=45+(pos%2)*745;y=150+(pos//2)*485
        image=Image.open(source/f"naslap-{idx}.png").convert("RGB")
        image.thumbnail((720,407),Image.Resampling.LANCZOS)
        im.paste(image,(x,y))
        label(x,y+411,head,24,True)
        label(x,y+444,caption,18)
    label(46,h-49,foot,19,False,"#006f65");im.save(DIR/name)
sheet("nahledy/studie-naslapu-eu47.png","Nášlap pro EU 47","Strana X+ v životní velikosti • zástavba do účelové boty • přední část míří na snímcích doleva",
 [(0,"Původní chodidlo","Pracovní nosná deska 250 × 98 mm a senzorová vrstva."),
  (1,"EU 47 v témže měřítku","Pod patou je modrá zásuvka pro oranžový jazýček."),
  (2,"Rozložení 16 tlakových zón","Pohled shora po sejmutí TPU a víka kanálu."),
  (3,"Rozpad chodidla","TPU s pevnou patkou nahoře, měřicí vrstva uprostřed.")],
 "Zobrazeny jsou spodní části účelové obuvi. Rozměry vycházejí z článku 001/47 a pracovního třmenu v Blenderu.")
sheet("nahledy/studie-naslapu-eu47-spoj.png","Jak drží vložka za patou","Pevný jazýček patří k měkké vložce. Modrá zásuvka je přišroubovaná k nosné desce.",
 [(5,"Spojeno","Čep M3 prochází z boku a zašroubuje se do protější lícnice."),
  (4,"Čep ven, potom zvednout","Dvojice otvorů v ploché kotvě je vyplněna TPU při zalití.")],
 "V detailu jsou skryté měkké vrstvy a okolní deska. Klíčové plochy vpředu, vzadu i na bocích vedou patku proti pootočení.")
