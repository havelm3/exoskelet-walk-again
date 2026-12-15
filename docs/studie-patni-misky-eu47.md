# Patní misky EU 47 pro obě nohy

Ověřeno 11. 12. 2026 v Blenderu 5.2. Studie C vychází z oboustranné sestavy v životní velikosti. Na každé straně spočívá měkká stélka přímo ve skořepině tvarované pod chodidlo. Skořepina obepíná patu zezadu a ze stran, od poloviny chodidla její lem přechází do ploché přední části. Pevná stojina vyrůstá z vnějšího okraje a nad límcem boty se připojuje ke kotníkové vidlici. Spodní plocha skořepiny je souvislá a bez otvorů i hlav šroubů. [Oboustranný Blender](../design/studie/studie-patni-misky-eu47.blend) · [Čtyři pohledy na skutečný model](../design/nahledy/studie-patni-misky-eu47.png) · [Uživatelská fotografie](../design/nahledy/patni-misky-reference.png)

## Rozměry a servis

| Část | Geometrie a účel |
|---|---|
| Pevná skořepina | Délka 316 mm podle půdorysu komponenty 001/47. Patní lem stoupá o 13 mm vzhledem ke dnu. U podélné stanice 140 mm končí zvýšení bočního lemu. Tloušťka skořepiny ve svislém směru 2,4 mm. U špičky je zdvih 2,8 mm. |
| Měkká stélka | Svislá tloušťka 2,80–5,49 mm, nejvýraznější profil pod vnitřní klenbou. Spodních 4 935 vrcholů kopíruje trojúhelníky dosedací plochy skořepiny s výpočetní odchylkou pod 0,001 mm. Hladkou stélku vede obrys misky. Odpor proti posuvu závisí na materiálu, botě a zatížení. |
| Rozebíratelný kotník | Dvě vnější osazené hlavy M4, rozteč 16 mm. Osazení Ø4 prochází otvory Ø4,25 ve vidlici a Ø4,20 v lůžku. Slepá jádra Ø3,3 mm leží ve stojině nad límcem. Šrouby, vedení a závit jsou návrhové obálky. |
| Orientace | X+ a X− sdílejí rozteč a zrcadlí se kolem projektové roviny X = 4 mm. Stojiny i přístup ke šroubům leží u každé nohy na vnější straně. Na modelech šroubů je hladký dřík, šroubovitá geometrie závitu chybí. |

Ovladač **EU47 | ovládání rozebrání → Rozpad** vysune oba šrouby o 23 mm na vnější stranu, zvedne měkké stélky o 75 mm, poté oddálí obě boty se skořepinou od vidlic o 16 mm ke středu a 13 mm dolů. V devíti nastaveních rozebrání se kontrolovaly stélka, skořepina, vnější límec, šroub a vidlice. Po uvolnění činí vzdálenost mezi skořepinou a vidlicí přibližně 15,88 mm a mezi skořepinou a prvním šroubem 33,59 mm. Přepínač **Řez obuvi** ukazuje referenční řezy podlahou a límcem. Přístup ruky a nástroje skrz svršek skutečné rozšněrované boty je třeba zaměřit.

## Ověřená geometrie

| Co bylo porovnáno | Výsledek podle uložených sítí |
|---|---|
| Skořepina vůči límci | Odhad nejbližší vzdálenosti z vrcholů na protilehlé trojúhelníky činí 2,78 mm na vnější straně a 2,62 mm na vnitřní. Konzervativní dolní meze přes všechny páry trojúhelníkových obálek činí 1,65 a 1,09 mm. Límec se pohybuje s chodidlem po celou modelovanou rotaci. |
| Stélka vůči límci | V sestavené poloze 6,86 mm vně a 3,82 mm uvnitř při metodě vrchol–plocha. Přímý dotyk se skořepinou patří k záměrnému uložení. Dosednutí spodní skořepiny na podlahu boty a příruby na vidlici je také záměrné. |
| Skořepina vůči vedení holeně a kotníku | Konzervativní průběžná dolní mez 1,00 mm od výsuvné lišty, jejího pouzdra a sestavy čepu v pěti výškových polohách při otáčení −10° až +10°. Rozmezí výšky je 32 mm po 8 mm. |
| Vidlice vůči liště a pouzdru | V celém stejném rozsahu vychází průběžná dolní mez 0,32 mm. Kontrola zachovává přesnou příčnou polohu bočnic a zahrnuje největší možný posun ostatních souřadnic v půlstupňových intervalech. Úmyslné připojení vidlice na společný čep je mimo tuto dvojici. |
| Topologie a orientace | Každá skořepina, vidlice a stélka má jednu uzavřenou souvislou síť. Pravá a levá strana sdílejí sítě v opačně orientovaných soustavách. Kontrola ověřila matice obou stran a protikusů při třech úhlech ve všech pěti výškách. |

