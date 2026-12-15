# Patní misky EU 47 · stojina přímo na ose kotníku

Na obou nohách vede stojina od pevného nášlapu přes límec neporušené boty přímo k původnímu čepu. Na vnější straně stojiny je jedno zesílené oko s vyměnitelným kluzným pouzdrem. Odpadá dosavadní boční vidlice, závitová příruba se smykovým klíčem i dvojice šroubů M4. U původního mezikusu pronikal dolní vnitřní roh do digitální paty o 3,15 a 3,23 mm. Nové rameno a oko vykazují na obou stranách nulový průnik s nezměněným STL boty. [Blender](primy-kotnik.blend) · [Před a po, demontáž a průřez osou](primy-kotnik-pred-po.png) · [Původní mezikus z požadavku](puvodni-mezikus.png)

## Jak je čep uložen

| Část | Nominální geometrie ve studii |
|---|---|
| Nášlap a stojina | Jedna souvislá uzavřená síť. Původní půdorys délky 316 mm a spodní plocha zůstávají zachované. Stojina nahoře přechází do oka o vnějším průměru 21 mm a tloušťce 5 mm. |
| Oko a kluzné pouzdro | Otvor Ø10 mm, pouzdro Ø10/8,10 mm. Vnitřní příruba Ø13,4 mm se při axiálním zatížení může opřít o širokou vnější plochu lišty. Vnější konec pouzdra vystupuje 0,12 mm nad oko. Geometrie vyjadřuje jmenovitý rozměr uložení. |
| Osazený čep | Hladká pracovní část Ø8 × 6,25 mm, vnější hlava Ø13 mm s vnitřním šestihranem 4 mm. Rameno čepu dosedá na pevnou závitovou vložku. Kluznému pouzdru zbývá nominální radiální vůle 0,05 mm a celková axiální vůle 0,35 mm. |
| Vnitřní uložení v liště | Původní 7mm výsuvná lišta si ponechává střed a otvor Ø8,2 mm. Nové je pouze vnitřní šestihranné zahloubení hluboké 1,74 mm. Tvarová hlava vložky M6 je zapuštěna o 0,11 mm, špička zašroubovaného čepu o dalších 0,59 mm vůči vnitřnímu čelu vložky. |
| Měkká stélka | Snímatelná měkká vrstva má u kořene stojiny zaoblený výřez otevřený k bočnímu okraji. Nejbližší naměřená vzdálenost stélky od stojiny je 1,80 mm. Pevná spodní plocha pod chodidlem nemá žádný nový otvor ani spojovací prvek. |

Vložka M6 přenáší utahovací moment přes šestihrannou hlavu do lišty. Její válcová část má v CAD průměr 8,21 mm pro nominální přesah 0,01 mm v otvoru lišty. Předpokládané zalisování ji drží i při vysunutém čepu. Materiál, předpis lícování a skutečná síla potřebná k vytlačení vložky dosud nejsou stanoveny. Šroubový závit je v sestavě modelovaný montážní obálkou.

## Rozpad a počet dílů

Na vybraném objektu **Přímý kotník | řez a demontáž** přepíná vlastnost **Řez obuvi** plnou botu a pohled do paty. Ovladač **Demontáž čepu** nejprve posune čep o 34 mm ven. Potom klesne celý nášlap s botou, stojinou a jejím pouzdrem o 46 mm. Závitová vložka zůstává v liště a přístup ke šroubu je pouze z vnější strany. Ovladač ukazuje posuv po povolení závitu. Prostor pro ruku a konkrétní nástroj vyžaduje kontrolu na skutečném výrobku.

| Počítané pevné CAD díly jedné nohy | 0.3.0, trasa přes límec | 0.4.0 |
|---|---:|---:|
| Nášlap a přechod ke kloubu | 4 — miska, stojina, závitová příruba, vidlice | 1 — miska se stojinou a okem |
| Šrouby boční příruby | 2 | 0 |
| Čep a jeho uložení | 3 — čep a dvě samostatně modelovaná zakončení | 3 — osazený čep, vložka M6, kluzné pouzdro |
| **Celkem** | **9** | **4** |

