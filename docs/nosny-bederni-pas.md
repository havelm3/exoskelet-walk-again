# Nosný bederní pás

Po integraci pevné opory hrudníku 11. 12. 2026 zůstávají při předklonu bederní pás i nosič baterie v neutrální poloze vůči pánvi. S trupem se naklápí celý tento celek v kyčlích. Původní polohy samostatně nakloněného pásu uvedené níže jsou archivním měřením. V aktuální hlubší přednastavené poloze s pevným trupem je vzorkovaný odstup přezky od horní stehenní manžety 100,29 mm v zapnutém stavu a 96,08 mm při otevření a povolení o 30 mm. [Hlavní sestava a kontrola](stit-torza.md#aktuální-hlavní-sestava-se-dvěma-předními-oporami)

V sestavě v životní velikosti obepíná boky jeden široký pás s čelní rozepínatelnou přezkou. Kovová sedla připojují pravé a levé křídlo přímo k původním polovinám pánevní výztuhy. Dva dosavadní pásy výše na trupovém štítu zůstávají pro fixaci trupu. Jejich výchozí výšky jsou 1 144 a 1 205 mm, nová čelní přezka má střed ve výšce 954,56 mm. Rozměry vycházejí ze syntetické figuríny 170 cm. [Hlavní model](../design/hlavni-model/osazena-strana.blend) · [Čtyři pohledy](../design/nahledy/bederni-pas.png)

## Kotvení, výstelky a přezka

### Zvednutí čelní přezky a odstranění skenu

Podle uživatelského zákresu z 11. prosince 2026 byl z aktivní sestavy odstraněn spodní šedý plát viditelný mezi motory kyčlí. Změna proti předchozí verzi činí jednu souvislou část skenu s 5 534 vrcholy a 10 366 stěnami, ve výšce 780,92–870,00 mm. Čtyři ponechané ostrůvky skenu mají shodné souřadnice vrcholů i stěny. Kovová pánevní výztuha, kyčelní moduly a zádová opěrka zůstaly ve stejné sestavě. [Zákres](../design/nahledy/bederni-pas-uprava-reference.png) · [Čelní srovnání ze stejné kamery](../design/nahledy/bederni-pas.png)

Ve stoji se střed přední přezky posunul ze Z = 934,00 na 954,56 mm, tedy o **20,56 mm výš**. Výchozí střed obou kotvicích nášivek byl 938,56 mm, nášivky se posunuly o 16,00 mm nahoru. Cílovou výšku určuje skutečná polovina vzdálenosti mezi horním a dolním okrajem křídla v úhlu 144° u předního uchycení. Středy obou tahových stuh jsou na této výšce po celé volné délce. Současně se posunuly vratné konce, průvleky a místa ohýbání při rozepnutí. Nejbližší vzorkovaný vrchol součástí spony k povrchu horních stehenních manžet byl v hlubší poloze 42,88 mm při zapnutí a 37,76 mm při úplném otevření a povolení o 30 mm. [Kontrola zachování výřezů a vystředění](../design/skripty/overit-stred-prezky.py) · [Archiv s původní výškou](../design/archiv/osazena-strana-pred-zvednutim-prezky.blend)

Na každé straně spojuje dopředu tvarované křídlo o tloušťce 2,7 mm a samostatná výstelka oblast boku s předním popruhem. Největší modelová svislá šířka polstrování je 89,4 mm. Pěna má v radiálním řezu přibližně 9 mm uprostřed a 5,7 mm na okraji. Přední spodní lem je místně zvýšený až o 32 mm pro průchod horní stehenní manžety při ohnutí kyčle. Oddělené kotvicí nášivky propojují křídlo s přední a zadní větví. Přední tahové větve mají šířku 36 mm. Dvě poloviny přezky mají samostatný jazyk, dutinu a stavěcí můstky pro vrácené konce popruhu.

Navržený přenos síly vede z výstelky a křídla přes boční přípoj na vozík, z dvojice kladek do obloukové desky a dvěma vzpěrami do děleného sedla na kovovém rámu. Každé sedlo obepíná skutečný modelový průřez výztuhy a používá dva schematické šrouby M4. Při instalaci se rozeberou poloviny sedla, obejmou stávající výztuhu a znovu sešroubují. Nosná výztuha v modelu má původní geometrii bez dodatečných otvorů. Plastový pánevní sken měl přední pás a část skořepiny ve stejné síti. Při první úpravě místní výřez nad Z = 870 mm před Y = 168 mm odstranil zdvojený pás. Druhá úprava odebrala i zbývající spodní středový plát z téže části skenu. Čtyři samostatné části mimo tento plát zůstaly zachované.

Každý zachycený boční vozík obsahuje dvě kladky Ø8 mm v drážce široké 8,8 mm na poloměru 126 mm. Jmenovitá radiální vůle na stranu je 0,4 mm. Drážka umožňuje změnit sklon pásu na pevném rámu. V Blenderu poloha následuje tři polohy figuríny se sklonem 0°, 12° a 23°. Výchozí přední zapnutí lze rozepnout v ovladači **Sestava | ovládání obou nohou** pomocí **Rozepnout bederní pás**. Parametr **Obvod bederního pásu mm** mění dohromady využitou délku obou předních větví až o 30 mm. Odvinutí je spojené se zkrácením volných konců.

## Ověření a omezení

Kontrola znovu otevřeného hlavního modelu proběhla 11. prosince 2026 v Blenderu 5.2. U 1 302 původních objektů souhlasí podle typu lokální geometrie, vazba na rodiče a světová transformace v neutrálu s archivem. Jediným změněným původním objektem je sken pánevního pláště. Kontrola nohou vůči dříve schválené studii navíc porovnala 813 dílů a instancí ve stoji a v ohnutí. Maximální odchylka jejich světových souřadnic vyšla 0,00 mm.

| Zkouška na uloženém modelu | Výsledek |
|---|---|
| 13 poloh kyčlí 0–60° v krocích 5°, synchronně kolena 0–90°, každá poloha při třech sklonech pásu | 39 kombinací bez povrchového průniku pásu do kontrolovaných motorů, dílů kyčlí, dorazů, krytů a stehenních součástí. Vzorkované vrcholy pásu měly při třech vybraných konfiguracích od povrchu obou kyčelních motorů nejméně 68,22 mm. |
| Osm sestavovacích a servisních konfigurací | Mezi novými díly a viditelnými původními částmi se potkaly pouze čtyři poloviny sedel s příslušnou kovovou výztuhou. Drážky a vzpěry neprotínaly pohyblivé díly vozíků. Výsuv baterie zahrnoval 0, 25, 50, 75 a 100 %. |
| Seřízení obvodu o 0 / 15 / 30 mm | Součet délek předních tahových větví 106,31 / 121,31 / 136,31 mm. Volné konce měly v součtu 96,00 / 81,00 / 66,00 mm. |
| Rozepnutí v hlubším ohnutí | Větve se při rozepnutí odklánějí o 62° do stran a zvedají se o 25° kolem místního ohybu. Ověřená krajní servisní poloha uvolnila i spodní můstek spony od suchého zipu horní stehenní manžety. |

Ověření povrchů používá průniky triangulovaných sítí a vybrané vzdálenosti bod–povrch. Mezipolohy mezi vzorky, deformace při tahu a tření přezky vyžadují další ověření. [Kontrola pohybu a přístupu](../design/skripty/overit-bederni-funkce.py) · [Kontrola sestavy a servisu](../design/skripty/overit-bederni-pas.py)

V polohách stoj, mezifáze vstávání a hlubší ohnutí je nejmenší vzorkovaná mezera povrchu obou pěnových výstelek k nezatížené figuríně 1,76 mm anatomicky vpravo (X−) a 1,80 mm vlevo (X+). Je to výchozí geometrické usazení bez zatížení. Při skutečném přenosu síly se musí vytvořit kontakt a pěna se stlačí. Tlak na tělo, tření sedel, styková napětí kladek, pevnost šroubů a švů, zajištění západky, únavu a dosažitelný podíl nesené hmotnosti model neurčuje. Chod kladek pod zatížením a riziko zachycení ve vedení potřebují samostatnou fyzickou zkoušku na přípravku.

Kontrola čelního přístupu měří každou polovinu zapnuté přezky pěti rovnoběžnými paprsky z prostoru 90 mm před přezkou do vzdálenosti 12 mm před ní. Překážkami jsou figurína, pánevní plášť, obálka telefonu a textilní větve trupových pásů. Kontrola odhalí překážku v těchto směrech. Dosah konkrétní ruky a ovládání v rukavicích z ní určit nelze.

## Reprodukce

Z kořene projektu v Blenderu 5.2 použij příkazy níže. Generátor vychází z oboustranné studie, naváže na zádovou opěrku, štít a elektroniku a uloží hlavní soubor. Při ověřování se scéna otevírá z disku. Archiv předchozího hlavního modelu má SHA-256 `35b4ec53df1f23f0669a07b639e9bee26153f9a2f93b31b0589c01c2f1d3f83e`. [Archiv](../design/archiv/osazena-strana-pred-bedernim-pasem.blend) · [Zdroj pásu](../design/skripty/bederni_pas.py)

```powershell
blender -b design/studie/studie-usazeni-nohy.blend --python-exit-code 1 --python design/skripty/osazena-strana.py
blender -b design/hlavni-model/osazena-strana.blend --python-exit-code 1 --python design/skripty/overit-bederni-pas.py
blender -b design/hlavni-model/osazena-strana.blend --python-exit-code 1 --python design/skripty/overit-bederni-funkce.py
blender -b design/hlavni-model/osazena-strana.blend --python-exit-code 1 --python design/skripty/overit-stred-prezky.py
blender -b design/hlavni-model/osazena-strana.blend --python design/skripty/nahled-bederniho-pasu.py
```
