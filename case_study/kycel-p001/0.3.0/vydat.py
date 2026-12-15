"""Publish measured parts, assembly drawing pack, BOM and updated individual mounting register."""
from pathlib import Path
import sys,re,os,json
D=Path(__file__).resolve().parent
P=D.parent/'0.2.0'
sys.path.insert(0,str(P))
import publikovat as old
import numpy as np
from PIL import Image,ImageDraw
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm
from collections import Counter
ROOT=old.ROOT;OUT=old.MOUNT.parent/'0.3.0';old.D=D;old.MOUNT=OUT
read,write,rel,fr=old.read,old.write,old.rel,old.fr
S={
'028':('Ocel, pracovní volba',7.85,'Jednodílná šestihranná patka AF6 s dosedacím ramenem a vnějším pravým svorníkem M4 × 0,70 dlouhým 5,00 mm. Od čela k rameni 3,39 mm. Vnitřní pravý závit M2,5 × 0,45 je slepý, hloubka k jeho dnu 2,89 mm. ART030 zasahuje 2,09 mm, k vnitřnímu dnu zbývá 0,80 mm. Nejmenší tloušťka plného dna mezi dvěma stupni je 0,50 mm k dosedacímu rameni.','Vyrobit z jediného ocelového šestihranu. Soustružit svorník i přechod u ramene, dokončit vnitřní závit se změřenou hloubkou plného profilu. Ověřit kalibry, lom krčku, stržení závitů a odolnost proti povolení při opakovaném sejmutí 030.'),
'045':('EN AW-7075-T6, studie materiálu',2.81,'Dvě slepé pravé dutiny M4 × 0,70 pro patky 028 na R65,20 mm od osy kyčle, úhly 18,5° a 97,5° od −Z směrem k +Y. Vstup na rovině u6,40 mm. Geometrická hloubka 6,50 mm včetně koncového výběhu; kontrolovaná společná plná část se svorníkem 4,02 mm. Hlavní rastry Ø105, Ø73,5 a pánevní připojení 14 × 10 mm zůstávají ve stejných polohách.','Obrobit a zkontrolovat osy vzhledem ke středicí ploše ložiska. Ověřit skutečnou hloubku plné šroubovice a tvar dna vhodnou technologií slepého závitu. Zkontrolovat krouticí moment při uvolnění a trhliny nosiče u nových otvorů.')}
def make_drawings():
    p=old;new=read(D/'dily.json');triangles=np.load(D/'rezy.npz')
    for r in new:
        i,k=r['i'],r['k'];folder=(ROOT/r['file']).parent;mat,rho,desc,process=S[i];t=triangles[i+'-'+k]
        c=Canvas(str(folder/'vykres.pdf'),pagesize=(420*mm,297*mm));c.setTitle('ART'+i+' · '+r['name'])
        p.caption(c,15,277,'ART'+i+'   '+r['name'],21,True);p.caption(c,15,263,k+'   /   revize artiklu 0.2.0   /   pasivní kyčle P001   /   mm',12)
        a,b=((0,2),(0,1)) if i=='028' else ((1,2),(0,2))
        p.caption(c,17,243,'Průmět  '+' / '.join('XYZ'[n] for n in a),12,True);p.project(c,t,a,(12,110,142,126))
        p.caption(c,163,243,'Řez  '+' / '.join('XYZ'[n] for n in b),12,True)
        cut=p.project(c,t,b,(155,110,115,126),True,0.0001)
        p.caption(c,164,231,'Rovina '+'XYZ'[3-sum(b)]+' = '+fr(cut)+' mm',9)
        p.caption(c,278,243,'Rozhraní v sestavě 005/0.3.0',13,True);y=p.paragraph(c,278,230,desc,126)
        p.paragraph(c,278,y,process,126)
        p.caption(c,15,91,'Obálka X × Y × Z',11,True);p.caption(c,15,77,' × '.join(fr(v) for v in r['size'])+' mm',15)
        p.caption(c,210,91,'Materiál vzorku',11,True);p.caption(c,210,77,mat,14)
        p.paragraph(c,15,58,'Souřadnice XYZ odpovídají výchozímu postoji v montáži. u roste ven od osy kyčle. Plný závit, skutečný výrobní náběh, lícování a předpětí vyžadují měření na přípravku. Modelová hodnota odvozená z objemu činí '+fr(r['vol_cm3']*rho)+' g.',376)
        p.caption(c,15,19,'Rozměrová studie   /   P001   /   S08   /   11. 12. 2026',10)
        if i=='045':
            c.showPage()
            p.caption(c,15,278,'ART045   /   dvě slepá sedla pro šroubované patky',20,True)
            p.caption(c,15,264,k+'   /   revize 0.2.0   /   P001   /   rozměry v mm',12)
            # Y/Z are physical directions shared by the left and right hip. Angles start at -Z.
            p.caption(c,18,240,'Poloha vůči ose ložiska',14,True)
            x0,y0,scale=91,140,1.00
            c.setStrokeColor('#839e9b');c.setDash(2,2)
            c.circle(x0*mm,y0*mm,65.2*scale*mm)
            c.setDash();c.line(23*mm,y0*mm,165*mm,y0*mm);c.line(x0*mm,48*mm,x0*mm,225*mm)
            p.caption(c,162,y0+2,'+Y',10);p.caption(c,x0+3,47,'−Z',10)
            for idx,ang in enumerate((18.5,97.5),1):
                rad=np.deg2rad(ang);dy,dz=65.2*np.sin(rad),-65.2*np.cos(rad)
                xx,yy=x0+scale*dy,y0+scale*dz
                c.setStrokeColor('#447470');c.line(x0*mm,y0*mm,xx*mm,yy*mm);c.circle(xx*mm,yy*mm,2*scale*mm)
                p.caption(c,xx+4,yy-5,'S'+str(idx),10,True)
            p.caption(c,177,215,'Středy v souřadnicích Y / Z od osy kyčle',12,True)
            p.caption(c,177,200,'S1     +20,69   /   −61,83       R65,20    18,5°',12)
            p.caption(c,177,188,'S2     +64,64   /     +8,51       R65,20    97,5°',12)
            p.caption(c,177,158,'Místní osový řez slepým závitem v 045',12,True)
            # Measured boundaries of the carrier at the actual lower mounting station.
            scan=read(D/'.pracovni/rez.json')['045']
            c.setFillColor('#aabfc0');c.setStrokeColor('#aabfc0')
            for yy,intervals in scan:
                if abs(yy)>2.7:continue
                for lo,hi in intervals:
                    lo=max(4.5,lo);hi=min(12.5,hi)
                    if lo<hi:c.rect((180+(lo-4.5)*12)*mm,(105+yy*12)*mm,(hi-lo)*12*mm,.28*mm,fill=1,stroke=0)
            p.caption(c,177,59,'Hloubka od ramene 6,50. Zasunutí 5,00. Rezerva ke dnu 1,50.',11)
            p.paragraph(c,177,45,'Závit M4 × 0,70 pravý. Slepý dokončený profil a vůli ověř kalibrem po výrobě. Místní řez je z dolního otvoru v uložené montáži.',220)
            p.caption(c,16,19,'Pasivní kyčle P001   /   S08   /   11. 12. 2026',9)
        c.save()
        oldimg=Image.open(D/'.pracovni'/(i+'-'+k+'-celek.png')).convert('RGBA')
        overlay=Image.open(D/'.pracovni'/(i+'-'+k+'-pruhled.png')).convert('RGBA');overlay.putalpha(overlay.getchannel('A').point(lambda a:int(a*.76)))
        page=Image.new('RGB',(1350,700),'#f4f6f5');d=ImageDraw.Draw(page)
        d.text((32,25),'ART'+i+'   '+r['name'],font=p.font(37,True),fill='#214741')
        d.text((33,86),k+'   /   revize 0.2.0   /   sestava 005/0.3.0',font=p.font(22),fill='#395951')
        p.photo(page,Image.alpha_composite(oldimg,overlay),(24,147,638,458));p.photo(page,Image.open(D/'.pracovni'/(i+'-'+k+'-dil.png')),(685,147,640,458))
        d.text((33,638),'Uložení v kyčli',font=p.font(22,True),fill='#244641');d.text((699,638),'Samostatný díl',font=p.font(22,True),fill='#244641');page.save(folder/'umisteni.png')
        write(folder/'popis.md',f"# ART{i} · {r['name']}\n\nVarianta **{k}**, revize 0.2.0. Stav 11. 12. 2026. {desc}\n\n{process}\n\nModelová obálka XYZ je {' × '.join(fr(v) for v in r['size'])} mm. Předpokládaný materiál {mat}, hustota {fr(rho)} g/cm³, odhad hmotnosti {fr(r['vol_cm3']*rho)} g. Zhotovený díl vyžaduje rozměrovou, pevnostní a servisní zkoušku.\n\n[Blender](model.blend) · [Kótovaný výkres](vykres.pdf) · [Poloha](umisteni.png) · [Zkouška](zatezovy-test.md) · [Navazující montáž]({rel(OUT/'README.md',folder)}) · [Studie a měření]({rel(D/'README.md',folder)}).")
        write(folder/'zatezovy-test.md',f"# Zkouška ART{i} · {k}\n\nStav 11. 12. 2026. {process}\n\nNa kovovém přípravku ověř průchodnost obou závitových kalibrů, dosednutí tří ramen a zbytkové dno. Snímej osovou sílu a krouticí moment při opakovaném utažení a povolení šroubu i svorníku s vybraným jištěním. Zaznamenej prokluz závitu, protočení patky, odtržení hlavy, trhliny, počet cyklů a možnost servisního rozebrání. U zatížení urči předem síly, momenty, kotevní podmínky, cykly a přejímací hranice pro skutečnou aplikaci. Dosud proběhla digitální kontrola geometrie. [Výsledky CAD]({rel(D/'overeni.json',folder)}).")
