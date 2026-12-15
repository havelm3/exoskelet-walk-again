"""Versioned reference catalogue, review drawings, manual and per-position attachment matrix."""
from pathlib import Path
import math,sys,os,json,runpy
from collections import Counter,defaultdict
import numpy as np
from PIL import Image,ImageDraw
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
D=Path(__file__).resolve().parent;P=D.parent/'0.1.0';sys.path.insert(0,str(P));sys.dont_write_bytecode=True
from dily_trupu import read,dump,T,slug,R,A as BASE
A=BASE.parent/'0.2.0';T['94']=('Pružná pojistka čepu bederní kladky','Bederní pás','083/085','Pružná otevřená pojistka s ústím užším než dno drážky. Vysunout radiálně, následně čep směrem od těla.','modelované jištění')
sys.path.insert(0,str(R/'cast_study/kycel-p001/0.2.0'))
from publikovat import font,fr,caption,paragraph,photo,project,write,rel
ART=read(D/'artikly.json');ROWS=read(D/'pozice.json');Q=read(D/'overeni.json');H=read(D/'audit-pozic.json')
F=np.load(D/'vykresy.npz');ALL=np.load(D/'.pracovni/pozice.npz')
def l(title,p,start):return f'[{title}]({rel(p,start)})'
def L(i):return str(int(i)).zfill(3)
INFO={
51:'Šroub M5 × 0,80, L22 pod hlavou; hlava Ø8,5 × 5, AF4. Stoh 17 mm, matice ART052 vysoká 4 mm, přesah konce 1 mm.',
52:'Pravý průchozí M5 × 0,80; AF8, výška 4 mm. S ART051 zasahuje celým průchozím závitem. Po povolení přidržet matici.',
53:'Přední čelist má dvě skutečné pravé šroubovice M4 × 0,70. Průchozí závit 10,60 mm. Stav zdroje byl Ø4,4 průchozí v obou čelistech.',
54:'Šroub M4 × 0,70, L20, hlava Ø7 × 4 mm, AF3. Zadní čelist 10,60 + štěrbina 0,80; zasunutí do přední čelisti 8,60 mm, k průchozímu výstupu 2,00 mm.',
61:'Slepý pravý M4 × 0,70 do hloubky 6 mm od čela. U dolních dvou patek jsou v pasivním provedení plné boky místo starých výřezů kabelu. Šroub zasahuje 5 mm, rezerva ke dnu 1 mm.',
63:'M4 × 0,70, délka pod hlavou 8 mm. Hlava Ø7 × 4, AF3. Stoh příruby 3 mm, zasunutí 5 mm do dokončeného otvoru 061.',
65:'Čtyři Ø4,40 pro nízké dvouhlavé nýty bočních vložek a čtyři Ø4,40 pro nýtové kotvy 074. Místa vycházejí ze skutečného štítu a výstelek.',
66:'Dvě slepé podříznuté dutiny pro vnitřní hlavy 067; Ø4,10 hrdlo, Ø6,90 dutina, hloubka 3,10 mm od rubu. Místní úleva pro zadní hlavy kotev 074.',
67:'Poddajný nýt s rozšířeným dnem na straně výstelky a průchozím krčkem v Ø4,40 štítu. Vnější hlava Ø6,42 a vnitřní Ø6,30; při servisu stlačit měkkou hlavu.',
71:'Pravý slepý M4 × 0,70 od vstupu 5 mm do dna. Šroub 072 zasahuje 4 mm; v ose zbývá 1 mm.',
72:'M4 × 0,70 délka 12 mm, hlava Ø7 × 4, AF3. Od ramene k patce 8 mm, geometrické zasunutí 4 mm. Ověřit pevnost krátkého závitu.',
73:'Na rubu jsou dva integrální poddajné hřibové knoflíky. Dřík Ø3,20, největší hlava Ø5,86, výstupek do sedla 2,79 mm. Tělová plocha zůstává hladká.',
74:'Jednodílná tvarovaná kotva se dvěma integrovanými dříky Ø3,96; po roznýtování na zadních plochách. Jedno zakončení projde štítem, druhé projde začátkem pásu. Roznosné hlavy Ø7,6 u štítu a Ø9,4 u textilu. Vyjmutí vyžaduje obětovat nýt a chránit textil.',
75:'Nosná větev má u pevného konce Ø4,40 pro ART074, volný vratný konec zůstává průchozí ve sponě. Roh otvoru, vyztužení textilu a vytržení prošití nutno odzkoušet.',
76:'V polstrovaném nosiči je slepé pružné sedlo: hrdlo Ø3,90, dutina Ø6,52, hloubka 3,18 mm. Zadní stěna odděluje hlavu od popruhu a vratného konce.',
79:'M4 × 0,70, délka 32 mm; AF3, Ø7 × 4 hlava. Přes 26 mm sevřeného stohu do 4mm průchozí matice, přesah 2 mm. Dotažení stanovit na vzorku.',
80:'Pravý M4 × 0,70, AF7, výška 4 mm. Matice se opírá pod sedlem kotvy, po povolení šroubu přidržet proti ztrátě.',
85:'Čep s hlavou Ø6,6; Ø3,90 v kladce a bočnicích. Drážka Ø3,08, plná šířka na dně 0,73 mm, osazení drží pojistku 094. Po sejmutí pojistky vytahovat ven.',
94:'Zakázková pružná radiální pojistka. Tloušťka 0,60; vnitřní Ø3,12, vnější Ø6,20; otevřené ústí 2,49 mm. V drážce Ø3,08 zbývá přibližně 0,13 mm axiální vůle. Ověřit pružný rozsah, sílu sejmutí, únavu a trvalé rozevření.'}
TEST={'šroub':'Závitové kalibry, dosednutí a opakovatelnost předpětí. Změřit vytržení, povolování a poškození při cyklech.', 'měkké':'Změřit sílu sepnutí a odpojení v mokrém a suchém stavu; opakovat po čištění. Prověřit otlačení, trhání, oděr a skluz.', 'kladka':'Změřit radiální nasazení/stažení pojistky, axiální tah na čep, valivý odpor, opotřebení v drážce a únavu.'}
def mat(i):
    if i in (66,67,73,76):return 'Poddajný polymer a omyvatelné čalounění. V místě knoflíku či dutiny navrhnout elastomer vyšší hustoty, spojený s nosnou vrstvou při výrobě. Tvrdost a spoj mezi materiály jsou otevřené.',TEST['měkké']
    if i==75:return 'Tkaný popruh s vyztuženým otvorem. Volbu výztuže, šev a jeho odolnost potvrdit na skutečném popruhu.',TEST['měkké']
    if i==65:return 'Houževnatý tvarovaný polymer; ověřit vytržení otvorů a lokální kontakt s hlavami nýtů.',TEST['měkké']
    if i in (85,94):return ('Ocelový obrobený čep.' if i==85 else 'Pružinová ocel pro stříhání a následné odjehlení; stav a tepelné zpracování otevřené.'),TEST['kladka']
    if i==74:return 'Tvárný kov pro roznýtované integrované dříky a nosný můstek; technologii tváření a mechanické vlastnosti je třeba ověřit.','Vytržení pásu, protlačení hlavy štítem, únava můstku, vliv nýtu na textil a servisní výměna.'
    if i in (53,61,71):return 'Obrobitelný kov pro zatíženou čelist či patku. Materiál a tolerance závitu podle zkoušky závitu a nosného spoje.',TEST['šroub']
    return 'Ocel jako návrhový materiál. Pevnostní třídu, povrch a tolerance spojovacího materiálu stanovit před výrobou.',TEST['šroub']
