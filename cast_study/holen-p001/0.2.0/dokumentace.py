"""Issue the two article variants and publish a new mounted revision without rebuilding S08."""
from pathlib import Path
import os,json,re
D=Path(__file__).resolve().parent;ROOT=D.parents[2];M=ROOT/'completation/sestava-002-holen-s08';A=ROOT/'completation/024_upevneni-krouzku-a-unasece-m5'
def link(at,path,word):return '['+word+']('+os.path.relpath(path,at).replace(os.sep,'/')+')'
def write(p,t):p.write_text(t.strip()+'\n',encoding='utf8')
def dec(a):return ('%g'%a).replace('.',',')
s=json.loads((D/'srouby.json').read_text(encoding='utf8'));qa=json.loads((D/'overeni.json').read_text(encoding='utf8'))
cases=[('65','vnitrni-m5x12',12,2.8,9.2,5.8,'výstupní čelo kroužku','unášeč → vnitřní kroužek IKO','OTH030213','https://www.exkalibr.cz/sroub-valc-hlava-vnitrni-sestihran-iso4762-m5x12-12-9-ocel-zn-mikrolamely-500-ks-_d286207.html'),('105','vnejsi-m5x16',16,9.6,6.4,2.6,'ploché dno nosiče','vnější kroužek IKO → pevný nosič','OTH030100','https://www.exkalibr.cz/sroub-valc-hlava-vnitrni-6hran-iso4762-m5x16-12-9-ocel-zn-mikrolamely_d286320.html')]
for r,k,L,g,h,z,last,way,sku,url in cases:
    d=A/'varianty'/k;ms=s[k]['mass_g'];ref=link(d,D/'README.md','úplnou studii')
    warning=('Průchozí závit kroužku je katalogový, tolerance a sražení obou skutečných ústí zůstávají ke kontrole.' if r=='65' else 'Pevný nosič má v CAD hladké slepé jádro Ø4,2 o hloubce 9 mm a ploché dno. Za dnem v ose je pouze 1 mm materiálu. Skutečná špička vrtáku a výběh závitníku mohou zkrátit plný závit. Prověřit výkres dílu, dostupnou hloubku a vzorek před volbou technologického postupu.')
    write(d/'popis.md',f"""# ART024 · M5 × {L} pro Ø{r}

Varianta **{k}**, konstrukce **0.2.0**, 11. 12. 2026. Účel: {way}. Osm shodných kusů na koleno, šestnáct této délky na obě nohy.

[Blender – celý šroub](model.blend) · [Kótovaný výkres s řezem uložení](vykres.pdf) · [Umístění](umisteni.png) · [Plán kontroly vzorku](zatezovy-test.md) · {ref}.

Válcová hlava ISO 4762, Ø8,5 × 5 mm, šestihran 4 mm s hloubkou 2,5 mm. Podhlavová délka {L} mm, celková {L+5} mm. Pravotočivý M5 × 0,8 je zobrazený na jednom souvislém dílu včetně hlavy. Poloměr pod hlavou, přechod a zakončení závitu jsou ilustrativní. Návrhová ocel 12.9; konečný povrch, stav mazání a předpětí se určí s nosičem a vybraným skutečným ložiskem.

**Montáž.** Dosedací plocha je v lokálním souřadném systému kolena na vzdálenosti {dec(11.2 if r=='65' else 19.4)} mm od osového počátku směrem ven od těla. Nasazuje se z tělové strany po odkrytí kloubu. V ose je jmenovitě {dec(g)} mm k začátku protikusu, {dec(h)} mm zasunutí a {dec(z)} mm rezervy k {('výstupnímu čelu kroužku' if r=='65' else 'modelovému dnu otvoru')}. Délka skutečně účinného záběru musí odečíst neúplné závity a sražení na obou součástech. {warning}

**Výběr a hmotnost.** K ověření lze použít odpovídající sériový šroub třídy 12.9. Nabídka uvádí délku závitu {L} mm, hlavu Ø8,5 × 5, imbus 4 a minimální hloubku 2,5 mm. Kód **{sku}**. Odhad {ms:.2f} g/ks vychází z objemu modelované sítě a hustoty oceli 7,85 g/cm³. Cena pro požadovaných 16 ks a dodání nebyly potvrzeny. [Rozměrový list dodavatele]({url}) · {link(d,ROOT/'docs/navody/bossard-bn3-iso4762.pdf','srovnávací list ISO 4762')} · {link(d,ROOT/'docs/navody/iko-krizova-loziska-crbf-katalog.pdf','katalog IKO')}.
""")
    write(d/'zatezovy-test.md',f"""# ART024 · ověření M5 × {L} ve vzorku Ø{r}

Revize 0.2.0. Plán stolní zkoušky bez člověka. Digitální výsledky zachycuje {ref}.

1. Na reálném protikusu ověřit stoupání 0,8 a závit M5 kalibrem. Hloubkoměrem a závitovým kalibrem změřit vzdálenost od sedla k prvnímu i poslednímu úplnému závitu. Zkontrolovat všechny osy rastru, sražení, výběh a rezervu ke {'dnu' if r=='105' else 'vzdálenému čelu'}.
2. Změřit délku šroubu pod hlavou, rádius pod hlavou, průměr zapuštění a průchozí vrtání. Na rozebraném kloubu ověřit vstup nástroje 4 mm a dosednutí po celé nosné ploše. Zkontrolovat, že se při usazování neopírá špička nebo náběh.
3. Pro daný materiál nosiče, povrch a mazání stanovit výpočtem potřebné předpětí, dovolený tlak v sedle a odolnost závitu proti stržení. Uspořádání utahování a případné zajištění ověřit s návodem k přesnému ložisku a při úplném dosednutí obou kroužků.
4. Na přípravku změřit vůli, házení a odpor otáčení před a po cyklech. Kontrolovat povolování, posun označených hlav, dotyk špiček, trhliny a opotřebení. Návrhový moment, únava, únosnost ani zkouška dosud nebyly potvrzeny.
""")
def cardlist(at):
    return '\n'.join('| Ø'+r+' | M5 × '+str(L)+' | '+way+' | '+dec(g)+' | '+dec(h)+' | '+dec(z)+' | '+link(at,A/'varianty'/k/'model.blend','Blender')+' · '+link(at,A/'varianty'/k/'vykres.pdf','PDF')+' · '+link(at,A/'varianty'/k/'popis.md','karta')+' |' for r,k,L,g,h,z,last,way,sku,url in cases)
