"""Publish measured part drawings, placement pictures, machine-readable BOM and assembly instructions."""
from pathlib import Path
import math,sys,os,json
from collections import Counter,defaultdict
import numpy as np
from PIL import Image,ImageDraw,ImageChops,ImageFilter
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from dily_trupu import *
sys.path.insert(0,str(R/'cast_study/kycel-p001/0.2.0'))
from publikovat import font,fr,caption,paragraph,photo,project,write,rel
ART=read(D/'artikly.json');ROWS=read(D/'pozice.json');QA=read(D/'overeni.json')
GEOM=np.load(D/'geometrie-pro-vykresy.npz');ALL=np.load(D/'.pracovni/pozice.npz')
def l(title,p,start):return f'[{title}]({rel(p,start)})'
def material(i):
    if i in (58,66,73,76,87):return 'Pružná čalounická pěna s omyvatelným textilem; tvrdost, stlačení a čištění ověřit.',None
    if i in (59,75,88,90,91,92):return 'Tkaný popruh nebo kontaktní textil. Složení, tření a odolnost švů zůstávají otevřené.',None
    if i in (65,57,86,77,93):return 'Houževnatý tvarovaný polymer; volba materiálu, technologie a směru vyztužení vyžaduje zkoušku.',None
    if i in (51,52,54,63,67,72,79,80,85):return 'Ocel jako pracovní volba pro spojovací prvek. Vybrat pevnostní třídu, povrch a tolerance.',7.85
    return 'Kovová konstrukční součást. Pro dílčí odhad hmotnosti předpokládáme hliníkovou slitinu 2,70 g/cm³. Materiál a jeho spojitelnost musí určit návrh nosného spoje.',2.70
