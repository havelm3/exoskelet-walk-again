# Patní misky EU 47 · revize 0.2.0

Boční stojina teď vyrůstá přímo z lemu patní misky a plynule se rozšiřuje do dosedací příruby. Ke kotníkové vidlici ji přitahují dva zápustné šrouby M4. Do stojiny zároveň zapadá samostatně tvarovaný smykový klíč vidlice. Na levém i pravém chodidle je spoj přístupný zvenku. Po vyjmutí měkké stélky je vnitřek misky hladký. [Otevřít Blender](patni-misky-eu47.blend) · [Detail před a po](uchyceni-pred-po.png)

## Co bylo vidět na původním snímku

Revize 0.1.0 již měla u obou šroubů kontakt přírub. Viditelná tmavá spára patřila ke schodu pod horní destičkou a volnému prostoru vedle dlouhého šikmého ramene. V řezu 32 mm před osou kotníku a 4 mm pod ní byla mezera 1,814 mm. Nový spoj v témže řezu dosedá po šířce. Otevřený prostor u pohyblivého čepu umožňuje pohyb výsuvné lišty. [Původní snímek uživatele](reference-uchyceni.png) · [Výchozí studie](../0.1.0/README.md)

| Změřeno na uložených sítích | 0.1.0 | 0.2.0 |
|---|---:|---:|
| Skutečný geometrický překryv rovných dosedacích ploch | 290,27 mm² | 308,32 mm² |
| Mezera ve srovnávacím řezu pod čelem | 1,814 mm | 0,000 mm |
| Předsazení přední hrany vidlice před osou kotníku | 46,0 mm | 37,9 mm |
| Poloha čela hlavy vůči vnější ploše vidlice | vyčnívá 3,80 mm | zapuštěno 0,22 mm |
| Celková délka modelu šroubu | 15,15 mm | 11,98 mm |
| Hloubka špičky za společnou rovinou přírub | 5,85 mm | 6,70 mm |
| Rezerva mezi špičkou a dnem slepého otvoru | 0,35 mm | 0,80 mm |
| Materiál za dnem slepého otvoru v ose šroubu | 1,00 mm | 1,75 mm |

Rozteč šroubů je 12 mm. Model předpokládá přibližně dvanáctimilimetrový zápustný šroub M4 se zahrnutou hlavou a kovovou závitovou oblast stojiny. Vnitřní závit představuje montážní obálka o průměru 4,14 mm. Hloubka špičky není totožná s využitelnou délkou plného závitu. Před výběrem spojovacího materiálu je potřeba ověřit konkrétní šroub, tvar dna a výběh závitu, toleranci zahloubení a vytržení závitu.

## Jak se spoj opírá a rozebírá

Navržená dráha zatížení vede z pevné misky širokým kořenem stojiny do příruby a odtud přes vidlici a společný čep do výsuvné lišty. Šrouby přitahují příruby k sobě. Při bočním posuvu po vyčerpání konstrukční vůle zachytí smyk zaoblený klíč. Vystupuje 2,20 mm do kapsy hluboké 2,55 mm. Mezi jeho boky a kapsou je nominálně 0,20 mm, u dna 0,35 mm. Rozdělení zatížení mezi tření, klíč a šrouby závisí na předpětí a deformaci. Udávaný překryv ploch vyjadřuje geometrii bez zatížení.

V Blenderu nastavte **EU47 | ovládání rozebrání → Rozpad** od 0 do 1. Oba šrouby se vysunou ven, měkká stélka se zvedne a miska se nejprve posune stranově. Ve chvíli, kdy začne klesat, je od vidlice odsunuta o 5,14 mm a klíč dlouhý 2,20 mm je již mimo kapsu. Po úplném rozebrání je vzdálenost skořepiny od vidlice přibližně 13,80 mm. Servis byl zkontrolován na 14 polohách obou zrcadlených mechanismů včetně zasunutého a právě uvolňovaného klíče.

## Vůle v pohybu

Znovuotevřená sestava prošla intervalovou kontrolou celého úhlu kotníku −10° až +10° ve všech pěti výškách s krokem 8 mm. Konzervativní dolní mez od výsuvné lišty a jejího pouzdra činí **0,50 mm pro vidlici**. Pro misku se stojinou je dolní mez vůči liště, pouzdru, čepu a jeho hlavám **0,73 mm**. Pro bližší ze zápustných šroubů je dolní mez 1,46 mm. Obě chodidla byla ověřena jako zrcadlový pár kolem projektové roviny X = 4 mm.

Vůči lidskou nohou nezatíženému modelovému límci vychází konzervativní dolní mez 1,65 mm vně a 1,09 mm uvnitř. Pružná stélka dál dosedá na misku na všech 4 935 kontrolovaných vrcholech. Obě chodidla jsou bez senzorů. Ověření porovnává 183 sledovaných objektů zbývající elektroinstalace a pánevní sestavy s předchozí studií.

Pro konkrétní botu je třeba změřit límec a dostupnost obou šroubů nástrojem. Studie neověřuje tlak na nohu, skutečnou kontaktní plochu při zatížení, únosnost, tuhost ani únavu misky a její stojiny. Zatěžovací ověření patří na přípravek bez člověka.

## Soubory a reprodukce

Ověřeno 11. 12. 2026 v Blenderu 5.2. Spusťte z tohoto adresáře postupně `blender -b --python-exit-code 1 -P model.py` a `blender -b --python-exit-code 1 -P overeni.py`. Detail vykreslí `blender -b -P nahled.py` a zkompletuje `python nahled.py` s Pillow. V tisku nebo při přenosu zachovejte relativní umístění projektové knihovny motoru. Hlavní sestava, výchozí revize 0.1.0 i její dvě předchozí studie byly zkontrolovány proti původním otiskům SHA-256. [Generátor](model.py) · [Měřicí skript](overeni.py) · [Výsledky včetně otisků a jednotlivých poloh](mereni.json) · [Zdroj náhledu](nahled.py)
