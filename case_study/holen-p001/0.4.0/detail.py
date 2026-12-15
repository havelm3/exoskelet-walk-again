from pathlib import Path
import math
from PIL import Image,ImageDraw,ImageFont
D=Path(__file__).resolve().parent
im=Image.new('RGB',(1400,710),'#fafbf8');d=ImageDraw.Draw(im)
def text(x,y,s,z,b=False):
    d.text((x,y),s,font=ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib.ttf' if b else 'segoeui.ttf'),z),fill='#193f44')
text(36,20,'ART035   |   Co nyní drží vratný lem',36,True);text(37,76,'Detail příčného řezu kapsou na R60,55–63 mm. Vodorovná osa u roste od těla ven.',21)
for q in range(2):
    origin=63+q*700;X=lambda u:origin+(u-14.9)*80;Y=lambda r:425-(r-60.55)*80
    text(origin,150,['0.3.0   Dvě tělesa bez spoje','0.4.0   Jeden průběžný profil'][q],25,True)
    hard='#447981';soft='#d39349'
    d.rectangle((X(15.1),Y(63),X(16.6),Y(60.55)),fill=hard)
    d.rectangle((X(16.35 if not q else 16.6)-int(q),Y(61.65),X(21.5),Y(60.55)),fill=soft if not q else hard)
    if not q:
        d.rectangle((X(16.35),Y(61.65),X(16.6),Y(60.55)),fill='#a55336')
        text(origin,484,'Přesah 0,25 mm pouze překrýval sítě.',20)
    else:text(origin,484,'Jedna síť ART034 od u15,1 do u21,5.',20)
    d.line((X(15.1),453,X(21.5),453),fill='#70898c',width=2)
    for z in [15.1,16.6,21.5]:
        d.line((X(z),446,X(z),459),fill='#70898c',width=2);text(X(z)-15,459,str(z).replace('.',','),13)
text(37,579,'Při R60,98 paprsek projde 6,4 mm souvislého materiálu. Ověřeno v šesti úhlech na každém koleni.',22)
text(37,639,'K rámu drží celou kapsu čtyři navržené lepicí plochy. Odtrh a únava spoje vyžadují zkoušku.',20)
im.save(D/'lem-pred-po.png',optimize=True)
