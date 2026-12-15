"""Publish the three assembly lists from the retained BOM and the Blender position map."""
import json
import re
from collections import Counter
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

D = Path(__file__).resolve().parent
ROOT = D.parents[2]
REG = ROOT / 'completation'
DIRS = {k: next(REG.glob('sestava-' + k + '-*')) for k in ('002','003','004')}
VERSION = {'002':'0.5.0','003':'0.1.0','004':'0.1.0'}
NAME = {'002':'Holeň a pasivní koleno','003':'Podkolenní manžeta','004':'Lýtková manžeta'}
positions = json.loads((D/'pozice.json').read_text(encoding='utf8'))
archive = Path(__file__).resolve().parents[1]/'0.4.0'/'kusovnik.md'
old = archive.read_text(encoding='utf8')
study = '../../case_study/holen-p001/0.5.0/'

def save(p, s):
    p.write_text(s.rstrip()+'\n', encoding='utf8')

def physical(k):
    counts=Counter()
    for row in positions.values():
        art=row['art']
        if row['sestava']!=k or not art.isdigit() or int(art)<13:
            continue
        key=art,row['varianta'],row['strana']
        if art=='023':
            counts[key]=1
        else:
            counts[key]+=1
    return counts

def lists():
    host = {k:physical(k) for k in DIRS}
    for k, counts in host.items():
        n=sum(counts.values())
        assert n==({'002':94,'003':28,'004':28}[k])
        prefix=VERSION[k]+'/'
        doc=[f'# Sestava {k} · {NAME[k]} S08','',
             f'[Montážní Blender {VERSION[k]}]({prefix}sestava.blend) · [Rozpad]({prefix}rozpad.png) · [Matice upevnění]({study}matice.md) · [Rozdělení a ověření]({study}README.md).','',
             f'**{n} fyzických kusů pro obě nohy, {n//2} na každé straně.** Pravá X+ a levá X− jsou samostatné kolekce. Vybraný ovladač má vlastnosti `Rozpad` (0–1) a `Koleno °` (0–90). Výchozí poloha obou je nula.','']
        if k=='002':
            doc+=['ART013 zůstává jediným vlastníkem nosníku. Otisky rozhraní u kotníku tvoří ART005, ART011 a ART012 ze [sestavy 001](../sestava-001-kotnik-s08/README.md). Na každé straně je vidět také výřez stehenního protikusu. Tyto čtyři reference na nohu jsou mimo součet. Každé ložisko IKO je jedna nakupovaná jednotka. Původní samostatné funkce ART035, 036, 039, 040 a 043 jsou součástí ART034.','',
                  'Manžety se na nosník připojují samostatně. [Podkolenní 003](../sestava-003-podkolenni-manzeta-s08/README.md) · [Lýtková 004](../sestava-004-lytkova-manzeta-s08/README.md) · [Úplný kusovník před rozdělením](../../case_study/holen-p001/0.4.0/kusovnik.md).','']
        else:
            coord = ('Z 396,00 mm na obou šroubech. Spojnice středů je vodorovná' if k=='003'
                     else 'Z 280,18 a 286,07 mm. Spojnice středů se směrem k zápornému Y zvedá přibližně o 9,8°')
            doc += ['## Uložení na nosníku','',f'V neutrálu jsou středy obálek dvojice ART016 na každé straně ve výšce {coord}. Jejich prostorová rozteč činí přibližně 34,5 mm. Výšky jsou ve společném souřadném systému modelu. Nosník [ART013 v sestavě 002](../sestava-002-holen-s08/README.md) prochází mezi profilovanými čelistmi ART014/015. Rozhraní umožňuje odejmout celý pás s čelistmi do stran.','',
                'Dva M4 ART016 svírají čelisti. Dva M4 ART017 spojují připojovací ucho ART021 s ART014 na rozteči 16 mm. Čtyři M2×4 ART022 svírají pás mezi ART020/021. Pro sejmutí celku rozepni pás a otevři objímku po uvolnění obou ART016. Při odděleném servisu uvolni čelní kontaktní zapínání ART018, stlač oba knoflíky ART019 a povol čtyři ART022 ze strany rámu. Nosnost třecího svěru, pevnost šití, závity i tah knoflíků vyžadují vzorky.','']
        doc+=['## Kusovník','', '| ID a díl | Varianta | Revize | Pravá | Levá | Ks celkem | g/kus | Podklady |','|---|---|---|---:|---:|---:|---:|---|']
        known_mass=0;unknown=0;total=0
        for line in old.splitlines():
            if not re.match(r'^\| \d{3} ',line):continue
            article,variant,ver,quantity,mass,links=[s.strip() for s in line.strip('|').split('|')]
            art=article[:3]
            r=counts[art,variant,'X+']; l=counts[art,variant,'X−']
            if not(r+l) and not(k=='002' and quantity=='0'):continue
            doc.append(f'| {article} | {variant} | {ver} | {r} | {l} | {r+l} | {mass} | {links} |')
            total+=r+l
            if r+l and mass=='otevřená':unknown+=r+l
            elif r+l:known_mass+=(r+l)*float(mass.replace(',','.'))
        assert total==n,(k,n,total)
        grams=f'{known_mass:.1f}'.replace('.',',')
        doc+=['',f'Dílčí součet známých kusových hmotností z původního katalogu je **{grams} g**. Počet kusů s dosud neznámou hmotností je **{unknown}**. Převzaté ceny a podmínky dodavatele jsou datované 11. 12. 2026. Úplná cena zakázkových dílů čeká na poptávku.','']
        if k=='002':
            doc+=['Dvě ložiska IKO mají katalogovou hmotnost 1 920 g dohromady. Dříve zjištěná cena obou je 1 153,22 GBP bez DPH. [Podklad a původní cenový soupis](../../case_study/holen-p001/0.4.0/kusovnik.md).']
        else:
            doc+=['Osm kusů kandidáta ART022 pro dvojici manžet odpovídá 2,82 Kč včetně DPH při rozpočítání balení 500 ks za 176 Kč. Cena kompletních manžet zůstává otevřená. [Výchozí soupis a nabídka M2](../../case_study/holen-p001/0.4.0/kusovnik.md).']
        save(DIRS[k]/'README.md','\n'.join(doc))

