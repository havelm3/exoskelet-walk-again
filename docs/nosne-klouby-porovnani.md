# Samostatná nosná kyčel a koleno X+

**Pro první zatěžovací zkoušku na stojanu doporučujeme variantu A s křížovým ložiskem IKO CRBF5515ATUU.** Její osazený modul v Blenderu vyšel axiálně o 12,5 mm užší než vidlice. Ložisko poskytuje známé montážní rozhraní pro přenos radiální síly, axiální síly i klopného momentu. U vidlice zbývá tyto funkce dimenzovat jako soustavu čepu, dvou pouzder, axiálních podložek a dvou ramen. Únosnost celé sestavy pro 110 kg zůstává otevřená u obou variant. [Katalog IKO](https://www.ikont.eu/files/Documents/Catalogues/CAT-57151UKv3_IKO_CRB.pdf#page=15) · [Dosavadní zatěžovací scénáře](pohony-75kg.md).

V [porovnávacím souboru](../design/studie/nosne-klouby-porovnani.blend) zvol scénu **A | Křížové ložisko IKO** nebo **B | Čep ve vidlici**. Každá obsahuje oba klouby X+, návrh návazných nosníků a referenční stranu X−. Oba klouby mají vlastní objekt **osa a rozpad**. V **Object Properties → Custom Properties → Rozpad** změň hodnotu z 0 na 1 pro axiální rozložení. Scéna **0 | Výchozí sestava, kryty a kabely** slouží pro kontrolu zástavby původního řešení. [Obrázek sestav a rozpadu](../design/nahledy/nosne-klouby-porovnani.png).

## Kam se přenáší zatížení

| Část | A – křížové válečkové ložisko | B – otočný čep ve vidlici |
|---|---|---|
| Nosné spojení | Pevná deska drží vnější kroužek. Navazující článek je připojen k unášeči na vnitřním kroužku. Klopný moment přenáší uložení přes kroužky do nosné desky. | Dvě propojené tváře pevné vidlice nesou pouzdra Ø20/26 × 8 mm. Jejich středy jsou 30 mm od sebe. Středové oko s ramenem pohání čep Ø20 přes pero. Radiální síly a klopný moment přecházejí z čepu přes obě pouzdra do vidlice, axiální sílu přebírají podložky Ø21/38 × 1,5 mm. |
| Rozměrový podklad | Katalogová obálka IKO Ø55/120 × 15 mm. Vnitřní kroužek má 8× M5 na Ø65, vnější 8× Ø5,5 na Ø105 se zahloubením Ø9,5 do 5,4 mm. Dráhy, dělení kroužků a zobrazené válečky jsou schématické. | Průměry, uložení pouzder, rozteč, pojistný kroužek, pera a radiální zajištění hnaného náboje jsou návrhové. Válcové polohy čepu v obou pouzdrech mají nepřerušený obvod. |
| Kyčel | Pevná deska navazuje na patku tuhé pánevní výztuhy, unášeč na stehenní nosník. | Horní příčník vidlice navazuje na pánevní výztuhu, otočné oko na stehenní nosník. |
| Koleno | Stehenní nosník nese pevnou desku, z otočného unášeče vychází holenní nosník. | Stehenní nosník nese vidlici, na středové oko navazuje holenní nosník. |

Příložky na koncích nosníků ukazují prostor pro čtyři šrouby M4. Pánevní výztuha je pracovní tvar pro budoucí pevný rám. Kotvení do skutečné pánve, servisní přístup, zakončení u kotníku a únosnost spojů vyžadují další návrh. [Tabulka montážních rozměrů IKO](https://www.vkloziska.cz/files/editor_source/PDF_katalogy/Dle_typu_loziska/Katalo_otoce_se_zkrizenymi_valecky.pdf#page=14).

## Uchycení motoru a spojka

U obou variant leží motor vně nosného kloubu, výstupem k tělu. Skříň drží osm M4 na Ø73,5 mm. Reakční moment jde ze skříně přes desku a dvojici pevných sloupků do proximálního článku. Výstup přenáší moment přes šest M5 na Ø40 mm do motorového náboje, odtud přes plovoucí disk do hnané části. U A je hnaný náboj součástí unášeče vnitřního kroužku, u B otáčí přes pero čepem. Kresba vychází z originálního CAD AKE90-8. Stacionární čelo a výstupní čelo jsou od sebe axiálně vzdálena 1 mm. Fáze šesti otvorů odpovídá 0,707° v souřadnicích původního STEP. [Předchozí kontrola STEP](ake90-8-kontrola-kycle.md) · [Archiv výrobce](navody/ake90-8-pohon-step.zip).

Plovoucí Ø36mm disk má dvě vzájemně kolmé drážky na opačných čelech. Návrhový kámen šířky 6 mm zapadá do drážky 6,5 mm. Mezi čely sousedních nábojů a diskem a pod koncem každého kamene je jmenovitě 0,5 mm. Příčný posuv umožní vyrovnat malé paralelní přesazení. V tomto záměrně volném modelu vzniká při změně směru vůle. Skutečná spojka vyžaduje výběr podle špičkového a cyklického momentu, přípustného házení, úhlové nesouososti, axiálního posuvu, životnosti a reakcí od tření. Výstup motoru je navržen jako vstup krouticího momentu; dotykové síly ve spojce zůstávají. [Princip Oldhamovy spojky, Ruland](https://www.ruland.com/servo-couplings/oldham-couplings.html).

## Ověřená zástavba

Odečet z opětovně otevřeného Blender souboru dne 10. 12. 2026. Axiální rozsah zahrnuje nosné uložení, reakční můstek, spojku, hlavy šroubů a CAD tělesa motoru. Kladné X směřuje od těla. Počátek je původní referenční bod mechanické osy. Kryty, kabelové oblouky a dodatečné montážní rezervy jsou v tabulce mimo rozměr.

| Varianta | Rozsah X od reference | Axiální šířka | Světové X u kyčle | Světové X u kolene |
|---|---:|---:|---:|---:|
| A | +6,0 až +106,5 mm | 100,5 mm | 223 až 323,5 mm | 191 až 291,5 mm |
| B | +1,5 až +114,5 mm | 113,0 mm | 218,5 až 331,5 mm | 186,5 až 299,5 mm |

B sahá o 4,5 mm dále směrem k tělu a o 8 mm více ven než A. V původní sestavě se samotný obráceně orientovaný motor rozkládal mezi −32,5 a +11 mm od reference. Přesun motoru ven uvolňuje vnitřní prostor za cenu větší celkové šířky. Skutečná vzdálenost od těla vyžaduje zaměření uživatele a polstrování.

Otvory obou motorových rozhraní prošly kontrolou průchodnosti. V devíti geometrických kombinacích přesazení motoru (−0,75, 0 a +0,75 mm nezávisle v obou příčných osách) nevykázaly sítě plovoucího disku a nábojů průnik. Kontrola otočného ramene proti pevnému nosiči a reakční desce prošla pro kyčel −15°, 0°, 15°, 30°, 45°, 60° a pro koleno 0° až 90° v kroku 15°. U A má rameno v místě přechodu přes čelo pevného kroužku jmenovitou axiální mezeru 1,2 mm. Výsledky popisují vybrané části a polohy v digitální studii. [Generátor](../design/skripty/nosne-klouby.py) · [Ověřovací skript](../design/skripty/overit-nosne-klouby.py).

**Původní kryty a kabeláž vyžadují úpravu.** U kyčle obou variant protíná nová sestava plášť pohonu a původní přívod kabelu do pánve; u A navíc obě poloviny krytu kabelového oblouku. U kolene A je průnik s pláštěm pohonu a základnou kabelového oblouku. U kolene B je průnik také s druhou polovinou krytu a se samotným kabelem kolenního oblouku. Před převzetím A do hlavní sestavy překreslit kyčelní přívod a kryty obou kloubů. Na stojanu ověřit tuhost, tření, vůli při reverzaci, zachycení motorové reakce a zatížení kombinací síly a klopného momentu.

## Integrace A do hlavní sestavy X+

V první integrované verzi měla každá osa vlastní pevný nosič, pohyblivý článek, obrácený AKE90-8 a kryt senzoru. Stehenní a holenní profil pokračují přímo do příslušných ramen kloubu. Způsob výroby tohoto přechodu a spojení s výztuhou pánve je otevřený. Holenní nosník zasahuje do pouzdra kotníku až k Z = 165 mm. Převzaté rozhraní motoru, rozměry kroužků i plovoucí disk jsou popsány výše. Kontrola se týká digitálního modelu v životní velikosti. Stav 10. 12. 2026.

Od převzetí nízkoprofilového nosiče popisuje tato kapitola předchozí provedení. Aktuální zástavba je popsána v oddílu [Nízkoprofilová varianta s přímým uchycením skříně AKE90](#nízkoprofilová-varianta-s-přímým-uchycením-skříně-ake90).

### Zmenšení obou kloubů odstraněním válcové kapotáže

V sestavě z 10. 12. 2026 jsou odkryté motor, nosné kroužky a prostor mezi reakčními deskami. V místě kabelu zůstává mělká sektorová kazeta. Její pevná část pokrývá 242° na kyčli a 193° na koleni podle rozdílné dráhy vratné smyčky. Posuvná clona doprovází otočný vývod. Na zadní straně jsou dvě distanční podpěry Ø6 mm, které dosedají na pevnou reakční desku. Montážní spoj podpěr, jištění víka a odolnost proti prachu nebo zachycení vyžadují dokončení. Rozměry níže vycházejí ze sítí obou uložených verzí v neutrální poloze. X je měřeno od původní osové reference směrem ven. [Srovnávací náhled před a po úpravě](../design/nahledy/iko-integrace.png).

| Rozměr | Před úpravou | Kyčel nyní | Koleno nyní |
|---|---:|---:|---:|
| Skutečný obdélník pro kryty kabelu a pohonu při pohledu podél osy (Y × Z) | 188,8 × 188,8 mm | 114,2 × 130,8 mm | 124,5 × 130,8 mm |
| Průměr souosé kružnice opisující vnější kryty | 188,8 mm | 132,8 mm | 132,8 mm |
| Vnější hrana modulu v X | +126 mm | +117,4 mm | +117,4 mm |
| Axiální rozsah kovového kloubu včetně vlastního krytování, bez navazujících profilů a vedení | +2 až +126 mm (124 mm) | +6 až +117,4 mm (111,4 mm) | +6 až +117,4 mm (111,4 mm) |
| Největší radiální vzdálenost vnější stěny kabelové drážky v řezu X = +74 mm | kyčel 106,99 mm / koleno 107,00 mm | 83,78 mm | 83,78 mm |

Původní válcový kryt Ø162 mm je odstraněný. Obě ložiska IKO Ø120 mm, kovové reakční desky Ø146 mm a motory Ø107,5 mm si zachovávají geometrii. Kazeta sahá 10,9 mm za čelo motoru; původně to bylo 19,5 mm. Uváděný průměr Ø132,8 mm platí pro obvod kazety. Vnější rozměr celého kloubu ovlivňují také reakční deska, jednostranné vedení a pokračující ramena. Odkrytá konstrukce odhaluje i pohyblivé mezery u spojky, ložiskových desek a ramen. Přístup k nim musí při poháněné zkoušce řešit ochranný prostor stojanu.

U obou kloubů vede chráněný svazek od spodního článku přes pohyblivou radiální průchodku do čelní kazety. V komoře se kabel Ø2,7 mm odvaluje po soustředných obloucích střednice R35 a R59 s vratným půlkruhem R12 mm. Výstup do vyššího článku prochází pevným otvorem v zadní stěně. Pohyblivá strana kolene tedy patří holeni a pevná stehně, na kyčli pohyblivá stehně a pevná pánvi. Senzorová vložka, šestiosá IMU, odpojitelný vývod, kotníková smyčka a pánevní rozbočovač jsou součástí téže sestavy. R12 je projektová volba. Přípustný dynamický poloměr, počet cyklů, krut a odlehčení konců vyžadují konkrétní svazek a zkoušku na stolici. Fázové a napájecí vodiče motorů mají samostatný nedořešený návrh.

### Kontrola uloženého Blenderu

[Ověřovací skript](../design/skripty/overit-iko-integraci.py) prošel na znovuotevřeném souboru v Blenderu 5.2.0. Test pracuje s trojúhelníky krytů, trubek, geometrie kabelů a zástavby včetně odkazovaných sítí pohonů. U kabelu navíc kontroluje, zda středový bod jeho dráhy neleží uvnitř uzavřeného dílu. Úmyslné dotyky na uložení a elektrické zakončení ve svorkovnici jsou mimo seznam kolizních dvojic.

| Zkouška | Výsledek ve vzorkovaných polohách |
|---|---|
| Kyčel / koleno (°) | (0,0), (−15,0), (0,30), (0,60), (0,90), (30,0), (60,0), (30,60), (60,90), (−15,90). Bez zjištěného průniku kontrolovaných obálek kabelů, jejich kanálů a krytů s uvedenými díly. |
| Návaznost celého vedení | Mezera mezi konci navazujících křivek nejvýše 0,00052 mm. Délka střednice vratné smyčky kolene 133,146–133,151 mm a kyčle 157,742–157,754 mm. Malá odchylka zahrnuje převod oblouku na lomenou křivku. |
| Pokrytí smyčky kazetou | Při kontrole jednotlivých bodů střednice byl započten poloměr vodiče 1,35 mm; pro každou krajní stěnu sektoru je uplatněna úhlová rezerva 3°. Kontrola po 1° prošla v 76 polohách kyčle (−15 až +60°) a 91 polohách kolene (0 až +90°). |
| Kotník | Pět délek × úhly −10°, 0°, +10° při neutrální kyčli a koleni. Nejmenší vypočtený odstup kabelové smyčky od kontrolovaných kotníkových dílů 1,85 mm. |
| Sejmutí v neutrálu | Obě poloviny stehenního krytu v příslušném směru ±X a obě čelní víka kabelových komor směrem +X. V odsazeních 1, 5, 10, 20, 35, 55 a 85 mm bez průniku s testovanými kanály, profily a motorovými obálkami. Pro stehno se před odsunutím uvolní popruhy a konzola podle jeho vlastního ovládání. |

Boční víko stehna má po zkrácení hrany v globálním Z na 564,5 a 728,5 mm. Uvnitř zůstala rovná dosedací plocha a obě objímky s konzolou horního popruhu. Kontrolní otisk názvů, sítě, transformace a viditelnosti referenčních objektů X− odpovídá dřívějšímu modelu. Od pevného uložení krytů po povrchové úpravy zůstávají tolerance otevřené. Vzorkování pohybu nedokládá celý spojitý rozsah, potřebnou vůli pro opotřebení, přístup nářadí nebo životnost svazku. [Náhled z uložené sestavy](../design/nahledy/iko-integrace.png).

## Nízkoprofilová varianta s přímým uchycením skříně AKE90

V [aktuálním modelu nohy](../design/hlavni-model/osazena-strana.blend) se skříň každého pohonu X+ připevňuje osmi M4 přímo do sestavy s **jedním pevným nosičem**. Šrouby procházejí nosičem do závitů skříně. Tentýž nosič na druhém čele podpírá vnější kroužek IKO. Na kyčli tvoří pokračování pánevní výztuhy, na koleni stehna. Samostatná deska motoru a oba dlouhé reakční sloupky tak odpadají. Krouticí moment přechází přes šest M5 do motorového náboje, plovoucí disk a pohyblivý článek. Disk Ø36 mm zasahuje do otvoru Ø55 mm ložiska. Otočení ložiska o 180° umožnilo připojit stehno a holeň k vnitřnímu kroužku z opačné strany. Stavební nákres vychází z originálního [STEP motoru](navody/ake90-8-pohon-step.zip) a [katalogu IKO](navody/iko-krizova-loziska-crbf-katalog.pdf). [Srovnávací náhled](../design/nahledy/iko-nizkoprofilovy.png).

| Stejný rozměr na kyčli i koleni; kladné X vede od těla | Předchozí osazení X+ | Aktuální přímý nosič |
|---|---:|---:|
| Skříň s výstupem motoru, bez dalších dílů | +63 až +106,5 mm | +38 až +81,5 mm |
| Krajní hrany místního modulu včetně kazety, bez pokračujících profilů a vedení | +6 až +117,4 mm | +6 až +92,4 mm |
| Axiální šířka stejného modulu | 111,4 mm | **86,4 mm** |
| Nejvzdálenější bod kazety v globálním X (kyčel / koleno) | 334,4 / 302,4 mm | 309,4 / 277,4 mm |
| Kruhová část pevného nosiče motoru | Ø146 mm | Ø126 mm |

Úspora činí **25 mm na vnější straně** (22,4 % z původní šířky 111,4 mm). Obálka směrem k tělu zůstala na stejné lokální souřadnici +6 mm. Mezi tímto číslem a odstupem od kůže není převod bez konkrétní anatomie a tloušťky polstrování. Oba motory jsou nadále na vnější straně s výstupem obráceným ke končetině. Otočení samotného motoru do prostoru uživatele nebylo pro tuto úsporu nutné. Ložisko má nadále Ø120 mm a vratný kabel je dál pod místní kazetou se stejnou radiální obálkou Ø132,8 mm.

### Kontrola dosednutí a pohybu

Ověřeno 10. 12. 2026. **Kruhová dosedací plocha skříně v novém X = +39 mm dosedá na nosič, zatímco čelo výstupu leží v X = +38 mm.** Výstupní adaptér Ø54 prochází otvorem Ø60 s jmenovitou radiální vůlí 3 mm. Kontrola v Open CASCADE potvrdila z osmi solidů původního STEP všech osm os závitových jader Ø3,3 na rozteči Ø73,5. Přesná plocha společné části CAD čela skříně a geometrického sedla nosiče činí 1 604,57 mm². Průnik objemů kontrolovaného mezikruží sedla se všemi osmi tělesy činí 0,00 mm³. Hodnota plochy vyjadřuje nominální geometrii bez rozložení tlaku. [Kontrola STEP](../design/skripty/overit-prime-uchyceni-step.py).

V uloženém Blenderu paprsky potvrdily na obou nosičích průchozí vrtání 8× Ø4,5, sedla hlav M4 v X = +35,5 mm, čelo v X = +39 mm, Ø60 a polohu všech šesti otvorů Ø5,5 pro výstupní M5 na Ø40 mm s fází převzatou ze STEP. Nejbližší čelo hlav M4 v X = +31,5 mm dělí od ložiska končícího v X = +29 mm **2,5 mm axiálně**. Hlava M5 pohyblivého unášeče v zahloubení vystupuje směrem k tělu nejdále k X = +6,2 mm. Sedlo v X = +11,2 mm ponechává pod hlavou k dosedacímu čelu na vnitřním kroužku **2,8 mm** materiálu. Pevnost tohoto průřezu, délky šroubů a zapojení závitů zůstávají otevřené.

Na znovuotevřeném souboru prošla geometrická kontrola pohyblivého a pevného ramene, adaptéru, disku, montážních hlav a okolí CAD motoru po 5° pro kyčel −15 až +60° (16 poloh) a koleno 0 až +90° (19 poloh). V kontrolovaných párech nebyl nalezen průnik. Kontrola vedení přes oba klouby, pokrytí kazetami, 15 stavů kotníku a vysunutí vík prošla ve stejném rozsahu jako v předchozí kapitole. Výsledky platí pro zvolené polohy, souosé modelové uložení a navrženou geometrii. Tuhost společného nosiče, únava, únosnost Oldhamova disku, reakce od otřesů a skutečné montážní tolerance vyžadují navazující návrh a stolní zkoušku. [Ověření sestavy](../design/skripty/overit-iko-nizkoprofilovy.py).

Předběžná montážní posloupnost vede od motoru. Nejdříve se nasadí výstupní náboj a dotáhne šest M5, potom se skříň přišroubuje k pevnému nosiči z přístupné vnitřní strany. Potom se nasadí kompletní ložisko IKO a připevní se jeho vnější kroužek k nosiči. Nakonec se osadí plovoucí disk a pohyblivý člen. Postup je koncepční. Ověření přístupu skutečného nářadí a servisní posloupnosti celé osazené nohy zůstává otevřené.

### Převzetí do hlavní nohy

Dne 10. 12. 2026 byl [hlavní soubor](../design/hlavni-model/osazena-strana.blend) znovu vytvořen z výchozího modelu generátorem nastaveným na přímé nosiče obou os X+. Po otevření jsou oba klouby v 0°, délka kotníku uprostřed na poloze 2 a všechny kryty sestavené. Při převzetí, před úpravou popruhů, názvy, rodičovství, transformace, základní viditelnost, sítě a řídicí body křivek všech 282 objektů odpovídaly [ověřené studii](../design/studie/iko-nizkoprofilovy.blend). Shoda geometrie a uložení strany X− byla ověřena také vůči původní referenci.

Na skutečně uloženém hlavním souboru znovu prošla kontrola čel a otvorů motoru, pohybu při 16 úhlech kyčle a 19 úhlech kolene, senzorové trasy v deseti dvojicích úhlů a patnácti poloh kotníku. Kontrola ovládacích prvků potvrdila, že inspekce zpřístupní vedení a vysunutí při plném rozložení přesune poloviny stehenního krytu o 85 mm na každou stranu. Kontrola původního STEP opět našla osm souhlasných os M4 a kontaktní plochu 1 604,57 mm². Výsledek platí pro digitální sestavu a dříve uvedené kolizní dvojice. [Tehdejší náhled jednostranné sestavy](../design/nahledy/osazena-strana-jednostranna-archiv.png) · [Ověřovací skript](../design/skripty/overit-iko-nizkoprofilovy.py).

Po následné úpravě stehenního a lýtkového pásu byl hlavní soubor znovu ověřen vůči oběma nosičům, pohybům kloubů a senzorové trase. [Upínky a jejich vlastní kontrola](../design/README.md#stehenní-a-lýtkové-upínky).

Do hlavní sestavy bylo 10. 12. 2026 převzato stehno s čelním esíčkem, přímým středem v bočním pohledu a kratší konzolou horního pásu. Volný konec ramena kyčelního unášeče se přiblížil k noze o 18 mm. Nízkoprofilové nosiče, osy a motorová sedla byly znovu prověřeny v sestavě. [Aktuální geometrie a ověření proti schválené studii](../design/README.md#kratší-konzola-horního-stehenního-pásu).

## Mechanické dorazy kyčle a kolene X+

V [hlavní sestavě](../design/hlavni-model/osazena-strana.blend) má každý kloub dvě pevné čelisti na nosiči vnějšího kroužku IKO a jeden prst na otočném unášeči vnitřního kroužku. V neutrálu se dotýká jedna dvojice ploch. Po celé zvolené flexi se dotkne druhá. Při dotyku se reakce přenáší přímo mezi sousedními nosnými články rámu. Motor přitom může dál vyvíjet moment do převodu, dokud jej řízení neodstaví. [Čtyři kontakty na skutečné geometrii Blenderu](../design/nahledy/dorazy-iko.png) · [Parametrický zdroj dorazů](../design/skripty/dorazy_iko.py).

| Kloub | Neutrální doraz | Maximální úhel mechanické flexe v CAD | Pohyb při kladném příkazu |
|---|---|---:|---|
| Kyčel X+ | 0°, dále dozadu blokováno | 60° | Stehno jde dopředu, rotace kolem místní +X má záporné znaménko. |
| Koleno X+ | 0°, další přepnutí dopředu blokováno | 90° | Holeň jde dozadu vzhledem ke stehnu, rotace kolem místní +X má kladné znaménko. |

Nula odpovídá původnímu neutrálu modelu. Je to úhel mezi místními soustavami kloubu. Nosníky jsou tvarované. Ve světové soustavě ukazuje obuv špičkou k −Y a patní miska je na +Y. Při samotné flexi kyčle o 10° se osa kolene posune z Y = +4,0 mm na −57,2 mm. Při samotné flexi kolene o 10° jde střed obálky obuvi z Y = −43,7 mm na +28,9 mm. Návrhová maxima 60° a 90° vymezují zvolenou zástavbu stolní zkoušky v životní velikosti. Z měření člověka ani z údajů o uživatelsky přípustné zátěži nepocházejí.

Čelisti jsou integrální součástí společného nosiče a vracejí se kolem Ø120 mm ložiska. Prst roste z unášeče mezi vnějšími okraji hlav M5. Styčná oblast na každém konci má nominálně 6,3 mm v ose a 7,6 mm v radiálním směru, přibližně 48 mm² před zavedením zaoblení nebo vložky. Její radiální interval je 60,9 až 68,5 mm. Vnější poloměr místních čelistí je 69,5 mm, což je o 3,1 mm více než poloměr kabelové kazety. Všechny nové tvary leží v původní axiální šířce 86,4 mm. Mezi vnitřní hranou přemosťující čelisti a nominálním vnějším poloměrem ložiska je 0,9 mm. Hrany, tolerance a průhyb při rázu je třeba dořešit. V modelu zatím zůstává odkryté místo sevření mezi prstem a čelistí.

Na objektech `Kyčel IKO | pevná osa` a `Koleno IKO | pevná osa` má vlastnost **Úhel** uvedený rozsah. Drivery pohybu i vedení svazku omezují výsledek také při zadání mimo rozsah skriptem. Tento ovladač pracuje jen v Blenderu. Před nasazením motorů má regulátor zabrzdit s rezervou před oběma mechanickými konci. Velikost rezervy závisí na rychlosti, setrvačnosti, reakční době, brzdném momentu, pružnosti a chybě snímače. Tyto údaje a dynamické zkoušky zatím chybějí.

**Kontrola ze dne 10. 12. 2026.** Po znovuotevření souboru měření rotace potvrdilo omezení obou krajů včetně příkazu o 12° pod minimum a 17° nad maximum. Na každé ze čtyř dvojic ploch byly ve skutečných sítích z obou stran lokalizovány stejné kontaktní body v rastru 3 × 3. Při odstupu 0,25° před koncem nebyl průnik a virtuální přejezd o 0,5° ho na každém konci vyvolal. Vnitřek dráhy byl mezi oběma úplnými nosnými členy ověřen po 1°. Nové objemy čelistí a prstu jsou porovnány s povrchy blízkých viditelných součástí a svazku po 2° a navíc v krajních a blízkých polohách. Standardní sestavová kontrola prošla pro deset dvojic úhlů kyčle a kolene, patnáct kombinací kotníku a vyjmutí vík. Prošly také kontroly tří upínek v osmi postojích. Výsledek platí pro digitální vzorky. Energie rázu, lokální deformace, pevnost nosiče, únava, ochrana proti skřípnutí a dovolená rychlost vyžadují výpočet a zkoušku na přípravku. [Kontrola dorazů](../design/skripty/overit-dorazy-iko.py) · [Kontrola sestavy a kabeláže](../design/skripty/overit-iko-nizkoprofilovy.py).
## Rešerše arXiv k usazení nohy a souososti

[Místní PDF všech pěti prací](arxiv/README.md)

Ověřeno 10. 12. 2026. V [archivované jednostranné sestavě](../design/archiv/osazena-strana-jednostranna-archiv.blend) stojí odhadnutá 170cm figurína v neutrálu. Geometrický překryv textilu na stehně je přibližně 31 mm nahoře a 26 mm dole. Shoda osy se zvoleným středem kolene ve stoji plyne z umístění figuríny vůči rámu. Překryvy jsou vodítko pro porovnání variant manžet. Tlak pod pásy ani anatomickou souosost během pohybu takto neurčíme. [Proporce figuríny a měření](../design/README.md#figurína-170-cm-v-neutrálním-stoji).

| Práce | Co nabízí pro náš návrh |
|---|---|
| Gautam, Singla a Singla, *Optimal Kinematic Synthesis and Prototype Development of Knee Exoskeleton* | Nejbližší postup pro Blender. V § 6 a obr. 6–8 autoři pomocí kamery a značek porovnávají dráhu lidského a mechanického kolene při vstávání ze sedu. Pro první porovnání použili maketu. U nás lze obdobně porovnat boční dráhu anatomických orientačních bodů s mechanickou osou. [arXiv:2409.02635v3](https://arxiv.org/abs/2409.02635v3) |
| Wang a kol., *Comfort-Centered Design of a Lightweight and Backdrivable Knee Exoskeleton* | § II ukazuje přizpůsobené manžety, odvalující se kloub pro pohyb v boční rovině a dvojitý pasivní kloub u lýtkového rámu pro pohyb v čelní rovině. Vhodné jako srovnávací varianta, pokud se při ohybu ukáže systematický nesoulad. Uváděné zlepšení o 74 % platí pro metriku jejich simulace při flexi do 120°. [arXiv:1902.03966](https://arxiv.org/abs/1902.03966) |
| Lambranzi a kol., *Impact of a Lower Limb Exosuit Anchor Points on Energetics and Biomechanics* | U měkkého kyčelního exosuitu se změnou kotvení měnila i kinematika kolene a kotníku při chůzi. Pro náš tuhý rám je přenositelná metoda porovnání polohy kotev vzhledem ke kloubům, jejich výsledné umístění závisí na konstrukci. [arXiv:2507.23579](https://arxiv.org/abs/2507.23579) |
| Rubin a kol., *Force Sensing for Wearable Human-Robot Interfaces via Fluidic Innervation* | Silikonová výstelka s tlakovým snímáním byla vyzkoušena při dřepech s vypnutým exoskeletem. U nás může měřicí výstelka u stehenního či podkolenního pásu porovnat varianty manžet na zatěžovacím přípravku. Výsledek studie nedává mez bezpečného tlaku pro náš rám. [arXiv:2602.13436v2](https://arxiv.org/abs/2602.13436v2) |
| Nesler a kol., *Enhancing Voluntary Motion with Modular, Backdrivable, Powered Hip and Knee Orthoses* | M-BLUE je mechanicky blízká reference pro jednostranně poháněnou kyčel a koleno na upravených komerčních ortézách. Autoři měřili částečnou dopomoc při zvedání a spouštění. Výsledky neověřují náš cíl 110 kg. [arXiv:2110.01562](https://arxiv.org/abs/2110.01562) |

První návrhový krok je parametrizovat figurínu podle délek kyčel–koleno a koleno–kotník, šířky pánve a obvodů ve výškách skutečných pásů. Obvod doplnit šířkou a hloubkou průřezu. V digitální studii porovnat stoj a ohyb při vstávání ze sedu v mezích aktuálního modelu. Anatomickou referenci vést nezávisle na otočných osách exoskeletu, jinak by shoda vznikla nastavením animace. V každé poloze zaznamenat relativní posun kolene v bočním pohledu, překryvy textilu a nejmenší vůle pevných destiček, krytů a rámu. Podle výsledku porovnat obvod manžety, výšku a odsazení úchytu včetně stávajícího sklonu horního pásu 29°. Případnou pasivní kompenzaci kolene posuzovat podle zjištěného nesouladu. Ověřeno 10. 12. 2026 na samostatné kopii sestavy se syntetickou figurínou a třemi polohami. [Ovládání a naměřené geometrické výsledky](studie-usazeni-nohy.md)