Rozdíl je pět pevných CAD objektů na nohu, deset v páru. Obuv, měkká stélka, sdílená výsuvná lišta a její aretace jsou z počtu vyloučeny. Počet skutečných výrobních operací závisí na zvolené technologii nosné misky a stojiny.

## Co prošlo digitální kontrolou

| Test na znovuotevřeném Blenderu | X+ | X− |
|---|---:|---:|
| Křížení trojúhelníků nosné stojiny a oka s neporušenou botou | 0 | 0 |
| Nejbližší naměřený odstup stojiny včetně oka od boty, metoda vrchol–plocha | 2,03 mm | 2,14 mm |
| Odstup čepu od boty v neutrálu stejnou metodou | 5,24 mm | 5,13 mm |
| Pohyb kotníku −10° až +10° po 1°, pět poloh vysunutí po 8 mm | 105 poloh | 105 poloh |
| Demontáž čepu a spuštění nášlapu v neutrálu | 27 poloh | 27 poloh |

Poloha středu čepu se proti původnímu středu odchýlila nejvýše o 0,00002 mm vlivem numerické přesnosti. V kontrolovaných polohách nebyl nalezen průnik nového ramene s lištou, jejím pouzdrem, čepem ani vložkou. Ve stejných polohách se kontrolovala také bota proti liště, pouzdru, čepu a vložce. Čep a pouzdro byly přeměřeny i radiálními řezy. Geometrický kontakt nalisované vložky s lištou a kluzného pouzdra s okem je součástí navrženého uložení. Výsledky platí pro sítě v testovaných úhlech a stavech. [Úplná měření obou nohou](mereni.json)

Původní problém samotné vidlice byl odstraněn. U společného nášlapu se stále objevují stejné střety s vyplněnou přední částí STL jako v 0.3.0. Na základě tohoto podkladu nelze potvrdit usazení celého nášlapu. Měřítko boty vychází z odhadu 340 mm vnější délky, nikoliv ze zaměření obuvi EU 47. Délku stélky, šířku paty a prostoru u stojiny i skutečnou výšku límce je nutné změřit na skutečné botě. [Podklady a řezy obuvi](../0.3.0/README.md)

Při jednostranném uložení působí radiální zatížení v oku vně střední roviny lišty. Střed oka má v modelu příčné odsazení 6,95 mm. Změna původního dvojstřižného uložení vyžaduje výpočet a zkoušku ohybu čepu, otlačení pouzdra, závitu, zachycení vložky v zeslabené liště a únavy kořene stojiny na stolním přípravku bez člověka. Měření CAD o únosnosti nebo individuálním komfortu nerozhoduje.

## Verze, zdroje, reprodukce

- Výchozí [studie 0.3.0](../0.3.0/bota-a-bocni-uchyceni.blend), SHA-256 `53C18CF71B87AA22AB027BF0718F702376826B51DE51F54B5BF542998041103D`. Hlavní [životní sestava](../../../design/hlavni-model/osazena-strana.blend) má původní SHA-256 `FC02590C1718942B1A1F0EDF4CA1B76BDFC56373FD4B540E9644AA4B32F0CF92`.
- Obrys článku 001 / 47 vychází z revize 0.1.0 přes studijní nášlap EU 47. Nová integrovaná stojina s okem, modifikovaná stélka a lišta, pouzdro, závitová vložka a osazený čep jsou studijní díly 0.4.0 bez katalogových čísel. Vybraná konfigurace používá obě úplné sítě ze [vstupního STL](../../../design/dily/Nike_Air_Max_95_Sneakers.stl). Geometrie obou bot je proti 0.3.0 shodná.
- Ověřeno 11. 12. 2026 v Blenderu 5.2. Z adresáře revize spusťte `blender -b --python-exit-code 1 -P model.py`, potom stejným způsobem `overeni.py` a `nahled.py`. Náhled sestaví `python nahled.py` s NumPy a Pillow. [Generátor](model.py) · [Geometrická kontrola](overeni.py) · [Zdroj náhledu](nahled.py)
