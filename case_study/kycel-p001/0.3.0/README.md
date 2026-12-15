# Šroubovaná patka čelní clony · 005/0.3.0

![Srovnávací řez původním a novým uložením](patka-pred-a-po.png)

Čelní clonu každé pasivní kyčle P001 drží dva šrouby ART030 v samostatných patkách ART028. Ve vydání 0.3.0 má patka vnitřní pravý závit pro ART030 a vnější pravý svorník zašroubovaný do nosiče ART045. Při sejmutí clony zůstává mechanicky zachycená v nosiči. Plošné lepení patky a čtyři filmy ART029 byly v obou kyčlích odstraněny. Ostatní lepicí vrstvy 033, 041 a 044 si zachovávají původní úlohu. Ověřeno 11. 12. 2026. [Blender](../../../completation/sestava-005-kycel-s08/0.3.0/sestava.blend) · [Rozpad](../../../completation/sestava-005-kycel-s08/0.3.0/rozpad.png) · [Manuál PDF](../../../completation/sestava-005-kycel-s08/0.3.0/manual.pdf) · [Matice všech 100 pozic](matice.md).

## Zástavba a změněné díly

Výchozí [005/0.2.0](../0.2.0/drobne-dily.md) měla u ART028 hladký válcový pilot a 0,25mm film k nosiči. Měření na všech čtyřech montážních osách dalo 27,60 mm souvislé tloušťky původního nosiče. Nový slepý otvor pro M4 sahá 6,50 mm od dosednutí a v ose za jeho dnem zbývá 21,10 mm materiálu. Odebrání lokálního materiálu může ovlivnit pevnost původního zatíženého nosiče. [Řezy, radiální stěny a otvory](overeni.json).

| Komponenta | Vydaná varianta | Rozměrová změna |
|---|---|---|
| ART028, společná pro čtyři místa | [kycel-svornik-m4, 0.2.0](../../../completation/028_kotevni-patka-vnitrni-clony/varianty/kycel-svornik-m4/revize/0.2.0/popis.md) | Jedno ocelové těleso s AF6, od čela k rameni 3,39 mm, celková délka 8,39 mm, vnější čep délky 5,00 mm. |
| ART045 | [pravá 0.2.0](../../../completation/045_nosny-pripoj-kycle-k-panvi/varianty/kycel-prava/revize/0.2.0/popis.md) a [levá 0.2.0](../../../completation/045_nosny-pripoj-kycle-k-panvi/varianty/kycel-leva/revize/0.2.0/popis.md) | Dva skutečné závitové protikusy M4 na R65,20 mm. Vzorkovaná nejmenší radiální stěna vyšla 2,24 mm na levé dolní pozici. |
| ART030 | [společná 0.2.0](../../../completation/030_sroub-kotevni-patky-clony-m2-5/popis.md) | Původní tvar s plnou pravou šroubovicí, L3,20, nízká hlava Ø4,4 × 0,88 a AF1,70. |
| ART029 | vydání v kolenu i archivu zachováno | Z obou aktuálních kyčlí odebrány čtyři kusy. Pár má 100 fyzických kusů, 50 na kyčel. |

## Závitové páry změřené na obou stranách

| Pár | Geometrické zasunutí | Konzervativní rozsah plného společného profilu¹ | Rezerva ke dnu |
|---|---:|---:|---:|
| 030 → 028, M2,5 × 0,45 | 2,09 mm | 1,47 mm, 3,27 otáčky | 0,80 mm |
| 028 → 045, M4 × 0,70 | 5,00 mm | 4,02 mm, 5,74 otáčky | 1,50 mm |

¹ Rozsah vynechává náběhy a výběhy obou protikusů. Na jedenácti řezech v rozsahu se znovu ověřila hloubka profilu po obvodu obou těles. Hloubka hotového plného závitu musí být změřena skutečným kalibrem. Rozložení sil mezi závity a přenos při předpětí nebyly počítány.

