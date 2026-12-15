# Pevný zadní štít, dva trupové pásy a pravý rámový dok

## Aktuální hlavní sestava se dvěma předními oporami

Ověřeno 11. 12. 2026 v Blenderu 5.2 pro koncept v životní velikosti. Štít, zádová opěrka, bederní pás, figurína od pánve výš a zajištěná baterie tvoří v provozní poloze tuhý celek. Předklon tohoto celku vůči stehnům zajišťují obě stávající motorové kyčle. Ze samostatné studie jsou převzaté dvě tvarované přední výstelky. Při zapnutí každá přiléhá k polstrování horního i dolního pásu na své straně. Při rozepnutí obou spon se jejich přední okraje rozejdou. Nosná cesta přední opory vede přes oba obepínající pásy do boků tuhého zadního štítu a pánevní kostry. Boční vedení a zadní výstelky již obsahovala předchozí hlavní sestava. [Hlavní Blender](../design/hlavni-model/osazena-strana.blend) · [Čtyři pohledy na předklon a zapnutí](../design/nahledy/pevny-trup.png)

Na ovladači **Sestava | ovládání obou nohou** zapni **Zobrazit figurínu**, nastav **Póza rámu = 3** a otáčej **Kyčel ručně °**. Pro pohled z náhledu nastav 23°. Stehna, bérce a opory chodidel při této demonstraci stojí. Původní polohy vstávání 0, 1, 2 i samostatné ruční nastavení nohou při −1 zůstávají dostupné. Figurína čte skutečné úhly kyčlí, kolen a kotníků sestavy. Historické nezávislé nastavení těla a mechaniky lze porovnat v původní studii usazení.

| Zkouška na znovu otevřeném hlavním souboru | Výsledek |
|---|---|
| Porovnání předních výstelek se schválenou studií | Shodná topologie, souřadnice vrcholů i tvar při rozepnutí. |
| Tři původní polohy rámu, osm poloh předklonu s pevnými stehny 0–60° a dva servisní stavy | Ve vzorcích při předklonu se vrcholy obou desek chodidel vůči podlaze i vrcholy hrudníku vůči pánvi posunuly méně než o 0,001 mm. Štít, zadní výstelky a zasunutý pack drží vůči pánvi stálou polohu. |
| Délka zapnutých větví dolního a horního pásu | Dolní vpravo / vlevo 258,91 / 248,60 mm, horní 274,02 / 263,70 mm. Odchylka v testovaných polohách pod 0,01 mm. |
| Nové přední výstelky vůči ostatním viditelným sítím a křivkám | Pouze očekávaný kontakt s horním a dolním polstrováním příslušného pásu. Nejmenší vzorkované vzdálenosti k nezatížené figuríně jsou přibližně 1,85 mm vpravo a 1,89 mm vlevo. |
| Servis | Zkontrolováno rozepnutí pásů a vyjmutí telefonu i baterie. Samostatná kontrola původních částí prošla také pro sejmutí zadních výstelek. |

Rozsah 0–60° odpovídá modelovým dorazům kyčlí. Zkouška předklonu ukazuje pohyb kloubů při geometricky fixovaných stehnech. Rovnováha celého těla, tlak výstelek, skluz, dýchání a únosnost při nesení pasivního trupu vyžadují měření na zatěžovacím přípravku. [Generátor](../design/skripty/pevny_trup.py) · [Ověření geometrie a shody se studií](../design/skripty/overit-pevny-trup.py)

Předchozí hlavní soubor má SHA-256 `0d378ec344d12c5c9d51a441c0e0fe3880aea6cc5a12b4cdedb7ddd7f1de45c7`. Samostatná studie s vlastním mechanismem štítu má SHA-256 `9f1d1ca99087aaa1eebf2969444bd5556b8f5b269a76e474b4051c7d73b5a075`. Tato dvě původní vydání jsou dostupná pro srovnání. [Archiv před integrací](../design/archiv/osazena-strana-pred-integraci-pevneho-trupu.blend) · [Samostatná studie](../design/studie/studie-pohybliveho-stitu.blend)

## Historická konfigurace před integrací předních opor

Následující hodnoty prodlužování pásů a odstupů v předklonu patří k původní figuríně s nezávislým pohybem trupu vůči pánvi.

