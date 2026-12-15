# Tvarovaná zádová opěrka

Stav zástavby v životní velikosti, 10. 12. 2026. [Hlavní model](../design/hlavni-model/osazena-strana.blend) · [Čtyři pohledy na opěrku](../design/nahledy/zadova-operka.png) · [Předchozí sestava](../design/archiv/osazena-strana-pred-operkou.blend).

Schválenou opěrku doplňuje v aktuální sestavě [vyšší štít s bočním vedením](stit-torza.md). Pro vyjmutí jejích výstelek má současný ovladač navíc dopředný úsek dráhy kolem vyššího štítu. Tato poznámka zachycuje původní montáž a měření před doplněním štítu.

## Tvar a přenos zatížení

Pevný nosič podpírá dvě podélné plochy podél páteře při vzpřímení. Jejich tvar vychází z řezů zad syntetické figuríny 170 cm. Skořepiny sahají od výšky 1080 do 1264 mm, tedy k přechodu beder a dolní hrudní části. Pro vyšší oporu směrem k lopatkám by bylo potřeba změnit trasu ramenních popruhů nebo senzorového svazku. V této sestavě horní okraj končí pod jejich křížením.

| Součást | Geometrie hlavního modelu |
|---|---|
| Dvě tvarovaná křídla | Každé vysoké 184 mm, nejvýše 44 mm široké. Tloušťka stěny ve směru předozadní osy přibližně 3,2 mm. Křídla mají plynulý obrys a v oblasti pohyblivých zadních pásů jsou zúžená. |
| Dvě samostatné výstelky | Každá vysoká 174 mm, široká až 38,3 mm. Typická projekční tloušťka základního středu 10,6 mm, k obvodu a k hornímu okraji se zmenšuje. Nejbližší příčné hrany pravé a levé výstelky dělí nejméně 37,8 mm. Zadní žebra propojují křídla za touto středovou mezerou. |
| Uchycení výstelek | Na každé straně dva modelované pásky zabírajícího suchého zipu. Vlastnost **Přídavek výstelky mm** přidává 0–3 mm na tělové straně středu výstelky. Uchycení a rozměr obvodu zůstávají stejné. Výchozí hodnota 0 mm. |
| Uchycení skořepin | Dvě dolní a dvě horní patky na tělové straně pevné zadní desky. Návrh předpokládá přivaření patek k vhodnému kovu při výrobě nosiče. Čtyři dolní a dva horní šrouby M4 přidržují příruby hloubkových konzol. Vzdálenost první a poslední řady šroubů je 80 mm. Horní dvojici zpřístupňují otvory Ø9,2 mm pod výstelkami. |
| Sousední kabely | Dolní příruby a patky mají místní odlehčení pro stávající svislé chráničky. Tloušťka zádového dílu směrem k jeho hornímu okraji ubývá o dalších až 2,6 mm, aby vznikl prostor pro CAN. |

Síla od zad má projít výstelkou, křídlem, žebry a hloubkovými konzolami do kovové desky na pánevním oblouku. Kazeta baterie se vysouvá samostatně dozadu. Výběr kovu pro patky, technologie spojení s deskou tloušťky 5 mm, závity, dotažení a pevnost křídel vyžadují výpočet a stolní zkoušku.

## Co vychází při pohybu

V neutrálu má základní výstelka malou montážní rezervu před prvním kontaktem. Při předklonu se záda od pevné opory odlepí. Hodnoty vycházejí ze znovuotevřeného modelu ve třech párových předvolbách těla a obou nohou.

| Předklon trupu | Nejmenší naměřená vzdálenost pravé / levé výstelky od zad | Předozadní mezera v pěti řezech podél středu pravé výstelky |
|---|---|---|
| 0° | 1,35 / 1,36 mm | 2,64 / 1,40 / 1,40 / 1,40 / 1,83 mm |
| 12° | 59,33 / 59,62 mm | 60,79 / 67,99 / 75,82 / 82,01 / 88,69 mm |
| 23° | 105,49 / 105,85 mm | 114,17 / 129,37 / 145,43 / 157,88 / 170,79 mm |

Řezy jsou ve výškách 1100, 1140, 1180, 1210 a 1240 mm v souřadnicích pánevního rámu. Nejmenší vzdálenost v tabulce je vzorek ze všech vrcholů výstelky vůči povrchu figuríny. Předozadní mezera má jiný směr měření. Při přidání 3 mm materiálu se ve stoji v řezu ve výšce 1180 mm obě strany překrývají s figurínou o 1,6 mm. Jde o geometrický přesah v měkké vrstvě. Tlak při nošení, skutečnou deformaci pěny, individuální tvar zad ani rozložení sil tento model neurčuje.

Nejmenší vzorkované vzdálenosti pevných skořepin od figuríny vyšly **10,32 / 66,61 / 109,01 mm** při 0 / 12 / 23°. U měřených ramenních a zadních stavěcích pásů vyšly **18,62 / 9,87 / 7,30 mm**. Z vybraných datových a silových tras má nejmenší rezervu samostatná chránička signálu STOP u levé horní patky, **2,57 mm**. Mezi patkou a vanou zasunutého akumulátoru je **10,0 mm**. Tyto vzdálenosti vycházejí z obousměrného měření vrcholů k povrchu vybraných dílů.

## Servis a rozsah kontroly

Na hlavním ovladači je **Sejmout zádové výstelky**. Servis se provádí mimo tělo. Ovladač nejprve posune výstelky 14 mm od skořepin a poté je zvedne o 145 mm. Horní montážní otvory se tak úplně odkryjí. CAD kontroluje pět paprsků ve stopě průměru 4 mm před každou hlavou; u horních šroubů 96 mm přímého přístupu a u dolních 46 mm pro krátký nebo zalomený klíč. Dlouhému přímému nástroji u spodních šroubů překáží sken pánevního pláště. Přístup rukou, ráčna a síla k odtržení suchého zipu musejí být odzkoušeny se skutečnými nástroji.

Kontrola průniků porovnává trojúhelníky všech nových dílů s dosavadními viditelnými sítěmi a křivkami. Zkouší stoj a obě fáze vstávání, šest poloh pohybu výstelek mimo tělo a pět poloh vysunutí baterie. Při standardní tloušťce zjistila jen čtyři záměrné kontakty patek s nosnou deskou. Bilance původních objektů vůči archivu zahrnuje jména, typ, rodiče, neutrální transformaci, topologii a souřadnice sítí a kontrolní body polygonálních křivek. Všech 1225 původních objektů souhlasí. Pohyb mezi vzorky, pružnost pásů, švy, výrobní tolerance a životnost upevnění zůstávají neověřené.

## Reprodukce

[Generátor](../design/skripty/zadova_operka.py) · [Ověření geometrie, pohybu a původních dílů](../design/skripty/overit-zadovou-operku.py) · [Měření vzdáleností](../design/skripty/mereni-odstupu-operky.py) · [Kamera náhledů](../design/skripty/nahled-zadove-operky.py). Geometrické hodnoty pocházejí z projektu. SHA-256 archivu před přidáním opěrky je `823C92DC8016E00AB3DD28F634C2FD330E077882797651B1767C86C10CF2BAF3`.

```powershell
blender -b design/studie/studie-usazeni-nohy.blend --python-exit-code 1 --python design/skripty/osazena-strana.py
blender -b design/hlavni-model/osazena-strana.blend --python-exit-code 1 --python design/skripty/overit-zadovou-operku.py
blender -b design/hlavni-model/osazena-strana.blend --python-exit-code 1 --python design/skripty/mereni-odstupu-operky.py
```
