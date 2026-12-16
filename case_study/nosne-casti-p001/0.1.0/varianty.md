# Porovnání tras nosníků

Pro další geometrii vychází mezi čtyřmi konfiguracemi **C**. Pořadí vychází z kontrol v relativním porovnání s A. Výchozí sestava má kontakty mezi pohony, spojovacími prvky a nosníky.

| Varianta | Nové dvojice průniků / pózy s novým průnikem | Max. změna vůle čelistí [mm] | Nejmenší měřená kladná vůle [mm] | Největší vzdálenost od spojnice kloubů [mm] |
|---|---:|---:|---:|---:|
| A | 0 / 0 | 0,0000 | 0,0100 | 33,31 |
| B | 18 / 21 | 21,9559 | 0,0100 | 29,49 |
| C | 0 / 0 | 0,0656 | 0,0100 | 29,49 |
| D | 0 / 0 | 0,0009 | 0,0100 | 33,23 |

Vůle je minimum kladných hodnot mimo kontakty klasifikované do 0,01 mm. Přesná dvojice a index pózy jsou u každé varianty ve výsledcích. Zdrojová A je srovnávací reference. Její sloupec nových průniků je z definice nulový.

## Střednice levých a pravých nosníků

| Varianta | Segment | Strana | Délka / navíc proti tětivě [mm] | Max / RMS od tětivy [mm] | Celkové natočení [°] | Min. poloměr [mm] | Počet změn ohybu XZ / YZ | Objemová proxy [cm³] |
|---|---|---|---:|---:|---:|---:|---:|---:|
| A | stehno | X+ | 330,89 / 17,29 | 27,36 / 15,04 | 160,98 | 12,45 | 5 / 3 | 57,71 |
| B | stehno | X+ | 313,62 / 0,08 | 1,16 / 0,73 | 15,82 | 100,00 | 1 / 1 | 54,70 |
| C | stehno | X+ | 314,09 / 0,56 | 5,31 / 3,39 | 35,98 | 111,74 | 2 / 1 | 54,78 |
| D | stehno | X+ | 326,18 / 12,58 | 26,94 / 13,26 | 107,28 | 53,28 | 2 / 3 | 56,89 |
| A | stehno | X− | 330,89 / 17,29 | 27,36 / 15,04 | 160,98 | 12,45 | 5 / 3 | 57,71 |
| B | stehno | X− | 313,62 / 0,08 | 1,16 / 0,73 | 15,82 | 100,00 | 1 / 1 | 54,70 |
| C | stehno | X− | 314,09 / 0,56 | 5,31 / 3,39 | 35,98 | 111,74 | 2 / 1 | 54,78 |
| D | stehno | X− | 326,18 / 12,58 | 26,94 / 13,26 | 107,27 | 53,28 | 2 / 3 | 56,89 |
| A | holen | X+ | 262,37 / 13,58 | 27,11 / 16,54 | 147,53 | 17,58 | 5 / 6 | 46,37 |
| B | holen | X+ | 248,89 / 0,10 | 0,86 / 0,26 | 22,94 | 92,44 | 3 / 3 | 43,99 |
| C | holen | X+ | 249,33 / 0,54 | 5,98 / 4,21 | 36,92 | 58,56 | 4 / 3 | 44,07 |
| D | holen | X+ | 261,68 / 12,89 | 26,63 / 15,62 | 134,59 | 17,58 | 7 / 3 | 46,25 |
| A | holen | X− | 262,37 / 13,58 | 27,11 / 16,54 | 147,53 | 17,58 | 5 / 6 | 46,37 |
| B | holen | X− | 248,89 / 0,10 | 0,86 / 0,26 | 22,94 | 92,43 | 3 / 3 | 43,99 |
| C | holen | X− | 249,33 / 0,54 | 5,98 / 4,21 | 36,92 | 58,56 | 4 / 3 | 44,07 |
| D | holen | X− | 261,68 / 12,89 | 26,63 / 15,62 | 134,59 | 17,58 | 7 / 3 | 46,25 |

Objemová proxy násobí plochu jednoho referenčního řezu délkou střednice. Skutečný objem kompletního dílu včetně obou přípojek je uveden zvlášť. Posun celých vodorovných řezů téměř zachovává objem modelu. Hmotnost v kg by vyžadovala hustotu materiálu. Úhly a délky koncových přechodů, maximální křivost a rozpětí i směrodatná odchylka stanic jsou v [tabulkových datech](vysledky.json).

## Společná vzdálenost a potřebná přímá vyložení

| Segment | Strana | Stanice | Dnes osa / povrch [mm] | Společná osová vzdálenost [mm] | Posun středu ok [mm] | Nové přímé vyložení od povrchu [mm] |
|---|---|---|---:|---:|---:|---:|
| stehno | X+ | horní | 32,00 / 28,50 | 32,00 | 0,00 | 28,50 |
| stehno | X+ | dolní | 32,00 / 28,95 | 32,00 | 0,00 | 28,95 |
| stehno | X− | horní | 32,00 / 28,50 | 32,00 | 0,00 | 28,50 |
| stehno | X− | dolní | 32,00 / 28,95 | 32,00 | 0,00 | 28,95 |
| holen | X+ | podkolenní | 24,00 / 20,50 | 24,00 | 0,00 | 20,50 |
| holen | X+ | lýtková | 24,00 / 20,73 | 24,00 | 0,00 | 20,73 |
| holen | X− | podkolenní | 24,00 / 20,50 | 24,00 | 0,00 | 20,50 |
| holen | X− | lýtková | 24,00 / 20,76 | 24,00 | 0,00 | 20,76 |

Kladná hodnota posouvá střed ok od nosníku po stávající spojnici. Přímé vyložení sahá od povrchu nosníku ke středu mezi oky. Ve variantě C jsou polohy obou ok, dvojice ramen, tvarová sedla a dvě průchozí páskové štěrbiny modelované ve všech osmi stanicích. CAD vyložení od osy je 32 mm na stehně a 24 mm na holeni. [Kusovník a parametry](uchyty-c.md) · [Měření skutečných sítí](uchyty-c-mereni.json).

Zdroj tvoří osobní produkt P001 0.8.0. Ověřeno 15. 12. 2026 v Blenderu 5.2.0. [Výsledky všech variant](vysledky.json) · [Test 21 poloh](kontrola.json) · [Souřadnice střednic](geometrie.json).
