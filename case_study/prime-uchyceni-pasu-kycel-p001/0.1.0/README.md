# Přímá kotva bederního pásu P001 · studie 0.1.0

**Varianta B spojuje pevný nosič nad kyčelním ložiskem přímo s vedením bederního pásu.** Používá čtyři stávající M4 na každé straně. Zadní sedlo se svými vzpěrami odpadá a slepý výběh nosiče končí hned za horní řadou šroubů. Jde o první samostatnou revizi pro pasivní sestavu P001 v životní velikosti. Stav k 15. 12. 2026. [Model se dvěma variantami](studie.blend) · [Zákres uživatele](zadani.png)

![Stejný výřez pevného kyčelního nosiče, původní kotva A vlevo a přímá kotva B vpravo](silova-cesta.png)

[Čelní srovnání obou stran](celo.png) · [Boční srovnání](bok.png) · [Pohled shora](shora.png)

## Co přesně propojují vzpěry

V produktu je oranžově obtažená součást ze zákresu u anatomicky levé kyčle pojmenovaná `A | napojení na tuhou pánevní výztuhu`. U pravé strany nese předponu `FIT X− |`. Dělené sedlo se nachází na dílu `FIT X+ | polovina pánevní výztuhy`, vzadu od kyčle. Z každého sedla vedou dva řetězce po čtyřech tyčkách k pevné obloukové desce s průchozí drážkou. K pásu pokračuje spoj přes dvojici kladek, příložky vozíku a přípoj pevného křídla. V osobní sestavě patří pánevní rám, oba nosiče a všech 81 sítí bederního pásu pod pevný objekt `P001 | ruční poloha pasivních kloubů`. Stehenní nosník se otáčí kolem samostatné osy kyčle. [Produkt 0.8.0](../../../product/michal-havelec-0.8.0/README.md) · [Původní konstrukce sedel a vzpěr](../../../design/skripty/bederni_pas.py) · [Návaznost na pánevní rám](../../../design/skripty/panev_rozhrani.py)

## Dvě srovnatelné sestavy

| Součást v jedné polovině | A · produkt | B · přímé připojení |
|---|---|---|
| Nosič spojený s kyčelním ložiskem | Pokračuje za rastr M4 až do Z = 1 073 mm | Zakončení v Z = 1 044,4 mm. U montážní plochy je zbývající úsek nad Z = 1 043 mm lokálně srovnán, nejvýše o 0,094 mm. |
| Spoj k pracovnímu vedení pásu | Samostatná závitová příložka, pánevní oblouk, dělené sedlo, dvě sestavy dříku, hlavy a matice, osm úseků vzpěr a vodicí deska | Jeden kus spojuje příložku, můstek a drážku. Z původního pánevního oblouku zůstává funkční součást rámu. |
| Spoj k pásu | Průchozí drážka se dvěma kladkami, vozík, křídlo a pás | Stejný vozík, kladky, křídlo a pás. Drážka má původní jmenovité poloměry 121,6 a 130,4 mm, úhly −30,8° až +8°. |
| Montáž nad kloubem | Čtyři původní M4 na rastru 14 × 10 mm | Stejných osm M4 na obou stranách a stejné osy. Modelová obálka otvoru v příložce má Ø4,0 mm, dřík Ø3,8 mm. |

Nový můstek přechází do spodního lemu vodicí desky přímo nad čtyřšroubovou patkou. Na straně drážky má vnější průřez 25 × 10 mm s rohovými rádiusy 2,4 mm. Směrem k montážní ploše roste na 28 × 20 mm. Vnitřní stěnu můstku zachovávají slepé konce obálek horních závitů. Obě poloviny jsou zrcadlené kolem X = 4 mm. Všechny rozměry jsou studijní. [Řezy a kusový seznam změn](geometrie.json)

Každá strana v B vyřazuje šestnáct samostatných sítí sedla, jeho šroubů a vzpěr a nahrazuje tři originální sítě dvěma novými. V A je 562 fyzických sítí, v B 528. Sdílených je 524 včetně čtyř nosníků nohou varianty C a všech 56 dílů jejich osmi stanic. Nové díly mají studijní označení `B | L/P | nosič kyčle` a `B | L/P | přímá kotva s vedením`, revizi 0.1.0 a dosud nemají samostatný katalogový artikl. Přesná jména originálů pro obě strany jsou ve strojovém seznamu. [Seznam vyřazených a nahrazených sítí](geometrie.json)

