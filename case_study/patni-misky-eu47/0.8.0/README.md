# 0.8.0 · Přímější holenní nosník k původnímu nášlapu 002

**[Otevřít samostatnou sestavu P001 v Blenderu](prima-holen-p001.blend)** · [Stejný boční pohled před a po, s detailem obou vidlic](pred-po.png) · [Oranžová trasa v zadání](zadani.png)

Úprava sleduje čáru na obrázku od podkolenní manžety k původní boční přírubě boty. Na obou nohách mění **holenní nosník, jeho vedení a koncovou vidlici**. Pravý a levý nášlap 002 se stojinou, měkké vložky i původní dva zápustné šrouby M4 používají stejné objekty jako v P001. V neutrálu zůstávají na stejném místě. Přímější trajektorie znamená posun mechanické osy kotníku; skutečný soulad s kotníkem P001 se musí změřit. [Předchozí pokus 0.7.0 se změnou patní misky](../0.7.0/README.md) zůstává samostatnou variantou.

## Výběr dílů

| Pozice | Osobní výchozí sestava | Výměna ve studii S08 |
|---|---|---|
| Nášlap a spoj do boty | [002 / 47-prava a 47-leva](../../../completation/002_pevny-naslap/README.md), návrh 0.1.0, výrobní rozměrový vzorek 0.1.0.1; původní stélka a šrouby C47 | Stejná dvojice artiklů bez změny sítě. Přímá kontrola obou dílů vůči registrovaným modelům 002 v souřadnicích původní osy dala nejvýše 0,00005 mm rozdílu polohy vrcholů. |
| Nosná kost bérce | Holenní spojka P001, obě strany | Vlastní S08, upravený průběh pod kolenem a přechod do uchycení pouzdra. V souřadnicích bérce se geometrie na Z ≥ 420 mm shoduje s P001; zahrnuje konec u kolenního dorazu. |
| Lýtková a podkolenní manžeta | P001, měkká výstelka a textil, přítlačné desky a objímky | Pozice textilu obou manžet zachována. Dolní rámová objímka se posunula o 13,61 mm vpřed a natočila o 9,83° kolem příčné osy spolu s úsekem nosníku a svěrnými šrouby. Tvar přechodu držáku u lýtka navazuje na původní úchyt u textilu. |
| Kotníkové vedení | Lišta s pěti otvory, pouzdro, stavěcí a průběžný čep P001 | Původní tvar vedení jako celek umístěn a nakloněn ve směru boční cílové přímky, asi 1,80° od svislice. S08 přidává ovladač skutečného vzájemného posuvu pouzdra, lišty a chodidla. |
| Dvoulícní vidlice | Původní předsazená vidlice C47 | Nová krátká vidlice nad původní přírubou. Čelo, dva kužely pro původní krátké M4 a smykový klíč navazují na 002. Příčné žebro sahá k oběma lícnicím, pro nástroj a vytažení šroubů má vidlice vnější otvory Ø8,84 mm. Nový nosník, držák a vidlice mají studijní geometrii bez výrobní revize. |

## Poloha osy a skutečný průběh nosníku

Ve střední poloze lišty je střed průběžného čepu proti P001 **o 26 mm dopředu, 22 mm nahoru a 10 mm směrem od nohy**. Osová přímka zůstává příčná. Posun jejího středu v trojrozměrném prostoru je 35,50 mm. V sagitální rovině se osa překládá o 34,06 mm. Boční posun o 10 mm prodlužuje odstup mezi levou a pravou vidlicí, na rotaci kolem prodloužené příčné osy sám nemá vliv. Osy X+/X− v neutrálu mají souřadnice [209; −5,18; 104] a [−201; −5,18; 104] mm. Při ±10° se stejný nášlap pohybuje proti původní variantě o **5,94 mm jinou dráhou**, i když v neutrálu souhlasí. Pro změnu konstrukce je tato odchylka zásadní; střed původního P001 byl rovněž pouze odhadnut.

