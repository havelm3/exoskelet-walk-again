"""Human-readable item cards, parts list and versioned study record."""
import json,os,collections
from katalog import *
from materialy import *
def put(f,t):f.write_text(t.strip()+'\n',encoding='utf8')
def link(at,f,n):return '['+n+']('+os.path.relpath(f,at).replace(os.sep,'/')+')'
def num(x):return f'{float(x):.2f}'.replace('.',',')
data=json.loads((DIR/'data.json').read_text(encoding='utf8'));qa=json.loads((DIR/'overeni.json').read_text(encoding='utf8'));rows=data['article'];pieces=data['pieces']
by=collections.defaultdict(list)
for r in rows:by[r['i']].append(r)
catalog=ROOT/'docs/navody/iko-krizova-loziska-crbf-katalog.pdf'
vendor='https://qualitybearingsonline.co.uk/products/crbf5515atuu-iko-mounted-holed-sealed-crossed-roller-bearing'
def mass(r):
    i=r['i'];rho=T[C[i][1]][1]
    if i=='023':return 960.
    return r['vol_cm3']*rho if rho else None
def nav(d,i,k):
    path=lambda j:folder(j)/'README.md'
    ids={'013':['014','015','023','024','027'],'014':['013','015','016','017','021'],'015':['013','014','016'],'016':['014','015'],'017':['014','021'],'018':['019','020','021','022'],'019':['018','020'],'020':['018','021','022'],'021':['014','017','018','020','022'],'022':['020','021'],'023':['013','024','025'],'024':['013','023'],'025':['026','023'],'026':['025'],'027':['028','029','030','031','032'],'028':['027','029','030'],'029':['028'],'030':['027','028'],'031':['027','032'],'032':['031','033'],'033':['032','013'],'034':['035','036','043'],'035':['034','032'],'036':['034','037','039','040'],'037':['036'],'038':['034','036'],'039':['034','036'],'040':['036','041'],'041':['040'],'042':['036','037'],'043':['034','044'],'044':['043']}[i]
    return ' · '.join(link(d,path(j),'ART'+j) for j in ids)
def source_for(i):
    if i=='013':return DIR.parents[1]/'patni-misky-eu47/0.8.0/model.py'
    if i in ('014','015','016','017'):return ROOT/'design/skripty/pasove_upinky.py'
    if i in ('018','019','020','021','022'):return ROOT/'design/skripty/manzety_fit.py'
    if i=='023' or i=='024':return ROOT/'design/skripty/nosne-klouby.py'
    if i in ('025','026'):return ROOT/'product/michal-havelec-0.1.0/sestavit.py'
    if int(i)<=30:return ROOT/'design/skripty/vnitrni_kryty.py'
    return ROOT/'design/skripty/bocni_uzaver.py'