def bom():
    base=read(OUT.parent/'0.2.0/composer.json');rows=read(D/'soupis.json');new=read(D/'dily.json')
    oldrows={};text=(OUT.parent/'0.2.0/kusovnik.md').read_text(encoding='utf8')
    for ln in text.splitlines():
        if re.match(r'^\| \d{3} \|',ln):
            cols=[v.strip() for v in ln.strip('|').split('|')];oldrows[cols[0],cols[2]]=cols[-1]
    weight={(r['i'],r['k']):r['vol_cm3']*S[r['i']][1] for r in new}
    cnt=Counter((r['i'],r['k'],r['side']) for r in rows);parts={};total=0.;unknown=0;md=text.split('| 023 |')[0].replace('52 fyzických kusů na kyčel, 104 za pár','50 fyzických kusů na kyčel, 100 za pár').strip().splitlines()
    for r in sorted(rows,key=lambda x:(x['i'],x['k'])):
        i,k=r['i'],r['k'];key=i,k
        if key in parts:continue
        q1,q2=(cnt[i,k,s] for s in ('X+','X−'));q=q1+q2;loc=rel(ROOT/r['path'],OUT)
        m=weight.get(key)
        if m is None:
            v=oldrows[key]
            if v!='otevřená':m=float(v.replace(',','.'))
        if m is None:unknown+=q
        else:total+=q*m
        parts[key]=dict(article_id=i,name=r['name'],variant=k,version=r['version'],quantity=q,right=q1,left=q2,model=loc)
        md.append(f"| {i} | [{r['name']}]({loc}) | {k} | {r['version']} | {q1} | {q2} | {q} | {fr(m) if m is not None else 'otevřená'} |")
    md+=['',f'Známý dílčí součet za pár činí přibližně **{fr(total)} g** s využitím zaokrouhlených hmotností převzatých položek. Pro {unknown} měkkých dílů a lepicích vrstev hmotnost zůstává otevřená. Původní čtyři patky byly nahrazeny šroubovanými patkami. Čtyři kruhové filmy 029 byly z obou kyčlí odebrány. Hmotnost malého množství zajišťovače závitů je mimo součet.','',
    'Poslední uložený cenový podklad pro dvě ložiska uvádí 1 153,22 GBP bez DPH. Cena nových patek, závitování nosičů a hotové sestavy dosud nemá nabídku. [Cenový podklad z 11. 12. 2026](../../../case_study/holen-p001/0.4.0/kusovnik.md).','', '[Composer JSON](composer.json) · [Matice všech fyzických kusů]('+rel(D/'matice.md',OUT)+').']
    base.update(version='0.3.0',total_quantity=len(rows),components=list(parts.values()))
    base['consumables']=[{'name':'LOCTITE 243','scope':'Návrhové jištění pouze vnějšího M4. Hodnoty pro náš spoj vyžadují vzorek.','technical_data':rel(ROOT/'docs/navody/henkel-loctite-243-tds.pdf',OUT)}]
    assert len(rows)==100 and sum(x['quantity'] for x in parts.values())==100
    old.dump(OUT/'composer.json',base);write(OUT/'kusovnik.md','\n'.join(md))