Stav zástavby v životní velikosti, 10. 12. 2026. [Aktuální hlavní sestava](../design/hlavni-model/osazena-strana.blend) · [Čtyři pohledy na skutečný model](../design/nahledy/stit-torza.png) · [Archiv s ramenními popruhy a hrudním držákem](../design/archiv/osazena-strana-pred-stitem.blend).

## Štít a nosná cesta

Vyšší zadní štít má souvislou horní plochu, dva zakřivené boky a vykrojení nad schválenou bederní opěrkou. Povrch generátor vzorkuje podél zad a boků syntetické figuríny 170 cm. Skořepina dosahuje v souřadnicích pánve od Z 1123 mm na bocích do Z 1401 mm uprostřed zad. Jmenovitá radiální tloušťka skořepiny je 3,6 mm. Dvě samostatné měkké vložky vynechávají prostor nad páteří. Každou drží dva modelované čepy. Dosavadní dvojice bederních výstelek má nadále samostatné ovládání tloušťky a sejmutí.

Štít přenáší reakci ze širokých bočních patic přes čtyři ramena do kovových stojin. Stojiny se šroubují čtyřmi M4 do vlastních patek na pevné zadní desce. Stojiny mají místní vybrání u motorové sběrnice. Rámový dok telefonu a jeho vzpěra přenášejí tíhu přímo do pravé stojiny. Baterie i řídicí jednotka si ponechaly samostatná uložení na kostře. Ramenní popruhy, jejich kotvy, hrudní můstek, sklopný závěs, ramenní USB kabel a zásobník kabelu byly z aktuální scény odstraněny.

## Pásy, zapnutí a předklon

Dva 28 mm široké textilní pásy mají přibližně 32 mm široké polstrované přední úseky a dvě samostatné přední spony. Pásy vycházejí ze štítu v neutrální výšce 1144 a 1205 mm. Pevnou délku nastavuje uživatel na předních průvlacích. Volný konec se vrací po vnější straně popruhu. Nastavení v Blenderu je diskrétní zástavbová zkouška, v každé z následujících poloh se prodloužení započítá na úkor skutečně modelovaného vratného konce.

| Větev pásu | Neutrální délka | Při 12° | Při 23° | Potřebné prodloužení od stoje při 23° |
|---|---:|---:|---:|---:|
| Dolní, anatomicky pravá | 258,9 mm | 325,2 mm | 384,9 mm | 126,0 mm |
| Dolní, levá | 248,6 mm | 315,0 mm | 374,8 mm | 126,2 mm |
| Horní, anatomicky pravá | 274,0 mm | 352,8 mm | 423,9 mm | 149,9 mm |
| Horní, levá | 263,7 mm | 342,6 mm | 413,8 mm | 150,1 mm |

V nejdelším nastavení zbývá na každé větvi 40 mm modelovaného konce. Je nutné vybrat sponu s odpovídající minimální rezervou a odzkoušet zachycení volného konce, skluz i uvolnění pod zatížením. **Seřízení pásů pro pózu** má polohy 0 / 1 / 2 odpovídající tělu ve stoji / při 12° / při 23°. Je záměrně nezávislé na ovladači polohy těla. **Rozepnout trupové pásy** vpředu oddálí obě poloviny každé spony o celkem 66 mm a posune je dopředu.

Ve výšce Z 1340 mm a X 34 mm vyšla předozadní vzdálenost pevné skořepiny od zad **12,86 / 119,84 / 225,22 mm**. U měkkých vložek štítu vyšly nejmenší vzorkované vzdálenosti k povrchu figuríny **1,85 / 56,63 / 107,18 mm** ve stejných polohách. Při ponechání neutrální délky a nastavení těla na 12° nebo 23° všechny čtyři větve protnou povrch figuríny. V průběhu jednoho pohybu tedy pevně utažené pásy omezí předklon. Delší nastavení poskytuje prostor pohybu a dovoluje odpoutání zad od štítu. Modelované tři polohy nevypovídají o tlaku na hrudník, dýchání ani o schopnosti zadržet pád.

## Anatomicky pravý telefon a jeho kabeláž

Obličej a špičky chodidel míří k −Y, vzhůru je +Z. Anatomická pravá strana tedy leží u **X−**. Jde o souřadnicovou konvenci této instalace; názvy starších technických kolekcí nohou zůstaly zachované.

