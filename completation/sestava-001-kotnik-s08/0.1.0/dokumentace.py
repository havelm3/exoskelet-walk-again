"""Build the component cards, manufacturing options and assembly map."""
import json,os
from pathlib import Path
from katalog import *
from specifikace import S,SOURCES
def rel(a,b):return os.path.relpath(b,a).replace(os.sep,'/')
def link(a,b,t):return f'[{t}]({rel(a,b)})'
def put(p,t):p.write_text(t.strip()+'\n',encoding='utf8')
stats=json.loads((HERE/'mereni.json').read_text(encoding='utf8'))['dily']
test=HERE/'overeni.json';q=json.loads(test.read_text(encoding='utf8'))
procure=ROOT/'docs/kotnik-s08-nakup.md'
market={
'003':'Zakázkový pravý nebo levý kus, cena a termín podle poptávky. [Xometry](https://xometry.eu/).',
'004':'Zakázkový kus podle pěti indexů studie, cena a termín podle poptávky. [Xometry](https://xometry.eu/).',
'005':'Horní objímka odpovídá konkrétní holeni S08. Zakázkové CNC a dokončení drážky, termín podle poptávky. [Xometry](https://xometry.eu/).',
'006':'HOPE fix D799110904012B1, cena a sklad po přihlášení. Exkalibr u M4×12 10.9 uvádí Ø8 / výšku max. 2,48 / imbus 2,5. Přiložit fyzický vzorek ke kuželu ve 003. [HOPE fix](https://www.hopefix.cz/sortiment/metricke-se-zapustnou-hlavou/din-7991-a2-iso10642) · [Exkalibr](https://www.exkalibr.cz/iso10642-sroub-zapustna-hlava-vnitrni-6hran-m4x12-10-9-ocel-din7991-_d241220.html).',
'007':'Srovnávací Ø8/M6×16 podle ISO 7379 stojí u Metalcom 8,42 Kč/ks, stav u dodavatele. Osazení kratší než vidlice. [Metalcom](https://shop.metalcom.cz/licovany-sroub-s-vnitrnim-sestihranem-a-valcovou-hlavou-iso-7379-drik-h8-a-f9) · [Výkres Killich](https://eshop.killich.cz/Content/custom/documents/sroubiso7379.pdf?v=20240418034846).',
'008':'Kovian DIN439M6, M6 × 3,2, SW10, pozinkovaná ocel. 0,24 Kč/ks s DPH, více než 1000 ks skladem. Vyžádat třídu a ověřit rádius/dosednutí na osazení. [Kovian](https://www.kovian.cz/din439m.html).',
'009':'Exkalibr ISO 4762 M5×20 má Ø8,5×5 proti Ø9×4 v CAD. Zobrazené balení 500 ks. Finální cena a dostupnost geometricky shodného šroubu nezjištěny. [Exkalibr](https://www.exkalibr.cz/sroub-valc-hlava-vnitrni-sestihran-iso4762-10-9-m5x20-ocel-pozink-500-ks-_d258783.html).',
'010':'Kondor 1006394, DIN 934 M5 tř. 8 pozink. 0,19 Kč/ks bez DPH, prodej po kuse, sklad na 3 pobočkách. Dodavatel uvádí hmotnost 1,8 g. Změřit skutečnou výšku, dosednutí a jištění proti uvolnění. [Kondor](https://www.kondor.cz/din-934-zn-m5-matice-presna-8/).',
'011':'Referenční ISO 4762 M4×25 A4 za 1,73 Kč/ks, balení 100, orientační dostupnost 5–10 dnů. Materiál i délka se liší. Vyhledat vzorek požadované třídy a ověřit úpravu délky. [Šrouby online](https://www.sroubyonline.cz/nerez-a4-din-912).',
'012':'VRABEC a VRABEC uvádí DIN 934 M4 tř. 8, kód 140150-4*, balení 2000 ks za 200 Kč bez DPH, skladem. Model vyžaduje výšku 4 mm; pro tuto výšku vyžádat výkres nebo zakázkovou variantu. [VRABEC a VRABEC](https://shop.vrabecavrabec.cz/cs/sestihranne-matice).'}
interfaces={
'003':'Čelo s klíčem dosedá na boční stojinu nášlapu ART002, dva zápustné ART006 vstupují z vnějšku. Mezi obě lícnice patří oko ART004. Kuželové dosednutí a únosnost nosného závitu v 002 jsou otevřené.',
'004':'Spodní oko sedí mezi lícnicemi ART003 na osazeném čepu ART007. Horní část zasouvat do ART005 podél jeho mírně nakloněné osy. Čep ART009 zajišťuje jeden z pěti otvorů.',
'005':'Objímka se sevře na konci holenní kosti S08 šroubem ART011 a maticí ART012. Okno směřuje ven, spodní část vede ART004 a nese dvojici ART009/010.',
'006':'Dva shodné šrouby na čele jedné ART003 a čtyři na kompletním páru. Protikus v registrovaném ART002 obsahuje slepé hladké otvory Ø4,14 × 7,5. Pro nosnou funkci navrhnout a zkoušet závit nebo vložku; běžným závitníkem M4 v tomto průměru nelze vytvořit řádný nový plný závit.',
'007':'Průběžné hladké osazení prochází přes obě lícnice ART003 a oko ART004. Nový redukovaný konec M6 přesahuje původní plnou vnitřní hlavu o 0,65 mm. Hlava s imbusem a dřík tvoří jeden souvislý kovový kus, ART008 je samostatná.',
'008':'Na vnitřní straně vidlice dosedá na osazení ART007. Při nominálu zbývá 0,15 mm proti sevření pohyblivých částí. Zkosení skutečné matice nesmí při utažení překlenout nebo pohltit dosedací rameno šířky 1 mm.',
'009':'Zasunout z vnějšku přes ART005 do vybraného otvoru ART004 a protější stěny, přidat ART010. Návrhově hladký úsek 12 mm, přechod do 14 mm a plný závit v posledních 6,5 mm; ověřit náběh, umístění výběhu, vůli a skutečné dotažení.',
'010':'Nasadit na vnitřní konec ART009 proti ploché boční stěně ART005. Nominální přesah 0,5 mm je menší než celé stoupání. Úplný záběr u zkosené matice a odolnost proti uvolnění je třeba změřit.',
'011':'Zasunout z vnějšku do horní objímky ART005. Protější matice ART012 uzavírá svěr. Zóna plného závitu má začít nejpozději 16 mm od hlavy při svěrné šířce 19 mm. Skutečné dosednutí hlavy i výběh se změří na vzorku.',
'012':'Na vnitřní straně objímky ART005 zachycuje ART011. Nominální přesah 0,5 mm a poloha šroubu vůči oblečení se ověří se skutečnou maticí.'}
def rationale(i):
    if i in ('003','005'):return 'Hliníková slitina omezuje hmotnost obráběného tělesa. Otlačení v dírách, odolnost povrchu a galvanický kontakt s ocelí vyžadují zkoušku.'
    if i in ('004','007','009'):return 'Zušlechtěná ocel je návrhovou volbou pro činné plochy ve střihu, ohybu a otěru. Předepsat stav, tvrdost a povrch až po vyhodnocení vzorku.'
    return 'Ocelový spoj umožňuje opakovanou demontáž. Doložit výrobní třídu, povrch a kompatibilitu se závitovým protikusem.'
