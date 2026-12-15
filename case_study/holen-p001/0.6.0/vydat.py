"""Publish measured Blender sections, the two interface drawings, and assembly documentation."""
from pathlib import Path
import math, json, os, sys
import numpy as np
from PIL import Image, ImageDraw
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
D=Path(__file__).resolve().parent
ROOT=D.parents[2]
A=ROOT/'completation/sestava-002-holen-s08/0.6.0'
WORK=D/'.pracovni'
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT/'case_study/kycel-p001/0.2.0'))
from publikovat import read, write, rel, font, caption, paragraph, photo, project, fr
W=read(D/'overeni.json')
S=read(D/'servis.json')
DATA=read(D/'podklad.json')['positions']
F=read(D/'rozhrani.json')
P=next((ROOT/'completation').glob('028_*'))/'varianty/kycel-svornik-m4/revize/0.2.0'
GREEN='#173e42'
def link(name,path,base):
    return f'[{name}]({rel(path,base)})'
def section():
    rows=read(WORK/'rez.json')
    im=Image.new('RGB',(890,480),'white')
    d=ImageDraw.Draw(im)
    x=lambda u:45+(u+1.5)*55
    y=lambda v:238-v*49
    colors={'REF':'#b3c5cd','027':'#76aeb1','028':'#e7a65a','030':'#40537d'}
    for key in ('REF','027','028','030'):
        for ordinate,ranges in rows[key]:
            for lo,hi in ranges:
                if lo<13.2:d.line((x(max(lo,-1.5)),y(ordinate),x(min(hi,13.2)),y(ordinate)),fill=colors[key],width=2)
    d.line((x(-1.3),238,x(13.2),238),fill='#566471',width=1)
    for i,(tag,label) in enumerate([('027','027   clona'),('030','030   šroub'),('028','028   patka'),('REF','REF   stehno')]):
        a=20+i*217;d.rectangle((a,453,a+22,472),fill=colors[tag]);d.text((a+29,447),label,font=font(19),fill=GREEN)
    return im
