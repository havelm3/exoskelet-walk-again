# Šrouby kolenního ložiska ART024 · studie 0.2.0

[Otevřít montážní Blender se všemi 32 šrouby](../../../completation/sestava-002-holen-s08/0.2.0/sestava.blend) · [porovnání obou rastrů](rastry.png) · [aktualizované karty a kótované výkresy](../../../completation/024_upevneni-krouzku-a-unasece-m5/README.md) · [předchozí rozpad](../0.1.0/README.md).

Pasivní koleno P001 používá stejné radiální a axiální rozhraní IKO CRBF5515ATUU jako zdrojová S08. V předchozím rozpadu byly na dvou montážních kružnicích pouze hlavy. Tato revize osazuje celistvé šrouby s viditelným pravotočivým závitem M5 × 0,8. Počet pozic a ostatní součástky zůstávají stejné.

| Kružnice | Šroub | Spoj | Pod hlavou k závitu [mm] | Zasunutí [mm] | Rezerva [mm] | Podklady |
|---|---|---|---:|---:|---:|---|
| Ø65 | M5 × 12 | unášeč → vnitřní kroužek IKO | 2,8 | 9,2 | 5,8 | [Blender](../../../completation/024_upevneni-krouzku-a-unasece-m5/varianty/vnitrni-m5x12/model.blend) · [PDF](../../../completation/024_upevneni-krouzku-a-unasece-m5/varianty/vnitrni-m5x12/vykres.pdf) · [karta](../../../completation/024_upevneni-krouzku-a-unasece-m5/varianty/vnitrni-m5x12/popis.md) |
| Ø105 | M5 × 16 | vnější kroužek IKO → pevný nosič | 9,6 | 6,4 | 2,6 | [Blender](../../../completation/024_upevneni-krouzku-a-unasece-m5/varianty/vnejsi-m5x16/model.blend) · [PDF](../../../completation/024_upevneni-krouzku-a-unasece-m5/varianty/vnejsi-m5x16/vykres.pdf) · [karta](../../../completation/024_upevneni-krouzku-a-unasece-m5/varianty/vnejsi-m5x16/popis.md) |

## Proč jsou délky různé

Lokální souřadnice u je v milimetrech podél osy kolena, kladně od těla ven i na levém koleni. Hlavy obou variant jsou uvnitř na tělové straně. Při měření vyšlo všech osm dvojic pozic na každé noze shodně.

- **Ø65, pohyblivá strana.** Hlava sedí na u = 11,2 v unášeči ART013. Zůstatek materiálu pod hlavou do čela ložiska u = 14 je 2,8 mm. Katalogové vnitřní M5 ve skutečném modelu představuje průchozí hladké jádro Ø4,2 od u14 do u29. Šroub M5×12 končí na u23,2. Osový přesah do oblasti závitu je 9,2 mm a po výstupní čelo zbývá 5,8 mm. Hlava je o 0,2 mm zapuštěná za tělovým čelem unášeče.
- **Ø105, pevná strana.** Vnější kroužek ložiska začíná na u14, má sílu 15 mm a osazení Ø9,5 do hloubky 5,4 mm. Hlava tedy sedí na u19,4. Šroub projde skrz Ø5,5 ve zbývajících 9,6 mm kroužku a zavrtává se až do pevného nosiče od u29. Jmenovitá špička M5×16 na u35,4 je 2,6 mm od plochého dna jádra na u38. Za dnem zbývá v ose jen 1 mm materiálu do u39. Prodloužení na M5×18 by nechalo jen 0,6 mm; rozměry běžné vrtací špičky a výběhu závitníku proto nelze převzít bez výrobního ověření. Hlava je o 0,4 mm pod tělovým čelem kroužku.

V obou spojích je pod hlavou měřen plochý prstenec sedla skutečné sítě. Průchod má jmenovitou radiální vůli 0,25 mm kolem Ø5, zapuštění hlavy Ø8,5 má 0,25 mm u unášeče a 0,50 mm u ložiska. Kvůli polygonům jsou naměřené minima při 12 směrech o několik setin menší. [Surové paprskové řezy všech 32 míst](rastry.json).

## Katalog a technologické podmínky

IKO pro uvedený typ doložilo 8× průchozí M5 na Ø65 a 8× průchozí Ø5,5 se zahloubením na Ø105. Závit pevného nosiče je návrhový, v síti je pouze hladké jádro a modelové ploché dno. Pro vnější kružnici je třeba v materiálu nosiče ověřit skutečnou hloubku **plného** závitu po odečtení výběhu závitníku a vstupního sražení. Zasunutí 6,4 mm nebo 9,2 mm vyjadřuje axiální překrytí, nikoli délku všech zatížených boků závitu. Prototyp musí doložit skutečné uložení a předpětí. [Místní katalog IKO, tabulka](../../../docs/navody/iko-krizova-loziska-crbf-katalog.pdf#page=14) · [Bossard, rozměrový list ISO 4762](../../../docs/navody/bossard-bn3-iso4762.pdf) · [distributor M5×12](https://www.exkalibr.cz/sroub-valc-hlava-vnitrni-sestihran-iso4762-m5x12-12-9-ocel-zn-mikrolamely-500-ks-_d286207.html) · [distributor M5×16](https://www.exkalibr.cz/sroub-valc-hlava-vnitrni-6hran-iso4762-m5x16-12-9-ocel-zn-mikrolamely_d286320.html).

## Kontrola po uložení

Oba artiklové modely mají jednu uzavřenou souvislou síť. Plné šrouby jsou osazeny ve všech původních sedlech bez podložky. Kontrola zopakovala na obou nohách všech 19 poloh od 0° do 90° po 5°. Pro každý z 32 šroubů se porovnal obal a podle potřeby skutečné trojúhelníky s ostatními díly. Celkem 608 poloh šroubu a 2 210 blízkých dvojic neukázalo další průnik. Sesazení s vlastním protikusem se kontrolovalo osovými měřeními a R/Ø, protože skutečná síť protikusu má hladké jádro místo boků vnitřního závitu. Při otevření rozpadu se vnitřní a vnější skupiny na každém koleni odsunou podle původního ovladače o 34 a 103 mm. Výsuv je studijní vizualizace. V sestavené konfiguraci není prokázána přístupnost všech hlav nástrojem přes osazené clony. Na vzorku se musí zkontrolovat montážní pořadí, bezpečný přístup, rozptyl předpětí, materiál nosiče a opotřebení. [Výsledky, původní SHA-256](overeni.json).

Pro tuto studii se znovu otevřely původní S08 a montážní celek 0.1.0. Bez změny zůstávají SHA hlavní a osobní sestavy, S08 a montáže první revize. Zdrojová S08 má SHA-256 `020FF3E2837A8B06E59D93DA7D275E117E60AC356AD4EE3D242389673412C685`. Předchozí montážní Blender má `CB5CD8E0A215EEAFD080AED43ACA8BAC1441D2FA5AE7109E68AFE0C97EBC6FCD`.

**Reprodukce.** Od kořene projektu v Blenderu 5.2 spustit postupně `merit.py`, `srouby.py`, `overit.py` a `nahledy.py` z této složky, vždy s parametry `-b --python-exit-code 1 -P`. V Pythonu s ReportLabem, Pillow, NumPy a pypdf spustit `vykresy.py` a `dokumentace.py`. Pro kontrolní raster výkresů je použit Poppler. Datum kontroly: 11. 12. 2026.