def modelsrc(i):
    if i in ('007','008'):return 'Nově definovaný rozebíratelný pár podle rozhraní S08. Ve zdroji byla vnitřní opěrná hlava plná; nová geometrie doplňuje samostatný závitový protikus.'
    if i in ('009','011'):return 'Sjednocená geometrie původních oddělených těles hlavy a dříku. Hlava a dřík jsou jeden souvislý díl s přístupným imbusem.'
    return 'Tvar přenesený z montážní geometrie S08 se zachováním rozměrů a v lokálních osách artiklu.'
hands={'prava':'pravá X+','leva':'levá X−','spolecna':'společná pro obě nohy'}
summary=[];total=0
for i,k in entries():
    a,d,m=paths(i,k);s=S[i];dat=stats[i+'-'+k];item=CAT[i];name=item[1];t=s['t'];rate=s['rate'];stock=s['stock'];mass=dat['mass_g'];vol=dat['volume_cm3'];qty=2 if i=='006' else 1
    count=1 if len(item[4])==2 else qty*2;total+=count*mass
    source=link(d,S08/'README.md','zdrojová studie 0.8.0')
    h=f'ART{i} · {name} · {hands[k]}';cost=t*rate+stock
    put(d/'popis.md',f"""# {h}

Konstrukce {REV}, 11. 12. 2026. Potřeba této varianty pro obě nohy činí {count} ks. {modelsrc(i)}

{interfaces[i]}

[Samostatný Blender](model.blend) · [Výkres v mm](vykres.pdf) · [Poloha ve studijní sestavě](umisteni.png) · [Zátěžová zkouška](zatezovy-test.md) · {link(d,m/'posouzeni.md','výroba '+MREV)}

## Rozhraní a materiál

{s['axis']} {' '.join(s['dims'])}

{item[2]}, předpokládaná hustota {item[3]} g/cm³ a hmotnost {mass:.2f} g podle uzavřené sítě. {rationale(i)} {s['proc']}

Model používá jmenovité rozměry. Pro závitové díly označuje hladký Ø závitovou obálku, k výrobě platí závitový předpis. Skutečné tolerance, životnost a mechanickou bezpečnost je nutné ověřit. Snímek ukazuje detail samostatné rozpadové sestavy. Podklady pro polohu a návazné díly obsahuje {source}.
""")
    put(d/'zatezovy-test.md',f"""# Zkouška · {h}

Plán pro vzorek {REV}; zkouška ani výpočet únosnosti zatím neproběhly. Zdroj konfigurace je {source}. Osoba P001 má 116 kg; skutečná síla v daném spoji závisí na fázi kroku, dynamice a rozložení sil mezi chodidlo a skelet.

1. Na stolici bez člověka změřit počáteční rozměry, vůli, skutečné usazení a stav povrchů. Zaznamenat materiál, povrch a případné předpětí.
2. {s['load']}
3. Získat návrhové zatěžovací případy ze sil a momentů v sestavě. Před zkouškou stanovit limit deformace, dovolené zvětšení vůle, počet cyklů a minimální rezervu. Uvést mezní polohu uložení i nejnepříznivější směr síly.
4. Zaznamenat sílu, posun a zbytkovou deformaci po odlehčení. Při trhlině, uvolnění, trvalém vyklouznutí nebo ztrátě funkce zkoušku ukončit. Po zkoušce rozebrat a prohlédnout kontaktní plochy.

Číselná kritéria a skutečná okolní zatížení zatím chybějí. Průchod digitální geometrické kontroly nedokládá přípustné zatížení.
""")
    rate_url='https://obrabenihudec.cz/kontakt/' if rate==900 else 'https://www.soustruzeni-frezovani.cz/cenik/'
    put(m/'posouzeni.md',f"""# Výroba {MREV} · {h}

Zdroj {link(m,d/'popis.md',REV+' / '+hands[k])}. [Výrobní model](model-vyrobni.blend) · [Kótovaný výkres](vykres-vyrobni.pdf). Stav k 11. 12. 2026.

| Varianta | Cena / hmotnost / dostupnost |
|---|---|
| Zakázkový 1 kus podle přesné obálky | Modelový rozpočet {t:.2f} h × {rate} Kč/h + {stock} Kč za polotovar = **{cost:.2f} Kč/ks**. Odhad zahrnuje volbu programu, upnutí a obrábění. Dokončení povrchu, případné tepelné zpracování, přípravek, dopravu, daň a zmetky musí nacenit dodavatel. Dodání podle poptávky. [Hodinová sazba]({rate_url}). |
| Nákup a dostupná srovnání | {market[i]} |
| Alternativní cesta | {s['alt']} |

**Doporučený postup.** {s['proc']} Konečnou cenu pro konkrétní šarži, dopravu do ČR, minimální odběr a termín potvrdit u vybraného dodavatele. Veřejná jednotková cena se může lišit od částky za nejmenší prodejní balení.

**Materiál a hmotnost.** {item[2]}; {vol:.4f} cm³ × {item[3]} g/cm³ = {mass:.2f} g/ks v konstrukční i výrobní verzi, kde je síť totožná. Závity, rádiusy, povlaky a výrobní úchylky mohou ovlivnit skutečnou hmotnost. {s['light']}

**Přímá návaznost.** {modelsrc(i)} {interfaces[i]} {s['axis']} Závitové obálky se na stroji realizují podle předpisu závitu. Rozhodnutí o mezních úchylkách, bezpečném jištění, materiálu a přípustném zatížení musí předcházet uvolnění série. {link(m,d/'zatezovy-test.md','Ověřovací plán')} · {link(m,procure,'Srovnání nákupních zdrojů')}.
""")
    summary.append('| '+i+' | '+name+' | '+hands[k]+' | '+str(count)+' | '+f'{mass:.2f}'+' | '+link(HERE,d/'model.blend','model')+' · '+link(HERE,d/'vykres.pdf','PDF')+' · '+link(HERE,d/'umisteni.png','poloha')+' · '+link(HERE,m/'posouzeni.md','výroba')+' |')
