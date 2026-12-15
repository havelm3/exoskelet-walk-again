# Pevný trup 006 / 0.2.0 · uchycení a servis

Vydaná horní sestava má čtyři funkčně modelované závitové objímkové spoje, jištěné čepy všech čtyř bederních kladek a oddělitelná sedla obou předních výstelek. Audit zahrnul 145 původních pozic. U 80 z nich se vrcholy a trojúhelníky ve světových souřadnicích shodují s předchozím vydáním. Geometrie 65 pozic se změnila. Přibyly čtyři pojistky ART094. Celkem je v kusovníku 149 pozic a 46 artiklů. Katalogová pravá odpovídá X−. Rozměry trupu vycházejí ze zdrojové figuríny 170 cm. Ověřeno 12. 12. 2026.

[Model sestavy](../../../completation/sestava-006-uchyceni-trupu-s08/0.2.0/sestava.blend) · [Rozpad a řezy](../../../completation/sestava-006-uchyceni-trupu-s08/0.2.0/rozpad.png) · [Manuál PDF](../../../completation/sestava-006-uchyceni-trupu-s08/0.2.0/manual.pdf) · [Kusovník](../../../completation/sestava-006-uchyceni-trupu-s08/0.2.0/kusovnik.md) · [Matice protikusů pro každou pozici](matice.md).

## Zadní objímka ART053 a šrouby ART054

Čtyři původní hladké šrouby procházely dvěma hladkými čelistmi. Přední čelist nyní obsahuje dvě pravé vnitřní šroubovice M4 × 0,70. Každý šroub je souvislé těleso s vnějším závitem a válcovou imbusovou hlavou Ø7 × 4 mm, klíč 3 mm. Od dosedací plochy jsou postupně zadní čelist 10,60 mm, svěrná štěrbina 0,80 mm a přední čelist 10,60 mm. Délka 20 mm pod hlavou dává 8,60 mm zasunutí. K průchozímu výstupu zbývají 2,00 mm. Tato konstrukce nemá slepé dno.

Radiální vzorky dokončených boků na úseku 7,25 mm mají minimální mezeru 0,057 mm. Přímé posunutí o půl stoupání bez otočení vytváří přesah přibližně 0,364 mm. Při správném poměru otočení a posuvu zůstala v ověřených bodech vůle. K hlavám vedl ve složených i rozepnutých pásech volný osový prostor pro dřík nástroje Ø3,40 mm o délce přibližně 31 mm. Úchop rukojeti, tolerance výroby, předpětí, ztráta svěru a únavová životnost potřebují ověření na přípravku.

## Čep ART085 a pojistka ART094

Na každý čep Ø3,90 mm působí z vnější strany integrovaná hlava a z tělové strany samostatná radiální pružná pojistka. Ve složeném stavu vychází mezera mezi bočnicí a pojistkou 0,19 mm. Drážka má průměr 3,08 mm, tloušťka pojistky je 0,60 mm a její ústí má 2,49 mm. V drážce zbývá 0,13 mm axiální vůle. Kladka má mezi bočnicemi 0,70 mm axiální vůle a na čepu přibližně 0,10 mm radiální vůle. ART094 je nová zakázková pozice s konstrukční revizí shodnou s vydáním sestavy.

Pojistku sejmout radiálně, čep vysunout v ose ven **16 mm**, potom jej posunout podélně ve směru **+Y nebo −Y**. Příčný druhý krok byl prověřen 42 mm po 0,5 mm na všech čtyřech pozicích. Při pokračování přímo v ose se v testu při 19 i 24 mm hlava protla s pánevním obloukem. Geometrický model rozevření pojistky a dráha při sejmutí prošly vzorkovanými kontrolami styku s ostatními díly. Vyžadují se fyzické zkoušky rozevření, opotřebení v drážce, zachycení při tahu a odporu kladky. [Výsledky včetně kolizí přímé dráhy](servis-kladek.json).

## Přední výstelky ART073 a čtyři sedla ART076

Na rubu každé přední výstelky jsou dva pružné knoflíky proti hornímu a dolnímu pásu. Tělová plocha zůstává hladká. Sedlo je slepé, s nominálním hrdlem Ø3,90 mm, dutinou Ø6,52 mm a hloubkou 3,18 mm. Nominalní krček Ø3,20 mm přechází do hlavy Ø5,86 mm. Ve skutečné polygonální síti vychází radiální zachycení přibližně 0,97 mm, boční vůle přibližně 0,34 mm a prostor na dně 0,39 mm. K nosnému popruhu je v nejbližším ze čtyř kontrolovaných osových řezů 0,95 mm. Zůstává nejméně 0,60 mm materiálu sedla za dutinou. Nosný popruh v místě sedla nevyžaduje otvor.

