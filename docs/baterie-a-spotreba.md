# Zadní postroj, akumulátor a odhad výdrže

Ověřeno 10. 12. 2026. Návrhový základ je čtyřosá sestava AKE90-8 KV35, 75 kg uživatel a až 110 kg celková hmotnost. Baterie a elektrické hodnoty níže jsou podklad pro zástavbu a stolní zkoušku.

[Zástavbové rozměry, vyjmutí a uložení v hlavním modelu](baterie-postroj-cad.md)

## Napětí, počet článků a zapojení

[Místní PDF specifikace článku Molicel P45B](navody/molicel-p45b-datovy-list.pdf)

AKE90-8 má jmenovité napětí 48 V. Zvolený měnič AK80-4830-1C-A4 má vstup 18–52 V. Počítá se s nejvyšším napětím čerstvě nabité baterie a s napěťovými špičkami při brzdění. 13S Li-ion se standardním koncem nabíjení 4,2 V/článek dává 54,6 V. Čtyři 12V olověné bloky při 14,4 V/blok dají 57,6 V. Čtyři 12,8V LiFePO₄ moduly při 14,6 V/modul dají 58,4 V. Dvě paralelní větve 4S problém s napětím nezmění. Ani čtyři samostatné moduly 3S Li-ion nespojovat bez výslovného souhlasu výrobce s jejich BMS pro sériové použití. [CubeMars motor](https://img.cubemars.com/products/cubemars-product-parameter/AKE90-8-KV35.pdf) · [Místní příručka měniče](navody/ake90-8-instalace-regulatoru.pdf#page=5)

Vybraný CAD formát je **jeden vyjímatelný 12S3P Li-ion pack s 36 válcovými články Molicel P45B**, **43,2 V jmenovitě**, **50,4 V** při nabití na 4,2 V/článek, **13,5 Ah / 583 Wh** typicky. Výrobce uvádí 3,6 V, 4,5 Ah a obálku Ø21,6 × 70,2 mm, nejvýše 69 g na článek dle produktové stránky. Hmotnost 36 článků vychází dle tohoto údaje na 2,48 kg, rozpočet hotového packu je orientačně 3–4 kg bez zádové desky. Ve dvou fyzických blocích je vždy šest sériových skupin po třech paralelních článcích. Oba bloky jsou pevně součástí společného packu pod jedním **12S BMS**. Pack má jedno trakční rozhraní. Kompletní modul včetně pouzdra, BMS, izolace a teplotních čidel poptat u výrobce sestav. [Molicel](https://www.molicel.com/product/inr-21700-p45b/)

Od 50,4 V do limitu měniče zbývá jen 1,6 V. Použít výrobcem packu a měničů schválenou kombinaci koncového nabíjecího napětí a nezávislé brzdné větve s absolutním prahem. Snížení nabíjecího limitu může pomoci, např. 48,6 V znamená 4,05 V/článek a statickou rezervu 3,4 V. Odpovídající využitelnou kapacitu stanovit měřením. Dříve nalezený ODrive Regen Clamp přidává podle výrobce až 2,5 V proti vstupu a s plným 12S by podle této hodnoty dovolil 52,9 V. Brzdnou větev dimenzovat pro současné brzdění a případ, kdy BMS odmítne nabíjecí proud. [Dosavadní rozbor regenerace](pohony-75kg.md)

Architektura DC má jeden pack s BMS, hlavní DC pojistku blízko výstupu, servisní odpojení, řízený stykač a přednabíjení vstupních kondenzátorů. Z chráněného rozvodu vedou jištěné větve k měničům kyčlí a kolen. Brzdný chopper s odporem je na straně měničů a teplotně oddělený od článků a zad. K měničům je veden DC pár, tři fáze U/V/W jsou krátké až lokálně od měniče k motoru. BMS, jištění, odpojovač, konektory, vodiče a přednabíjení vybírat společně podle DC napětí včetně špiček, délky, oteplení a změřeného souběhu. Záběr řídicího systému musí zohlednit ztrátu napájení z kteréhokoli důvodu.

## Spotřeba a výdrž

Katalogový bod motoru 55 N·m při 120 ot/min představuje **691 W mechanicky na osu** a **2,76 kW mechanicky při souběhu čtyř os**. Při ilustrativní celkové účinnosti 70 % a 15 W pro elektroniku znamená souběh asi **3,96 kW DC**, ~92 A při 43,2 V nebo 110 A při 36 V. Je to výpočet katalogového pracovního bodu. Trvalé dosažení při 12S, jeho vybíjení a se zvolenými měniči zůstává nepotvrzené. Proudové údaje regulátoru a katalogový proud motoru nepoužívat bez ověření měřicí konvence jako limity DC odběru při chůzi. Elektrický odběr při pomalém pohybu, držení polohy a souběhu je nutné měřit, protože při stání může být mechanický výkon nulový a elektrické ztráty kladné.

Pro plán výdrže používáme **80 % z 583 Wh → 467 Wh**, tj. zvolenou rezervu 20 % včetně konce vybíjení. Skutečná dostupná energie závisí na nabíjecím limitu, propadu napětí, teplotě a stárnutí. Rekuperace se v odhadu nezapočítává.

| Průměrný odběr celé sestavy na DC | Proud při 43,2 V | Odhad provozu |
|---:|---:|---:|
| 150 W | 3,5 A | 3 h 7 min |
| 300 W | 6,9 A | 1 h 33 min |
| 500 W | 11,6 A | 56 min |
| 750 W | 17,4 A | 37 min |
| 1 000 W | 23,1 A | 28 min |
| 3 960 W hypoteticky | 91,7 A | 7 min energeticky, bez potvrzení proudu a teploty |

První návrhový bod chůze je 300 W. Pro ilustraci k němu vede 50 W kladného mechanického výkonu na osu v průměru přes cyklus a čtyři osy, účinnost 70 % a 15 W pomocného odběru, tedy přibližně 301 W bez kreditu z brzdění. Zatížený pomalý převod a držení mohou mít nižší účinnost. **300–500 W je scénář pro dimenzování výdrže, nikoli naměřená spotřeba zařízení.** Srovnatelný komerční Indego má v podání FDA 159 Wh a uvádí 1,5 h souvislé chůze při jiné kinematice a hmotnosti. Nelze převzít jeho spotřebu do našeho návrhu. [FDA, str. 9 PDF](https://www.accessdata.fda.gov/cdrh_docs/pdf15/k152416.pdf#page=9)

Pro dvě hodiny při 300 W a 80% využití je třeba alespoň **750 Wh jmenovitě**, tedy orientačně **12S4P / 48 článků / 18 Ah / 778 Wh**. Pro dvě hodiny při 500 W je třeba **1 250 Wh**, u stejných článků alespoň **12S7P / 84 článků / 31,5 Ah / 1 361 Wh**, tedy kolem 5,8 kg samotných článků dle produktové specifikace. Ve čtyřosé zkoušce na přípravku logovat napětí a proud DC oběma směry, průměr na krok, souběhové špičky a teploty. Cílových 110 kg patří do mechanického zatěžovacího scénáře, samotná hmotnost neurčuje elektrický odběr.

## Dodavatelé a zástavba

Menší kontrolní varianta 12S2P má 24 článků a 389 Wh. Při stejné 80% rezervě využití a odběru 300–500 W odpovídá asi 37–62 minutám, ale na každou paralelní skupinu připadá při stejném odběru vyšší proud na článek. Pro první prototyp proto zástavbu kreslíme pro 12S3P. Výchozí požadavek při poptávce je kapacita a zástavba, nikoli odvození dovoleného proudu packu z katalogového maxima jednotlivého článku. Výrobce musí potvrdit proud a jeho trvání pro celý pack včetně BMS, propojů, konektoru a chlazení. Například při 36 V vyžaduje 750 W přibližně 21 A a krátký špičkový odběr 1,5 kW přibližně 42 A. Jsou to zkušební body pro poptávku, ne změřené špičky.

| Kandidát | Konkrétní formát a dostupnost |
|---|---|
| AVACOM, ČR | Zakázková Li-ion sestava s balanční ochranou a možností návrhu držáků. Poptávkový rozměr dvou vnitřních obdélníkových bloků v jednom packu, společný BMS a jeden servisní konektor. Cena a termín zakázky nejsou veřejné. [Výroba AVACOM](https://www.avacom.cz/repase-a-vyroba-akupacku) |
| Bech Akku Power, ČR | Výroba na zakázku. Poptat 12S3P v obálce návrhu, použitelnost konkrétních vysokoproudých článků, výstupní charakteristiky, ochrany, tloušťku pouzdra, výkres a cenu. Veřejná nabídka konkrétního packu chybí. [Zakázková výroba](https://eshop.akkupower.cz/na-zakazku) |
| Grepow/Tattu, hotový referenční formát | Standardní měkký LiPo 12S / 44,4 V / 10 Ah / 444 Wh, obálka výrobce **182 × 67 × 115 mm**, přibližně 2,8 kg. Česká nabídka TAA10K12S30AU uváděla **10 599 Kč**, na objednávku. Pro naši zástavbu by vyžadovala jiné pouzdro a ochrany, konektor a přesné rozměry ověřit podle objednacího kódu. [Výrobce](https://www.grepow.com/uav-battery/tattu-12s-lipo-drone-battery.html) · [Česká nabídka](https://www.peckamodel.cz/taa10k12s30au-baterie-tattu-10000mah-44-4v-30c-12s1p-lipo-s-konektorem-as150u) |

Do zadního postroje je navržen jeden pack co nejblíže zádům, se samostatnou nosnou deskou propojenou s pánevní výztuhou. Tvarované plastové držáky vedou pack a tvoří jeho kryt. Zajištění, opěrné body, materiál a odvod tepla je nutné ověřit při zatížení a při poruše. PA11-CF nepoužívat jako jedinou elektrickou izolační bariéru. Od živých částí ho oddělit samostatnou izolací a posoudit odstupy, teplo a otěr. CAD obálka se před výrobou upraví na potvrzený výkres od vybraného výrobce.
