# Kandidátní pohony pro exoskelet v životní velikosti

Cílová hmotnost uživatele 75 kg. Čtyři aktivní osy. Vstávání ze židle, dřep a chůze se posuzují samostatně. Předběžný statický příklad 74 N·m na koleno vychází z rovnoměrného zatížení a ramene síly 200 mm. Skutečné požadavky určí geometrie, pohyb a podíl opory horních končetin.

## Otevřená rozhodnutí a závislosti

[Samostatný návrh zadního postroje, baterie a výdrže](baterie-a-spotreba.md)

| Rozhodnutí | Co chybí k uzavření |
|---|---|
| Výroba držáku jednoho AKE90-8 | Spárovat motor, desku a zkušební držák v originálním STEP. Ověřit pevné a pohyblivé čelo, montážní plochy a mezeru enkodéru. |
| Nákup prvního pohonu a regulátoru | Potvrdit uvedené výrobní kódy, firmware, sklad a cenu dopravy do ČR. |
| Provedení statického stojanu | Uzavřít výkres vidlic a kotvení, ověřit délky závitů a navrhnout kryt a záchyt. |
| Rozpočet laboratorního vybavení | Ověřit dostupnost měřidel k zapůjčení a zvolit zdroj s řešením odvodu brzdné energie. |
| Volba pohonu pro pohyb člověka | Změřit moment a teplotu na stojanu a odděleně stanovit zatížení kyčle a kolena pro konkrétní geometrii. |
| Výběr baterie | Změřit DC spotřebu, špičky a rekuperaci, zvolit požadovanou výdrž a ověřit čtyřosý souběh. |

