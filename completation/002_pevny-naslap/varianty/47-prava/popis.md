# 002 / 47-prava · Pevný nášlap se stojinou

**Varianta EU 47, pravá X+, návrh 0.1.0, vydáno 11. 12. 2026.** Pevný jednodílný nášlap uvnitř obuvi má na vnější straně integrovanou stojinu ke kotníkové vidlici. Model zachovává geometrii schválenou v prostorové studii 0.6.0 a při umístění do lokálního počátku pasivního kotníku přebírá původní montážní polohu. [Samostatný Blender](model.blend) · [Kótovaný dvoulistový výkres A3](vykres.pdf) · [Obrázek skutečné zástavby v pracovní sestavě](umisteni.png)

| Rozměr či rozhraní | Nominální hodnota |
|---|---:|
| Délka × šířka × výška | 316 × 108 × 53,2 mm |
| Základní ploška, svislá tloušťka mimo stojinu | 2,40 mm |
| Čelo stojiny v soustavě této varianty | X −6,50 mm |
| Dvě osy M4 v soustavě kotníku | Y −20 / −32 mm, Z +4 mm |
| Příruba a otvor pro smykový klíč | Vnější 23,40 × 15,70 mm, kapsa 7,40 × 3,40 × 2,55 mm |
| Slepé dutiny původního CAD | 2× Ø4,14 × 7,50 mm, za dnem zbývá 1,75 mm |

Špička míří k −Y a Z roste vzhůru. Stélka a šrouby patří k odděleným komponentám. Na čelo dosedá vidlice s klíčem zasunutým 2,20 mm do kapsy. Nominální hloubková rezerva klíče je 0,35 mm; boční rezerva 0,20 mm na každé straně. Předchozí geometrické ověření dalo překryv dosedacích ploch 308,32 mm² a minimální konzervativní odstup misky od okolních tuhých částí 0,73 mm při otáčení kotníku −10° až +10° v pěti výškách lišty. [Zdrojová konfigurace 0.2.0](../../../../cast_study/patni-misky-eu47/0.2.0/README.md)

Pro rozměrový vzorek je navrženo SLS PA12. Bez vnějších tištěných podpor lze zhotovit bočně vybočující čelo a vrátit samostatnou stélku na plynulou základnu. Odprášit slepé otvory, zkontrolovat rovinnost a porovnat protikus. SLS vzorek obsahuje hladké dutiny pro kontrolu prostoru. Pro nosnou funkci chybí závitové rozhraní, mechanické zkoušky a schválená tolerance. [Výrobní revize 0.1.0.1](../../manufactory/varianty/47-prava/0.1.0.1/posouzeni.md)

Studie 0.6.0 ověřila průchod skrz místní bočnici s oknem 55 × 53 mm při usazení −4/0/+4 mm. U nominální boty ve studii 0.5.0 zasahuje špička na měřené podélné ose až 2,0 mm přes vnější běhoun. Zda existuje dost prostoru až ke skutečné stélce, kolik povolí límec při vyjmutí a jaké bude rozložení tlaku, zůstává otevřené. V hlavním modelu je dosavadní chodidlová sestava. [Studie 0.5.0](../../../../cast_study/patni-misky-eu47/0.5.0/README.md) · [Studie 0.6.0](../../../../cast_study/patni-misky-eu47/0.6.0/README.md) · [Plán ověření](zatezovy-test.md) · [Digitální kontrola a kontrolní součty](kontrola.json)