U čtyř šroubů a čtyř svorníků jsou obě šroubovice pravé, na levé straně byl použit vlastní prostorový obrat. Ve jmenovité fázi byla nejmenší vzorkovaná radiální vůle přibližně 0,033 mm pro M2,5 a 0,057 mm pro M4. Při přímém posunu o půl stoupání bez otočení se boky střetly. Šestnáct mezikroků povolení kombinujících otočení a odpovídající posun vyšlo u každého páru s kladnou vůlí. Průchod zakroucenou dráhou dokládá geometrickou kompatibilitu. Reálný závit musí splnit zvolené tolerance, na zatíženém boku musí skutečný kus po dotažení dosednout.

Řezy ověřily společnou rovinu hlavy s clonou, clony s čelem šestihranu a ramene šestihranu s nosičem. Původní nominální překryv 0,010 mm mezi clonou a patkou byl odstraněn. Dva předpokládané závitové spoje s předpětím tvoří mechanickou cestu z clony do nosiče. Kontakty původních dorazů v kyčli zůstávají na svých nosných dílech. [Zdrojová měření ve všech čtyřech pozicích](overeni.json).

## Montáž, jištění, servis

Patku nejprve usaď samostatnou hlavicí AF6 až na rameno. Vnější M4 je navržen s doplňkovým středně pevným závitovým zajišťovačem LOCTITE 243 na čistém kovovém závitu. Dávku, vytvrzení v kombinaci zvolené oceli a hliníku a skutečný montážní moment musí stanovit zkouška podle technického listu. Před nasazením malého šroubu nech vnější spoj vytvrdit a na patce a nosiči udělej kontrolní značku. Ověř, že při povolování 030 zůstává vnější M4 utažený. Pokud se značka posune, sestavu rozebírej podepřenou na přípravku a obnov zajištění. Údaje z testů výrobce na M10 nepoužívej jako hodnoty pro zdejší M4. [Henkel, technický list z dubna 2025, uložený 11. 12. 2026](../../../docs/navody/henkel-loctite-243-tds.pdf).

Přímá obálka tenkostěnné hlavice s vnějším Ø8,40 mm a délkou 27 mm prošla u všech čtyř patek po odstranění clony a jejích šroubů. Jde o geometrickou obálku, skutečný nástroj je třeba změřit. Čelní clona s lemem, pánevní příložka a odpojená zadní komora prošly na obou stranách deseti kroky výsuvu do 32 mm při příslušném odstrojení. Kontrola celého uloženého kloubu od 0 do 60° po 5° vyhodnotila 12 766 dvojic pevných a pohyblivých těles a nalezla čtyři očekávané krajní dotyky pánve se stehnem při 0° a 60°. Pohyb mezi vzorky, deformace, bezpečnost proti skřípnutí a použití na člověku nebyly ověřeny. [Servisní kroky](servis.json).

## Reprodukce a zdroje

Výchozí sestava má SHA-256 `31616E4D826728E177505F9E677BE4373D22311923B4E9132160FB45F81D4981`. Znovu byly porovnány kontrolní součty hlavního Blenderu i osobní soustavy P001. Všechny tři vydané díly mají po novém otevření jednu uzavřenou souvislou síť. [SHA obou modelů a výsledky](overeni.json) · [Strojový kusovník s přesnými verzemi](../../../completation/sestava-005-kycel-s08/0.3.0/composer.json).

V Blenderu 5.2 z kořene projektu spusť postupně následující skripty pomocí `-b --python-exit-code 1 -P` a příslušné cesty. [patka.py](patka.py) sestaví katalogové modely i montáž. [zkontrolovat.py](zkontrolovat.py) změří závity a pohyb, [servisni-drahy.py](servisni-drahy.py) servis, [nahled.py](nahled.py) vykreslí díly. Poté Pythonem s NumPy, Pillow a reportlab spusť [vydat.py](vydat.py), [rez.py](rez.py) a [manual-pdf.py](manual-pdf.py). Původní srovnávací řez pro obrázek vzniká opětovným spuštěním [měření předchozí verze](../0.2.0/dosednuti-drobnych-dilu.py). Poppler a pypdf kontrolují výkresy. [Kontrola celého vydání](overit-vydani.py).

Porovnání neutrální montáže podle skutečných vrcholů ve světových souřadnicích a indexů trojúhelníků našlo 164 dalších sítí beze změny. Geometricky upraveny byly čtyři patky a oba nosiče, odstraněny byly čtyři filmy. [Porovnání vydání](srovnani-siti.json) · [Reprodukční skript](porovnat-site.py).