Nejbližší CAD milník je ověřit orientaci motoru a montáž desky podle originálního zkušebního držáku. [STEP podklady a postup převodu](../design/README.md#podklady-pro-ověření-montáže-ake90-8).

## Návrhová hmotnost

Pro předběžné dimenzování počítat s celkovou hmotností **110 kg**, z toho **75 kg uživatel** a až **35 kg rozpočet na zařízení** včetně mechaniky, pohonů, baterie, elektroniky a upevnění. Čtyři AKE90-8 váží dohromady 5,6 kg. Skutečná hmotnost a rozložení se dopočítají z kusovníku.

Při statickém stoji odpovídá 110 kg celkové tíze přibližně 1,08 kN. Při symetrické opoře připadá přibližně 540 N na každou stranu, při plné opoře na jedné noze může svislá reakce dosáhnout přibližně 1,08 kN už bez dynamiky. Jde o zatížení na úrovni celé sestavy. Zatížení jednotlivých kloubů určit podle polohy těžišť, místa upevnění dílů, postoje a opory. Dřívějších 74 N·m je orientační příklad pro samotného 75kg uživatele.

### Citlivost zatížení na postoj

Příspěvek svislé reakce k momentu kolem kolena ve zjednodušeném statickém modelu je síla krát vodorovná vzdálenost její přímky působení od osy kloubu.

| Vodorovná vzdálenost | Rovnoměrná opora, 540 N na nohu | Jedna opěrná noha, 1 079 N |
|---:|---:|---:|
| 50 mm | 27 N·m | 54 N·m |
| 100 mm | 54 N·m | 108 N·m |
| 150 mm | 81 N·m | 162 N·m |
| 200 mm | 108 N·m | 216 N·m |

Tabulka porovnává příspěvek reakce podložky ve zvolených mezních scénářích. Skutečné momenty zahrnou i tíhu segmentů pod kloubem, oporu rukou, vodorovnou reakci a zrychlení. Při 108 N·m a 10 ot/min odpovídá mechanický výkon na výstupu přibližně 113 W. Moment 108 N·m je nad jmenovitým momentem obou kandidátů. Při dalším výběru je proto důležitá doba zatížení a momentová křivka při nízké rychlosti. Nejdřív modelovat podporované vstávání a kritické fáze chůze se skutečnou geometrií a rozložením hmot.

| Pohon | Jmenovitý moment | Špička | Jmenovité otáčky | Rozměry a hmotnost | Cena výrobce k 9. 12. 2026 |
|---|---:|---:|---:|---|---|
| [CubeMars AKE90-8 KV35](https://www.cubemars.com/product/ake90-8-kv35-quasi-direct-drive-actuator.html) | 55 N·m | 170 N·m | 120 ot/min při 48 V | Ø107,5 × 43,5 mm, 1,4 kg | 483,90 USD, externí regulátor zvlášť |
| [CubeMars AK80-64 KV80](https://www.cubemars.com/goods.php?id=1143) | 48 N·m | 120 N·m | 48 ot/min při 48 V | Ø98 × 61,9 mm, 0,85 kg | 889,90 USD na produktové stránce, až 989,90 USD v obchodě, integrovaný regulátor |

AKE90-8 dává při předběžných 74 N·m větší prostor pro krátkodobé zatížení a je první kandidát pro zkoušku zatíženého kloubu na stojanu. AK80-64 má výhodu nižší hmotnosti a vestavěného regulátoru. Při dlouhém držení 74 N·m překračují oba modely svůj katalogový jmenovitý moment.

Před výběrem ověřit momentovou charakteristiku při 0–20 ot/min, dovolené trvání špičky a ohřev při opakovaném vstávání a sestupu. Ověřit dovolené radiální a axiální síly a klopný moment na výstupu, rozhraní regulátoru a nezávislé zajištění kloubu při výpadku. Při 74 N·m a 10 ot/min odpovídá mechanický výkon na výstupu přibližně 77 W. Tento pracovní bod popisuje výkon kloubu a neurčuje elektrický příkon.

## Regulátor AKE90-8

CubeMars pro AKE90-8 uvádí desku **AK80-4830-1C-A4** o půdorysu **76,33 × 85 mm**. Uvádí konektory XT60PW-M a GH125 se čtyřmi piny a kabely pro napájení, CAN a sériovou komunikaci. Pro stojan jednoho kloubu počítat s jednou deskou. Pro čtyři aktivní osy se čtyřmi. Cena konkrétní desky v ověřené nabídce chybí a součet 1 935,60 USD pokrývá samotné čtyři pohony. [Přehled regulátorů, instalační návod a STEP](https://www.cubemars.com/product/driver-board.html).

Pro model vyhradit prostor na této ploše i mimo ni pro konektory a poloměr ohybu kabelů. Z katalogových hodnot proudu pohonu nelze přímo vyvodit odběr ze 48V zdroje. Před dimenzováním napájení ověřit význam jmenovitého a špičkového proudu v dokumentaci desky, časové omezení špičky, chlazení a chování při brzdění.

**Rozhraní držáku regulátoru.** Návod doporučuje šrouby M2,5, uvádí toleranci vnějších rozměrů desky ±0,15 mm, toleranci montážních otvorů +0,1/0 mm a toleranci tloušťky PCB ±0,16 mm. Výšku držáku odvodit od plochy čipu enkodéru a protilehlé plochy magnetu v originální sestavě. Do kontroly mezery zahrnout nejen distanční sloupky a tloušťku desky, ale i polohu čipu a magnetu, axiální vůli a průhyb držáku. Souosost doporučenou do 0,3 mm kontrolovat vůči ose magnetu, protože vnější obrys desky je pouze zástavbový rozměr. [Návod, str. 6–7](navody/ake90-8-instalace-regulatoru.pdf#page=6) · [STEP desky](navody/ake90-8-regulator-step.zip).

**Nákupní ověření 9. 12. 2026.** CubeMars zobrazuje na společné produktové stránce regulátorů cenu od 59,90 USD a mezi variantami nabízí firmware pro AKE90-8 KV35. Z veřejného zobrazení se nepodařilo potvrdit cenu po výběru konkrétní desky. Evropský RobotShop má samostatnou položku s přesným typovým označením AK80-4830-1C-A4. Cenu, dodání do ČR a firmware pro KV35 ověřit před objednáním. Pro předběžnou kalkulaci, pokud by platila základní cena, vychází pohon s deskou na 543,80 USD a čtyři sady na 2 175,20 USD před dopravou a daněmi. [CubeMars](https://www.cubemars.com/product/driver-board.html) · [RobotShop EU](https://eu.robotshop.com/products/cubemars-v10-pcb-ake-xl-size-compatible-w-ake90-8).

## Zapojení a montáž AKE90-8

**Upřesnění evropské ceny:** RobotShop EU uvádí u přesné varianty **AK80-4830-1C-A4**, kód **RB-Cbe-130 / AJT01010030**, cenu **175,89 EUR včetně daně** a čekání na naskladnění bez potvrzeného termínu. Čtyři kusy při stejné ceně vycházejí na **703,56 EUR** bez dopravy. Součástí balení jsou napájecí, CAN a sériový kabel. Obecná cena CubeMars od 59,90 USD zůstává nepotvrzená pro tento konkrétní regulátor. [Cenová nabídka RobotShop EU](https://eu.robotshop.com/products/cubemars-v10-pcb-ake-xl-size-compatible-w-ake90-8).

- Napájecí cesta vede ze stejnosměrného zdroje přes jištění a odpojení do regulátoru. Deska má XT60PW-M, kabelová protistrana je XT60H-F. Červený vodič je kladný, černý záporný. Motor se připojuje třemi fázemi U/V/W k regulátoru a řídicí jednotka komunikuje přes CAN 1 Mbit/s.
- Regulátor má jmenovité napětí 48 V a povolený rozsah 18–52 V. Jmenovitý výstupní proud 30 A RMS se vztahuje k výstupu regulátoru. Pro dimenzování zdroje měřit vstupní proud na DC sběrnici.
- Snímač polohy je na desce. Doporučená mezera mezi čipem a magnetem je 1 mm, přípustné maximum 3 mm a doporučená maximální nesouosost 0,3 mm. [Instalační návod, str. 5–8](https://www.cubemars.com/data/cms/202607/ak80-4830-1c-a4-driver-installation-instructions.pdf#page=5).
- Pevný adaptér má spojit tělo pohonu u kyčle s pánví a u kolena se stehnem. Pohyblivý adaptér má spojit výstup u kyčle se stehnem a u kolena s holení. Výkres uvádí 8× M4 na Ø73,5 mm a 6× M5 na Ø40 mm, obojí s hloubkou závitu 8 mm. Přiřazení vnějšího rastru k tělu a vnitřního k výstupu je předběžné. Před výrobou ověřit dosedací plochy, délku šroubů a únosnost výstupu při bočním zatížení a klopném momentu. [STEP pohonu](https://www.cubemars.com/data/cms/202602/ake90-8-quasi-direct-drive-3d-drawing.zip) · [STEP zkušebního držáku](https://www.cubemars.com/data/cms/202602/ake90-8-test-housing-design-3d-drawings.zip) · [Model v Blenderu](../design/dily/ake90-8-kv35.blend).

## Konstrukční reference pro samostatnou opěru kloubu

Z originálního zkušebního držáku je doloženo upevnění skříně přes vnější rastr **8× M4 na Ø73,5 mm**. Shodné průchozí otvory Ø4,5 končí na pracovní montážní rovině Y = −10 mm. Samostatný středový rastr Ø40 je kandidát pro výstupní adaptér. [Rozbor originálního CAD](../design/README.md#převod-step).

**Doporučená architektura pro životní velikost, 10. 12. 2026.** Kyčel a koleno mají vlastní nosné uložení. Na kyčli tvoří nosnou cestu stehno → otočný náboj → ložisko → pánev. Na koleni vede obdobně z holeně do stehenního rámu. AKE90-8 přivádí k náboji krouticí moment kolem osy kloubu. Skříň pohonu přenáší opačný reakční moment do rámu. Nosné uložení má zachytit radiální síly, axiální síly a klopný moment. Ve veřejném technickém listu AKE90-8 jsem nenašel dovolené kombinované zatížení výstupu v těchto třech složkách. Jmenovitý ani špičkový krouticí moment tuto únosnost nedokládá. [Technický list CubeMars](https://img.cubemars.com/products/cubemars-product-parameter/AKE90-8-KV35.pdf).

Pro příští zástavbu porovnat souosý náboj v křížovém válečkovém ložisku a vidlici s čepem uloženým na obou stranách mimo tělo pohonu. U obou variant má výstup pohonu pohánět náboj přes spojení tuhé v krutu s řešenou montážní nesouosostí a axiální tolerancí. Dodatečné ložisko samo o sobě nezaručuje odlehčení převodovky. Dvě natvrdo svázaná uložení mohou při nesouososti nebo průhybu nést nežádoucí reakce. Nejdřív ověřit souosost, zátěžovou cestu, zástavbovou šířku, tuhost a prostor pro kabelové průchody podle zvolené geometrie. Současný model s pákou na adaptéru používáme jako zástavbovou studii a podklad pro měření na stojanu. [IKO, působení kombinovaných zatížení](https://ikont.com/products/rotary-motion/crossed-roller-bearings).

IKO CRBF5515ATUU je křížové válečkové ložisko s montážními otvory, rozměry **55 × 120 × 15 mm** a referenční hmotností **0,96 kg**. Pro Blender je to rozměrový kandidát na samostatnou opěru vedle AKE90-8. Vrtání Ø55 mm je o 2 mm větší než středicí osazení pohonu Ø53 mm, takže by bylo třeba vlastní souosé rozhraní. Vnější Ø120 mm přesahuje obálku pohonu Ø107,5 mm o 6,25 mm na poloměru. Před výběrem ověřit zatížení a tuhost celého uložení včetně šroubů a adaptérů. [Katalog IKO](https://www.ikont.eu/files/Documents/Catalogues/CAT-57151UKv3_IKO_CRB.pdf#page=15) · [Český katalog VK ložiska](https://www.vkloziska.cz/files/editor_source/PDF_katalogy/Dle_typu_loziska/Katalo_otoce_se_zkrizenymi_valecky.pdf#page=13).

Dne 9. 12. 2026 zobrazoval evropský dodavatel cenu **455,15 EUR** u odlišné varianty CRBFV5515ATUUT1 se stejnou obálkou. Cena slouží jako srovnávací bod. Cenu českého dodavatele a přesnou variantu je třeba potvrdit. [Nabídka 2RS](https://www.2rs.eu/en-gb/roller-bearings?product_id=182189).

**Porovnání rozhraní.** Katalog IKO uvádí pro CRBF5515ATUU vnitřní kroužek **8× M5 průchozí na Ø65 mm** a vnější kroužek **8× Ø5,5 mm na Ø105 mm** se zahloubením Ø9,5 mm do hloubky 5,4 mm. U AKE90-8 je na výkresu **6× M5 na Ø40 mm** a **8× M4 na Ø73,5 mm**. Přímé přišroubování tedy nevychází. Pro zkoušku na stojanu by uložení vyžadovalo dvě souosá rozhraní a prostor pro hlavy šroubů. Polohu pohyblivého čela nejprve potvrdit podle zkušební STEP sestavy výrobce. [Tabulka montážních rozměrů IKO](https://www.vkloziska.cz/files/editor_source/PDF_katalogy/Dle_typu_loziska/Katalo_otoce_se_zkrizenymi_valecky.pdf#page=14) · [Podklady AKE90-8](../design/README.md).

Čtyři taková ložiska přidají **3,84 kg**. S pohony AKE90-8 vychází mezisoučet **9,44 kg** bez adaptérů, regulátorů a kabeláže. Z rozpočtu 35 kg na exoskelet pak zbývá 25,56 kg na ostatní díly. Variantu vyhodnotit i proti lehčí samostatné opěře po určení požadovaných sil a klopného momentu.

**Lehčí kandidát IKO CRBF3515ATUU:** Ø35 × Ø95 × 15 mm, 0,66 kg. Čtyři kusy ušetří 1,20 kg proti CRBF5515ATUU před započtením adaptérů. Průchod Ø35 mm je menší než osazení pohonu Ø53 mm, takže by šlo o axiálně oddělené uložení s vlastním spojovacím dílem. Katalogové základní únosnosti jsou 17,3 kN dynamická a 20,9 kN statická. Vhodnost pro klopný moment a tuhost montovaného kloubu vyžaduje samostatný výpočet. Cenový orientační bod je 309,78 EUR k 9. 12. 2026 u odlišné varianty CRBFV3515ATUUC1. [Katalog IKO](https://www.vkloziska.cz/files/editor_source/PDF_katalogy/Dle_typu_loziska/Katalo_otoce_se_zkrizenymi_valecky.pdf#page=13) · [Cenový přehled 2RS](https://www.industek-kugellager.de/de-de/lager/walzlager/kreuzrollenlager/page/5/).

### Vliv bočního odsazení

Při svislé reakci 1,08 kN a předběžném bočním odsazení její přímky působení od středu opěry o 30, 50 nebo 70 mm odpovídá samotný příspěvek reakce ke klopnému momentu přibližně **32, 54 nebo 76 N·m**. Vztah je M = F × e. Při symetrické statické opoře na obou nohách jsou hodnoty pro jednu stranu přibližně poloviční. Odsazení jsou scénáře pro kontrolu zástavby. Skutečné klopné zatížení určí volné těleso sestavy, geometrie adaptéru, rozložení sil mezi opěry a dynamika. Pro výběr ložiska vyžádat dovolený kombinovaný radiální a axiální náklad s momentem a zkontrolovat protikusy i uložení.

## Předběžný kusovník stojanu s jedním AKE90-8

| Položka | Množství | Cenový podklad k 9. 12. 2026 |
|---|---:|---|
| AKE90-8 KV35 | 1 | 483,90 USD [CubeMars](https://www.cubemars.com/product/ake90-8-kv35-quasi-direct-drive-actuator.html) nebo 532,29 EUR včetně daně [RobotShop EU](https://eu.robotshop.com/products/cubemars-ake90-8-kv35-ri-series-frameless-inrunner-torque-motor) |
| Regulátor AK80-4830-1C-A4 | 1 | 175,89 EUR včetně daně u RobotShop EU, čeká na naskladnění. [RobotShop EU](https://eu.robotshop.com/products/cubemars-v10-pcb-ake-xl-size-compatible-w-ake90-8) |
| Izolované rozhraní USB–CAN pro počítač | 1 | PCAN-USB FD IPEH-004022, 278 EUR v ceníku výrobce 2026. Cena dodání do ČR otevřená. [Ceník PEAK](https://www.peak-system.com/produktcd/Catalogs/Pricelist.pdf#page=1) · [Český dodavatel EHL](https://ehl.cz/produkt/pcan-usb-fd/) |
| Zemic H3 100 kg + Papouch TE485 | po 1 | 3 234 Kč za snímač a 2 870 Kč bez DPH za převodník [Snímač](https://www.profivahy.cz/profi-vahy/eshop/3-1-Prislusenstvi-a-komponenty-vah/59-3-Tahove-snimace-typu-S) · [Převodník](https://papouch.com/mereni/tenzometry-hmotnost/) |
| Diferenciální sonda a osciloskop | po 1 | 7 290 Kč za kandidátní sondu, osciloskop dle vybavení laboratoře [Sonda](https://www.silcon.cz/micsig) |
| Zdroj a odvod brzdné energie | 1 řešení | Obousměrný zdroj nebo samostatný zdroj s brzdným modulem. Jde o alternativy. |
| Držák, zatěžovací rameno, opěra, kryt, záchyt a kabeláž | 1 sada | Otevřené do rozměrového ověření a volby pracovního cyklu. |

Tabulka odděluje zkušební vybavení od dílů budoucího čtyřosého exoskeletu. Ceny z různých měn a režimů DPH zatím nesčítat. Před finálním rozpočtem ověřit, které přístroje lze zapůjčit, a potvrdit české dodací ceny.

**Jednotná evropská kalkulace pohonů:** RobotShop EU zobrazuje AKE90-8 KV35, SKU RB-Cbe-76, za 532,29 EUR a odpovídající regulátor RB-Cbe-130 za 175,89 EUR. Dohromady **708,18 EUR za osu** nebo **2 832,72 EUR za čtyři osy**, podle zobrazených cen včetně daně a před dopravou. U obou položek byl stav čekání na naskladnění bez potvrzeného termínu. [Pohon](https://eu.robotshop.com/products/cubemars-ake90-8-kv35-ri-series-frameless-inrunner-torque-motor) · [Regulátor](https://eu.robotshop.com/products/cubemars-v10-pcb-ake-xl-size-compatible-w-ake90-8).

**Rám stojanu, český kandidát:** konstrukční profil ASKMT BR-10 45 × 90 mm s drážkou 10 mm. Prodejce uvádí momenty setrvačnosti 124,6 a 32,8 cm⁴ a cenu **1 704,89 Kč/m včetně DPH** při ověření 9. 12. 2026. Alternativa 3842990300 na eProfily má stejný vnější rozměr a cenu 1 375,40 Kč/m bez DPH. Shodná obálka nedokládá shodnou tuhost ani kompatibilní spojky. Pro stojan posoudit rám i kotvení podle maximální reakce, síly v záchytu a momentu. K délce profilů připočíst cenu řezů, spojek, kotevní desky a krytu. [ASKMT](https://www.askmt.com/profil-br-10-45x90/) · [eProfily](https://www.eprofily.cz/hlinikovy-konstrukcni-profil-45x90-s-drazkou-10-mm-990300/kat1035.html).

Při referenčním kurzu 24,45 Kč/EUR k 9. 12. 2026 vychází evropský pohon s regulátorem přibližně na **17 315 Kč za osu** a **69 260 Kč za čtyři osy**. Jde o přepočet zobrazených cen před dopravou. Skutečná platba se může lišit podle kurzu a daně v košíku. Částka pokrývá pohony a regulátory, další položky se vedou zvlášť. [Kurz k 9. 12. 2026](https://ratum.cz/kurzy-men/2026-12-09/).

Pro přesnou identifikaci v poptávce použít výrobní kód **AJD03010087** pro pohon a **AJT01010030** pro desku. Popis pohonu v nabídce RobotShop obsahuje i text „RI Series Frameless“, ale kód a popis sestavy uvádějí AKE90-8 KV35 s integrovanou převodovkou. Před nákupem porovnat kód, fotografii a rozsah dodávky. Alternativní ověřený evropský sklad pro tuto dvojici k 9. 12. 2026 nenalezen. [Pohon a kód výrobce](https://eu.robotshop.com/products/cubemars-ake90-8-kv35-ri-series-frameless-inrunner-torque-motor) · [Deska a kód výrobce](https://eu.robotshop.com/products/cubemars-v10-pcb-ake-xl-size-compatible-w-ake90-8).

### Předběžná geometrie stojanu

Datový list Zemic potvrzuje **M10 × 1,5** a délku těla **76,2 mm** u řady H3 100–150 kg. Pro dvě stejné hlavice SA 10 E vychází geometrická rozteč čepů `76,2 + 2 × 48 − e1 − e2` mm, kde `e1` a `e2` jsou skutečné délky zašroubování. Hodnota 172,2 mm je součet před zašroubováním. Teprve podle ověřené hloubky závitu, požadavků na záběr a zajištění se stanoví poloha obou vidlic v Blenderu. Výrobce nabízí také STEP rodiny H3. [Datový list Zemic](https://www.zemiceurope.com/media/Documentation/H3_Datasheet_FR.pdf#page=3) · [Produkt a CAD podklady](https://www.zemiceurope.com/en/industries/sectors/weighing-machinery/s-type-load-cells/h3).

**Kontrola současné zástavby:** rameno má připojovací bod při X = 0 mm a pravý sloupek má vnitřní hranu při X = 150 mm. Vodorovná rozteč čepů 150 mm leží uvnitř teoretického rozsahu, konkrétně odpovídá součtu zašroubování 22,2 mm. Skutečné čepy mohou ležet jinde podle tvaru vidlic. V rovině Y má zatěžovací člen souřadnici 25 mm, přední hrana sloupku je na 70 mm. Pevná vidlice tedy potřebuje překlenout nejméně 45 mm předozadního rozdílu. Síla 432 N na tomto rameni představuje přibližně 19,4 N·m místního klopného momentu do držáku. Tento příspěvek má vstoupit do návrhu spojů a kotvení. Současná poloha obálky snímače v Blenderu je pracovní a koncovky nejsou osazeny.

**Koncovky snímače:** pracovní kandidát je [SKF SA 10 E](https://www.proprumysl.cz/skf-sa-10-e-kloubova-hlavice/) s vnějším pravým závitem M10 × 1,5, okem Ø10 mm, hlavou Ø30 mm a vzdáleností konce dříku od středu oka 48 mm. Česká nabídka uváděla **709,95 Kč s DPH za kus**, tedy **1 419,90 Kč za pár** při kontrole 9. 12. 2026. Kloubové koncovky mají přenášet sílu ve směru osy snímače a omezit zavlečení ohybu. Před modelováním vidlic potvrdit stoupání a hloubku závitu obou konců konkrétního Zemic H3, délku zašroubování, výslednou rozteč čepů a přípustné síly sestavy. [Rozměry a stoupání závitu](https://www.ikh.fi/en/rod-end-m10x1-5-male-right-thread-skf-skfsa10e).

V [Blenderu](../design/studie/stojan-ake90-8.blend) jsou pracovní osy obou čepů vyznačené v rozteči 150 mm a snímač je vycentrovaný mezi nimi. Značky určují referenční body pro návrh vidlic. Výrobný rozměr se stanoví po ověření hloubky závitu a montážního záběru.

Kontrola výkresu Zemic Rev10 rozlišuje šířku těla W1 = 19,0 mm a celkovou šířku W = 22,4 mm. Obálka v Blenderu používá celkových 22,4 mm. Vývod kabelu potřebuje další prostor pro ohyb. Kóta H1 = 15,3 mm označuje výšku části těla a nelze ji použít jako doloženou hloubku závitu. [Výkres Zemic Rev10, str. 3](https://www.zemiceurope.com/media/Documentation/H3_Datasheet.pdf#page=3).

Pro zástavbovou studii počítat se dvěma vzpěrami délky 450 mm, dvojicí základových profilů po 500 mm a příčníkem 300 mm. Celková délka 2,20 m vychází při jednotkové ceně ASKMT přibližně na **3 751 Kč včetně DPH** za samotné profily. Rozměry jsou pracovní a nezahrnují překrytí, řezné ztráty, kotevní desku ani spojky.

Kontrolní výpočet izolovaného konzolového profilu délky 450 mm s příčnou silou 432 N na konci, předpokládaným modulem pružnosti 70 GPa a katalogovým momentem setrvačnosti 32,8 cm⁴ dává průhyb přibližně **0,57 mm**. Při orientaci silnější osou (124,6 cm⁴) přibližně **0,15 mm**. Výpočet slouží k porovnání orientace profilu. Celkový průhyb a natočení stojanu zahrnou spoje, kotvení a držák motoru. Pro návrh zkontrolovat zvlášť sílu na snímači a opačnou reakci na držáku, největší moment a zatížení při zásahu mechanického záchytu.

### Oddělení statické a pohybové zkoušky

Zástavba s krátkým přímým tahem přes Zemic H3 je přípravek pro **statické měření momentu** při daném úhlu a téměř nulovém pohybu ramene. Pevně připojený snímač uzavírá silovou smyčku do rámu. Pohybový cyklus o 90° vyžaduje samostatný přípravek s řízeným zatížením a volným rozsahem chodu.

Záchyt dimenzovat pro konkrétní zátěž a dráhu po odpojení. Podklady pro jeho výpočet jsou hmotnost a těžiště pohyblivých částí, jejich rychlost v okamžiku odpojení a dráha zastavení. Energie celého pracovního cyklu uvedená níže se používá pro odhad energie motoru a brzdného obvodu. Pro záchyt je relevantní energie, kterou pohyblivé části skutečně předají během havarijního zastavení. Funkci krytu a záchytu ověřit bez člověka ještě před zatíženým pohybem.

## Baterie pro čtyři osy

Pro přímé napájení zvažovat hotový **12S Li-ion akumulátor s BMS**. U článků s nominálním napětím 3,6 V a nabíjecím limitem 4,2 V vychází 43,2 V nominálně a 50,4 V při plném nabití. Do stropu regulátoru 52 V zbývá u plně nabitého akumulátoru jen 1,6 V. Kompatibilitu při brzdění a případném odpojení BMS musí potvrdit měření a návrh ochrany sběrnice. Běžný 13S Li-ion s plným nabitím na 54,6 V překračuje limit pro přímé připojení. [Příklad specifikace Li-ion článku Panasonic](https://actec.dk/media/wysiwyg/Actec/PDF/NCR-18650.pdf#page=1) · [Limity regulátoru](https://www.cubemars.com/data/cms/202607/ak80-4830-1c-a4-driver-installation-instructions.pdf#page=5).

První zkoušky na stojanu provést se zdrojem s proudovým omezením a ověřeným způsobem zachycení energie při brzdění. Zaznamenat průměrný a špičkový DC příkon během reprezentativních cyklů a souběh více kloubů. Z příkonu a cílové výdrže odvodit potřebné Wh, z naměřených proudů zvolit BMS, jištění, konektory a kabeláž. Například 200 W v průměru po dobu 1 hodiny znamená 200 Wh odebraných z baterie před rezervou. Jde o příklad výpočtu. Konkrétní model baterie a cena zůstávají otevřené.

### Co změřit na stojanu

**Konfigurace regulátoru:** CubeMars odkazuje z nabídky AKE90-8 na **RUBIK LINK V3.0**, USB–sériový převodník za **21,90 USD** při ověření 9. 12. 2026. S CubeMars Tool V3 slouží např. pro nastavení CAN ID a kalibraci enkodéru. Produktový seznam převodníku AKE90-8 výslovně nevyjmenovává, proto před nákupem potvrdit kombinaci s AK80-4830-1C-A4 a odpovídajícím firmwarem. PCAN slouží samostatně pro provozní sběrnici CAN. [Příslušenství AKE90-8](https://www.cubemars.com/product/ake90-8-kv35-quasi-direct-drive-actuator.html) · [RUBIK LINK V3.0](https://www.cubemars.com/product/rubik-link-v-3-0.html).

[Místní návod PCAN-USB FD](navody/pcan-usb-fd-manual.pdf) popisuje připojení v kapitole 4, test komunikace v kapitole 6 a rozhraní PCAN-Basic v kapitole 7. Při prvním testu zaznamenat přesnou verzi ovladače, režim klasického CAN, datový tok a výsledky kontroly chyb sběrnice. Ověření komunikace provést před povolením momentu.

**Kabel CAN pro laboratorní sestavu:** PCAN má na D-sub pin 2 pro CAN_L a pin 7 pro CAN_H. Na čtyřpinovém konektoru CubeMars jsou podle instalačního návodu CAN_L na pinech 1 a 4 a CAN_H na pinech 2 a 3. Před zapojením ověřit číslování na konkrétním konektoru a spojit stejně označené signály krouceným párem. Volitelný napájecí pin 1 PCAN ponechat nepřipojený. Vysokorychlostní CAN vyžaduje 120 Ω na obou fyzických koncích. PCAN-USB FD má interní terminaci z výroby vypnutou. Terminaci na straně regulátoru ověřit na konkrétní desce, než se přidá externí odpor. [PCAN, kapitola 4](https://ehl.cz/wp-content/uploads/2026/02/PCAN-USB-FD_UserMan_eng.pdf) · [CubeMars, str. 7–8](navody/ake90-8-instalace-regulatoru.pdf#page=7).

Pro laboratorní ovládání lze použít galvanicky oddělené PCAN-USB FD v režimu **klasického CAN s 1 Mbit/s** podle návodu CubeMars. Adaptér je kandidát na fyzické rozhraní. Před oživením ověřit kabel mezi konektorem D-sub a deskou, zakončení sběrnice a kompatibilitu zvoleného programu. Pro příkazy z vlastního programu použít protokol CubeMars a rozhraní PCAN-Basic. USB–RS485 pro TE485 je samostatný převodník. [PEAK](https://www.peak-system.com/products/hardware/external-pc-interfaces/pcan-usb-fd/) · [Návod CubeMars](navody/ake90-8-instalace-regulatoru.pdf#page=8).

Pro vyhodnocení bezpečné napěťové rezervy porovnat s mezí 52 V horní hranici výsledku včetně nejistoty měření. Samotná odchylka ±1 % uvedená v aktuálním [návodu sondy DP10007](navody/micsig-dp-manual.pdf#page=2) znamená kolem 0,5 V v okolí 50 V. Připočítat nejistotu osciloskopu a ověřit použitý rozsah a revizi sondy. Ukládat průběh i nastavení sondy, časové základny a triggeru, aby výsledek šel zopakovat.

**Zachycení napěťových špiček:** kandidát Micsig DP10007 má při útlumu 10× diferenciální rozsah 70 V špičkově a šířku pásma 100 MHz. Připojit k osciloskopu a měřit přímo mezi póly DC vstupu regulátoru. Při výběru rozsahu a vyhodnocení maxima zahrnout přesnost sondy i osciloskopu, zejména když je očekávaná hodnota blízko 52 V. Pomalý záznam z Modbusu časové špičky nepokrývá. Český prodejce zobrazoval 7 290 Kč k 9. 12. 2026. [Manuál Micsig, str. 2](https://www.micsig.com/uploads/High%20Voltage%20Differential%20Probe%20DP%20Series%20User%20Manual.pdf#page=2) · [Česká nabídka](https://www.silcon.cz/micsig).

**Záznam a kalibrace:** TE485 připojit k počítači přes USB–RS485. Pro jednotný protokol s měřením zvolit Modbus RTU podle [místního návodu](navody/papouch-te485-datovy-list.pdf). Rozhraní regulátoru CubeMars zůstává samostatně na CAN. Časovat oba proudy dat monotónními hodinami počítače a v logu uchovat surový údaj síly i kalibrovanou hodnotu. Nejdřív změřit nulu na odlehčeném namontovaném přípravku. Poté použít známé síly v postupných bodech zamýšleného pracovního rozsahu, ověřit čtení v tahu a tlaku a zopakovat nulový bod po odlehčení. Moment určit z naměřené síly a skutečné kolmé páky. Při změně úhlu páky přepočítat kolmou vzdálenost.

**Převodník síly pro pomalé zkoušky:** český Papouch TE485 budí čtyřvodičový můstek 5 V, přijímá bipolární signál a komunikuje přes RS485 (Modbus RTU nebo Spinel). Výchozí rozsah ±10 mV při 5 V odpovídá 2 mV/V, což sedí na jmenovitý výstup Zemic H3. Pro kalibraci a rezervu při vyšším signálu je dostupný rozsah 3 mV/V. Napájení převodníku vyžaduje samostatných 8–30 V DC. Režim 50 vzorků/s je kandidátem pro pomalé cykly a statické měření momentu. Pro krátké rázy a špičky DC napětí použít rychlejší samostatné měření. Cena 2 870 Kč bez DPH dle českého výrobce k 9. 12. 2026. [TE485 a cena](https://papouch.com/mereni/tenzometry-hmotnost/) · [Datový list](https://cdn.en.papouch.com/data/user-content/products/TE485/20241112/te485-datasheet_en.pdf#page=7).

**Měření statického momentu jedné osy.** Kandidát je tahový/tlakový tenzometr **Zemic H3-C3-100KG-3B**, jmenovitě přibližně 981 N, rozměry 50,8 × 19 × 76,2 mm, závit M10 × 1,5 a citlivost kolem 2 mV/V. Pro 108 N·m dává kolmé rameno 250 mm sílu 432 N. Moment se vypočítá z naměřené síly a kolmé vzdálenosti osy od přímky síly. Při návrhu přípravku ověřit kalibraci, rozsah při špičkách, souosost bez bočního namáhání a mechanickou únosnost uchycení. Tento snímač je určen pro měření přípravku, zajištění závaží řešit samostatně. Český prodejce uváděl 3 234 Kč za H3 100 kg k 9. 12. 2026. Potvrdit přesný suffix a doplnit mostový zesilovač. [Specifikace varianty](https://cz.wiautomation.com/zemic/general-automation/other/h3c3100kg3b) · [Česká nabídka](https://www.profivahy.cz/profi-vahy/eshop/3-1-Prislusenstvi-a-komponenty-vah/59-3-Tahove-snimace-typu-S).

**Odhad energie zkušebního cyklu.** Pro řízený pohyb o 90° při konstantním momentu 30, 55 a 108 N·m vychází práce na výstupu asi 47, 86 a 170 J. Při 10 ot/min trvá každý pohyb 1,5 s a mechanický výkon v těchto bodech je přibližně 31, 58 a 113 W. Při kontrolovaném sestupu může část energie téct zpět do sběrnice. O vhodnosti brzdného odporu rozhodne energie jednoho pulzu, teplota, interval opakování a špičkový proud. Tyto hodnoty jsou scénáře k výpočtu a porovnání měření. Zejména bod 108 N·m předpokládá předchozí ověření povolené délky špičky a mechaniky stojanu. Elektrický příkon ani proud při držení polohy z této tabulky odvodit nelze.

Pro levnou první zkoušku jedné osy lze porovnat zdroj **Siglent SPS5051X** s mezemi 50 V, 10 A a 180 W. Při 48 V odpovídá výkonové mezi **3,75 A DC**, což omezuje rozsah zkoušky na oživení nebo nízké zatížení podle skutečného odběru. Absorpce brzdné energie se řeší samostatně. V katalogu je také **SPS5081X**, 80 V, 15 A a 360 W, tedy nejvýše **7,5 A při 48 V**. U modelu s vyšším napěťovým rozsahem je nutné ověřit nezávislou ochranu před překročením vstupního limitu pohonu při chybě nastavení. Cenu a českou dostupnost těchto dvou konkrétních modelů zatím nemáme potvrzenou. [Katalog Siglent](https://siglentna.com/wp-content/uploads/dlm_uploads/2026/05/Siglent-time-domain-products-catalog-2026-04.pdf#page=85).

**Levnější varianta pro prověření:** ODrive Regen Clamp přesměruje energii do brzdného odporu. Výrobce uvádí pracovní rozsah 12–58 V a omezení nárůstu na 2,5 V vůči vstupnímu napětí. Při regulovaném vstupu 48 V tak katalogově vychází 50,5 V, což nechává 1,5 V do maxima CubeMars. Je třeba zahrnout toleranci zdroje, lokální špičky a zatížitelnost odporu. Při plně nabitém 12S bloku by stejný výpočet dal **52,9 V**, takže tato kombinace limit 52 V sama nezaručuje. Evropská stránka uváděla 89 EUR k 9. 12. 2026 a nabízela upozornění na naskladnění. Přibalený odpor 2 Ω / 50 W je výchozí příslušenství, jeho vhodnost určí energie a střída zkoušky. [ODrive Europe](https://eu.odriverobotics.com/shop/odrive-regen-clamp) · [Parametry ODrive](https://shop.odriverobotics.com/products/odrive-regeneration-clamp).

**Referenční laboratorní zdroj:** obousměrný EA-PSB 10060-60 2U má rozsah 0–60 V, maximální proud 60 A a výkonovou mez 1 500 W. Při 48 V odpovídá výkonové mezi přibližně 31 A, takže maximální proud a napětí nelze uvažovat současně. Umí přijímat energii při brzdění. Cena v evropské nabídce k 9. 12. 2026 byla 4 790 EUR bez DPH. Vzhledem k ceně prověřit zapůjčení nebo využití vybavené laboratoře. Před zkouškou nastavit omezení podle motoru, regulátoru a kabeláže, ověřit zachycení přepětí pod hranicí 52 V a začít s jednou osou. [Nabídka a specifikace](https://eleshop.eu/catalog/product/view/id/6124/s/ea-psb-10060-60-bi-directional-power-supply/category/60/).

Zaznamenávat čas, napětí na vstupu regulátoru, obousměrný proud DC sběrnice, úhel, rychlost, zatěžovací moment a teplotu pohonu a desky. Pro krátká přepětí použít samostatné měření napětí u vstupu regulátoru s dostatečnou šířkou pásma. Proud se znaménkem plus znamená odběr, mínus vracení energie do sběrnice.

Pro každý cyklus vyhodnotit energii odebranou ze zdroje, energii vracenou při sestupu, maximální napětí a nejvyšší proud v obou směrech. Pro kapacitu baterie počítat první odhad z odebrané energie bez zápočtu rekuperace. Nabíjecí proud a napěťovou rezervu posoudit zvlášť, zejména při plné baterii. Zkouška jednoho kloubu dodá profil jednoho pohonu. Odběr čtyř os ověřit při souběhu pohybů.

Před zatíženou zkouškou ověřit schopnost zdroje či ochranného obvodu přijmout energii při brzdění a funkci mechanického záchytu ramen při odpojení. Podklady pro výběr měřidel a zdroje navázat na [limity regulátoru](https://www.cubemars.com/data/cms/202607/ak80-4830-1c-a4-driver-installation-instructions.pdf#page=5).