Při výběru příčného umístění byla zvlášť porovnána lišta, pouzdro, vnitřní hlava a čep s původním vnějším skenem obou bot. Při bočním posunu 6 mm se vnitřní hlava protínala s pláštěm v celé předběžné sadě. První průchozí vyzkoušená hodnota byla 8 mm. Pro následný hustší test jsme zvolili 10 mm. Vnitřní kontakt více zapuštěného nebo jinak jištěného čepu by bylo třeba posoudit jako další samostatný návrh. [Průzkum odstupu](hledani-odsazeni.json).

Cílovou přímku v bočním pohledu spojují nový střed čepu a střed nosníku v podkolenním přípoji na Z = 396 mm. V 42 vodorovných řezech po 5 mm mezi Z = 200 a 405 mm činí největší odchylka středu obrysu od této přímky **22,90 mm u P001 a 1,10 mm u S08**. Například na Z = 280 mm je podélná souřadnice původního středu Y = 14,48 mm, nového Y = 0,35 mm; cílová přímka zde také prochází Y = 0,35 mm. V čelní rovině zůstává tvar záměrně odsazený kolem nohy. V kontrolách poloh kyčel/koleno 0°/0°, 30°/45° a 60°/90° síť nového bérce neproťala povrchy měkkých manžet ani jejich vnitřní přítlačné destičky. Poddajnost těla ani tlak nebyly simulovány. [Všechny řezy a výsledky](mereni.json).

## Rameno stejné svislé síly

V obou variantách je aplikační bod **stejný střed spodní nosné plošky původního klíče**. V lokální soustavě původního čepu leží na X/Y/Z = −7,60/−26,00/−3,15 mm, X roste směrem ven a −Y směrem ke špičce. Počítáme moment stejné svislé síly F vůči středu každého čepu při svislém bérci. Rameno e = √(X² + Y²) používá vodorovný průmět rozdílu poloh. Podélná složka určuje moment kolem příčné osy kotníku a příčná složka představuje samostatné boční vyložení.

| Kotník | Původní X / Y / e | Nové X / Y / e |
|---|---|---|
| −10° | −7,60 / −26,15 / 27,23 mm | −17,60 / −4,37 / 18,13 mm |
| 0° | −7,60 / −26,00 / 27,09 mm | −17,60 / 0,00 / 17,60 mm |
| +10° | −7,60 / −25,06 / 26,19 mm | −17,60 / +4,37 / 18,13 mm |

V neutrálu klesá celkové místní rameno proti P001 přibližně o **35 %**. Při 1 kN to odpovídá 27,09 a 17,60 N·m. Boční složka při stejném návrhu naopak roste o 10 mm. Přenos třením, přenos přes M4, rozdělení mezi lícnicemi a reakce v kořeni klíče nejsou výsledek simulace. Moment skutečné síly chodidla závisí také na poloze centra tlaku a podílu zatížení v kostře. P001 váží 116 kg bez zařízení; dřívější 110 kg byla návrhová celková hmotnost původní soustavy. Nosnost celého setu ani vhodnost zvolené osy pro P001 nebyly ověřeny.

## Čep, prostor ve skutečném skenu a montáž