Ovladač **Uvolnit přední výstelky** nejprve zmenší pružné hlavy, poté oddálí výstelky od pásů. Ve 20 bodech sestavy (čtyři knoflíky × pět poloh pásů) zůstávají nasazené hlavy zachycené. V 88 kontrolách (čtyři knoflíky × jedenáct poloh uvolnění × oba koncové stavy pásů) byly vzorkovány vrcholy hlav proti dutinám sedel. Po úplném sejmutí je vzorkovaná nejmenší vzdálenost celé výstelky od odpovídajících sedel 11,36 mm. Animace idealizuje poddajnost. Zkouška musí určit sílu odpojení mokré a suché součásti, trhání, přilnutí elastomeru k pěně, čistitelnost a místní tlak. [Řez výstelkou](rez-vystelkou.png) · [Naměřené hodnoty](overeni.json).

## Další uchycení nalezená při auditu

| Pozice řešené ve druhém vydání | Modelované uchycení | Zbývající fyzická zkouška |
|---|---|---|
| 4 sestavy 051/052 a 4 sestavy 079/080 | M5×22 přes 17mm stoh a 4mm matici, přesah 1 mm. M4×32 přes 26mm stoh a 4mm matici, přesah 2 mm. Vnější a vnitřní závity mají stejnou pravou šroubovici. | Předpětí, odolnost proti povolení, povrch a únosnost. |
| 6 přírubových šroubů 063 a 4 šrouby stojiny 072 | M4×8 prochází 3 mm příruby a zasahuje 5 mm do 061. M4×12 prochází 8 mm a zasahuje 4 mm do 071. Slepá dna jsou po usazení vzdálena 1 mm. Dolní 061 mají plné boky v původní oblasti kabelového výřezu. | Krátký záběr u 071, vytržení, svařování patek k desce. |
| 4 čepy 067 bočních výstelek | Dvouhlavý poddajný nýt prochází štítem 065 a podříznutím rubu 066. Před vnitřní hlavou zbývá nejméně 4,74 mm výstelky. | Odtrh hlavy, dotyková síla a opakovaná rozborka. |
| 4 pevné kotvy trupových pásů 074 | Dvoukoncová kotva prochází jedním dříkem štítem 065 a druhým začátkem pásu 075. Roznýtované konce zajišťují obě strany otvorů. Ve složeném stavu nejsou průniky s cizími díly. Při výměně se nýt odvrtá. | Vyztužení otvoru textilu, vytržení, únavová odolnost můstku a výroba dvouhlavého spoje. |

Tři spony v pěti vzorkovaných polohách své dráhy vykázaly rostoucí rozestupy. Oba trupové pásy měly mezi otevřenými polovinami 58,00 mm, bederní 70,56 mm. U zavřených vyšly 0,00 mm a 0,20 mm. U 077/093 zůstává výběr skutečné pružné západky a ověření síly přezky otevřené. Matice uvádí jako otevřené také spoje zadních stojin s deskou 055/056, svary patek 061/071, přechody kov–polymer u 064 a 069/070, oba konce 089, sešití nášivek 090 a zadního popruhu 092 i upevnění textilních rubů. Blízké povrchy nebo propojené pózy v Blenderu samy únosnost neprokazují. Připojení ke kyčlím používá 12 referencí z 005 / 0.3.0. Úplná zkouška trupu na člověku nebyla provedena.

## Reprodukce a rozsah kontroly

Z kořene projektu spusť nejprve v Blenderu 5.2 pomocí `-b --python-exit-code 1 --python` postupně [audit výchozí sestavy](audit.py), [konstrukci](konstrukce.py), [ověření spojů a přezek](overit-spoje.py), [ověření servisních drah](servis-kladek.py) a [výpočet náhledů](nahledy.py). Poté v Pythonu s NumPy, Pillow, reportlab, pypdf a Popplerem spusť postupně [vydání karet a kusovníku](vydat.py), [montážní PDF](manual.py) a [kontrolu vydání](kontrola-vydani.py).

Kontrola znovu otevírá novou sestavu i 39 jednotlivých změněných variant. Každá nová síť má uzavřené hrany. Osové a radiální vzorkování 42 spojových míst doplňuje matici všech 149 pozic. Číselné vzdálenosti platí pro jmenovitý polygonální model. Přímé vzorkování povrchu nenahrazuje výrobní toleranci, pružnost, ohyb nástroje ani průkaz držení člověka.

