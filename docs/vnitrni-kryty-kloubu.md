# Vnitřní kryty kyčlí a kolen

Stav CAD 10. 12. 2026 pro oboustrannou sestavu v životní velikosti. Hlavní model obsahuje také [boční uzávěr a jeho srovnání](#boční-uzávěr-dorazů). Čtyři samostatné pevné clony leží mezi tělem a pohyblivým unášečem s prstem dorazu. Přepínač **Sejmout vnitřní kryty** na hlavním ovladači zobrazí prostor pod clonou. Při vypnutí levé nohy se skryjí i její montážní patky. [Hlavní Blender](../design/hlavni-model/osazena-strana.blend) · [Kyčel a koleno před a po](../design/nahledy/vnitrni-kryty.png)

Střední část Ø124 mm zakrývá čelo náboje, šrouby a kroužek IKO Ø120 mm. V úhlovém sektoru dorazů přechází do poloměru 73 mm a přehýbá se přes obvod. Celá clona je připevněna na pevné straně. Na tělovém povrchu není posuvná dělicí spára mezi dvěma částmi krytu. Pevnost ani odolnost zaoblených hran proti zachycení oblečení nebyly stanovovány.

| Rozhraní | Nominální geometrie |
|---|---|
| Čelní stěna | 2 mm, tělová plocha na lokálním X +1 mm |
| Úhlový sektor rozšířené části | kyčel 11–105°, koleno −135 až −11°; měřeno od svislice dolů směrem k zadnímu +Y |
| Radiální mezera od vnitřní stěny lemu R71 k vnějšímu okraji pohyblivého prstu R68,5 | 2,5 mm |
| Axiální mezera mezi čelní stěnou a prstem, mimo patky | 3,49 mm z X 3,01 na 6,5 |
| Axiální mezera k čelu pevných čelistí, mimo patky | 3,39 mm |
| Axiální přesah obvodového lemu za pohyblivý prst | 2,0 mm z X 12,8 na 14,8 |
| Zajištění a prostor pro objímání | na každé cloně dvě zapuštěné M2,5 do samostatných patek Ø7 mm; návrhová lepicí vrstva 0,25 mm |

Patky dosedají na pevné boční plochy čelistí. U kyčlí se nejprve zpřístupní vnitřní strana sejmutím pánevního pláště. Při ponechaném plášti se v diskrétním testu přímého výsuvu objevil průnik po 10 mm u X+ a po 4 mm u X−. Kolena mají přímý přístup i s pláštěm. Při servisu se vyjmou oba šrouby a clona se vysune axiálně směrem k tělu na odstaveném nezatíženém zařízení bez uživatele. Materiál patek, příprava lepeného povrchu, odolnost spoje proti odloupnutí, stav závitu a potřebný způsob jištění šroubů patří k ověření na přípravku. Poškozený kryt nesmí nést sílu dorazu.

## Co bylo změřeno

V Blenderu byly vzorkovány dvojice kyčel/koleno po 1° od 0/0 do 60/60, dále od 60/61 do 60/90 a samostatné kombinace 0/90 a 60/0. Kontrola hledá průsečíky skutečných trojúhelníků všech čtyř clon s blízkými nosníky, pohyblivými částmi, dorazy, kanály, vodiči, manžetami a kryty. Jde o 93 kombinací v jedné rovině. Tři předvolby těla posuzují vůli k povrchu referenční figuríny. Zvlášť se kontroluje vytažení clony bez figuríny v neutrálu do 108 mm, s pánevním pláštěm předem sejmutým u kyčlí. [Zkouška pohybu](../design/skripty/overit-vnitrni-kryty.py) · [Přístup a vytažení](../design/skripty/overit-pristup-kryt.py)

Kolmé paprsky kontrolují pokrytí v oblasti čelistí a celé úhlové dráhy prstu v řezu po 0,5° a 1 mm v poloměru. Šikmé paprsky z čel obou hran pohyblivého prstu v rozsahu R61–68,5 mm a na dvou stanicích v jeho tloušťce míří z nebezpečného místa k tělu 30° od osy, v osmi azimutech a po 1° otočení kloubu. Zahrnuty jsou stěna, zahnutý lem a hlavy šroubů. Jde o přímé dráhy nulově tlustého paprsku. Pohyb poddajného prstu z boku, zavlečení textilu, deformace při opření, vnější strana kloubu a odtržení krytu mají jinou geometrii. Pro posouzení ochrany je potřeba stolní zkouška přístupnosti odpovídajícími sondami, ověření upevnění, průhybu, tolerancí a kontaktu hran při zatížení. [Zdroj geometrie](../design/skripty/vnitrni_kryty.py)

Po opětovném otevření finálního souboru test ve všech 93 kombinacích prošel bez průniku clon s kontrolovanými mechanickými díly a vedením. Také všech 29 184 šikmých drah v zadaném vzorku zastavila clona nebo hlava šroubu. Při všech třech párových předvolbách byla nejmenší vzdálenost vzorkovaných vrcholů clony od povrchu figuríny u kyčle X+ 39,80 mm, u kyčle X− 32,41 mm a u obou kolen 26,35 mm. Vypočtené mezery závisí na hrubém tvaru figuríny. U původních čelních krytů zbýval vně lemovaného sektoru mezi nehybnou hranou a pohyblivým nosníkem vstup z boku. Zkouška s přímými paprsky nenahrazuje posouzení střižných nebo vtažných hran z boku.
Pro navazující posouzení přístupnosti použít principy pevných krytů a bezpečnostních vzdáleností jako podklad pro zkušební metodiku. Rozsah použitelnosti na nositelný exoskelet a podmínky fyzické zkoušky je potřeba stanovit podle konkrétního rizika. [ISO 14120](https://www.iso.org/standard/59545.html) · [ISO 13857](https://www.iso.org/standard/69569.html)

## Boční uzávěr dorazů

Na obou kyčlích i kolenou přibyla za pohyblivým prstem pevná zadní kapsa. Z každého jejího konce vede radiální přepážka směrem k náboji. Tyto přepážky blokují šikmý vstup uvnitř obrysu ložiska. Druhý lem kapsy překrývá obvod původního čela. U výstupu pohyblivého nosníku je nasazen souosý hladký kotouč spojený s nábojem. Po jeho obvodu běží měkká obruba upevněná k čelní cloně. Díky soustředným plochám má vstup mezeru stejné nominální šířky ve všech úhlech. Sedla a těsnění jsou samostatně viditelné díly. [Hlavní Blender](../design/hlavni-model/osazena-strana.blend) · [Původní stav, nový uzávěr a rozpad](../design/nahledy/bocni-kryt.png) · [Archiv čelních krytů](../design/archiv/osazena-strana-se-celnimi-kryty-archiv.blend)

| Detail | Nominální geometrie |
|---|---|
| Kapsa a původní obvodový lem | radiální spára 1,1 mm a axiální přesah 4,1 mm; oba díly stojí |
| Měkká čelní obruba a rotující kotouč | R60,9 vůči největšímu R59,85, nominálně 1,05 mm radiálně |
| Pohyblivý prst a zadní stěna | 2,3 mm axiálně; u koncových přepážek nejbližší přípoj začíná na X13,45 za zadní plochou prstu X12,8 |
| Vnější obrys komory | nově do R75,6, dříve R73 mm |
| Vnitřní stírací břit přepážek | konstrukční vnitřní R39,48; tenký poddajný kraj před pevnou přepážkou R39,6 |

Přepínač **Pouze sejmout čelní clony** ukáže rotující překryv a pevnou kapsu pod čelem. **Sejmout vnitřní kryty** odkryje i mechanismus dorazu. Při fyzickém servisu odchází čelo s měkkou obrubou směrem k tělu. Kapsa nese přední a zadní vratný lem, průběžné přepážky a úchyty na pevných čelistech. Výrobní návrh musí řešit pořadí montáže pevné kapsy do otevřeného kloubu a ověřit trvanlivost spoje k nepohyblivým čelistem i spoje kotouče k náboji. Úplná výměna zadní kapsy na sestaveném pohonu nebyla simulována. Stírací hrana a lepené sedlo jsou koncepční. Materiál, tuhost, únava, teplotní roztažnost a rozměrové tolerance vyžadují výběr a zkoušku.

Porovnávaly se stejné geometrie pevných čelistí, prstu, jeho nosného dílu a vnějšího kroužku ložiska spolu s příslušnou variantou krytu. Ze tří poloměrů a tří axiálních stanic těsně vedle každé hrany prstu vedou z modelu úsečky délky 110 mm. Úhly kloubu jsou vzorkovány po 1°, směr po 15° v obou souřadnicích. V krajní poloze se vynechává hrana již v kontaktu s čelistí. Zkouška zaznamenává volnou přímou cestu až do konce úsečky. [Skript přístupu](../design/skripty/overit-bocni-pristup.py)

| Kloub | Počet drah na jedné straně | Volné v archivu | Volné s novým uzávěrem |
|---|---:|---:|---:|
| Kyčel 0–60° | 287 280 | 36 992 | 0 |
| Koleno 0–90° | 430 920 | 57 680 | 0 |
| Obě kyčle a obě kolena | 1 436 400 | 189 344 | 0 |

U původní varianty se paprsky dostaly z oblasti sevření i do stran a dozadu. Nová kapsa v tomto vzorku uzavřela všechny přímé dráhy. Samostatně se hledají průsečíky přídavných stěn s nosníky, pohonem v blízkém okolí, kabelovými kanály a ostatními díly při pohybu, včetně vzájemného střetu pohyblivých a pevných částí krytu. Rotační souosost odstraňuje proměnlivou klínovou spáru na vstupu. Úzká obvodová spára stále sousedí s pohyblivým povrchem. Přímý paprsek nevyhodnotí poddajný prst, vlákno textilu, přitlačení do spáry, průhyb břitu, zablokování úlomkem ani ztrátu krytu. Potvrzení ochrany proti sevření a vtažení vyžaduje zkoušku na stolici s odpovídajícími sondami, oděvem, silami a tolerancemi. [Zdroj geometrie](../design/skripty/bocni_uzaver.py) · [Kontrola pohybu](../design/skripty/overit-bocni-uzaver.py) · [Měření obvodových vůlí](../design/skripty/overit-vule-bocniho-krytu.py)

Po znovuotevření byly po 1° změřeny vrcholy měkkých částí vůči trojúhelníkům rotoru. U obou boků obou kloubů vyšlo nejméně 1,107 mm od vzorkovaných vrcholů obruby k překryvu. Na koncovém měkkém břitu bylo minimum 0,280 mm k nosnému dílu. Tato malá modelová mezera je citlivá na toleranci a průhyb. Před návrhem výroby je nutná kontrola skutečného házení a chování břitu při dotyku a znečištění. Uložená verze s bočním uzávěrem má SHA-256 A1019BC0294BE4D68AD64913649DE236B053163DC547AB78536518441CAC5C41; archiv předchozího čelního krytu má SHA-256 8084BF79F42FBD3B840939801069B681E53A898BA15D849437EB8F0E2825A77A.

V neutrálu a obou párových předvolbách vstávání bez průniku s figurínou byla nejmenší vzorkovaná vůle nových dílů k tělu 28,28 mm u kolenní obruby. Původní čelní kryt zůstává blíže, nejméně 26,35 mm. Servisní kontrola zahrnuje i nový rotující kotouč a pevnou kapsu při vysouvání čela s obrubou do 108 mm. U kyčlí předpokládá sejmutý pánevní plášť. Porovnání s archivem potvrdilo nezměněné síťové souřadnice, topologii, tvarové klíče a rodičovské vazby všech 120 dílů zádové sestavy včetně postroje a baterie.

Poslední kontrola finálního souboru při 93 dvojicích úhlů skončila bez nalezených průniků doplněných částí s kontrolovanými sousedy a mezi pevnými a rotujícími částmi nového uzávěru. Původních 820 dílů a instancí se při samostatném porovnání shodovalo se zdrojovou studií ve stoji i ohybu, největší odchylka světových souřadnic vyšla 0,000 mm.
