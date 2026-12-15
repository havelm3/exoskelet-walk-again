# Holeň S08 rozdělená na tři samostatné montáže

Vydáno 11. 12. 2026 z uložené [montáže 0.4.0](../../../completation/sestava-002-holen-s08/0.4.0/sestava.blend). U osobní pasivní sestavy P001 lze teď samostatně otevřít holeň s kolenem, podkolenní manžetu a lýtkovou manžetu. Každý model obsahuje pravou (X+) i levou (X−) variantu ve společných souřadnicích.

![Tři samostatné montáže pravé nohy](prehled.png)

| Sestava | Verze | Kusů pravá / levá | Podklady |
|---|---|---:|---|
| 002 · Holeň a pasivní koleno | 0.5.0 | 47 / 47 | [Blender](../../../completation/sestava-002-holen-s08/0.5.0/sestava.blend) · [Kusovník](../../../completation/sestava-002-holen-s08/README.md) · [Rozpad](../../../completation/sestava-002-holen-s08/0.5.0/rozpad.png) |
| 003 · Podkolenní manžeta | 0.1.0 | 14 / 14 | [Blender](../../../completation/sestava-003-podkolenni-manzeta-s08/0.1.0/sestava.blend) · [Kusovník](../../../completation/sestava-003-podkolenni-manzeta-s08/README.md) · [Rozpad](../../../completation/sestava-003-podkolenni-manzeta-s08/0.1.0/rozpad.png) |
| 004 · Lýtková manžeta | 0.1.0 | 14 / 14 | [Blender](../../../completation/sestava-004-lytkova-manzeta-s08/0.1.0/sestava.blend) · [Kusovník](../../../completation/sestava-004-lytkova-manzeta-s08/README.md) · [Rozpad](../../../completation/sestava-004-lytkova-manzeta-s08/0.1.0/rozpad.png) |

## Hranice a poloha

Každá manžeta obsahuje na jedné noze šest tvarových a měkkých dílů (ART014, 015, 018, 019, 020, 021) a osm šroubů (2× ART016, 2× ART017, 4× ART022). Podkolenní a lýtkové verze mají různý tvar a osazení. Středy obálky obou svěrných šroubů pod kolenem leží ve výšce 396,00 mm. Na lýtku jsou ve výškách 280,18 a 286,07 mm. Odpovídá tomu sklon spojnice středů přibližně 9,8° v rovině YZ oproti 0° pod kolenem při neutrálním nastavení. Na obou stranách zůstaly originální osy. Rozteč středů obou šroubů činí přibližně 34,5 mm. Sestava 002 účtuje společný protikus ART013 jednou na nohu. Rozpad se ovládá vlastností `Rozpad`, natočení kolem původní osy vlastností `Koleno °`.

Původních 150 fyzických kusů se dělí na 94 + 28 + 28. Každé ložisko IKO je jedna kupovaná jednotka s 34 zobrazenými sítěmi. Referenční pouzdro ART005, ART011/012 a výřez stehenního protikusu jsou čtyři neúčtované sítě na jednu stranu v 002. To vysvětluje rozdíl mezi 150 účtovanými kusy a 224 sítěmi Blenderu. Každá síť má právě jednoho vlastníka. [Matice protikusů, zachycení a demontáže](matice.md) · [Strojově čitelný seznam každé sítě s pozicí](pozice.json) · [Původní audit a měření uchycení](../0.4.0/README.md).

## Co bylo ověřeno

Po znovuotevření všech tří Blenderů porovnal kontrolní skript souřadnice vrcholů, členění stěn, indexy sítě, identitu artiklu a variantu se zdrojem. Žádné překrytí seznamů, chybějící síť ani osiřelý datový blok sítě. V souboru 002 nezůstaly ani skryté geometrie ART014 až 022. Devatenáct sestavených nastavení kolena od 0 do 90° po 5° a čtyři kombinace úhlu a rozpadu daly 5 152 porovnaných světových transformací s nulovým rozdílem. Zdrojová 0.4.0 i hlavní a osobní model souhlasí s původními SHA-256. [Protokol s kontrolními součty](overeni.json).

Tato revize ověřuje zachování geometrie a její polohy vůči předchozí kolizní kontrole. Mezi vzorkovanými úhly se zde průběžná kolize nepočítala. Předpětí svěrů, skluz po nosníku, zachycení měkkých vrstev a únosnost při profilu P001 (116 kg) zůstávají otevřené. Vizuální rozpad ukazuje vazby. Montážní postup a jednotlivé směry sejmutí jsou v matici.

## Reprodukce

Spusť z kořene projektu v PowerShellu. Blender byl ověřen ve verzi 5.2. Poslední krok vyžaduje Python s Pillow.

```powershell
$blender = 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
$revize = 'cast_study/holen-p001/0.5.0'
& $blender -b --python-exit-code 1 --python "$revize/rozdelit.py"
& $blender -b --python-exit-code 1 --python "$revize/overit.py"
& $blender -b --python-exit-code 1 --python "$revize/nahledy.py"
python "$revize/podklady.py"
```

[Rozdělení podle varianty a polohy](rozdelit.py) · [Nezávislé znovuotevření](overit.py) · [Pohledy z Blenderu](nahledy.py) · [Kusovníky, matice a popsané náhledy](podklady.py) · [Archiv souhrnného kusovníku 0.4.0](../0.4.0/kusovnik.md).