def previews():
    im=section();im.save(D/'rez-patkou.png')
    out=Image.new('RGB',(1500,1000),'#eaf0f0');d=ImageDraw.Draw(out)
    d.text((34,15),'002   /   Šroubované patky obou kolen',font=font(42,True),fill=GREEN)
    d.text((36,76),'Pravá X+ a levá X−   •   2 shodné patky ART028 na koleno   •   revize 0.6.0',font=font(25),fill='#426367')
    for j,(label,file) in enumerate([('Složeno  /  obě kolena','002-obe'),('Pravá strana  /  vedený rozpad','002-detail'),('Pravá strana  /  složeno','002-prava'),('Řez horní patkou  /  od clony do stehenního protikusu',None)]):
        a,b=26+(j%2)*738,129+(j//2)*428
        d.rounded_rectangle((a,b,a+714,b+404),radius=12,fill='white')
        d.text((a+13,b+10),label,font=font(21,True),fill=GREEN)
        photo(out,Image.open(WORK/(file+'.png')) if file else im,(a+12,b+47,690,340))
    out.save(A/'rozpad.png');out.save(D/'patka-koleno.png')
def drawing(r):
    path=(ROOT/r['file']).parent;side=r['side']
    t=np.load(D/'rezy.npz')[r['k']]
    c=Canvas(str(path/'vykres.pdf'),pagesize=(420*mm,297*mm))
    title=f"REF-STEHNO-KOLENO  /  {side}  /  dolní rozhraní stehenního nosníku"
    c.setTitle(title)
    caption(c,15,277,title,21,True)
    caption(c,15,262,'Rozhraní 0.2.0   •   sestava 002 / 0.6.0   •   kóty v mm   •   referenční výřez',12)
    caption(c,15,242,'Čelní průmět Y/Z',13,True);project(c,t,(1,2),(12,99,125,137))
    yz=t.reshape(-1,3)[:,1:];lo=yz.min(0);hi=yz.max(0)
    scale=min((125-31)/(hi-lo)[0],(137-31)/(hi-lo)[1])
    origin=np.array([12+125*.53,99+137*.54])-scale*(lo+hi)/2
    for o in (q for q in DATA if q['side']==side):
        center=np.array(o['center_yz_mm'])-r['world_center_mm'][1:]
        x,y=center*scale+origin
        c.setStrokeColor('#a45716');c.setLineWidth(1)
        c.circle(x*mm,y*mm,2*mm)
        c.line((x-2)*mm,y*mm,(x-8)*mm,(y+2)*mm)
        caption(c,x-18,y+3,'M4',9,True)
    caption(c,143,242,'Boční průmět X/Z',13,True);project(c,t,(0,2),(141,99,72,137))
    caption(c,220,242,'Osový řez horním spojem v sestavě',13,True)
    c.drawImage(ImageReader(section()),220*mm,137*mm,185*mm,99*mm)
    caption(c,220,127,'Oba otvory z tělové strany, podél osy X směrem ven.',11)
    caption(c,220,116,'M4 × 0,70 pravý; slepý, hloubka 6,50 od dosedací plochy.',11)
    caption(c,220,106,'Svorník patky zasahuje 5,00; rezerva do dna 1,50.',11)
    caption(c,15,81,'Osy obou otvorů vůči ose kolena',13,True)
    records=[v for v in DATA if v['side']==side]
    for j,o in enumerate(records):
        dy,dz=np.array(o['center_yz_mm'])-o['axis'][1:]
        caption(c,15,68-11*j,('Horní' if dz>0 else 'Dolní')+f'    ΔY {fr(dy)}     ΔZ {fr(dz)}     R {fr(math.hypot(dy,dz))}',11)
    caption(c,15,36,'Z stoupá k hlavě. Y a Z jsou společné světové osy obou stran.',10)
    caption(c,220,81,'Kontrolní rozměry a meze',13,True)
    paragraph(c,220,67,'Místní tloušťka základního kovu 27,60. Za slepým dnem zůstává 21,10. Nejmenší naměřená radiální stěna přibližně 2,24. Před výrobou ověřit materiál, náběh závitníku, tolerance, závitové kalibry a pevnost spoje.',178)
    caption(c,15,16,'11. 12. 2026    /    Projektový CAD    /    Detail pro návaznou stehenní sestavu; výřez končí před zbytkem nosníku.',10)
    c.save()
    write(path/'popis.md',f"""# Dolní rozhraní stehenního nosníku · {side}

REF-STEHNO-KOLENO, {r['k']}, revize 0.2.0, 11. 12. 2026. Dvě pravé slepé díry M4 × 0,70 v původním referenčním výřezu. Hloubka 6,50 mm. Vlastníkem je stehenní nosník. Do počtu 45 kusů příslušného kolena se rozhraní nepřičítá. Úplný nosník ve výrobě musí obě sedla převzít a projít zkouškou.

[Model](model.blend) · [Kótovaný výkres](vykres.pdf) · {link('Měření obou stran',D/'README.md',path)}.""")
def manifest():
    doc=read(A.parent/'0.5.0/composer.json');doc.update(version='0.6.0',total_quantity=90)
    doc['components']=[c for c in doc['components'] if c['article_id']!='029']
    pad=next(c for c in doc['components'] if c['article_id']=='028')
    pad.update(variant='kycel-svornik-m4',version='0.2.0',model=rel(P/'model.blend',A))
    doc['external_interfaces']=[{'assembly':'001','version':'0.1.0','articles':['005','011','012'],'model':'../../sestava-001-kotnik-s08/0.1.0/sestava-artiklu.blend'}]+[{'interface':'REF-STEHNO-KOLENO','variant':r['k'],'version':'0.2.0','quantity':1,'model':rel(ROOT/r['file'],A)} for r in F]
    write(A/'composer.json',json.dumps(doc,ensure_ascii=False,indent=2))
    masses={}
    for line in (A.parent/'README.md').read_text('utf8').splitlines():
        bits=[v.strip() for v in line.strip('|').split('|')]
        if len(bits)>=8 and bits[0][:3].isdigit():masses[(bits[0][:3],bits[1])]=bits[6]
    rows=[];unknown=0;total=0
    for c in doc['components']:
        i=c['article_id'];path=(A/c['model']).resolve().parent
        m='1,12' if i=='028' else masses[(i,c['variant'])]
        if m=='otevřená':unknown+=c['quantity']
        else:total+=float(m.replace(',','.'))*c['quantity']
        rows.append('| '+' | '.join(map(str,[i+' · '+c['name'],c['variant'],c['version'],c['right'],c['left'],c['quantity'],m,link('karta',path/'popis.md',A)+' · '+link('výkres',path/'vykres.pdf',A)]))+' |')
    intro='# Kusovník 002 / 0.6.0\n\nObě kolena mají 90 fyzických kusů, 45 na stranu. Ložisko 023 se počítá jako jeden kupovaný celek. ART029 se nepoužívá.\n\n'
    write(A/'kusovnik.md',intro+'| Artikl | Varianta | Revize | Pravá | Levá | Celkem | g/ks | Doklady |\n|---|---|---|---:|---:|---:|---:|---|\n'+'\n'.join(rows)+f'\n\nZnámé položky ze zaokrouhlených kusových hmotností dávají {fr(total)} g. Dalších {unknown} kusů má otevřenou hmotnost. Detail vstupních cen má [předchozí cenový soupis](../../../case_study/holen-p001/0.4.0/kusovnik.md).\n\nMimo součet jsou dva stehenní protikusy REF a po dvou ART005, ART011 a ART012. Přesné modely obsahuje [composer.json](composer.json).')
    return doc
def matrix(doc):
    ids={c['article_id'] for c in doc['components']}|{'005','011','012'}
    rows=[]
    for line in (D.parent/'0.5.0/matice.md').read_text('utf8').splitlines():
        fields=[s.strip() for s in line.strip('|').split('|')];i=fields[0]
        if i not in ids:continue
        n=fields[1];last=fields[4:7]
        if i=='028':last=['REF stehenní nosník / 030 a 027','Rameno AF6 dosedá na kov. Svorník M4×0,70 zasahuje 5,00 mm do slepého závitu. Dosednutí lemu clony a vnitřní závit přenášejí uchycení clony.','Po sejmutí 030 a 027/031 vyšroubovat AF6. Ověřit dotažení, vytržení, povolování a opakovaný servis.']
        if i=='030':last=['027 / vnitřní závit 028','Hlava sedí v osazení 027. Pravý M2,5×0,45 zasahuje 2,09 mm, do dna 0,80 mm.','Povolit imbusem; zkouška oddělení malého šroubu bez povolení patky.']
        if i=='027':last=['028 / 030 / 031','Dvě sedla 030 proti patkám 028; měkký lem je mechanicky přichycen k 027.','Vyjmout oba 030 a stáhnout clonu s lemem směrem k tělu.']
        rows.append('| '+' | '.join([i,n]+last)+' |')
    rows+=['| 029 | 0 | Vyřazen pod oběma patkami | Předchozí 002/0.5.0 používala film. | Zde se nevkládá. |','| REF-STEHNO-KOLENO | 2 ref. | Stehenní nosník, dolní výřez L/P | Dva integrální pravé slepé závity, ramena na přilehlé ploše; stehno nese pevnou část kloubu. | Nová lokální rozhraní předepisuje [kusovník](../../../completation/sestava-002-holen-s08/0.6.0/composer.json). |']
    write(D/'matice.md','# Uchycení všech artiklů 002 / 0.6.0\n\nPočty za obě kolena. Manžety jsou nadále v 003/004. Ostatní vazby a jejich otevřené zkoušky přebírá [předchozí audit](../0.5.0/matice.md).\n\n| ID | Kusy | Hostitel / protikus | Zachycení | Servis a meze |\n|---|---:|---|---|---|\n'+'\n'.join(rows))
STEPS=[
('1  Nosník a kotníkové rozhraní','Připojit dolní konec ART013 do pouzdra ART005. Svěr používá 011/012; tyto díly počítá sestava 001. Zkontrolovat zamýšlenou stranu X+ nebo X−.'),
('2  Pevné rozhraní a víko','Na konci stehenního nosníku připravit verzi REF 0.2.0 pro zvolenou stranu. Osadit víko 025 a jeho osm 026 před zakrytím přístupu ložiskem. Prověřit slepá sedla pro patky a jejich náběhy.'),
('3  Ložisko a unášeč','Vnější kroužek 023 připevnit osmi 024 M5×16 na Ø105. Vnitřní na Ø65 spojit s dílem 013 osmi 024 M5×12. Zkontrolovat orientaci osazení a průběh dorazu.'),
('4  Zadní ochrana','Kapsu 034 s prvky 037/038/042 a s filmy 041/044 a překryv 032 se sedlem 033 montovat podle matice. Tyto lepené spoje zůstávají v sestavě.'),
('5  Dvě šroubované patky','Z tělové strany zavést obě shodné 028 do REF. M4×0,70, hlavice AF6. Rameno dosedá na stehenní kov. Zkouška zajištění vnějšího závitu musí určit přípravu povrchu, dotažení a povolovací moment. Vnitřní M2,5 ponechat čistý.'),
('6  Čelní clona a servis','Clonu 027 s lemem 031 přiložit na obě patky, zašroubovat oba původní 030. Pro servis uvolnit 030, stáhnout 027/031 směrem k tělu a až poté vyšroubovat patky. Po sestavení na nezatíženém přípravku ověřit rozsah a světlosti.')]
def manual():
    write(A/'manual.md','# Montáž 002 / 0.6.0\n\n'+ '\n\n'.join('## '+t+'\n\n'+w for t,w in STEPS)+'\n\n[PDF](manual.pdf) · [Matice všech vazeb](../../../case_study/holen-p001/0.6.0/matice.md).')
    c=Canvas(str(A/'manual.pdf'),pagesize=(210*mm,297*mm));c.setTitle('Holeň a pasivní koleno 002 / 0.6.0')
    for page in range(2):
        caption(c,15,276,'002   /   Montáž pasivního kolena',20,True)
        caption(c,15,262,f'0.6.0    •    pravá X+ a levá X−    •    11. 12. 2026    •    {page+1}/2',11)
        img=Image.open(WORK/'002-detail.png') if page==0 else section()
        flat=Image.new('RGB',img.size,'white');photo(flat,img,(0,0,*img.size));c.drawImage(ImageReader(flat),20*mm,166*mm,170*mm,85*mm,preserveAspectRatio=True,anchor='c')
        y=150
        for t,w in STEPS[3*page:3*page+3]:
            caption(c,16,y,t,14,True);y=paragraph(c,16,y-10,w,178)-8
        caption(c,16,15,'Konstrukční návrh. Utahovací momenty, odolnost proti povolení a únosnost vyžadují měření.',9)
        c.showPage()
    c.save()
if __name__=='__main__':
    previews()
    for part in F:drawing(part)
    matrix(manifest());manual()