head='| Kružnice | Šroub | Spoj | Pod hlavou k závitu [mm] | Zasunutí [mm] | Rezerva [mm] | Podklady |\n|---|---|---|---:|---:|---:|---|'
NEW='0.2.0'
article_header=f"""# ART024 · upevnění kroužku a unášeče M5

**Revize 0.2.0 má dvě délky kompletního šroubu ISO 4762**. Každý obsahuje hlavu s imbusem a dřík s pravotočivým závitem v jediné souvislé síti. Obě kružnice se montují z tělové strany. Na každé koleno patří osm kusů každé délky.

{head}
{cardlist(A)}

U Ø65 je rezerva měřená k výstupnímu čelu průchozího kroužku, u Ø105 ke dnu slepého jádra v pevném nosiči. Skutečný záběr a předpětí se musí doložit vzorkem. {link(A,D/'rastry.png','Pohled na obě varianty')} · {link(A,D/'README.md','měření 32 pozic')} · {link(A,M/NEW/'sestava.blend','aktuální sestava s rozpadem')}.

[Historická karta 0.1.0 a původní obálka hlavy](popis.md) zůstávají podkladem prvního rozpadu. Platné celé šrouby jsou v adresářích obou variant.
"""
write(A/'README.md',article_header)
# Keep first-issue historic files where the original verifier expects them. Flag direct entry from old links.
historical=A/'popis.md';old=historical.read_text(encoding='utf8')
if 'Historická revize 0.1.0' not in old:write(historical,old.split('\n',1)[0]+'\n\n**Historická revize 0.1.0. [Aktuální modely celých šroubů 0.2.0 pro oba rastry](README.md).**\n'+old.split('\n',1)[1])
write(D/'README.md',f"""# Šrouby kolenního ložiska ART024 · studie 0.2.0

{link(D,M/NEW/'sestava.blend','Otevřít montážní Blender se všemi 32 šrouby')} · [porovnání obou rastrů](rastry.png) · {link(D,A/'README.md','aktualizované karty a kótované výkresy')} · [předchozí rozpad](../0.1.0/README.md).

Pasivní koleno P001 používá stejné radiální a axiální rozhraní IKO CRBF5515ATUU jako zdrojová S08. V předchozím rozpadu byly na dvou montážních kružnicích pouze hlavy. Tato revize osazuje celistvé šrouby s viditelným pravotočivým závitem M5 × 0,8. Počet pozic a ostatní součástky zůstávají stejné.

{head}
{cardlist(D)}

## Proč jsou délky různé

Lokální souřadnice u je v milimetrech podél osy kolena, kladně od těla ven i na levém koleni. Hlavy obou variant jsou uvnitř na tělové straně. Při měření vyšlo všech osm dvojic pozic na každé noze shodně.

- **Ø65, pohyblivá strana.** Hlava sedí na u = 11,2 v unášeči ART013. Zůstatek materiálu pod hlavou do čela ložiska u = 14 je 2,8 mm. Katalogové vnitřní M5 ve skutečném modelu představuje průchozí hladké jádro Ø4,2 od u14 do u29. Šroub M5×12 končí na u23,2. Osový přesah do oblasti závitu je 9,2 mm a po výstupní čelo zbývá 5,8 mm. Hlava je o 0,2 mm zapuštěná za tělovým čelem unášeče.
- **Ø105, pevná strana.** Vnější kroužek ložiska začíná na u14, má sílu 15 mm a osazení Ø9,5 do hloubky 5,4 mm. Hlava tedy sedí na u19,4. Šroub projde skrz Ø5,5 ve zbývajících 9,6 mm kroužku a zavrtává se až do pevného nosiče od u29. Jmenovitá špička M5×16 na u35,4 je 2,6 mm od plochého dna jádra na u38. Za dnem zbývá v ose jen 1 mm materiálu do u39. Prodloužení na M5×18 by nechalo jen 0,6 mm; rozměry běžné vrtací špičky a výběhu závitníku proto nelze převzít bez výrobního ověření. Hlava je o 0,4 mm pod tělovým čelem kroužku.

V obou spojích je pod hlavou měřen plochý prstenec sedla skutečné sítě. Průchod má jmenovitou radiální vůli 0,25 mm kolem Ø5, zapuštění hlavy Ø8,5 má 0,25 mm u unášeče a 0,50 mm u ložiska. Kvůli polygonům jsou naměřené minima při 12 směrech o několik setin menší. [Surové paprskové řezy všech 32 míst](rastry.json).

## Katalog a technologické podmínky

IKO pro uvedený typ doložilo 8× průchozí M5 na Ø65 a 8× průchozí Ø5,5 se zahloubením na Ø105. Závit pevného nosiče je návrhový, v síti je pouze hladké jádro a modelové ploché dno. Pro vnější kružnici je třeba v materiálu nosiče ověřit skutečnou hloubku **plného** závitu po odečtení výběhu závitníku a vstupního sražení. Zasunutí 6,4 mm nebo 9,2 mm vyjadřuje axiální překrytí, nikoli délku všech zatížených boků závitu. Prototyp musí doložit skutečné uložení a předpětí. [Místní katalog IKO, tabulka](../../../docs/navody/iko-krizova-loziska-crbf-katalog.pdf#page=14) · [Bossard, rozměrový list ISO 4762](../../../docs/navody/bossard-bn3-iso4762.pdf) · [distributor M5×12]({cases[0][-1]}) · [distributor M5×16]({cases[1][-1]}).

## Kontrola po uložení

Oba artiklové modely mají jednu uzavřenou souvislou síť. Plné šrouby jsou osazeny ve všech původních sedlech bez podložky. Kontrola zopakovala na obou nohách všech 19 poloh od 0° do 90° po 5°. Pro každý z 32 šroubů se porovnal obal a podle potřeby skutečné trojúhelníky s ostatními díly. Celkem 608 poloh šroubu a 2 210 blízkých dvojic neukázalo další průnik. Sesazení s vlastním protikusem se kontrolovalo osovými měřeními a R/Ø, protože skutečná síť protikusu má hladké jádro místo boků vnitřního závitu. Při otevření rozpadu se vnitřní a vnější skupiny na každém koleni odsunou podle původního ovladače o 34 a 103 mm. Výsuv je studijní vizualizace. V sestavené konfiguraci není prokázána přístupnost všech hlav nástrojem přes osazené clony. Na vzorku se musí zkontrolovat montážní pořadí, bezpečný přístup, rozptyl předpětí, materiál nosiče a opotřebení. [Výsledky, původní SHA-256](overeni.json).

Pro tuto studii se znovu otevřely původní S08 a montážní celek 0.1.0. Bez změny zůstávají SHA hlavní a osobní sestavy, S08 a montáže první revize. Zdrojová S08 má SHA-256 `020FF3E2837A8B06E59D93DA7D275E117E60AC356AD4EE3D242389673412C685`. Předchozí montážní Blender má `CB5CD8E0A215EEAFD080AED43ACA8BAC1441D2FA5AE7109E68AFE0C97EBC6FCD`.

**Reprodukce.** Od kořene projektu v Blenderu 5.2 spustit postupně `merit.py`, `srouby.py`, `overit.py` a `nahledy.py` z této složky, vždy s parametry `-b --python-exit-code 1 -P`. V Pythonu s ReportLabem, Pillow, NumPy a pypdf spustit `vykresy.py` a `dokumentace.py`. Pro kontrolní raster výkresů je použit Poppler. Datum kontroly: 11. 12. 2026.
""")
mountdoc=M/'README.md';old=mountdoc.read_text(encoding='utf8');archive=M/'0.1.0-README.md'
if not archive.exists():write(archive,old)
old=archive.read_text(encoding='utf8')
old=old.replace('[studie a výsledky](../../cast_study/holen-p001/0.1.0/README.md)', '[aktuální úprava obou rastrů](../../cast_study/holen-p001/0.2.0/README.md)')
old=old.replace('(sestava.blend)','(0.2.0/sestava.blend)',1).replace('Všechny pozice jsou v konstrukční revizi 0.1.0.','ART024 je ve dvou variantách revize 0.2.0, ostatní artikly v konstrukční revizi 0.1.0.')
partline=next(line for line in old.splitlines() if line.startswith('| 024 |'))
newlines=[]
for r,k,L,g,h,z,last,way,sku,url in cases:
    d=A/'varianty'/k
    newlines.append('| 024 | '+f'M5 × {L} na Ø{r} | {k} · 0.2.0 | 8 / 8 | '+f"{s[k]['mass_g']:.2f}".replace('.',',')+' | '+link(M,d/'popis.md','popis')+' · '+link(M,d/'vykres.pdf','PDF')+' · '+link(M,d/'model.blend','model')+' · '+link(M,d/'umisteni.png','poloha')+' |')