def test(r):
    i=r['i'];n,typ,inf=C[i];d=(ROOT/r['file']).parent;mat,rho,proc,how=T[typ];k=r['k']
    measured=('Katalog uvádí 960 g pro celé ložisko.' if i=='023' else (f"{num(r['vol_cm3'])} cm³ × {num(rho)} g/cm³ = **{num(mass(r))} g** při zvoleném materiálu." if rho else 'Hmotnost celého dílu vyžaduje hmotnostní specifikaci nebo vážení vzorku.'))
    extra=''
    if i=='023':extra=f' [Stažený katalog IKO]({os.path.relpath(catalog,d).replace(os.sep,"/")}#page=14). Dodavatel uvádí SKU crbf5515atuu-iko, 576,61 GBP/ks bez DPH. Ověřeno 11. 12. 2026; česká dodaná cena a dostupnost u zákazníka otevřené. [Nabídka dodavatele]({vendor}).'
    if i=='013':extra=' Dolní svěr, otvory pouzdra a stavitelná lišta jsou již evidovány v '+link(d,REG/'005_vodici-pouzdro-listy/README.md','ART005')+'. Podrobný průběh profilu ukazují čtyři řezy druhé strany výkresu.'
    if typ=='hlava':extra+=' Položka je otevřenou evidencí montážní pozice. Hladká hlava bez dříku nemůže držet spoj. Není zadaná pro objednání ani pro výrobní obrábění.'
    if i in ('028','030'):extra+=' Jmenovité osazení neprokazuje, že skutečná M2,5 dosáhne potřebného plného záběru. Šroub má samostatný protikus ART028.'
    if i=='013':extra+=' Pevné protilehlé čelisti leží na stehenním dílu. V montáži je zobrazený jen jeho koncový řez; do této skupiny se neúčtuje.'
    ids='; '.join(r['source'][:2])+(' a dalších '+str(len(r['source'])-2)+' sítí' if len(r['source'])>2 else '')
    put(d/'popis.md',f"""# ART{i} · {n}

Varianta **{k}**, konstrukce **{REV}**, pasivní osobní sestava P001, stav k 11. 12. 2026. Tato varianta je v obou nohách dohromady v množství {r['count']} ks nebo evidovaných pozic.

[Model](model.blend) · [Kótovaný výkres](vykres.pdf) · [Umístění v pasivní studii](umisteni.png) · [Plán zkoušky](zatezovy-test.md)

{inf} {DIMS.get(i,'')}{extra}

**Rozměry.** V obálce souřadnic neutrální sestavy X × Y × Z {' × '.join(num(u) for u in r['size'])} mm. Počátek samostatného modelu leží ve středu jeho obálky. Zástavbový snímek na levé straně zvýrazňuje vybraný díl přes překážející plochy. Na pravé straně je stejný díl zvětšený.

**Materiál a postup.** {mat}. {proc} {measured}

**Původ.** Zdrojová pozice v uloženém Blenderu: {ids}. Tvary a umístění přebírá {link(d,DIR/'README.md','studie holeně')}. Dřívější definici profilu nebo montážních rozhraní obsahuje {link(d,source_for(i),'zdroj projektu')}. Konstrukce je posouzena v digitálním modelu. Pro uvolnění výroby doplnit funkční tolerance, reálné povrchy, uložení a zkoušku.

**Sousední články.** {nav(d,i,k)}.
""")
    put(d/'zatezovy-test.md',f"""# ART{i} · plán ověření varianty {k}

Revize {REV}. Vykonaná digitální kontrola rozměrů a pohybu je uvedená ve {link(d,DIR/'overeni.json','výsledku měření')}. Fyzická zkouška dosud neproběhla.

1. Na nezávislém přípravku bez člověka osadit díl s jeho skutečným protikusem a předepsaným způsobem montáže. Předem zaznamenat rozměry, materiál, povrch a stav upevnění.
2. {how}
3. Návrhová síla, klopný moment a počet cyklů musí vycházet z měření sil v sestavě a jejího způsobu použití. P001 má 116 kg; tíhu celého uživatele nelze automaticky přiřadit tomuto dílu. Před zahájením stanovit číselné meze přípustné vůle, posunu nebo poškození podle funkce.
4. Zdokumentovat průběh zatížení i stav po odlehčení a rozebrání. Trhlina, uvolnění do kloubu, ztráta ustavení či stržení závitu vyžadují ukončení zkoušky a nové posouzení.
""")
for r in rows:test(r)
for i,rs in by.items():
    d=folder(i);lines=[]
    for r in rs:
        v=(ROOT/r['file']).parent
        lines.append('- **'+r['k']+'** · '+link(d,v/'popis.md','popis')+' · '+link(d,v/'model.blend','Blender')+' · '+link(d,v/'vykres.pdf','PDF')+' · '+link(d,v/'umisteni.png','poloha')+' · '+str(r['count'])+' ks za pár nohou.')
    put(d/'README.md','# ART'+i+' · '+C[i][0]+'\n\n'+C[i][2]+'\n\n'+'\n'.join(lines)+'\n\n'+link(d,MOUNT/'README.md','Sestava 002 a celkový kusovník')+'.')
