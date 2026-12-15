# Stolní prototyp jedné nohy

Zmenšený dvouosý mechanismus pro ověření kinematiky, komunikace a záznamu polohy. Obě osy reprezentují kyčel a koleno. Montáž na pevný stojan, pohyb ve svislé rovině, lehká ramena bez přídavné zátěže. Zkoušky výhradně bez člověka. [Ortotické klouby HKAFO](ortoticky-kycelni-kloub.md) zůstávají referencí pro geometrii nositelné koncepce.

## Kusovník

| Položka | Množství | Cena za kus | Mezisoučet | Stav |
|---|---:|---:|---:|---|
| ROBOTIS DYNAMIXEL XL430-W250-T (902-0135-000) | 2 | 23,90 USD | 47,80 USD | Kandidát. [Cena výrobce](https://en.robotis.com/shop_en/item.php?it_id=902-0135-000) z 9. 12. 2026. Doprava a dovozní náklady zvlášť. |
| Kloubová vidlice s opěrou ROBOTIS FR11-H101K Set (903-0290-100) | 2 | 27,30 USD | 54,60 USD | Sada pro XL430 obsahuje vidlici FR12-H101K a opěru HN11-I101. [Cena a obsah sady](https://en.robotis.com/shop_en/item.php?it_id=903-0290-100). |
| ROBOTIS DYNAMIXEL Starter Set INTL (902-0161-200) | 1 | 59,70 USD | 59,70 USD | U2D2, Power Hub Board a adaptér 12 V / 5 A. Ověřit koncovku pro ČR. [Cena a obsah sady](https://en.robotis.com/shop_en/item.php?it_id=902-0161-200). |
| Stojan, dvě lehká ramena, kryt a odpojení napájení | 1 sada | — | — | Navrhnout po stanovení geometrie. |

Oceněné díly celkem **162,10 USD** k 9. 12. 2026. Zbývá nacenit stojan, prodloužení ramen, držáky těl serv, kryt, odpojení napájení a dodání do ČR.

## Montážní rozhraní kloubů

Pro základní variantu použít dvě katalogové vidlice FR11-H101K Set. Samostatná opěra HN11-I101 je součástí tohoto balení. Objednací kód celé sady je důležitý, protože výrobce nabízí i FR12-H101K Set s opěrou HN12 pro jiné pohony. [Sada pro XL430](https://en.robotis.com/shop_en/item.php?it_id=903-0290-100) · [Sada pro XM430 a XH430](https://en.robotis.com/shop_en/item.php?it_id=903-0239-000).

Tělo kyčelního serva se upevní ke stojanu. Jeho výstup a protilehlá opěra nesou vidlici stehna. Stehenní prodloužení nese tělo kolenního serva. Kolenní výstup a jeho opěra nesou druhou vidlici a prodloužení holeně. Rozteče děr na prodlouženích odvodit z výkresu vidlice a zkontrolovat přístup ke šroubům a kabelům. Výrobce poskytuje soubory pod společnou položkou FR12-H101K (FR11-H101K). [Výkres a STEP model](https://en.robotis.com/service/downloadpage.php?ca_id=70).

## Připojení

Počítač komunikuje přes U2D2. Napájecí deska přivádí externích 12 V na třípinovou sběrnici JST pro oba pohony. Výrobce při 12 V uvádí 1,4 A na zablokovaný pohon, tedy aritmeticky 2,8 A pro dva. Adaptér 5 A má vůči této hodnotě jmenovitou rezervu. Při oživování ověřit proudové špičky a napětí na napájecí desce, zejména při brzdění, protože 12 V je zároveň horní hranice vstupního napětí XL430. [U2D2](https://en.robotis.com/shop_en/item.php?it_id=902-0132-000) · [Power Hub Board](https://en.robotis.com/shop_en/item.php?it_id=902-0145-001) · [XL430](https://emanual.robotis.com/docs/en/dxl/x/xl430-w250/).

U2D2 má katalogovou obálku 48 × 18 × 14,9 mm a Power Hub Board půdorys 57 × 48 mm. V aktuálním modelu jsou oba díly na zadní straně stojanu. Nosná deska 65 × 58 × 3 mm a polohy distančních sloupků jsou pracovní. Pro finální polohu přidat obálky zasunutých konektorů a rezervu na ohyb kabelů. [U2D2](https://emanual.robotis.com/docs/en/parts/interface/u2d2/) · [Power Hub Board](https://en.robotis.com/shop_en/item.php?it_id=902-0145-001).

### Délky kabelů a umístění elektroniky

Obě serva obsahují po jednom kabelu JST–JST X3P délky 180 mm. Napájecí deska obsahuje krátký X3P kabel délky 100 mm pro propojení s U2D2. Pro vedení od napájecí desky k servům navrhnout řetězec Power Hub → kyčel → koleno. [Obsah balení XL430](https://en.robotis.com/shop_en/item.php?it_id=902-0135-000) · [Obsah balení Power Hub](https://en.robotis.com/shop_en/item.php?it_id=902-0145-001).

Původní umístění desky na základně dávalo vzdálenost přibližně 271 mm od osy kyčle, takže kabel 180 mm nestačil. Přesun na sloupek se středem desky v bodě (0, 70, 190) mm vzdálenost zkrátil na 103 mm. Funkční délku ověřit mezi skutečnými konektory přes příchytky a ohyby. Kolenní úsek má 120 mm mezi osami a kabel bude potřebovat volnou smyčku u kyčle. Délku změřit provázkem přes krajní polohy a konektory odlehčit na obou koncích.

## Ověření kandidáta

Pohon má rozměry 28,5 × 46,5 × 34 mm, hmotnost 57,2 g, absolutní 12bitový snímač a TTL sběrnici. Při 11,1 V výrobce uvádí 1,4 N·m při zablokování a 57 ot/min bez zátěže. Pro návrh použít průběhovou charakteristiku a zkoušku oteplení při skutečném pracovním cyklu. Katalogový moment při zablokování popisuje mezní krátkodobý stav. [Technická příručka ROBOTIS](https://emanual.robotis.com/docs/en/dxl/x/xl430-w250/).

Kyčelní osa nese i kolenní pohon. Při vodorovném stehně a vzdálenosti os 120 mm spotřebuje jeho hmotnost přibližně 0,067 N·m statického momentu (0,0572 × 9,81 × 0,120). Délka je předběžná. Celkový moment musí zahrnout obě ramena, opěrné díly, kabeláž a zrychlení. Před zkouškou ověřit, že případ ramen po odpojení napájení zachytí stojan a že prsty nemají přístup do prostoru kloubů.

## Předběžná geometrie a statické zatížení

Pro první 3D model použít rozteč kyčel–koleno 120 mm a délku koleno–konec 100 mm. Níže uvedené hmotnosti jsou pracovní rozpočet včetně uchycení. Po návrhu dílů jej nahradit hmotnostmi a těžišti z modelu a následně měřením.

| Pohyblivý díl | Hmotnost | Rameno síly vůči kyčli | Rameno síly vůči koleni |
|---|---:|---:|---:|
| Stehenní rameno s uchycením | 35 g | 60 mm | — |
| Kolenní servo a díly upevněné ke stehnu | 67,2 g | 120 mm | — |
| Holenní rameno s uchycením | 35 g | 170 mm | 50 mm |
| Rezerva na konci holeně | 10 g | 220 mm | 100 mm |

Při vodorovném natažení obou ramen vychází gravitační moment podle součtu m × g × r přibližně **0,180 N·m na kyčli** a **0,027 N·m na koleni**. Výpočet pokrývá statické zatížení v modelu s těžišti na osách ramen. Pro pohyb je potřeba přičíst účinky zrychlení, tření a kabeláže. Skutečnou polohu těžiště kolenního serva určí orientace držáku.

[ROBOTIS America](https://robotis.us/products/dynamixel-xl430-w250-t) odhaduje trvalý moment jako 20 % momentu při zablokování. Při 11,1 V tomu odpovídá 0,28 N·m. Předběžná statická zátěž kyčle činí asi 64 % této orientační hodnoty. Pro další návrh má smysl držet hmotnost distálních dílů nízko a ověřit pracovní cyklus a teplotu na stojanu.

### Gravitační moment v pracovním rozsahu

Pro pracovní rozsah kyčle α = −30° až +30° a relativního kolena β = −60° až 0° vychází při stejném hmotnostním modelu gravitační moment na kyčli jako 9,81 × [0,015564 sin(α) + 0,002750 sin(α + β)] N·m. Na koleni je to 9,81 × 0,002750 sin(α + β) N·m. Jde o zatěžovací moment se znaménkem podle zvolené orientace os.

Oba sinusy na příslušných intervalech rostou. Největší absolutní moment nastává při α = −30° a β = −60°. Vychází **0,103 N·m na kyčli a 0,027 N·m na koleni**. Maximum v opačném směru je přibližně 0,090 a 0,013 N·m. Hodnoty ověřeny průchodem úhlů po 1°. Pro návrh prvního cyklu tyto hodnoty popisují pouze gravitaci v pracovním rozsahu a používají odhadované hmotnosti a těžiště z tabulky. Při zatěžovací zkoušce počítat také s účinky zrychlení, kabeláže a tření.

### Odhad setrvačnosti pro pohyb jedné osy

Pro první zkoušku s pohybem vždy jedné osy vychází odhad momentu setrvačnosti při nataženém koleni **0,00266 kg·m² na kyčli** a **0,000217 kg·m² na koleni**. Ramena jsou pro tento výpočet rovnoměrné tyče, kolenní pohon a koncová zátěž bodové hmotnosti. U holeně vůči kyčli se používá věta o paralelních osách, tedy m × (r² + L²/12). Natažená poloha maximalizuje příspěvek holeně k setrvačnosti kolem kyčle v uvažovaném rozsahu.

Při zvoleném pracovním stropu zrychlení 2 rad/s² přidává člen J × zrychlení přibližně 0,0053 N·m na kyčli a 0,00043 N·m na koleni. Součet absolutních mezí gravitace a setrvačnosti pro samostatný pohyb vychází přibližně 0,109 N·m a 0,028 N·m po zaokrouhlení nahoru. Při zkoušce zrychlení ověřit ze zaznamenané polohy a času. Současný pohyb obou os vyžaduje započítat dynamickou vazbu, tření, kabely a reálné rozložení hmotnosti. Zde jde o výpočet pro zmenšený stojan bez přídavné zátěže.

### Časový průběh první zkoušky

Pro stolní zkoušku každé osy zvlášť použít referenční posun o 60° za 2 s. Pro u = t / T definovat polohu jako q = q₀ + Δq × (10u³ − 15u⁴ + 6u⁵). Rychlost a zrychlení jsou na obou koncích nulové. Pro T = 2 s vychází špičková rychlost **0,982 rad/s (56,25°/s)** a špičkové zrychlení **1,51 rad/s²**, pod pracovním odhadem 2 rad/s². Pohyb tam a zpět se sekundovou prodlevou na každém konci zabere 6 s. Druhá osa se při prvním průchodu drží ve výchozí poloze.

Zapisovat čas, žádanou polohu a přečtenou skutečnou polohu obou serv. Navržený interval záznamu 20 ms dává přibližně 100 intervalů na přesun. Uložit skutečné časové značky, aby šlo zkontrolovat změnu polohy i při kolísání intervalu. Průběh je referenční, dosaženou trajektorii určí konfigurace profilu serva a ověření měřením na sestaveném stojanu.

### Interní profil XL430 pro ověření šestisekundového cyklu

Pro samostatnou zkoušku časového profilu ověřit na každém XL430 firmware od verze 42 a časové řízení v bitu 2 registru Drive Mode (10). V polohovém režimu lze zadat Profile Velocity (112) = 2000 ms a Profile Acceleration (108) = 500 ms. Na začátku každého přesunu se pošle jediná cílová poloha. Pro předpokládaný lichoběžníkový průběh s rozjezdem a brzděním po 0,5 s odpovídá 60° přesunu vrchol rychlosti 60° / (2 − 0,5) s = 40°/s a velikost zrychlení 80°/s², tedy 1,40 rad/s². Tento výpočet předpovídá interní profil; referenční polynom v předchozí části má jiný průběh. Ověřit změřenou odchylku průběžným čtením Position Trajectory (140) a Present Position (132) v už plánovaném kroku 20 ms. Při dalším zápisu Goal Position (116) servo trajektorii přepočítá. Ověřeno v manuálu 10. 12. 2026, fyzická zkouška dosud chybí. [ROBOTIS e-Manual XL430](https://emanual.robotis.com/docs/en/dxl/x/xl430-w250/#profile-velocity112) · [Uložená kopie manuálu](navody/robotis-xl430.html).

### Pohyblivý kabel mezi kyčlí a kolenem

Tělo kyčelního serva a napájecí deska jsou na stojanu. Pohyblivý přechod je mezi výstupem kabelu z kyčelního serva a první příchytkou na stehnu. Od té příchytky vede kabel k tělu kolenního serva, které se pohybuje se stehnem. Relativní úhel kolena proto délku této trasy nemění, ale jeho pohyblivá vidlice může zasáhnout do kabelu.

Pro předběžnou kontrolu uvažujme vedení po oblouku s pracovním poloměrem 25 mm kolem kyčelní osy. Rozsah −30° až +30° znamená změnu odvinuté délky 25 × π/3 ≈ 26 mm mezi krajními polohami. Z kabelu 180 mm tak pro kratší polohu vychází nejvýše přibližně 154 mm před započtením rezervy u konektorů. Rozteč os 120 mm slouží jen jako srovnávací rozměr. Poloměr 25 mm je předpoklad prostorového návrhu, katalogový minimální poloměr ohybu zůstává neověřený.

Při zkoušce bez napájení změřit provázkem trasu mezi konektory přes obě příchytky v obou krajních polohách i uprostřed. Ověřit volný kabel a odstup od vidlice ve všech polohách. Pokud přibalený kabel nestačí, záložní položka kusovníku je **ROBOTIS X3P JST–JST 240 mm, 903-0250-000**. Český katalog 9. 12. 2026 zobrazoval 460,10 Kč bez DPH za 10 ks, dostupnost zůstává neověřená. Japonský obchod výrobce uvádí u této délky ukončení prodeje. Záložní položka se do součtu prototypu započítá teprve při potvrzené potřebě a dostupnosti. [Český katalog](https://www.robotis.cz/64-robot-parts?page=22) · [Katalog výrobce](https://e-shop.robotis.co.jp/product.php?id=221).

#### Kontrolní trasa v souřadnicích stolního modelu

Pro umístění příchytek je vyzkoušena trasa po straně výstupní příruby. Pracovní body v milimetrech jsou vývod kyčle (20, −15, 265), pevná příchytka (20, −25, 265) a dvě příchytky na stehně 30 a 101 mm od kyčelní osy v rovině Y = −25. Poslední bod je pracovní vývod kolena 101 mm od kyčelní osy v rovině Y = −15. Body na stehně se otáčejí s kyčlí podle souřadnic (r × sin α, Y, 265 − r × cos α). Polohy vývodů jsou předpoklady k ověření proti konektorům.

| Úhel kyčle | Délka lomené trasy | Rozdíl proti délce kabelu 180 mm |
|---|---:|---:|
| −30° | 134,6 mm | 45,4 mm |
| 0° | 127,1 mm | 52,9 mm |
| +30° | 117,5 mm | 62,5 mm |

Délky jsou součty vzdáleností mezi sousedními body. Nejdelší přímý přechod mezi pevnou a pohyblivou příchytkou v daném rozsahu je při −30°. Zbývajících 45,4 mm je prostor v délkovém rozpočtu pro skutečný oblouk, vedení k vývodům a volnost kabelu. Ověřit polohu zasunutých konektorů, jejich směry a nejmenší odstup smyčky od výstupní příruby a vidlice před definitivním výběrem délky.

V [sestavě Blender](../design/studie/stolni-prototyp.blend) jsou tři polohy příchytek a lomenice mezi pracovními vývody ve vlastní kolekci `Kabelaz | pracovni voditka`. Pro aktuální úhel kyčle +25° vychází délka lomenice 119,16 mm. Lomenice vyznačuje trasu pro zástavbu. Tvar kabelové smyčky, úchyty příchytek a kolize vyžadují kontrolu podle skutečných konektorů.

### Hmotnostní rozpočet prodloužení

Dvojice plochých hliníkových pásků 15 × 2 mm po celé pracovní délce by při předpokládané hustotě 2,70 g/cm³ vážila 19,4 g pro stehno (2 × 120 mm) a 16,2 g pro holeň (2 × 100 mm). Do předběžných 35 g tak zbývá 15,6 g na stehenní vidlici a spojovací díly, respektive 18,8 g na holenní vidlici a spojovací díly. Skutečné výrobní délky pásků vyplynou z překrytí a otvorů. Průřez slouží pro odhad hmotnosti, jeho tuhost a únosnost u otvorů zbývá ověřit.

Každých dalších 10 g na konci holeně přidá při vodorovném natažení 0,022 N·m na kyčli a 0,010 N·m na koleni. Stejná hmotnost u kolenní osy přidá přibližně 0,012 N·m na kyčli. Zvážit samostatně vidlici, opěru a spojovací materiál a do výpočtu je zahrnout podle umístění a podle toho, s kterým ramenem se pohybují.

Pro převzetí rozměrů využít [kategorii rámů v dokumentaci ROBOTIS](https://en.robotis.com/service/downloadpage.php?ca_id=7030), položku FR12-H101K (FR11-H101K). Ověřit konkrétní revizi výkresu a dostupné dosedací plochy. Hmotnost samotné vidlice a rozteče děr zůstávají otevřené.

### Světlost stojanu a rozsah pohybu

Výška kyčelní osy v koncepčním modelu je 265 mm a horní plocha základny je ve výšce 10 mm. Součet délek ramen je 220 mm. V nejnižší poloze (obě ramena svisle dolů) tedy mezi koncovým bodem a základnou zbývá **35 mm**. Od této hodnoty odečíst přesah koncového dílu pod koncový bod, průhyb a případnou výšku záchytu. Výpočet se týká koncového bodu kinematiky. Kolize bočnic, motorů a kabelů se stojanem vyžadují kontrolu skutečných obálek.

Pro první kontrolu modelu použít úhel kyčle α od −30° do +30° vůči svislici dolů a relativní úhel kolena β od −60° do 0°. Pro koncový bod platí X = 120 sin α + 100 sin(α + β) a Z = 265 − 120 cos α − 100 cos(α + β) v mm. Na uvedeném rozsahu je α + β mezi −90° a +30°, takže oba členy X rostou s úhlem. Krajní X jsou **−160 a +110 mm**, krajní Z **45 a 161,1 mm**. Hodnoty potvrzuje i průchod mřížkou po 1°. Základna sahá v X od −145 do +145 mm, takže koncový bod může přesáhnout o **15 mm na záporné straně**. Kryt a záchyt musí zohlednit i šířku, skutečné obálky součástí, kabely a montážní vůli. Úhly zatím slouží pro prostorový návrh.

### Pracovní prostor pro kryt

Pásky mají v rovině pohybu šířku 15 mm. Každý jejich roh může ležet nanejvýš 7,5 mm od osy příslušného segmentu. Pro obě ramena proto použít konzervativní rozsah X **−167,5 až +117,5 mm** a spodní mez Z **37,5 mm**. Sama obálka pásků přesahuje stávající základnu na záporné straně až o 22,5 mm. Obálka kolenního serva zůstává uvnitř tohoto rozsahu X. Jeho osa je v intervalu X ±60 mm a pracovní obálka těla má nejvzdálenější roh do 37 mm od osy (odvozeno z odsazení 12,5 mm, délky 46,5 mm a šířky 28,5 mm).

Pro příští Blender studii použít vnitřní boční roviny krytu **X = −190 a +140 mm**. Vůči vypočtené obálce ramen ponechávají po 22,5 mm. Tyto roviny jsou pracovní geometrií pro porovnání s rámem krytu. Kabelová smyčka, koncový díl a záchyt zatím nemají ověřené obálky. Záporná rovina leží 45 mm vně stávající základny, takže nosnou patku krytu zakreslit na prodlouženou základnu nebo na vlastní rám.

V [sestavě Blender](../design/studie/stolni-prototyp.blend) je v kolekci `Kryt | pracovni obalky` vnitřní prostor krytu X −190 až +140, Y −70 až +110 a Z 10 až 300 mm. Varianta základny 360 × 240 × 10 mm má střed v (−25, 20, 5) mm. Čtyři pracovní sloupky s průřezem 10 × 10 mm mají osy v X −195 a +145 mm a v Y −75 a +115 mm. Jejich půdorys leží vně vnitřního prostoru a uvnitř navržené základny. Po stranách zbývá 5 mm mezi hranou sloupku a hranou desky, ve směru Y 20 mm. Přesný způsob montáže patek, prostor pro konektory, kabely a tloušťka krycích panelů se ještě musí ověřit.

Pracovní patky krytu 28 × 28 × 3 mm jsou posunuté od os sloupků o 7 mm dovnitř v X. Na každé jsou dva orientační středy otvorů Ø4,5 mm, 14 mm od osy sloupku směrem dovnitř v X a ±8 mm v Y. Mezi okrajem naznačeného otvoru a nejbližší hranou patky vychází alespoň 3,75 mm. Patky sahají do Z = 13 mm, tedy 24,5 mm pod vypočtenou dolní obálku samotných pásků. Tyto rozměry slouží pro zástavbu. Spojení patek se sloupky, šrouby, tloušťka základny a únosnost vyžadují ověření.

### Rozvržení přípojek krytu

Pro zástavbu vyhradit zadní rovinu Y = +110 mm pro nízkonapěťový přívod od adaptéru a kabel USB. Pracovní středy jsou (−45, 110, 190) mm pro napájení a (+45, 110, 190) mm pro USB. Přímé vzdálenosti od středů Power Hub a U2D2 jsou přibližně 60 a 52 mm. Délka skutečné trasy se určí od konektorů včetně zasunutých zástrček a odlehčení u panelu. Obálka U2D2 končí na Y ≈ 90,5 mm, takže přímo za ní zbývá jen asi 19,5 mm před panelem. Proto jsou průchodky odsazené do stran. Otvory v panelu se určí podle konkrétních dílů.

Ruční odpojení napájení pohonů umístit na pravou stěnu v rovině X = +140 mm poblíž přední hrany. Pracovní bod je (+140, −45, 220) mm. Pro výběr ověřit spínání stejnosměrného zátěžového proudu, startovací proud zdroje, chování při obnovení napájení a fyzický záchyt ramen při jeho ztrátě. Zapojení řešit v napájecí větvi Power Hub a ověřit na stojanu, že při odpojené větvi nemůže komunikace pohony napájet. Návrh umístění a volba prvku zůstávají otevřené. [Power Hub Board](navody/robotis-power-hub.html) · [U2D2](navody/robotis-u2d2.html).

Kandidát pro zadní USB panel je **Neutrik NAUSB-W-B**, otočný průchozí adaptér USB 2.0 A–B. Česká nabídka při ověření 9. 12. 2026 zobrazila 195,28 Kč bez DPH za kus a montážní rozteč 19 × 24 mm. Vnitřní kabel a skutečnou hloubku se zasunutým konektorem je potřeba ověřit. Jde o volitelnou položku, která zatím není zahrnutá do ceny základního prototypu. [Výrobce](https://www.neutrik.com/en/product/nausb-w-b) · [Česká nabídka](https://www.tme.eu/cz/details/ntr-nausbwb/konektory-usb-a-ieee1394/neutrik/nausb-w-b/) · [Lokální montážní výkres](navody/neutrik-nausb-w-vykres.pdf).

ROBOTIS od srpna 2025 změnil port U2D2 z Micro-B na USB-C. U zakoupeného kusu ověřit revizi. Pro panelový Neutrik obrátit vložku na USB-B ven a USB-A dovnitř. Uvnitř může být přibalený kabel U2D2, pokud má na straně počítače USB-A a vejde se jeho délka. Vně použít datový kabel s USB-B na straně panelu a konektorem podle počítače. Tato orientace používá běžné kabely pro obě revize U2D2. Před vyříznutím panelu ověřit délku, výstupní směr a rezervu na ohyb přibaleného kabelu. [Revize U2D2](https://emanual.robotis.com/docs/en/parts/interface/u2d2/#layout) · [Otočná vložka Neutrik](https://www.neutrik.com/en/product/nausb-w).

V Blenderu jsou vyhrazené pracovní obálky pro zadní USB **30 × 60 × 32 mm**, zadní napájení **30 × 50 × 32 mm** a boční odpojovací prvek **50 × 40 × 40 mm**, vše v pořadí XYZ. Středy zadních průchodů jsou nyní X = ±51 mm, Z = 190 mm. Hrana obálky USB je tak na X = 36 mm a od půdorysu nosné desky ji v X dělí 3,5 mm. Jedná se o dostupný prostor k porovnání s naměřenou hloubkou konektorů a ohybem kabelu.

Originální STEP Neutrik NAUSB-W-B načtený přes Open CASCADE dává obálku **26 × 31 × 40,57 mm** v osách CAD X/Y/Z. Osa zasunutí je lokální Z. Při orientaci podle plánovaného panelu se samotné tělo vejde do obálky 30 × 60 × 32 mm v osách stojanu. Pokud pro odhad započítáme do vnitřního prostoru konzervativně celou hloubku těla, zbývá **19,43 mm** na zástrčku a ohyb. Skutečná montážní rovina a délka přímé nebo úhlové zástrčky zůstávají k ověření. [Lokální STEP výrobce](navody/neutrik-nausb-w-b.step).

## Otevřená rozhodnutí

### Časový rozpočet měření obou XL430

Pro plánovaný 20ms interval vychází jeden standardní `Sync Read` (0x82) pro dva různé identifikátory. Číst souvislých 12 bajtů od adresy 132. První čtyři bajty udávají Present Position, další čtyři Velocity Trajectory a poslední čtyři Position Trajectory. Pro každou osu lze počítat odchylku ve stupních jako (Position Trajectory − Present Position) × 360 / 4096 při shodné souřadné soustavě. Dekódovat obě polohy jako čtyřbajtová celá čísla se znaménkem v pořadí little-endian. [Tabulka XL430](https://emanual.robotis.com/docs/en/dxl/x/xl430-w250/#control-table-of-ram-area) · [Příručka protokolu](navody/robotis-protocol2.html).

Požadavek má 16 bajtů (10 základ + 4 rozsah + 2 ID) a každá odpověď 23 bajtů (11 základ + 12 dat). Celkem 62 bajtů při 8N1 zabere nejméně **10,76 ms při výchozích 57 600 bit/s**, 5,38 ms při 115 200 bit/s a 0,62 ms při 1 Mbit/s. Jde o čas bitů na vodiči bez případných vložených bajtů, prodlev odpovědí, převodníku USB a plánování hostitele. Odpovědi přicházejí postupně. Jeden skupinový požadavek sám nedokládá současný snímek obou os. Ověřeno 10. 12. 2026. [ROBOTIS Protocol 2.0](https://emanual.robotis.com/docs/en/dxl/protocol2/#sync-read-0x82) · [Rychlosti a Return Delay Time](https://emanual.robotis.com/docs/en/dxl/x/xl430-w250/#baud-rate8).

Nejbližší zkouška bez pohybu je zaznamenat 300 skupinových čtení na skutečné dvojici při známé rychlosti. U každého požadavku uložit monotónní čas před odesláním a po poslední odpovědi a stav obou ID. Vyhodnotit maximum i 95. percentil délky přenosu, skutečné rozestupy zahájení, počet chybějících odpovědí a počet překročených 20ms termínů. Do změření zůstává dosažitelná frekvence otevřená; chybějící hodnotu zanést jako výpadek.

### Zbývající konstrukční rozhodnutí

- Skutečné hmotnosti a těžiště ramen po návrhu vidlic a rozsah pohybu.
- Rozteče otvorů prodloužení a držáků, koncovka zdroje a způsob samostatného odpojení napájení pohonů.
- Maximální rychlost a doba cyklu pro ověření teploty a opakovatelnosti.
- Cena kompletní sestavy s dodáním do ČR.

## Prostorový model

[Sestava Blender](../design/studie/stolni-prototyp.blend) zobrazuje dvě serva XL430, výstupní příruby Ø20,5 mm, čtyři místa M2 na roztečné kružnici Ø16 mm, protilehlé opěry a hliníkové pásky 15 × 2 mm. Rozteče kloubů odpovídají prvnímu návrhu. [Rozměrový list XL430](https://media.distrelec.com/Web/Downloads/_t/ds/Dynamixel_XL-Series_eng_tds.pdf#page=1).

[Skript modelu](../design/skripty/stolni-prototyp.py) umožňuje měnit délky, úhly a výšku osy. Obálky vidlic a protilehlých opěr jsou pracovní geometrie. Odsazení osy od konce těla a orientaci šroubového rastru je třeba ověřit na použité revizi. Šrouby jsou zakreslené jako značky montážního rastru. Výrobní otvory, držáky, napájení, kryt a kolizní kontrola zůstávají otevřené.

## Deník iterací

- 9. 12. 2026 — Založen kusovník a ověřeny parametry a cena kandidátního pohonu. Další krok je nacenit kompatibilní připojení a opěrné díly a dopočítat statické zatížení obou os.
- 9. 12. 2026 — Doplněny opěry a napájecí sada. Pro návrh vidlic je k dispozici [výkres a STEP model opěrné sady](https://en.robotis.com/service/downloadpage.php?ca_id=7020). Další krok je odvodit geometrii a hmotnost ramen a spočítat moment na obou osách.
- 9. 12. 2026 — Stanovena předběžná geometrie a spočítány statické momenty. Další krok je vytvořit prostorové uspořádání stojanu a ramen a určit montážní rozhraní vidlic.
- 9. 12. 2026 — V Blenderu vygenerována a uložena koncepční sestava. Další krok je zpřesnit montážní rozhraní XL430 a HN11-I101 podle výkresů výrobce.
- 9. 12. 2026 — Nalezena katalogová vidlice s opěrou pro XL430. Cena dvou sad nahrazuje předchozí samostatné opěry v kusovníku. Další krok je převzít rozměry z výkresu a ověřit hmotnost kompletních ramen.
- 9. 12. 2026 — Odhadnuta hmotnost pásků a citlivost momentu na hmotnost příslušenství. Další krok je získat kótovaný výkres konkrétní revize vidlice a odvodit délky i otvory prodloužení.
- 9. 12. 2026 — Odvozena světlost stojanu a obálka pohybu pro návrh krytu. [Odkaz výrobce na kótovaný výkres](https://www.robotis.com/service/download.php?no=312) otevřel mezistránku pro stažení, takže kóty vidlice stále čekají na ověření. Další krok je porovnat obálky součástí s navrženou základnou a zakreslit záchyt a kryt.
- 9. 12. 2026 — Překreslena serva a montážní rastr podle rozměrového listu. Doplněny opěry a vidlice jako pracovní obálky a pásky ve zvoleném průřezu.
- 9. 12. 2026 — Do sestavy přidány obálky U2D2 a napájecí desky podle katalogových rozměrů. Další krok je model kabelových vývodů a montážních otvorů.
- 9. 12. 2026 — Geometrická kontrola odhalila, že přibalený kabel nedosáhne ze základny ke kyčli. Další krok je zakreslit držák elektroniky na sloupku a ověřit trasu přibalených kabelů vůči pohyblivým částem.
- 9. 12. 2026 — Elektronika přesunuta v Blenderu na nosnou desku na sloupku. Další krok je změřit trasu od konektorů a navrhnout odlehčení kabelu přes kyčel.
- 9. 12. 2026 — Určen pohyblivý úsek kabeláže a odhad změny délky přes kyčel. Doplněna cena záložního kabelu X3P 240 mm. Další krok je zakreslit příchytky a změřit trasu mezi konektory v krajních polohách.
- 9. 12. 2026 — Stanoveny pracovní souřadnice příchytek a přepočteny tři polohy kabelu. Další krok je ověřit vývody obou serv a s jejich skutečnou orientací vykreslit plynulou smyčku do sestavy.
- 9. 12. 2026 — Pracovní příchytky a kontrolní trasa zaneseny do parametrické Blender sestavy. Další krok je zpřesnit zasunuté konektory a zkontrolovat prostor pro oblouk u pohyblivé vidlice.
- 9. 12. 2026 — Zpřesněna nesymetrická obálka koncového bodu pro návrh krytu. Další krok je přidat obálky pohyblivých součástí a ověřit přesah krytu vůči stojanu.
- 9. 12. 2026 — Započtena šířka pásků a kolenní servo do obálky v ose X. Stanoveny pracovní boční roviny krytu. Další krok je jejich zástavba v Blenderu s rámem a místem pro kabel.
- 9. 12. 2026 — Zakreslena vnitřní obálka krytu a varianta prodloužené základny. Další krok je rozmístit patky a ověřit kabelové vývody a prostor pro záchyt.
- 9. 12. 2026 — Zakresleny čtyři rohové sloupky krytu a posunuta varianta základny v ose Y. Další krok je prověřit patky a odpojení nebo vyvedení kabelů přes panel.
- 9. 12. 2026 — Zakresleny obálky čtyř patek a osm středů otvorů. Další krok je rozmístit konektory a odpojení napájení na pevném panelu.
- 9. 12. 2026 — Navrženy pracovní polohy přívodu, USB a ručního odpojení. Další krok je vybrat konkrétní průchodky a vypínací prvek a ověřit jejich zástavbu.
- 9. 12. 2026 — Doplněn kandidát USB adaptéru, katalogová cena a lokální výkres. Další krok je zkontrolovat hloubku se zástrčkou a vybrat prvek pro odpojení napájení.
- 9. 12. 2026 — Ověřena změna portu U2D2 z Micro-B na USB-C. Navržena orientace vložky panelového adaptéru umožňující použít přibalený kabel obou revizí, pokud má USB-A na straně počítače.
- 9. 12. 2026 — Zakresleny tři prostorové rezervy pro panelové prvky. Další krok je porovnat je s vybranými díly a nasazenými kabely.
- 9. 12. 2026 — Změřena obálka USB adaptéru z originálního STEP. Další krok je porovnat rezervu s konkrétní zástrčkou a podle potřeby upravit polohu průchodu.
- 9. 12. 2026 — Vypočtena gravitační zátěž obou os v užším pracovním rozsahu stolního modelu. Další krok je doplnit zrychlení a navrhnout první zkušební cyklus.
- 9. 12. 2026 — Odhadnuta setrvačnost obou ramen pro pohyb jedné osy. Další krok je zvolit časový průběh a způsob záznamu polohy při krátké zkoušce.
- 9. 12. 2026 — Navržen referenční šestisekundový cyklus pro každou osu zvlášť a záznam polohy. Další krok je ověřit, jak profil XL430 ovlivní skutečný průběh při řízení.
- 10. 12. 2026 — Časový profil XL430 z manuálu propojen se šestisekundovým cyklem. Přesun 60° za 2 s s rozjezdem 0,5 s odpovídá 1,40 rad/s². Další krok je ověřit verzi firmware obou serv a změřit rozdíl mezi vnitřní trajektorií a polohou na stojanu.
- 10. 12. 2026 — Odvozen čas pro čtení trajektorie a polohy obou serv jediným požadavkem. Při výchozí rychlosti zabere přenos alespoň 10,76 ms z 20 ms. Další krok je měření latence a výpadků bez zapnutí momentu. Hardware ani ceny v kusovníku se pro tuto zkoušku nemění.