Ověřované zdroje zahrnují hlavní model, osobní P001 a sestavu kyčlí 005. Převzatá revize 006 / 0.1.0 má SHA‑256 `973D685010B4EA7283FEE9DA64C642609C883524D4363C84926DA325734F6416`. [Referenční SHA a inventář](../0.1.0/inventar-zdroju.json) · [Kontrola nového vydání](vydani.json).

## Předběžné posouzení nosnosti bočního vedení bederního pásu

12. 12. 2026. Výřez z rozpadu ukazuje oblast obloukové vodicí desky ART081, vzpěry ART082 a kladkového vozíku ART083–085. Podklady sestavy ověřují geometrii a jištění čepu. Únosnost této cesty zatížení je otevřená, zejména na obou koncích přípoje ART089. Tah mimo rovinu uchycení vyvolává ohybový moment M = F × e, kde e je kolmá vzdálenost od osy působící síly k posuzovanému uložení. Vedle ohybu vedení a vzpěry je nutno zkontrolovat vytržení či prokluz uchycení, otlačení otvorů a chování při opakovaném jednostranném zatížení. Axiální pojistka čepu sama únosnost uložení neprokazuje.

Pokud vozík pouze nastavuje polohu pásu, doporučená varianta vede tah pásu samostatnou mechanickou kotvou přímo do tuhého pánevního rámu. Pokud má vozík přenášet síly od trupu, je nutné určit síly a jejich směry při předklonu v kyčlích, vstávání a asymetrickém zatížení, poté ověřit celý řetězec staticky a cyklicky na přípravku bez člověka. Návrhových 110 kg celého poháněného systému nelze přímo převést na zatížení jednoho vozíku.

Zdroje jsou model 006 / 0.2.0, [matice protikusů](matice.md) a jako metodická reference k mechanickým zkouškám [21 CFR 890.3480](https://www.govinfo.gov/content/pkg/CFR-2025-title21-vol8/pdf/CFR-2025-title21-vol8-sec890-3480.pdf), ověřeno 12. 12. 2026.

### Výpočtová kontrola 12. 12. 2026

Zdroj geometrie je [export pozic složeného CAD modelu 006 / 0.2.0](pozice.json). Použit je svislý bodový tah ve středu obálky ART089. Horizontální vzdálenost tohoto bodu od středu vnitřní bočnice ART083 je 14,47 mm na X+ (pozice 134/114) a 10,56 mm na X− (135/116). Jde o geometrickou aproximaci ramene vůči referenčnímu bodu, protože skutečná poloha předání sil a tuhost obou spojů ART089 zůstávají otevřené. Zvolená síla slouží ke srovnání, provozní zatížení nebylo stanoveno.

| Zkušební síla | Moment X+ | Moment X− | Nominální ohyb čepu | Průměrný dvojitý smyk čepu |
| ---: | ---: | ---: | ---: | ---: |
| 100 N | 1,45 N·m | 1,06 N·m | 25,8 MPa | 4,2 MPa |
| 300 N | 4,34 N·m | 3,17 N·m | 77,3 MPa | 12,6 MPa |
| 500 N | 7,24 N·m | 5,28 N·m | 128,8 MPa | 20,9 MPa |

Moment je F × e. Čep Ø3,90 mm byl samostatně idealizován jako prostě podepřený přes 6mm čistou mezeru s celou zadanou příčnou silou na jedné kladce ve středu. Pro ohyb platí M = F × L / 4 a W = πd³ / 32. Pro smyk platí τ = F / (2A). Výpočet nepokrývá skutečnou vzdálenost reakcí v bočnicích, kontakt, vrub, šikmé zatížení ani přídavné reakce vyvolané momentem na vozíku. Rozdělení síly mezi kladky není doloženo. Výsledky nelze použít jako mez únosnosti nebo součinitel bezpečnosti.

Při stejném svislém tahu vychází geometrický moment na X+ přibližně o 37 % vyšší. První fyzická zkouška tedy má zahrnout jednostranné zatížení X+ na přípravku s reálnými protikusy. Podmínkou vyhodnocení je výrobní specifikace obou konců ART089, materiálu čepu a opor. Sleduje se prokluz, trvalá deformace a volný chod kladek před zatížením a po odlehčení. Fyzická zkouška neproběhla.