mrows=[];ms=0.;unknown=0
for r in rows:
    i=r['i'];d=(ROOT/r['file']).parent;m=mass(r);num_r=sum(1 for p in pieces if p['i']==i and p['k']==r['k'] and p['side']=='X+');num_l=r['count']-num_r
    if m is None:unknown+=r['count']
    else:ms+=m*r['count']
    mrows.append('| '+i+' | '+C[i][0]+' | '+r['k']+' | '+str(num_r)+' / '+str(num_l)+' | '+(num(m) if m is not None else 'otevřená')+' | '+link(MOUNT,d/'popis.md','popis')+' · '+link(MOUNT,d/'vykres.pdf','PDF')+' · '+link(MOUNT,d/'model.blend','model')+' · '+link(MOUNT,d/'umisteni.png','poloha')+' |')
put(MOUNT/'README.md',f"""# Sestava 002 · holeň S08 s pasivním kolenem

[Otevřít montážní model s rozpadem a pohybem](sestava.blend) · {link(MOUNT,DIR/'rozpad.png','čtyři montážní pohledy')} · {link(MOUNT,DIR/'README.md','studie a výsledky')}.

Kusovník od svěrné objímky ART005 po koleno. Všechny pozice jsou v konstrukční revizi {REV}. V tabulce odpovídá X+ pravé a X− levé noze. Na nezatížené digitální sestavě vybrat **Ovládání | rozpad a úhel pasivního kolena**. Proměnná **Rozpad** 0–1 přesune skupiny do čitelného rozložení. **Koleno °** 0–90 nastaví oba klouby. Posun při rozpadu je ilustrace vazeb, fyzické pořadí vyjímání ovlivní lepené zóny a přístup ke šroubům.

| ID | Položka | Varianta | Ks X+ / X− | g/ks | Konstrukce |
|---|---|---|---:|---:|---|
{chr(10).join(mrows)}

**Celkem 168 montážních pozic na obě nohy**, 84 na jednu. Započteno je 48 pozic pro nedokončené šrouby 024/026 (32 × M5, 16 × M4). Kroužky a schematické válečky nakupovaného ložiska tvoří po jednom katalogovém celku na koleno. Obě ART005 a dva koncové řezy stehenních protikusů jsou zobrazené pro orientaci a v tomto součtu nejsou. {link(MOUNT,REG/'sestava-001-kotnik-s08/README.md','Předchozí montážní celek ART002–012')}.

**Hmotnost.** Dvě ložiska dohromady 1,920 kg podle katalogu. Včetně součtu dalších tvarů se zvolenou pracovní hustotou vychází mezisoučet **{num(ms/1000)} kg**. Zbývajících {unknown} pozic, například neúplné závitové prvky, pěny, textil a lepidla, nemají uzavřenou hmotnost. Vypočtený mezisoučet není celkovou ani zváženou hmotností.

**Cena.** Pro přesné označení IKO uvádí britský dodavatel **576,61 GBP/ks bez DPH**, tedy **1 153,22 GBP bez DPH za obě kolenní ložiska**. Cena dopravy, dovozní náklady a konečná cena do ČR nebyly potvrzeny. Zakázkové nosníky, manžety, kryty a definitivní šrouby nemají v tomto vydání nabídky, celková cena sestavy je otevřená. Ověřeno 11. 12. 2026. [Quality Bearings Online, SKU crbf5515atuu-iko]({vendor}) · {link(MOUNT,catalog,'katalog IKO')}.
""")
source_names=[]
for p in pieces:
    names=' · '.join(n.replace('|','／') for n in p['source'])
    source_names.append(f"| {p['side']} | {p['i']} | {p['k']} | {names} |")
