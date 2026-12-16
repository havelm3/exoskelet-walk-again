# Obloukové vedení bederního pásu P001 se zdvihem 60/40

**Z původní polohy může vozík ujet 35,86 mm dopředu a 23,91 mm dozadu.** Poměr 60/40 vznikl zkrácením předního a prodloužením zadního konce pevné vodicí desky na obou stranách. Přechod desky do montážní patky je na původním místě. Výchozí úhel vozíku je stále 0°. Jde o geometrickou studii pasivní sestavy P001 v životní velikosti, ověřenou 15. 12. 2026. [Blender s variantami A/B/C](studie.blend) · [Uživatelský zákres](zadani.png) · [Předchozí revize 0.1.0](../0.1.0/README.md)

![Boční detail při stejné poloze pásu, kladek a montážního rozhraní](bok.png)

[Pohled shora na vozík, patku a oba konce vedení](shora.png)

## Úprava desky

| Konfigurace v Blenderu | Osazení kyčle | Počet aktivních sítí |
|---|---|---:|
| 0 · A | Výchozí produkt se sedly a tyčovými vzpěrami | 562 |
| 1 · B | Přímá kotva s původním rozložením zdvihu z revize 0.1.0 | 528 |
| 2 · C | Přímá kotva s novými konci vodicí desky | 528 |

Drážka C má konce v −22,118° a +16,682°. Oproti B se oba konce posunuly o 8,682° směrem dozadu, což na poloměru 126 mm odpovídá 19,09 mm. Celková úhlová délka drážky zůstává 38,8°. Na předním konci desky materiál ubyl a na zadním přibyl. Středová oblast kolem patky a rastr 4×M4 používají původní geometrii. [Parametry drážky a původní rozhraní](geometrie.json)

V předchozí revizi byla vodicí deska a patka jediný souvislý díl. **C proto nahrazuje přesně jeden díl na každé straně.** Vlevo se jmenuje `C | L | přímá kotva s vedením`, vpravo `C | P | přímá kotva s vedením`. Jde o studijní díly 0.2.0 bez přiděleného katalogového artiklu. V každé smontované konfiguraci B a C je shodných dalších 526 sítí včetně obou vozíků, celého pásu, kladek, čepů, šroubů a kyčelních nosičů. Soubor ponechává i úplné konfigurace A a B pro srovnání. Přepínač na objektu `Studie | přímá kotva bederního pásu` ovládá vlastnost `Varianta`. [Ověření shody a viditelnosti](kontrola.json)

## Zdvih měřený na uloženém modelu

Směr dopředu odpovídá −Y, dozadu +Y. Vzdálenost je měřena po oblouku středů kladek od klidové polohy k prvnímu dotyku. Doraz v obou směrech tvoří kontakt krajní kladky s koncovou stěnou drážky. Osy kladek zůstávají na −4° a +4°.

| Rozsah společného pohybu pásu a obou vozíků | Dopředu | Dozadu | Celkem |
|---|---:|---:|---:|
| B · původní přímá kotva, do dotyku | 24,989° / 54,95 mm | 2,189° / 4,81 mm | 27,178° / 59,77 mm |
| C · upravená deska, do dotyku | 16,307° / 35,86 mm | 10,871° / 23,91 mm | 27,178° / 59,77 mm |
| C · interval s rezervou 0,5° od každého dorazu | 15,807° / 34,76 mm | 10,371° / 22,81 mm | 26,178° / 57,57 mm |

Pro kontrolu chodu před dotykem byla zvolena stejná geometrická rezerva 0,5° na obou koncích, tj. 1,10 mm po oblouku. V takto zúženém intervalu připadá na dopředný chod 60,38 %. Skutečná provozní rezerva bude záviset na výrobních tolerancích, vůli uložení a deformaci při zatížení. [Měření obou dorazů a test rezervy](kontrola.json)

## Rozsah ověření

Ověřovací skript znovu načetl obě revize. Porovnal geometrii a transformace všech 566 výchozích sítí včetně alternativ A/B. Oba nové díly jsou uzavřené, každý tvoří jednu souvislou síť s nulovým počtem nalezených samoprůniků a nemanifoldních hran. Statická kontrola obou změněných dílů v 21 pózách našla pouze původní dosednutí na kyčelní nosič. Vůči pánevní výztuze nový průnik nevznikl. [Podrobnosti kontrol a povrchů můstku](kontrola.json)

Na samotné patce bylo na každé straně souřadnicově shodných všech 1 022 trojúhelníků ležících mimo tloušťku desky. Ve středovém sektoru ±7° souhlasilo 1 315 z 1 315 celých trojúhelníků vlevo a 1 311 z 1 311 vpravo. Porovnání zahrnulo také vrcholy, středy hran a těžiště na přechodu mezi deskou a můstkem.

U všech osmi původních pomocných objektů souhlasí typ, rodič i transformace. V neutrálu zůstala u C na obou stranách průchozí i původní servisní cesta s vytažením čepů směrem ven. Všech osm M4 prošlo zkouškou vytažení 24 mm a přístupu sondou Ø3 × 40 mm. Po sejmutí vnější příložky a kladek šlo obě upravené desky samostatně vyjmout.

Pohybová kontrola otáčela pouze pro měření všech 47 sítí pásu a vozíků společně kolem příčné osy Y = 32 mm, Z = 930 mm. V 107 úhlových polohách s rezervou a 21 produktových pózách nohou proběhlo 2 247 kombinací bez povrchového průniku. První dotyky byly samostatně dohledány půlením úhlového intervalu. Počítaly se průsečíky skutečných triangulovaných sítí. Měření nepokrývá spojitý pohyb mezi vzorky, měkké tkáně, deformaci pásu, provozní síly ani pevnost dílu. [Ověřovací skript a testované úhly](overit.py) · [Výsledky](kontrola.json)

## Zdroj a reprodukce

Uživatel 16. 12. 2026 schválil převzetí konfigurace C do [produktu P001 0.8.0](../../../product/michal-havelec-0.8.0/README.md). Přesnou starší sestavu, na kterou se vztahuje níže uvedený produktový hash, zachycuje [lokální archiv před převzetím](../../../product/michal-havelec-0.8.0/design/zdroje/pred-prevzetim-bederniho-pasu-c/sestava.blend).

Zdrojový model revize 0.1.0 měl před prací i po práci SHA-256 `05DA1DC374B93CDF146FF054F9EC1C4684904F99E1295378C5A8B5ED0A7B49C6`. Produkt 0.8.0 měl v obou případech SHA-256 `D8216F2DDDE53984147B677865BD10B5303DD00D1D4081ADDADFA6A7F16EBE6A`, hlavní model `E75333A885A45A74022A6976522A6E361B3B9F1C76CC518A3C48954F5A842DE6`. [Výchozí studie](../0.1.0/studie.blend) · [Zdrojový produkt](../../../product/michal-havelec-0.8.0/README.md) · [Generátor](sestavit.py) · [Snímky](nahled.py)

Z adresáře revize spusť následující příkazy. Kompozice snímků používá Python s Pillow.

```powershell
blender -b --python-exit-code 1 --python sestavit.py
blender -b --python-exit-code 1 --python overit.py
python nahled.py --blender blender
```