## Jak dlouhá je cesta mezi stejnými rozhraními

Měření začíná ve středu dosedací plochy M4 a končí na spodní pracovní ploše drážky pod jednou ze dvou kladek. A sleduje střednici pánevního oblouku, sedlo, vybranou větev vzpěry a materiál kolem bližšího uzavřeného konce drážky. V B prochází přímo středem můstku do spodního lemu pod kladkou. Tětiva má v obou případech 24,73 mm. Excentricita je kolmá vzdálenost geometrické trasy od přímky mezi společnými daty. RMS je vážený délkou. [Souřadnice měřicích tras a výpočet](geometrie.json)

| Neutrální poloha, každá strana | Délka trasy | Největší excentricita | RMS excentricita |
|---|---:|---:|---:|
| A · větev ke kladce −4° | 518,04 mm | 137,88 mm | 72,12 mm |
| A · větev ke kladce +4° | 371,50 mm | 76,81 mm | 45,11 mm |
| B · každá ze dvou kladek | 35,83 mm | 8,05 mm | 4,91 mm |

B je geometricky přímější na obou stranách a potřebuje o 34 fyzických sítí méně na celé sestavě. Výpočet nezahrnuje síly, vůli závitů ani pružnost. Skutečné reakce v kladkách, namáhání šroubů a příčného přechodu vyžadují zatěžovací stavy, volbu materiálu, pevnostní analýzu a zkoušku na přípravku.

## Pohyb, montáž a demontáž

Kontrola načetla uloženou studii a zopakovala 21 produktových póz s kyčlemi 0–60°, koleny 0–90° a kotníky −10° až +10°, včetně nesouměrného ohnutí. Kontrolovala všechny dvojice, v nichž je alespoň jeden díl měněné oblasti. Na polohu to znamená 20 615 dvojic u A a 2 102 u B. **U B nevznikl žádný nový nepovolený pár s průnikem povrchů.** U nosičů v blízkosti ložiska zůstávají kontakty a průniky známé z A. Na nových montážních plochách vyšlo všech 18 měření dosednutí na 0,00 mm. Každý ze čtyř nových dílů tvoří jedna uzavřená souvislá síť s nulovým počtem nemanifoldních hran a nalezených samoprůniků. [Kontrola všech párů a jednotlivých sítí](kontrola.json)

Pod Z = 1 043 mm byla největší vzorkovaná obousměrná vzdálenost mezi vrcholem a povrchem původního a znovu triangulovaného nosiče pod 0,00054 mm. Nad touto výškou byla srovnána dosedací plocha. Všech 81 převzatých sítí původního bederního pásu zůstává při produktových pózách v pevné poloze vůči pánvi. Produktový ovladač dovoluje nastavit šest kloubů nohou. Historické nastavení sklonu vozíku a rozepnutí pásu z hlavního modelu tento produktový test nepokrývá.

V neutrální poloze má každý původní M4 modelové osové překrytí 3,50 mm s pásmem příložky. Středy řezu vrtem a dříkem souhlasí do 0,00006 mm. U všech osmi šroubů vyšla volná dráha sondy Ø3 × 40 mm a vyjmutí hlavy s dříkem 24 mm směrem ven. V modelu lze na obou stranách následně vyjmout čepy 16 mm směrem ven, vnější příložku odsunout 3 mm ven a 20 mm nahoru, kladky 18 mm ven a kotvu po odlepení o 0,05 mm od dosedací plochy posunout 54 mm nahoru. Na pravé straně při alternativním vysouvání čepu dovnitř překáží křídlo pásu. [Kroky a překážky obou servisních tras](kontrola.json)

Pohybová kontrola vzorkuje pózy a povrchy, servisní kontrola posuny v krocích nejvýše 1 mm. Výsledky nepokrývají plné vnoření bez průsečíku povrchů, spojitou obálku mezi pózami, výrobní tolerance, dostupnost rukou, zajištění rozpojené pánve při práci ani chování měkkých dílů pod zatížením.

## Poloha vozíku a využitelný zdvih pásu