put(DIR/'pozice.md','# Všechny fyzické a otevřené pozice\n\nJedna řádka představuje jeden díl nebo evidované místo pro budoucí šroub. Obě části fyzického šroubu ART030 jsou uvedené spolu. Ložisko má společný řádek za každé koleno. Oddělené části jeho CAD reprezentace zůstávají dohledatelné podle původních názvů.\n\n| Strana | ID | Varianta | Zdrojové objekty |\n|---|---|---|---|\n'+'\n'.join(source_names))
put(DIR/'README.md',f"""# Holeň P001 od ART005 po koleno · studie 0.1.0

**{link(DIR,MOUNT/'sestava.blend','Montážní model v Blenderu')} · [čtyři pohledy na rozpad](rozpad.png) · {link(DIR,MOUNT/'README.md','kusovník s odkazy na jednotlivé články')} · [všech 168 pozic](pozice.md).**

Otázkou bylo, co tvoří oranžově zvýrazněný úsek mezi horním koncem kotníkového pouzdra a pasivním kolenem a co na něm skutečně drží. [Předloha](zadani.png) vyznačuje jeden holenní nosník. Na obrazovém výřezu nelze rozlišit revizi dolního vyosení. Použita byla oboustranná pasivní konfigurace osobní sestavy P001 v aktivní variantě **studie 0.8.0**, protože její pouzdro a svěr už odpovídají vydaným ART005, 011 a 012. V původním samostatném P001 zůstává dřívější průběh holeně. U horního konce nad Z420 mm se zachovává tvar z P001. V 0.8.0 byla dolní objímka posunuta asi o 13,61 mm dopředu a natočena o 9,83°. Zdroj neobsahuje pohon, kotníkové senzory ani nezávislou aretaci stojného kolena. [Výchozí studie](../../patni-misky-eu47/0.8.0/README.md).

## Co je v mechanismu

| Odspodu vzhůru | Fyzická funkce a hranice |
|---|---|
| Horní svěr ART005 | Dole je stávající pouzdro jako referenční díl. Jeho šroub a matice jsou již ART011/012, dolní výsuv vede do předchozí skupiny. |
| ART013 | Nosník s dolním koncem pro svěr a s integrovaným unášečem a pohyblivým prstem dorazu nahoře. Svislá obálka 353,65 mm, na jeho výkrese jsou čtyři skutečné příčné řezy. |
| ART014–022 | Dvě výškové stanice na každé noze. Každá obsahuje dvě mechanické čelisti, dva šrouby dělené objímky, dva přípojné M4, textil a měkkou výstelku, dvě tvarované desky a čtyři šrouby M2. Síla má jít z pásu přes destičku a přípoj do nosníku. |
| ART023–026 | Na koleno jedno IKO CRBF5515ATUU, kružnice unášeče a vnějšího uložení M5 a vnější víko s kružnicí M4. Vnitřní a vnější kroužek a 32 schematických válečků jsou počítány jako jeden nákupní celek. |
| ART027–044 | Tělová clona, patky se šrouby, měkké hrany, rotující překryv, zadní kapsa a její koncové přepážky včetně lepených a pružných mezivrstev. Každý doložený díl má samostatný článek, opakované díly stejného profilu společné ID. |
| Pevný protikus u stehna | Pevné dorazové plochy a nosič vnějšího kroužku jsou součástí ramene na straně stehenního nosníku. V grafice jsou znázorněny řezem původního dílu 82 mm nad osou kolena. Rozsah nových článků na stehno nepokračuje. |

**Podstatná mezera v montážních datech.** Šestnáct pozic M5 a osm M4 na každé koleno má ve skutečném zdroji jen hlavy s vybráním pro klíč. Nové evidenční ART024 a ART026 dokumentují očekávaný účel a dostupný prostor. Před objednáním je nutné vyřešit délku, plný závit, skutečné sedlo a záběr u obou kružnic. U dvou malých šroubů ochranné clony na koleno už model obsahoval zvlášť hlavu i dřík s překrytím 0,01 mm. Pro rozpad byly spojeny do skutečných samostatných šroubů ART030, matice se v těchto místech ve zdroji nevyskytuje. Protikus tvoří patka ART028.

## Výsledky kontroly

- Znovu otevřeno **52 variant pro 32 ID ART013–044**. Každý vlastní díl má jedinou uzavřenou spojenou síť. Nakupované IKO má v jednom evidenčním modelu 34 samostatných uzavřených sítí, které společně představují dodávané ložisko. Ve zdrojové a zveřejněné sestavě se póza změří podle původního pohybu kroužků. Skutečné valení jednotlivých válečků se nesimuluje.
- V nové sestavě je 238 CAD objektů s plochou: 168 montážních pozic, navíc 66 vnitřních částí reprezentace obou ložisek a čtyři referenční díly či řezy. Rozpad se vrací do sestavené polohy, největší ilustrativní odsun činí 153 mm.
- V polohách 0°, 45° a 90° byl největší rozdíl poloh přímo převzatých vrcholů proti skutečnému zdrojovému Blenderu **0,00014 mm**. U nově sjednocených šroubů clony se obálky liší nejvýše o 0,00007 mm. Hlavní, osobní a původní studijní sestavy mají shodné SHA-256 jako před vydáním.
- Na každé straně bylo zkontrolováno po 5° od 0° do 90° osm konkrétních párů ploch. Sedm dvojic zahrnujících nosník, čelní clonu, vratný lem, vnější kroužek, přední lem a rotující překryv nemělo průsečík trojúhelníků. Osmá dvojice, nosník proti pevnému protikusu s dorazy, má kontakt v krajích 0° a 90° a ve vzorkovaných mezilehlých polohách zůstala bez průsečíku. Kontrola neměří kontaktní tlak, vůle po tolerancích, zachycení prstů nebo schopnost nést člověka. P001 o 116 kg přesahuje dřívější návrhovou celkovou hmotnost 110 kg. [Strojově čitelný výsledek](overeni.json).
- Všech 52 jednotlivých PDF výkresů a 52 náhledů patří k příslušným variantám. Rozměry jsou nominální pro zástavbu. Jediným doloženým katalogovým celkem v této skupině je uvedené IKO. Materiály zakázkových dílů jsou pracovními předpoklady. {link(DIR,MOUNT/'README.md','Hmotnostní a cenový mezisoučet')}.

## Reprodukce

První vydání této studie. Výchozí zdroj [S08](../../patni-misky-eu47/0.8.0/prima-holen-p001.blend) má SHA-256 {data['hashes'][str(S08.relative_to(ROOT))]}. [Úplný soupis zdrojových meshů a výměr](data.json) · [výběr viditelné geometrie](rozsah.py) · [generátor](model.py) · [kontrola po otevření](overit.py) · [vykreslení záběrů](nahledy.py) · [kótování a PNG](vykresy.py) · [tvorba dokumentace](dokumentace.py).

Z kořene projektu postupně spustit Blender s argumenty `-b --python-exit-code 1 -P` a skripty v této složce v pořadí `rozsah.py`, `model.py`, `overit.py`, `nahledy.py`. Pak v Pythonu s NumPy, Pillow, ReportLab a pypdf spustit `vykresy.py`, `dokumentace.py`, `kontrola-pdf.py` (vyžaduje Poppler). V rozpadovém Blenderu jsou zachovány jednotlivé ovladače **Rozpad** a **Koleno °**. Lokální zdroj P001 může být potřeba dodat vzhledem k pravidlům verzování osobních modelů.
""")
put(DIR.parent/'README.md',"""# Holeň P001 od kotníkového pouzdra ke kolenu

[Studie 0.1.0 s rozpadem, kontrolami a odkazy](0.1.0/README.md) · [montážní celek a kusovník](../../completation/sestava-002-holen-s08/README.md).

První vydání 11. 12. 2026. Rozlišuje nosný holenní díl, oba úchyty pásu a pasivní kolenní kloub s pevnými i měkkými částmi ochrany dorazů. Vychází z aktivní varianty osobní studie holeně 0.8.0. Otevřená je délka dvou skupin šroubů, výrobní rozhraní, mechanické a ergonomické zkoušky.
""")
print('Součet známých/odhadnutých hmotností g',ms,'pozic bez hmotnosti',unknown)