EXTRA={
49:'V každé polovině 4 průchozí osy pro ART047. Rastr 14 × 10; tloušťka přes dosednutí 6,00 mm. Hlavní model Y=25,39 a Z=923,933 mm.',
56:'Nosná deska vysoká 158 mm a silná 5 mm. Dvě odlehčovací okna. Společný základ pevných opor; čtyři šrouby držáku baterie jsou mimo rozsah.',
57:'Jmenovitá stěna křídla přibližně 3,2 mm; dolní a horní řada uchycení se liší.',
58:'Samostatná výstelka vysoká 174 mm, středové polstrování přibližně 10,6 mm. Dvě místa spojení.',
65:'Tuhý štít podle figuríny 1700 mm, základní stěna 3,6 mm. Horní hrana zad dosahuje v neutrálu Z 1401 mm.',
73:'Na každé straně samostatná plocha. Při zavření přiléhá k oběma úrovním předních polstrování.',
75:'Jmenovitá šířka pásu 28 mm. Vratný konec tvoří část stejného střihu; vyznačené úseky se v CAD modelují odděleně.',
76:'Přední polstrovaná část přibližně 32 mm široká. Poloha horní a dolní větve se liší.',
77:'Sestava obsahuje horní a dolní přední přezku. Funkční mechanismus je zatím schématický.',
78:'Dva příčné průchody Ø4,5 na sedlo. Tvar výřezu přebírá průřez nosného oblouku.',
81:'Průchozí drážka široká 8,8 mm pro kladky Ø8. Poloměr jejich dráhy 126 mm.',
84:'Kladka Ø8 v drážce široké 8,8 mm, geometrická radiální vůle na stranu 0,4 mm.',
86:'Nominální tloušťka pevného materiálu 2,7 mm; vybrání před stehnem sleduje tvar pásu.',
87:'Modelovaná pěna přibližně 9 mm uprostřed a 5,7 mm na okraji.',
91:'Jmenovitá šířka přední tahové větve 36 mm. Napojení na stavěcí můstek a kotvicí nášivku.',
93:'Samostatná přezka na bederním pásu. Střed v neutrální projektové poloze Z 954,56 mm.'}
STEPS=[
('Pánev a rozhraní 005','Označit pánevní poloviny 049 podle světového X a přiložit zadní příložku 050. Čtyři spoje 051/052 přitáhnou poloviny. Kyčle 005 vlastní své 045/046 a čtyři 047 na stranu. Na místě ověřit rastr 14 × 10 a tloušťku 6 mm. Rozteč osobních kyčlí P001 vyžaduje přizpůsobení celého rámu.'),
('Pevná nosná deska','Před osazením opor určit a odzkoušet spoje 053–056. Dvě dvojice čelistí obepnou zadní úsek 049. Hladké modelové šrouby 054 ještě nemají doložené matice nebo závitové protikusy. Deska se musí opřít a přenášet síly do obou stojin.'),
('Bederní a hrudní opěra','Na pevnou desku připevnit patky 061 a 071, na ně příruby a nosníky. Osadit křídla 057 a štít 065. Žebra, boční ramena a jejich patice přenášejí reakci. Přesahy ve zdroji vyžadují konkrétní svar, mechanické uchycení nebo předepsaný materiálový spoj.'),
('Tři pásy a výstelky','Bederní křídla nasadit přes 078–090, připojit přední a zadní větve a obě poloviny 093. Trupové větve 075 vést z kotev 074 přes polstrování a můstky 077. Přiložit přední opory 073 a ověřit jejich držení na rubu obou pásů. Dvě bederní výstelky 058 přichytit v místech 059.'),
('Rozepnutí a servis','V montáži jsou tři přední uzávěry. Dvě spony trupu se uvolňují souběžně ovladačem Trup otevřít; bederní pás samostatně. Mimo tělo lze sejmout výstelky opěrky a zpřístupnit horní šrouby. Před uvolněním konstrukčních členů podepřít rám.'),
('Zkoušky na přípravku','Před výrobou ověřit geometricky otevřené spoje a všechny závity. Na nezávislém přípravku měřit posun objímek, chování čepů, skluz textilu, držení tří spon, odtrh výstelek, únavu a trvalé deformace. Dýchání, tlak na tělo i nosnost zůstávají otevřené.')]
def overview():
    out=Image.new('RGB',(1490,1110),'#e9f0ef');d=ImageDraw.Draw(out)
    d.text((32,17),'006   /   Pevná opora trupu',font=font(46,True),fill='#173e42')
    d.text((34,83),'Pánevní oblouk, zadní štít, bederní opěrka a tři rozepínatelné pásy',font=font(24),fill='#456565')
    for j,(tag,name) in enumerate([('predek','Zepředu  /  tři přední uzávěry'),('zada','Zezadu  /  nosná deska na pánvi'),('rozpad','Vedený rozpad  /  šest skupin'),('servis','Rozepnuté pásy a uvolněné výstelky')]):
        x=24+(j%2)*737;y=136+(j//2)*478
        d.rounded_rectangle((x,y,x+717,y+459),12,fill='white')
        d.text((x+15,y+9),name,font=font(25,True),fill='#244944')
        photo(out,Image.open(D/'.pracovni'/(tag+'.png')),(x+16,y+50,685,399))
    out.save(A/'rozpad.png')
def diagram_setup():
    uv=np.array([[.91,-.15],[.415,.33],[0,-.93]])
    world=np.vstack([np.array(QA['bounds_mm'][0]),np.array(QA['bounds_mm'][1])])
    allpts=np.vstack([ALL[str(r['position'])].reshape(-1,3)[::6]@uv for r in ROWS]);lo=allpts.min(0);hi=allpts.max(0);z=min(590/(hi-lo)[0],465/(hi-lo)[1])
    origin=np.array([335,325])-z*(hi+lo)/2
    from PIL import ImageDraw
    front=Image.new('RGB',(1120,620),'white');fd=ImageDraw.Draw(front)
    for r in ROWS:
        tr=(ALL[str(r['position'])]@uv*z+origin).astype(int).reshape(-1,6).tolist()
        for f in tr:fd.polygon(f,fill='#d9e3e3')
    return front,uv,z,origin
def position(p,tag,parts,base,uv,z,origin):
    im=base.copy();d=ImageDraw.Draw(im);i=int(p['id'])
    for row in parts:
        tr=ALL[str(row['position'])]@uv*z+origin
        for f in tr.astype(int).reshape(-1,6).tolist():d.polygon(f,fill='#d47a34')
        mid=tr.reshape(-1,2).mean(0)
        if max(np.ptp(tr.reshape(-1,2),axis=0))<28:d.ellipse((*tuple(mid-13),*tuple(mid+13)),outline='#a94d19',width=2)
    tri=GEOM[tag];dim=np.argsort(np.ptp(tri.reshape(-1,3),axis=0))[-2:]
    small=tri[:,:,sorted(dim)];small[:,:,1]*=-1;lo=small.reshape(-1,2).min(0);hi=small.reshape(-1,2).max(0)
    zz=min(355/max(.001,(hi-lo)[0]),330/max(.001,(hi-lo)[1]));small=(small-(lo+hi)/2)*zz+np.array([882,317])
    for f in small.astype(int).reshape(-1,6).tolist():d.polygon(f,fill='#c7793a')
    d.line((681,94,681,537),fill='#d4dddd',width=2)
    d.text((30,18),'ART'+p['id']+'   '+T[str(i)][0],font=font(29,True),fill='#163f42')
    d.text((31,62),'Uložení v sestavě 006  •  zvýrazněné příslušné pozice',font=font(19),fill='#306066')
    d.text((714,63),'Samostatný díl  /  zvětšeno',font=font(20,True),fill='#306066')
    d.text((34,563),'Varianta '+p['variant']+'   •   0.1.0   •   počet v sestavě '+str(len(parts)),font=font(20),fill='#306066')
    return im
def draw(p,path,tag):
    cid=p['id'];i=int(cid);name,group,host,fix,state=T[str(i)]
    c=Canvas(str(path/'vykres.pdf'),pagesize=(420*mm,297*mm));c.setTitle('ART'+cid+' '+name)
    caption(c,15,277,'ART'+cid+'   /   '+name,21,True)
    caption(c,15,261,p['variant']+'    /    0.1.0    /    mm    /    katalogová geometrie 006',12)
    tri=GEOM[tag];d=p['dimensions'];ordr=np.argsort(d)
    a=tuple(sorted(ordr[1:]));b=tuple(sorted([ordr[0],ordr[2]]))
    for title,axes,box in [('Pohled 1',a,(11,98,133,141)),('Pohled 2',b,(147,98,111,141))]:
        caption(c,box[0]+4,244,title+'   '+''.join('XYZ'[z] for z in axes),12,True);project(c,tri,axes,box)
    caption(c,268,244,'Montážní rozhraní',13,True)
    y=paragraph(c,268,230,'Protikusy: '+host+'. '+fix,130)
    paragraph(c,268,y,EXTRA.get(i,'Poloha a orientace jsou převzaté z neutrální hlavní scény. Výrobní tolerance a konečný postup určí zkouška protikusu.'),130)
    caption(c,16,79,'Obálka X × Y × Z',11,True);caption(c,16,65,' × '.join(fr(x) for x in d)+' mm',16)
    caption(c,16,49,'Konstrukční stav',10,True);caption(c,16,38,state,12)
    caption(c,189,79,'Materiál a výrobní hranice',11,True);paragraph(c,189,65,material(i)[0],204)
    caption(c,16,15,'11. 12. 2026   •   Katalogový výkres sestavy 006. Kóty obálky a zdrojové sítě slouží pro zástavbu. Chybějící výrobní tolerance a funkční zkoušky jsou otevřené.',10)
    c.save()
def run():
    overview();base,uv,z,origin=diagram_setup();bom=[];variants=defaultdict(list);counts=Counter();mass=0.;estimated=0;rows=[]
    for tag,p in ART.items():
        cid=p['id'];i=int(cid);n,g,host,fix,state=T[str(i)];path=(R/p['model']).parent;arts=path if path.parent.name!='varianty' else path.parent.parent
        parts=[r for r in ROWS if r['id']==cid and r['variant']==p['variant']];num=len(parts);zone=Counter(r['strana'] for r in parts)
        draw(p,path,tag);position(p,tag,parts,base,uv,z,origin).save(path/'umisteni.png')
        density=material(i)[1];t=GEOM[tag].astype(float);mass_text='otevřená'
        if density and len(p['names'])==1 and i not in (52,54,67,74,79,80,85,89,90):
            vol=abs(np.einsum('ij,ij->i',t[:,0],np.cross(t[:,1],t[:,2])).sum()/6000)
            if vol>0:
                grams=vol*density;mass+=grams*num;estimated+=num;mass_text=fr(grams)+' g'
        ints=[row['position'] for row in parts];dim=' × '.join(fr(k) for k in p['dimensions'])
        split=state+'; '+fix
        write(path/'popis.md',f"""# ART{cid} · {n}

Varianta **{p['variant']}**, verze **0.1.0**, 11. 12. 2026. Skupina {g}. V sestavě je tato varianta v počtu {num}, na pozicích {', '.join(map(str,ints))}. Souřadnice a orientaci poskytuje hlavní model pro referenční figurínu 170 cm. Počátek samostatného dílu leží ve středu jeho světové obálky v neutrálu.

**Rozměry X × Y × Z** jsou {dim} mm. {EXTRA.get(i,'Shodný tvar ve více pozicích se počítá jako společná varianta.')} Protikusy {host}. {fix}

**Materiál a zkouška.** {material(i)[0]} Konstrukční stav je {state}. Kusová hmotnost z modelu je {mass_text}. Číselný odhad používá objem sítě a pracovní hustotu, bez švů, svarů, povrchů a tolerance. Nákupní položka ani konkrétní dodavatel nejsou potvrzeny. Převzaté CAD polotovary mají otevřené výrobní předpisy.

[Editovatelný Blender](model.blend) · [Kótovaný výkres](vykres.pdf) · [Umístění](umisteni.png) · [Plán zkoušky](zatezovy-test.md) · {l('Sestava a manuál',A/'README.md',path)} · {l('Původní objekty a pozice',D/'pozice.json',path)}.""")
        write(path/'zatezovy-test.md',f'# Zkouška ART{cid} · {p["variant"]}\n\nPlán pro zkušební přípravek bez člověka. Připravit skutečné protikusy {host}; změřit vstupní rozměry a materiál. {fix} Při zátěži zaznamenat relativní posun, uvolnění a trvalé poškození; po více montážních cyklech opakovat rozměrovou kontrolu. Síly, rezervu, počet cyklů a přijímací meze musí určit návrh zatížení celé sestavy. Fyzická zkouška dosud neproběhla.\n\n[Podklad](popis.md).')
        variants[arts].append((p,path,parts));counts[cid]+=num
        bom.append(dict(article_id=cid,name=n,variant=p['variant'],version='0.1.0',quantity=num,right=zone['X−'],left=zone['X+'],center=zone['střed'],model=rel(path/'model.blend',A)))
        rows.append('| '+' | '.join([cid+' · '+n,p['variant'],str(num),str(zone['X−']),str(zone['X+']),str(zone['střed']),mass_text,l('karta',path/'popis.md',A)])+' |')
    for path,entries in variants.items():
        p=entries[0][0];cid=p['id'];n=T[str(int(cid))][0]
        msg='\n'.join('- '+entry['variant']+' · '+str(len(parts))+'× · '+l('karta',directory/'popis.md',path)+' · '+l('Blender',directory/'model.blend',path)+' · '+l('PDF',directory/'vykres.pdf',path)+' · '+l('umístění',directory/'umisteni.png',path) for entry,directory,parts in entries)
        write(path/'README.md',f'# ART{cid} · {n}\n\nKatalogové vydání 0.1.0.\n\n'+msg+'\n\n'+l('Sestava 006',A/'README.md',path)+'.')
    dump(A/'composer.json',dict(schema_version=1,assembly_id='006',assembly=A.parent.name,version='0.1.0',scope='torso_with_bilateral_and_central_parts',side_convention='right = anatomical X−, left = anatomical X+, center = near sagittal plane; paired buckles classified by actual occupied lateral side',total_quantity=len(ROWS),components=bom,external_interfaces=[dict(assembly_id='005',version='0.3.0',model='../../sestava-005-kycel-s08/0.3.0/sestava.blend',articles=['045','046','047'],right_refs=6,left_refs=6,source_to_torso_mm={'X+':[-42,0,-106],'X−':[42,0,-106]})]))
    write(A/'kusovnik.md',f'# Kusovník 006 / 0.1.0\n\n{len(ROWS)} fyzických pozic včetně výslovně schématických dílů, {len(counts)} artiklů a {len(bom)} tvarových variant. Kandidátní shoda se přijala pouze u shodné triangulace a souřadnic po tuhé transformaci s odchylkou pod 0,003 mm. Pravá je zde anatomická X−, levá X+. Střed označuje souřadnici středu obálky do 6 mm od osy pánve.\n\n| Artikl | Varianta | Ks | Pravá | Levá | Střed | Odhad/kus | Podklady |\n|---|---|---:|---:|---:|---:|---|---|\n'+'\n'.join(rows)+f'\n\n**Dílčí modelová hmotnost {fr(mass)} g pro {estimated} z {len(ROWS)} pozic.** Ostatní hmotnosti jsou otevřené. Odhad předpokládá hustoty uvedené v kartách, bez svařovacích přídavků, kování, dokončení a budoucích změn. Celková hmotnost, nákupní ceny a cena zakázkových dílů jsou otevřené. Finální dodavatelská nabídka zatím nebyla zadána.\n\n[Strojový kusovník](composer.json) · [Každá pozice](../../../cast_study/uchyceni-trupu/0.1.0/pozice.json).')
    text='\n'.join(f'| {str(i).zfill(3)} · {n} | {counts[str(i).zfill(3)]} | {h} | {fix} | {state} |' for i,(n,g,h,fix,state) in T.items())
    write(D/'matice.md','# Nosná cesta, uchycení a servis\n\nPočty zahrnují obě strany i společné těleso. Integrální úseky zdrojové sítě jsou rozepsané po pozicích. Popisy označují dostupnou geometrii a chybějící jištění. Předpokládané svarové nebo textilní spoje potřebují výrobní specifikaci.\n\n| Artikl | Ks | Protikusy | Zachycení a servis | Stav |\n|---|---:|---|---|---|\n'+text+'\n\n[Zdroj každého objektu](pozice.json).')
    write(A/'manual.md','# Montáž a demontáž pevné opory trupu\n\n'+ '\n\n'.join('## '+t+'\n\n'+b for t,b in STEPS)+'\n\n[PDF](manual.pdf) · [Kusovník](kusovnik.md).')
    c=Canvas(str(A/'manual.pdf'),pagesize=(210*mm,297*mm));c.setTitle('006 / Sestavení pevné opory trupu')
    for j in range(3):
        caption(c,14,276,'006  /  Uchycení trupu',22,True);caption(c,15,261,f'Montáž a servis   •   0.1.0   •   {j+1}/3',12)
        im=Image.open(D/'.pracovni'/(['zada','predek','servis'][j]+'.png'));bg=Image.new('RGB',im.size,'white');photo(bg,im,(0,0,*im.size))
        c.drawImage(ImageReader(bg),22*mm,154*mm,164*mm,99*mm,preserveAspectRatio=True,anchor='c')
        y=140
        for t,b in STEPS[j*2:j*2+2]:
            caption(c,15,y,t,15,True);y=paragraph(c,15,y-11,b,179)-8
        caption(c,15,17,'Referenční velikost 170 cm. Utahovací momenty, fyzická únosnost a individuální usazení zůstávají otevřené.',9)
        c.showPage()
    c.save()
if __name__=='__main__':run()