def matrix():
    import matice as previous
    previous.routes.update({
    '028':('045 přes vlastní svorník M4 / 030 do vnitřního M2,5','Patka AF6 sedí ramenem na pevném kovovém nosiči. Hloubka zasunutí svorníku 5,0 mm, pod špičkou 1,5 mm. Vnitřní závit drží 030 na geometrii 2,09 mm. Vnější závit má navržené sekundární jištění.','Po sejmutí 048 vyšroubovat 6mm hlavicí. Ověřit oba závity, uvolňovací moment a opotřebení při opakovaném sejmutí 030.'),
    '030':('048 → 028','Zakázkový pravý M2,5 × 0,45 se zasunutím 2,09 a rezervou 0,80 mm. Hlava i spodní strana clony v CAD dosedají.','Povolovat od těla. Sledovat současné pootočení patky a únosnost nízkého imbusu.'),
    '048':('2×030 do šroubovaných patek 028 / měkký lem 031','Dvojice zapuštěných hlav a protilehlé čelní plochy šestihranů svírají pevnou clonu. Šest dutin drží 031.','Po vyjmutí 030 sejmout k tělu. Prověřit chod, únavu krytu, zachycení prstů a otěr.'),
    '045':('REF-PANEV + 046/047, ložisko 023, dvě patky 028','Pánev a ložisko zůstávají na vlastních rastrech. Dvě nová závitová lůžka nesou 028 přes kovová ramena a šroubovice M4.','Patky uvolnit až po sejmutí clony. Na přípravku ověřit vytržení M4, únavu zbývající stěny a otlačení ramen.'),
    })
    md=['# Matice vazeb všech 100 fyzických pozic','', 'Každá kyčel má 50 kusů. Katalogové ložisko je započtené jako jednotka. P = X+, L = X−. ART029 je v této revizi odebrán z obou kyčlí. Zbývající lepicí vrstvy 033, 041 a 044 mají původní účel.','', '| Pozice | ART a varianta | Objekt ze zdroje | Protikus | Uchycení | Servis |','|---|---|---|---|---|---|'];c=Counter()
    for r in read(D/'soupis.json'):
        i,s,k=r['i'],r['side'],r['k'];key=i+('i' if k.startswith('vnitrni') else 'v') if i=='024' else i
        h,x,y=previous.routes[key];c[s]+=1;pos=('P' if s=='X+' else 'L')+f'{c[s]:02d}';n=r['source'][0].replace('|','/')
        md.append(f"| {pos} | [{i} · {k}]({rel(ROOT/r['path'],D)}) | {n} | {h} | {x} | {y} |")
    md+=['','[Měření obou rozhraní](overeni.json) · [Předchozí matice](../0.2.0/matice.md).'];write(D/'matice.md','\n'.join(md))
if __name__=='__main__':old.preview();make_drawings();bom();matrix()