def matrix():
    m=(D.parent/'0.4.0/matice.md').read_text(encoding='utf8')
    first=m.split('## Jednotlivé obsazené pozice')[0]
    doc=['# Matice vazeb po rozdělení','',
         'Počet kusů je uveden za obě nohy. Hostitel může patřit do druhé sestavy, například ART013 pro objímku manžety. Vazby a servis vycházejí ze shodné geometrie 0.4.0. [Dřívější měření nejbližších ploch pro každou pozici](../0.4.0/matice.md) · [Každá síť, přiřazení a souřadnice ve společném systému](pozice.json).','',
         '| Artikl | 002 | 003 | 004 | Hostitel / protikus | Zachycení | Demontáž a otevřené zkoušky |','|---|---:|---:|---:|---|---|---|']
    allcounts={k:physical(k) for k in DIRS}
    for line in first.splitlines():
        if not re.match(r'^\| \d{3} ',line): continue
        a,oldnum,host,method,service=[s.strip() for s in line.strip('|').split('|')]
        ns=[sum(n for (art,variant,side),n in c.items() if art==a) for c in allcounts.values()]
        if int(a)<13:ns[0]='2 ref.'
        doc.append('| '+' | '.join(map(str,[a,*ns,host,method,service]))+' |')
    save(D/'matice.md','\n'.join(doc))

def font(size,bold=False):
    return ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib.ttf' if bold else 'segoeui.ttf'),size)

def paste(canvas, path, box):
    im=Image.open(path).convert('RGBA')
    region=im.getchannel('A').getbbox()
    if region:im=im.crop(region)
    im.thumbnail((box[2]-box[0],box[3]-box[1]),Image.Resampling.LANCZOS)
    canvas.paste(im,(int((box[0]+box[2]-im.width)/2),int((box[1]+box[3]-im.height)/2)),im)

def plates():
    bg='#f1f4f4';dark='#153333';fg='#34534f'
    tmp=D/'.pracovni'
    for k in DIRS:
        im=Image.new('RGB',(1490,620),bg);d=ImageDraw.Draw(im)
        d.text((42,24),k+'   '+NAME[k],font=font(37,True),fill=dark)
        for i,(tag,title) in enumerate([('obe','Levá a pravá'),('prava','Pravá • montáž'),('detail','Pravá • rozpad')]):
            x=24+i*489;d.rounded_rectangle((x,96,x+465,570),radius=12,fill='white')
            d.text((x+15,110),title,font=font(22,True),fill=fg)
            paste(im,tmp/(k+'-'+tag+'.png'),(x+17,160,x+448,545))
        im.save(DIRS[k]/VERSION[k]/'rozpad.png')
    im=Image.new('RGB',(1490,665),bg);d=ImageDraw.Draw(im)
    d.text((40,27),'Holeň S08   /   tři samostatné sestavy',font=font(37,True),fill=dark)
    for i,k in enumerate(DIRS):
        x=24+i*489;d.rounded_rectangle((x,102,x+465,570),radius=12,fill='white')
        d.text((x+16,116),f'{k}   {NAME[k]}',font=font(23,True),fill=fg)
        paste(im,tmp/(k+'-prava.png'),(x+20,167,x+445,541))
    d.text((40,596),'Pravá strana v montážní poloze. Každý snímek má vlastní měřítko.',font=font(23),fill=fg)
    im.save(D/'prehled.png')

if __name__=='__main__':
    lists()
    matrix()
    plates()
