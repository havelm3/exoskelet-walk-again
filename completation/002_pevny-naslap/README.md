# 002 · Pevný nášlap se stojinou

**[Výrobní soubory obou nášlapů s úchytem](manufactory/README.md)** · [Pravý díl zblízka](manufactory/varianty/47-prava/0.1.0.1/naslap-s-uchytem.png) · [Levý díl zblízka](manufactory/varianty/47-leva/0.1.0.1/naslap-s-uchytem.png)

Jednodílná patní miska pro projektovou obuv EU 47 nese plošku pod chodidlem a boční stojinu s dosedacím čelem. Vydání **0.1.0** přebírá přesný díl ze [studie 0.2.0](../../case_study/patni-misky-eu47/0.2.0/README.md). Je schválený pro digitální zástavbu s průchodem bočnicí ze [studie 0.6.0](../../case_study/patni-misky-eu47/0.6.0/README.md). První výrobní revize **0.1.0.1** je jednodílný rozměrový vzorek. Hlavní sestava má nadále vlastní původní chodidlové díly.

| Varianta | Výkres a umístění | Výrobní data a ověření |
|---|---|---|
| [47-prava · pravá X+](varianty/47-prava/popis.md) | [PDF](varianty/47-prava/vykres.pdf) · [Blender](varianty/47-prava/model.blend) · [V sestavě](varianty/47-prava/umisteni.png) | [Posouzení a STL](manufactory/varianty/47-prava/0.1.0.1/posouzeni.md) · [Plán zkoušek](varianty/47-prava/zatezovy-test.md) |
| [47-leva · levá X−](varianty/47-leva/popis.md) | [PDF](varianty/47-leva/vykres.pdf) · [Blender](varianty/47-leva/model.blend) · [V sestavě](varianty/47-leva/umisteni.png) | [Posouzení a STL](manufactory/varianty/47-leva/0.1.0.1/posouzeni.md) · [Plán zkoušek](varianty/47-leva/zatezovy-test.md) |

Každý díl měří **316 × 108 × 53,2 mm** v pořadí délka, šířka, výška. Plný objem 61,902 cm³ odpovídá přibližně **57,6 g** v SLS PA12 při hustotě 0,93 g/cm³. Orientační objemová cena vychází na **1 114 Kč za kus**, celkem cca 2 228 Kč za pár před potvrzením dopravy, daně a dokončení. V kalkulaci je jeden pravý a jeden levý kus. [Výrobní srovnání a zdroje](manufactory/srovnani.md)

**Rozhraní v této revizi má dvě hladké dutiny Ø4,14 mm.** Původní CAD jimi pouze vyhradil obálku pro M4. V přesném vzorku šroub nemá závit, do kterého by se mohl sevřít. Pro funkční nosný kus je třeba navrhnout a samostatně vydat slepý závit nebo vložku, zkontrolovat zbytkovou tloušťku v přírubě a celý spoj odzkoušet na přípravku. Vyjímatelná měkká stélka, vidlice a spojovací materiál jsou samostatné díly. Stélka ve studii je tvarově přizpůsobena misce a vychází z [artiklu 001](../001_ergonomicka-vlozka/README.md).

## Reprodukce vydání

[Skript pro vydání a kontrolu sítí](sestavit.py) otevře původní model, ověří oba díly proti 0.6.0 a uloží pravý a levý kus. Levá síť má zrcadlení zapečené do vrcholů a správné vinutí trojúhelníků. Obě varianty mají jednotkové měřítko. Kontrolní součty vstupů a STL jsou v souboru `kontrola.json` každé varianty. [Skript zástavbového renderu](zastavba.py) používá schválenou pracovní sestavu 0.6.0. [Výkresový skript](vykresy.py) čte skutečná STL a vykresluje řezy a obrysy. Vše ověřeno 11. prosince 2026.

```powershell
blender -b --python-exit-code 1 -P completation/002_pevny-naslap/sestavit.py
$env:EXO_002_QA = Join-Path ([System.IO.Path]::GetTempPath()) 'exo-002-nahled'
blender -b --python-exit-code 1 -P completation/002_pevny-naslap/zastavba.py
python completation/002_pevny-naslap/vykresy.py
./completation/002_pevny-naslap/manufactory/kontrola-rezu.ps1 -Slicer prusa-slicer-console
```