- Oboustranné podepření potvrzuje příčný řez sítí. Vůči středu čepu zaujímá vnitřní lícnice X = −8,5 až −4 mm, oko −3,5 až +3,5 mm a vnější lícnice +4 až +8,5 mm. Obě lícnice mají u vrtání 4,5 mm, oko má 7 mm a zůstává po 0,5 mm na každé straně. Původní čep Ø8 mm prochází otvorem Ø8,2 mm. Skutečné uložení, tření, opotřebení, průhyb a rozložení sil mezi lícnice je třeba ověřit na přípravku.
- **210 kombinací** tvoří 21 úhlů kotníku od −10 do +10° po 1°, pět poloh vysunutí a dvě nohy. Lišta a pouzdro v nich neprotínaly misku ani novou vidlici. Dotyk opěrné hlavy s lícnicí odpovídá její dosedací ploše; po kontrolním oddálení o 0,05 mm zmizel. U sestavy s pouzdrem zůstaly ve všech pěti polohách souosé příčné otvory Ø5,2 mm pro čep Ø5 mm. Ke stropu dutiny je ve směru vysunutí podle polohy 2 / 10 / 18 / 26 / 34 mm. Index 0–4 dovoluje rozsah 32 mm v krocích 8 mm podél skloněné osy. Výšky čepu 119,99 / 112,00 / 104,00 / 96,00 / 88,01 mm platí při pevné pánvi v dané digitální scéně.
- Pro lištu, pouzdro, průběžný čep a jeho vnitřní hlavu se vůči **neporušenému vnějšímu skenu** v těchto kombinacích neobjevilo protnutí. Spodní geometrické meze příčného odstupu vůči skenu vycházejí na obou nohách nejméně 9,27 mm pro lištu, 6,93 mm pro pouzdro, 3,78 mm pro čep a **1,48 mm pro vnitřní hlavu**. Jsou to meze z párování vnějších trojúhelníků boty s promítnutým rozsahem každého dílu, bez skutečných tolerancí, pohybu svršku nebo otoku nohy.
- **Kontaktní příruba vidlice, šrouby a boční stojina nášlapu nadále vyžadují výřez v botě.** Tyto součástky se stejně jako dříve protínají s nedotčeným povrchem dodaného STL. Nová vidlice a původní nášlap prošly zkouškou s tvarovaným místním panelem a oknem **55 × 53 mm ze studie 0.6.0**. Před nasazením by bylo nutné změřit konkrétní obě boty, švy, podšívku a nosné oblasti. Délka 340 mm a vnitřní prostor jsou dřívější odhady podle vnějšího skenu; dřívější nález na špičce přibližně 2,0/2,45 mm nadále platí. [Usazení a omezení skenu](../0.6.0/README.md).
- Po odlehčení se z vnější strany uvolňují oba původní M4. Radiální kontrola dráhy nástroje do zahloubení a boční posun obou šroubů po 1 mm až do 36 mm vyšly bez průniku s novou vidlicí či panelem po opuštění počátečního kuželového dosednutí. Stejně byl ověřen místní boční odsun uvolněné vidlice od stojiny a protisměrný posun misky při jejím vyjímání. Úplné vytažení přes límec reálné boty zůstává otevřené. Stejně jako u původního artiklu mají dvě slepé dutiny Ø4,14 × 7,5 mm pouze hladkou geometrickou obálku. Nosný závit, skutečné zajištění a zkouška vytržení musejí vzniknout samostatně.

## Reprodukce a soubory

V Blenderu zvolit objekt **Studie | přímá holeň a index**. Hodnota **Varianta** 0 ukazuje původní P001 a 1 novou sestavu. **Index výšky** 0–4 nastavuje výsuv nové lišty, výchozí hodnota 2. **Obuv** umožňuje vypnout obuv, zobrazit místní panel, nebo zobrazit celý vstupní plášť. Původní ovladač P001 dál mění klouby obou nohou samostatně. Změny nebyly přeneseny do osobního ani do hlavního Blenderu.

Ověřeno 11. 12. 2026 v Blenderu 5.2.0. [Generátor](model.py), [pomocný výpočet řezů](rez.py), [ověření](overit.py), [hledání bočního odstupu](odsazeni.py), [vykreslení](nahled.py) a [složení náhledu](slozit.py).

~~~powershell
blender -b --python-exit-code 1 -P case_study/patni-misky-eu47/0.8.0/model.py
blender -b --python-exit-code 1 -P case_study/patni-misky-eu47/0.8.0/overit.py
blender -b --python-exit-code 1 -P case_study/patni-misky-eu47/0.8.0/odsazeni.py
blender -b --python-exit-code 1 -P case_study/patni-misky-eu47/0.8.0/nahled.py
python case_study/patni-misky-eu47/0.8.0/slozit.py
~~~

[Osobní zdroj P001](../../../product/michal-havelec-0.1.0/sestava.blend) má SHA-256 707D02BB94B050F2EAA226838BE7844FE03D6D70B5147871D11110CFB81172AE. [Hlavní model](../../../design/hlavni-model/osazena-strana.blend) má FC02590C1718942B1A1F0EDF4CA1B76BDFC56373FD4B540E9644AA4B32F0CF92. Zdroj obuvi [0.6.0](../0.6.0/pruchod-oznacenou-stenou.blend) má F82DEC745462FB323A8CA4E534352C1EA0BB4154DD08FBC8DBB6C23478885A7F. Všechny tři kontrolní součty byly znovu porovnány s výchozími.