Průběžná kontrola ohraničuje každou dvojici trojúhelníků v prostoru a odečítá největší možný posun od středu úhlového intervalu. Úhel se podle výsledku dělí až na intervaly nejvýše 0,5°. Uložení závěsné vidlice na společném čepu zahrnuje záměrné kontaktní plochy. Vzájemný pohyb skořepiny a modelového límce má v provozu nulový počet stupňů volnosti. Zkouška zahrnuje nominální tuhé sítě. Tolerance, deformace skořepiny a vybavení konkrétní boty vyžadují fyzické zaměření. [Úplná měření a zdrojové SHA-256](../design/mereni/studie-patni-misky-eu47-mereni.json)

## Změny elektroinstalace

Z obou nohou byly vyňaty všechny tlakové zóny, podklad senzoru, vstupní FPC, konektor ZIF, elektronika ADC a chodidlová IMU. Byla odebrána vyhrazená signální vedení od pat přes kotníky, holeně, kolena a stehna k pánevním odbočnicím, vlastní odbočnice a jejich přívody. Otvor samostatného senzorového CAN v krabičce je zaslepený. Prázdné kloubové lemy IKO a prachové clony zůstávají mechanickými kryty. Starý objekt „Senzory X+ | inspekce vedení“ je prázdný ovladač servisního zobrazení krytů.

Kontrola srovnává 183 zachovaných objektů napájení, řízení a pánevní sestavy se studií B. Zahrnuje kabely DC a motorové fáze U/V/W na obou stranách, motorový CAN, připojení USB, signalizaci STOP a pánevní IMU. Porovnává polohy a souřadnice vrcholů sítí nebo kontrolních bodů křivek. Studie C už neposkytuje měření plantárního tlaku ani orientace chodidla.

## Podklady a reprodukce

- Tvar patního vedení a oboustranná orientace vycházejí z fotografie uživatele. Rozměry vycházejí z dosavadního obrysu 001/47 a z os stávající sestavy. Materiál, spojovací rozměry ani pevnost fotografované konstrukce nejsou z obrázku zjistitelné. Velikost 47 sama neurčuje vnitřní půdorys boty. [Komponenta 001/47](../completation/001_ergonomicka-vlozka/varianty/47/) · [Předchozí studie B](studie-naslapu-eu47-bocni.md)
- Z kořene projektu se nejprve spustí `blender -b --python-exit-code 1 -P design/skripty/studie-patni-misky-eu47.py`, potom `blender -b --python-exit-code 1 -P design/skripty/overit-patni-misky-eu47.py`. Náhled vytvoří `blender -b -P design/skripty/nahled-patni-misky-eu47.py` a následně `python design/skripty/nahled-patni-misky-eu47.py` s Pillow. [Generátor](../design/skripty/studie-patni-misky-eu47.py) · [Kontrola](../design/skripty/overit-patni-misky-eu47.py) · [Náhledový skript](../design/skripty/nahled-patni-misky-eu47.py)
- Kontrola opakovaně ověřuje SHA-256 nedotčené hlavní sestavy a obou předchozích studií. Konstrukce je určena pro CAD porovnání. Únosnost, únavu boční stojiny, fixaci vložky v konkrétní botě, tření, tlaky na tělo a přenos momentu musí ověřit samostatná zátěžová a kontaktní zkouška bez člověka.