def sec(typ):
    rec=read(D/'.pracovni/rezy.json')[typ];lo,hi,top,bot=rec['window'];im=Image.new('RGB',(960,475),'white');d=ImageDraw.Draw(im)
    palette=['#bd762d','#75939b','#75adab','#898f9b','#52637d']
    if typ=='predni':palette=['#398d84','#cfa467','#737e92']
    scale=min(900/(hi-lo),385/(bot-top));origin=np.array([479,211])-scale*np.array([(lo+hi)/2,0])
    for y,components in rec['rows']:
        yy=origin[1]-y*scale
        for j,ranges in enumerate(components):
            for left,right in ranges:d.line((origin[0]+left*scale,yy,origin[0]+right*scale,yy),fill=palette[j],width=2)
    for j,k in enumerate(rec['positions']):
        id=next(r['id'] for r in ROWS if r['position']==k);x=22+j*185;d.rectangle((x,435,x+20,455),fill=palette[j]);d.text((x+27,427),'ART'+id,font=font(22),fill='#23434b')
    return im
def overview():
    out=Image.new('RGB',(1500,1090),'#eaf0ef');d=ImageDraw.Draw(out)
    d.text((33,17),'006   /   Jak drží spoje horní sestavy',font=font(42,True),fill='#173e42')
    d.text((35,77),'Sestavená geometrie a osové řezy   •   0.2.0',font=font(24),fill='#36595b')
    for j,(im,title) in enumerate([(Image.open(D/'.pracovni/rozpad.png'),'Vedený rozpad mechaniky'),(sec('M4'),'Svěr objímky  /  závitová přední čelist'),(sec('kladka'),'Kladka  /  čep s hlavou a pojistkou'),(sec('predni'),'Přední výstelka  /  knoflík v podříznutém sedle')]):
        x=24+(j%2)*738;y=130+(j//2)*465;d.rounded_rectangle((x,y,x+717,y+446),12,fill='white')
        d.text((x+14,y+12),title,font=font(22,True),fill='#264947');photo(out,im,(x+15,y+55,688,376))
    out.save(A/'rozpad.png');sec('predni').save(D/'rez-vystelkou.png')
def pos(p,tag,parts):
    # Source outline for context plus a true neutral, isolated silhouette of the revised component.
    old=next((x for x in read(P/'artikly.json').values() if x['id']==p['id']),None)
    context=Image.open(D/'.pracovni/predek.png')
    out=Image.new('RGB',(1060,620),'white');d=ImageDraw.Draw(out);d.text((24,16),'ART'+p['id']+'   '+T[str(int(p['id']))][0],font=font(29,True),fill='#244846')
    # Place markers using an exact frontal X/Z projection of every revised position.
    uv=np.array([[1.,0.],[0.,0.],[0.,-1.]])
    scale=.86;init=np.array([302,298])-scale*np.array([4.,-1150.])
    draw=ImageDraw.Draw(out)
    if not hasattr(pos,'back'):
        bg=Image.new('RGB',(575,485),'white');bd=ImageDraw.Draw(bg)
        for r in ROWS:
            tr=ALL[str(r['position'])]@uv*scale+init-np.array([0,72])
            for fc in tr.astype(int).reshape(-1,6).tolist():bd.polygon(fc,fill='#dce6e5')
        pos.back=bg
    out.paste(pos.back,(0,72))
    for r in parts:
        tr=ALL[str(r['position'])]@uv*scale+init
        for fc in tr.astype(int).reshape(-1,6).tolist():d.polygon(fc,fill='#ca752b')
        q=tr.reshape(-1,2).mean(0)
        if max(np.ptp(tr.reshape(-1,2),axis=0))<28:d.ellipse((*tuple(q-11),*tuple(q+11)),outline='#a64e20',width=2)
    tri=F[tag];axes=sorted(np.argsort(p['dimensions'])[-2:]);small=tri[:,:,axes].copy();small[:,:,1]*=-1;lo=small.reshape(-1,2).min(0);hi=small.reshape(-1,2).max(0);zoom=min(390/max(.001,(hi-lo)[0]),340/max(.001,(hi-lo)[1]))
    for fc in ((small-(lo+hi)/2)*zoom+[815,320]).astype(int).reshape(-1,6).tolist():d.polygon(fc,fill='#bd762d')
    d.text((599,75),'Samostatný díl  /  zvětšeno',font=font(22),fill='#355959')
    d.text((26,567),'Osazení v 006 / 0.2.0   •   '+p['variant']+'   •   pozice '+', '.join(str(r['position']) for r in parts),font=font(20),fill='#355959')
    return out
def doc(p,path,tag):
    cid=p['id'];i=int(cid);n=T[str(i)][0];parts=[r for r in ROWS if r['id']==cid and r['variant']==p['variant']];txt=INFO[i];mt,test=mat(i)
    dim=' × '.join(fr(x) for x in p['dimensions']);links=l('Sestava',A/'README.md',path)+' · '+l('Měření spojů',D/'README.md',path)
    write(path/'popis.md',f'# ART{cid} · {n}\n\nVarianta **{p["variant"]}**, konstrukční revize 0.2.0, ověřeno 12. 12. 2026 ve vydané sestavě. Obálka X × Y × Z je {dim} mm. Pozice v montáži '+', '.join(str(r['position']) for r in parts)+f'.\n\n{txt}\n\n{mt} Výkres zachycuje projektové řešení. Výrobní tolerance, konečný materiál a síly předpětí jsou otevřené.\n\n[Blender](model.blend) · [Výkres](vykres.pdf) · [Umístění](umisteni.png) · [Plán zkoušky](zatezovy-test.md) · '+links+'.')
    write(path/'zatezovy-test.md','# Zkouška na přípravku · ART'+cid+'\n\n'+test+' Zaznamenat materiál, rozměry, směr síly, počet cyklů a změnu po opakovaném rozebrání. Kritéria a zatížení vztáhnout na výsledný rám. Fyzická zkouška dosud neproběhla.\n\n[Popis dílu](popis.md).')
    pos(p,tag,parts).save(path/'umisteni.png')
    c=Canvas(str(path/'vykres.pdf'),pagesize=(420*mm,297*mm));c.setTitle('ART'+cid+' / '+n)
    caption(c,15,277,'ART'+cid+'   /   '+n,20,True);caption(c,15,262,p['variant']+'   /   0.2.0   /   mm   /   konstrukční výkres',12)
    tri=F[tag];order=np.argsort(p['dimensions']);axes=tuple(sorted(order[1:]));other=tuple(sorted([order[0],order[2]]))
    caption(c,14,244,'Průmět '+''.join('XYZ'[k] for k in axes),13,True);project(c,tri,axes,(11,101,132,137))
    caption(c,148,244,'Řez nebo druhý průmět',13,True)
    try:project(c,tri,other,(146,101,111,137),True)
    except (ValueError,IndexError):project(c,tri,other,(146,101,111,137))
    caption(c,268,244,'Kritické rozhraní',13,True)
    y=paragraph(c,268,229,txt,135);paragraph(c,268,y,mt,135)
    caption(c,16,80,'Obálka X × Y × Z',11,True);caption(c,16,67,dim+' mm',16)
    caption(c,170,80,'Před převzetím do výroby',11,True);paragraph(c,170,67,test,225)
    caption(c,16,17,'12. 12. 2026   •   Nominální geometrie bez výrobních tolerancí   •   Všechny rozměry ověřit na skutečném protikusu.',10);c.save()
def run():
    overview();revlinks=defaultdict(list)
    for tag,p in ART.items():
        path=(R/p['model']).parent;doc(p,path,tag);root=next((R/'completation').glob(p['id']+'_*'))
        revlinks[root].append(l(p['variant'],path/'popis.md',root))
    for root,ls in revlinks.items():
        ind=root/'README.md';prev=ind.read_text('utf-8-sig').split('## Uchycení trupu 006 / 0.2.0')[0].strip() if ind.is_file() else '# ART094 · Pružná pojistka čepu bederní kladky'
        write(ind,prev+'\n\n## Uchycení trupu 006 / 0.2.0\n\n'+' · '.join(ls)+' · '+l('Sestava 006',A/'README.md',root)+'.')
    old=read(BASE/'composer.json');oldmodels={(c['article_id'],c['variant']):(BASE/c['model']).resolve() for c in old['components']}
    packed=defaultdict(list)
    for r in ROWS:packed[(r['id'],r['variant'],r['version'])].append(r)
    rr=[];bom=[]
    for (cid,k,ver),items in sorted(packed.items()):
        model=R/ART[cid+'-'+k]['model'] if ver=='0.2.0' else oldmodels[(cid,k)];z=Counter(r['strana'] for r in items)
        rr.append(dict(article_id=cid,name=items[0]['name'],variant=k,version=ver,quantity=len(items),right=z['X−'],left=z['X+'],center=z['střed'],model=rel(model,A)))
        bom.append('| '+' | '.join([cid+' · '+items[0]['name'],k,ver,str(len(items)),str(z['X−']),str(z['X+']),str(z['střed']),l('karta',model.parent/'popis.md',A)])+' |')
    old.update(version='0.2.0',total_quantity=len(ROWS),components=rr);dump(A/'composer.json',old)
    write(A/'kusovnik.md','# Kusovník 006 / 0.2.0\n\n145 původních pozic a čtyři nové ART094; celkem 149 pozic, 46 artiklů. Katalogová pravá zde označuje anatomickou X−. Dvanáct externích dílů kyčlí 005 se nepřipočítává. Počty zahrnují i pozice, jejichž výrobní spoje čekají na určení.\n\n| Artikl | Varianta | Revize | Ks | Pravá | Levá | Střed | Podklady |\n|---|---|---|---:|---:|---:|---:|---|\n'+'\n'.join(bom)+'\n\nHmotnost a cena úplné sestavy jsou otevřené. [Předchozí soupis](../0.1.0/kusovnik.md) měl jen dílčí materiálový odhad. Upravené spojovací pozice a výrobní ceny se musí přepočítat po výběru materiálů.\n\n[composer.json](composer.json) · [Matice všech fyzických míst](../../../cast_study/uchyceni-trupu/0.2.0/matice.md).')
    lines=[];by={r['position']:r for r in ROWS}
    for r in ROWS:
        k=r['position'];cid=r['id'];i=int(cid);v=r['version'];n,g,h,fix,state=T[str(i)]
        if v=='0.2.0':
            fix=INFO[i];state='geometrie 0.2.0, ověřit na přípravku'
            if i==53:h='049, zadní 053 a závit 054'
            if i==54:h='obě 053, v přední M4'
            if i==74:h='065 a 075, dvě roznýtovaná zakončení'
            if i in (75,76):h='074 nebo 073, textilní vrstva 075/076 a 077'
            if i in (85,94):h='083, 084 a vzájemně 085/094'
        if i in (83,84):fix='Bočnice a kladka jsou mezi hlavou 085 a pojistkou 094. Po sejmutí pojistky rozebrat směrem ven. Měřit valivý odpor a opotřebení.'
        if v=='0.1.0' and i==53:fix='Průchozí zadní čelist. Druhá čelist 053 má dva závity M4; společné šrouby 054 vytvářejí svěr. Při povolení podepřít stojinu.'
        if i==92:fix='Pravá a levá textilní větev končí u středu zad. Navržené sešití konců a nášivek potřebuje definovaný přesah, stehy a zkoušku tahu.'
        if i in (55,56,60,62,64,69,70,82,89):state='otevřený výrobní spoj; polohu dokládá geometrie'
        if i in (59,76,88,90,91,92):state='textilní spoj: předpis šití nebo připojení rubu otevřený'
        if i in (61,71):state='závit ověřen v CAD; přivaření patky k 056 otevřené'
        if i in (77,93):state='polohy ověřeny; západka a jištění dosud funkční obálka'
        nearest=H.get(str(k),[]);samples=', '.join(f'{j} ({by[j]["id"]}) {fr(gap)}' for j,gap in nearest[:3]) or 'bez blízkého vzorku; viz popis spoje'
        lines.append('| '+' | '.join([str(k),cid+' '+r['variant'],r['strana'],h,fix,state,samples])+' |')
    write(D/'matice.md','# Všechny fyzické pozice a jejich připevnění\n\nPozice 1–145 si zachovávají čísla předchozího vydání; 146–149 jsou čtyři pojistky ART094. Poslední sloupec uvádí pozice, ID protikusů v závorce a vzorkovanou vzdálenost vrchol–povrch v mm. Porovnává nejvýše přibližně 85 vrcholů z každé strany a příslušné modelované kandidáty. Geometrická blízkost sama nedokládá retenci. Rozlišení zámku, předpětí, svaru, textilního spoje a volného dosednutí popisují prostřední sloupce.\n\n| Pozice | ID a varianta | Strana | Hostitel / protikus | Zachycení a servis | Stav | Nejbližší vzorky [mm] |\n|---:|---|---|---|---|---|---|\n'+'\n'.join(lines)+'\n\n[Surové měření všech kandidátů](audit-pozic.json) · [Přímé ověření otvorů a zachycení](overeni.json) · [Kusovník](../../../completation/sestava-006-uchyceni-trupu-s08/0.2.0/kusovnik.md).')
if __name__=='__main__':run()