old=old.replace(partline,'\n'.join(newlines)).replace('Započteno je 48 pozic pro nedokončené šrouby 024/026 (32 × M5, 16 × M4).','ART024 obsahuje 32 celých M5. Pouze 16 pozic ART026 pro upevnění víka M4 má stále modelovanou jen hlavu.').replace('3,09 kg','3,21 kg').replace('Zbývajících 82 pozic','Zbývajících 50 pozic')
write(mountdoc,old+'\n\n'+link(M,D/'README.md','Studie ART024, změřené rastry, závity a rezervy')+' · [historický kusovník a původní model 0.1.0](0.1.0-README.md).')
write(D.parent/'README.md',f"""# Holeň P001 od kotníkového pouzdra ke kolenu

[Aktuální studie 0.2.0 – kompletní šrouby obou kružnic kolena](0.2.0/README.md) · [celý kusovník a všechny artikly](../../completation/sestava-002-holen-s08/README.md) · [aktuální montážní model](../../completation/sestava-002-holen-s08/0.2.0/sestava.blend).

| Revize | Obsah |
|---|---|
| 0.2.0 | Proměřené sedlo a nový celý šroub pro každou z obou kružnic ART024, kontrola obou kolen. |
| [0.1.0](0.1.0/README.md) | První rozpad od pouzdra ART005, oba pásy, pasivní koleno a jeho kryty. Archivní model má pouze hlavy šroubů ART024/026. |
""")
root=ROOT/'README.md';txt=root.read_text(encoding='utf8');txt=txt.replace('potřebujeme z dostupných rozhraní určit délku dříku a záběr závitu zvlášť pro oba montážní rastry.','máme podle obou montážních rastrů navržené M5×12 a M5×16. Na fyzickém nosiči ještě potřebujeme změřit hloubku plného závitu a ověřit předpětí.')
txt=txt.replace('(completation/sestava-002-holen-s08/sestava.blend)','(completation/sestava-002-holen-s08/0.2.0/sestava.blend)');write(root,txt)