**Z výchozí polohy zbývá u přímé kotvy B 54,95 mm dopředu a 4,81 mm dozadu.** Vozík tedy stojí blízko zadního dorazu, přibližně v poměru 92 % ku 8 % dostupného zdvihu. Pro stejné rezervy stačí posunout vozík po stávajícím oblouku o **25,07 mm dopředu** (−11,40°). Do obou stran odtud zbývá 29,88 mm. Výchozí polohu v uloženém modelu určuje původní sestava.

| Oboustranný pás, polohy do prvního dotyku | Z výchozí polohy dopředu (−Y) | Z výchozí polohy dozadu (+Y) | Využitelný zdvih | Poloha středu vůči výchozí | Ze středu na každou stranu |
|---|---:|---:|---:|---:|---:|
| B · přímé uchycení | 24,989° / 54,95 mm | 2,189° / 4,81 mm | 27,178° / 59,77 mm | −11,400° / 25,07 mm dopředu | 13,589° / 29,88 mm |
| A · původní produkt | 24,109° / 53,02 mm | 2,189° / 4,81 mm | 26,298° / 57,83 mm | −10,960° / 24,10 mm dopředu | 13,149° / 28,92 mm |

Drážka má mezi koncovými stěnami 38,8°, na poloměru 126 mm tedy 85,33 mm. Dvě kladky Ø8 mm však mají osy v −4° a +4° od výchozího středu vozíku. Každý konec tak potřebuje místo pro vnější kladku. U A se navíc v předním směru první dotkne vedení vnitřní příložka vozíku, anatomicky vlevo při −24,109° a vpravo při −24,147°. Tabulka bere první dotyk spojeného pásu. U B oba směry omezuje plášť krajní kladky na odpovídajícím konci drážky. Všechny délky jsou měřeny po kružnici středů kladek.

Ověřeno 15. 12. 2026 v Blenderu 5.2 na skutečných triangulovaných sítích. V paměti se 47 sítí zapnutého pásu, obou vozíků a jejich spojů otáčelo společně kolem příčné osy Y = 32 mm, Z = 930 mm. Kontrola průniků s ostatními fyzickými sítěmi zahrnula 112 pozic po oblouku včetně −11,40° a 21 produktových póz nohou. V B byl celý vyšetřený interval od −24,98° do +2,18° bez zachyceného průniku. První dotyky na obou koncích byly dohledány půlením úhlového intervalu. Jde o geometrický zdvih do dotyku, bez provozní rezervy, zatížení, deformace pásu a anatomie uživatele. Pohyb nebyl přidán do produktového ovladače. [Studijní model A/B](studie.blend) · [Archiv výchozího produktu](../../../product/michal-havelec-0.8.0/design/zdroje/pred-prevzetim-bederniho-pasu-c/sestava.blend) · [Geometrie vedení](sestavit.py)

## Reprodukce

Od 16. 12. 2026 se přesná podoba produktu použitá jako vstup čte z [archivované sestavy](../../../product/michal-havelec-0.8.0/design/zdroje/pred-prevzetim-bederniho-pasu-c/sestava.blend) a z [původní kontroly](../../../product/michal-havelec-0.8.0/design/zdroje/pred-prevzetim-bederniho-pasu-c/kontrola.json). Tato kopie má stejný kontrolní součet jako níže uvedený původní soubor.

Z adresáře této revize se v Blenderu 5.2 spouštějí následující příkazy. Kompozice náhledů používá Python s Pillow. V souboru je vybraný ovladač `Studie | přímá kotva bederního pásu`. Hodnota vlastnosti `Varianta` 0 zobrazí A, hodnota 1 zobrazí B.

```powershell
blender -b --python-exit-code 1 --python sestavit.py
blender -b --python-exit-code 1 --python overit.py
python nahled.py --blender blender
```

Zdrojový produkt `product/michal-havelec-0.8.0/sestava.blend` měl před sestavením i po něm SHA-256 `D8216F2DDDE53984147B677865BD10B5303DD00D1D4081ADDADFA6A7F16EBE6A`. Hlavní model `design/hlavni-model/osazena-strana.blend` měl v obou případech SHA-256 `E75333A885A45A74022A6976522A6E361B3B9F1C76CC518A3C48954F5A842DE6`. [Generátor](sestavit.py) · [Ověřovací skript](overit.py) · [Renderovací skript](nahled.py)
