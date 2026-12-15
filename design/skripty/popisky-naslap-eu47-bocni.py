"""Sazba dvou přehledů ze skutečných snímků Blenderu."""
from pathlib import Path
import sys
from PIL import Image,ImageDraw,ImageFont
DIR=Path(__file__).resolve().parent.parent
SOURCE=Path(sys.argv[1])
def page(name,title,sub,panels,foot):
    rows=len(panels)//2;w,h=1560,152+rows*485+72
    im=Image.new("RGB",(w,h),"#f2f4ef");d=ImageDraw.Draw(im)
    def label(x,y,msg,px,b=False,col="#19333c"):
        d.text((x,y),msg,font=ImageFont.truetype("C:/Windows/Fonts/"+("arialbd.ttf" if b else "arial.ttf"),px),fill=col)
    label(45,28,title,44,True);label(47,93,sub,23)
    for pos,(idx,head,caption) in enumerate(panels):
        x=45+(pos%2)*745;y=150+(pos//2)*485
        pic=Image.open(SOURCE/f"bok-{idx}.png").convert("RGB");pic.thumbnail((720,407),Image.Resampling.LANCZOS)
        im.paste(pic,(x,y));label(x,y+411,head,24,True);label(x,y+444,caption,18)
    label(46,h-49,foot,19,False,"#006f65");im.save(DIR/name)
page("nahledy/studie-naslapu-eu47-bocni.png","EU 47 • pevná ploška uvnitř boty","X+ v životní velikosti. Šedá označuje pracovní řez botou, oranžová vnitřní nosnou plošku se stojinou.",
 [(0,"Předchozí studie","Deska pod botou a samostatný zadní zámek."),
 (1,"Nové uložení uvnitř boty","Stojina vychází vzhůru u vnějšího límce."),
 (2,"Po sejmutí TPU a skrytí řezu obuvi","16 aktivních polí na vyjímatelném nosiči."),
 (3,"Rozpad sestavy","Měkká vložka, měřicí vrstva a nosná ploška se oddělují.")],
 "Řez předpokládá otevřený límec konkrétních pracovních rozměrů. Skutečná obuv se musí přeměřit.")
page("nahledy/studie-naslapu-eu47-bocni-detail.png","Jak se ploška spojuje s kotníkem","Dva boční šrouby s osazením napojují oranžovou stojinu na modrou vidlici pohybující se s chodidlem.",
 [(4,"Spoj nad límcem","Šrouby se zavádějí z vnější strany do slepých lůžek."),
 (5,"Rozpojení","Vysunuté šrouby ponechají plošce volný směr do strany."),
 (6,"Chráněný páskový vývod u límce","Průřez s odklopeným víkem. Pod botou kabel nevede."),
 (2,"Poloha vůči měřicím zónám","Boční stojina a šrouby leží mimo aktivní nášlapné plochy.")],
 "Původní pasivní kotník, poloha jeho osy a návazná signálová trasa zůstávají referencí studie.")