for i,item in CAT.items():
    folder=paths(i,item[4][0])[0]
    txt='\n'.join('- '+hands[k]+' — '+link(folder,paths(i,k)[1]/'popis.md','konstrukce '+REV)+' · '+link(folder,paths(i,k)[2]/'posouzeni.md','výroba '+MREV) for k in item[4])
    msg=({'003':'Zrcadlová montážní čela a klíče, shodné rozměry rozhraní.','005':'Zrcadlové varianty mají kontrolní okno na vnější straně pouzdra.'}).get(i,'Jeden fyzický tvar se používá na obou nohách.')
    put(folder/'README.md',f"# ART{i} · {item[1]}\n\n{msg}\n\n{txt}\n\n"+link(folder,HERE/'README.md','Montážní přehled a společná ověření'))
put(HERE/'README.md',f"""# Kotník od nášlapu k holeni · ART003–012

[Otevřít montážní detail obou nohou v Blenderu](sestava-artiklu.blend) · [Nášlap ART002, pravý a levý](../../002_pevny-naslap/README.md) · [Studie celé nohy 0.8.0](../../../cast_study/patni-misky-eu47/0.8.0/README.md)

Konstrukční revize {REV}, výrobní revize {MREV}, 11. 12. 2026. Od chodidla vede spoj z klíčované stojiny již vydaného ART002 přes dvoulícní vidlici 003, průběžný čep 007 a oko stavitelné lišty 004 k vodicímu pouzdru 005 na holeni. Každý šroub s vlastní imbusovou hlavou je jeden fyzický díl. Matice mají vlastní ID. Pravá noha odpovídá projektové značce X+, levá X−.

| ID | Díl | Varianta | Ks v kompletním páru | g/ks | Otevřít |
|---|---|---|---:|---:|---|
{chr(10).join(summary)}

**Celkem 22 dílů, odhad {total:.1f} g za oba kotníkové mechanismy** bez již vydaného ART002, stélek a nosníků bérce. V jednotlivých variantách jsou také plány zkoušek, předepsaný materiál, rozměrová rozhraní a ceny pro první vzorek. [Nákupní podklady](../../../docs/kotnik-s08-nakup.md) · [Stažený srovnávací výkres ISO 7379](../../../docs/navody/killich-iso7379-srovnavaci-vykres.pdf).

## Čep, demontáž a otevřené rozhraní

U původní vnitřní protilehlé hlavy Ø13 × 3,5 mm nebyl otvor pro čep ani závit. Nový čep 007 spojuje hlavu Ø14 × 4 s hladkým osazením Ø8 × 17,15 a zakončením M6 × 1 délky 4 mm do jednoho kusu. Matice 008 je samostatná, SW10 × 3,2. Jmenovitá šířka vidlice je 17 mm, teoretická axiální vůle 0,15 mm a přesah konce za matici 0,8 mm. Konec se posunul o 0,65 mm blíže k obuvi. Tolerance uložení, zajištění proti povolování a skutečná dosedací plocha pod zkosením matice zůstávají otevřené.

Po odlehčení rozlišit tři spoje: dvě zápustné M4 drží vidlici na stojině nášlapu, osazený čep drží kotníkové oko mezi lícnicemi a příčný M5 volí otvor aretace výšky. Horní M4 svírá pouzdro na holeni. V kontrolní sestavě lze vybrat **Ovládání | rozpad spojovacího materiálu** a nastavit **Rozpad** z 0 na 1. Přímý posun ukazuje přiřazení a stranu každého šroubu a matice. Skutečný montážní prostor na přípravek, klíč za maticí a úplné vytažení v obuvi je třeba změřit.

Dvě slepé dutiny Ø4,14 × 7,5 v původním ART002 stále postrádají určený nosný závit. Před zátěžovou zkouškou je potřeba navrhnout a samostatně ověřit závitový protikus nebo vložku. Registrovaný nášlap se touto dokumentací nemění.

## Ověření a reprodukce

Znovuotevřeno 24 jednotlivých Blenderů a montážní detail. U každého dílu kontrolována jediná spojená uzavřená síť, ID, varianta, skutečné rozměry a shoda vrcholů i ploch konstrukční a výrobní verze. Oba kotníky používají 4 shodné šrouby 006 celkem. Obě sestavy používají pravotočivé spojovací díly v rigidně otočených polohách. Výkresy zobrazují řezy skutečnými sítěmi. Všech 24 jedno­stránkových PDF bylo otevřeno, vykresleno a zkontrolováno spolu s 12 zástavbovými pohledy.

Pro každý kotník a každý z obou nově definovaných dílů 007/008 bylo ověřeno 105 poloh proti vnějšímu skenu obuvi: pět indexů výšky a úhly od −10° do +10° po 1°. Žádný průnik v kontrolovaných polohách. Konzervativní dolní mez odstupu ve směru X vychází pro čep 0,869 mm vpravo / 0,837 mm vlevo a pro matici 1,917 / 1,637 mm. Výpočet porovnává nejbližší příčnou souřadnici dílu s nejvzdálenějším vrcholem všech trojúhelníků boty, jejichž obdélníky v YZ se překrývají s obdélníkem dílu. Jde o geometrický odhad pro tuhou obálku s předpokládaným měřítkem. Okno ve stěně boty pro nášlap se přebírá ze studie 0.6.0. Číselné tolerance, uložení na konkrétní obuvi, únosnost pro osobu 116 kg a opotřebení jsou bez fyzické zkoušky.

[Zdrojové rozměry a hmotnosti](mereni.json) · [Výsledky kontroly, SHA-256 tří původních modelů](overeni.json). Modely sestavy 0.8.0, osobního P001 a hlavní konstrukce mají po vydání stejné SHA-256 jako před vydáním.

Spustit z kořene projektu v tomto pořadí. Skripty pro PDF a PNG vyžadují NumPy, Pillow, ReportLab, pypdf, systémové písmo Segoe UI a pro závěrečnou kontrolu Poppler.

~~~powershell
blender -b --python-exit-code 1 -P completation/sestava-001-kotnik-s08/0.1.0/export.py
blender -b --python-exit-code 1 -P completation/sestava-001-kotnik-s08/0.1.0/nahledy.py
blender -b --python-exit-code 1 -P completation/sestava-001-kotnik-s08/0.1.0/overit.py
python -B completation/sestava-001-kotnik-s08/0.1.0/vykresy.py
python -B completation/sestava-001-kotnik-s08/0.1.0/overit-vykresy.py
python -B completation/sestava-001-kotnik-s08/0.1.0/dokumentace.py
~~~
""")
print('Total g',total)