Pevný dok nese telefon 170 × 85 × 15 mm se středem přibližně **X −325, Y −32, Z 1119 mm** v neutrální pánvi. Displej míří vzhůru a k uživateli, jeho normála je od svislice odkloněná o 38°. Příhradové uchycení vede za pravou paží. V Blenderu **Vyjmout telefon** nejprve odjistí oba rohy a stáhne USB-C o 15 mm. Poté telefon překoná boční vodítka zvednutím o 26 mm kolmo k displeji s malým pohybem podél podložky. Následuje vytažení 98 mm dopředu spolu s pohybem k vnější hraně doku.

Krátká ohebná část u konektoru přechází do samostatné kabelové chráničky na kovové konstrukci a vede k původnímu USB portu zadní jednotky. Délka osy pevné části v CAD je **412,23 mm**. Přední úsek mění v geometrii délku mezi **49,35 a 57,57 mm**; při výběru kabelu je třeba počítat s rozdílem a skutečnou délkou koncovek, zajistit vůli a ověřit poloměr při odpojení. K napájení telefonu a konektorovým rolím viz [elektrotechnická poznámka](elektronika-a-rizeni.md).

## Ověření a servis

- Při osmi polohách vyjmutí v každé ze tří póz figuríny prošla kontrola průniků telefonu s tělem a zasouvaným jazýčkem USB. Nejmenší naměřená vzdálenost mezi vrcholy a protějším povrchem byla **15,98 mm**. Model má paže v omezeném počtu poloh. Volný švih rukou, aktivní dosah, použití berlí a skutečné uchopení telefonu ještě vyžadují zkoušku.
- Ve zkoušených nastaveních pásů, při vyjmutí telefonu a baterie i při servisním pohybu nové zástavby byly porovnány trojúhelníky se stávajícími viditelnými sítěmi a křivkami. Mezi novými a původními díly jsou očekávaná dosednutí patek na nosnou desku a připojení nového vedení k původnímu USB. U obou spon byla kontrolována přímá přední přístupová linie délky přibližně 50 mm. Výpočet nezahrnuje obálku prstů nebo rukavic.
- Bederní výstelky se při servisu mimo tělo nejprve odlepí, zvednou a v horním úseku se posunou více dopředu kolem štítu. Celkový posun je **32 mm dopředu a 145 mm nahoru**. Zachovány jsou přístupové osy k šesti šroubům bederní opory.
- Při porovnání s archivem souhlasí 1209 původních objektů podle jména, typu, rodiče, neutrální transformace a geometrie. U 17 přesunutých součástí telefonu souhlasí lokální geometrie. Bylo odebráno 36 objektů původního postroje, hrudního doku a USB a přidáno 77 objektů nové zástavby.
- Síly v páscích, deformace při dýchání, pevnost desky a patek, torze konzoly telefonu, odolnost telefonu proti pádu, ohyb kabelu a tolerance výroby zůstávají neověřené. Zvláště boční vyložení telefonu a vliv na ovládání berlí má smysl ověřit na přestavitelné stolní maketě.

## Reprodukce

[Štít a pásy](../design/skripty/stit_torza.py) · [Boční dok a USB](../design/skripty/telefon_na_ramu.py) · [Zástavbové kontroly](../design/skripty/overit-stit-torza.py) · [Délky, polohy, odstupy, porovnání s archivem](../design/skripty/overit-stit-funkce.py) · [Kamery náhledu](../design/skripty/nahled-stitu-torza.py). Zdrojem rozměrů jsou znovuotevřená geometrie a projektová figurína. Archiv před instalací má SHA-256 `04D1DBFDC472D43703E8923F77FFB020EB196451F0C834508C08121669727BF3`.

```powershell
blender -b design/studie/studie-usazeni-nohy.blend --python-exit-code 1 --python design/skripty/osazena-strana.py
blender -b design/hlavni-model/osazena-strana.blend --python-exit-code 1 --python design/skripty/overit-stit-torza.py
blender -b design/hlavni-model/osazena-strana.blend --python-exit-code 1 --python design/skripty/overit-stit-funkce.py
blender -b design/hlavni-model/osazena-strana.blend --python-exit-code 1 --python design/skripty/overit-zadovou-operku.py
```
