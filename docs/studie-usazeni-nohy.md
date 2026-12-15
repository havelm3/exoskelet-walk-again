# Usazení osazené nohy ve stoji a při vstávání

[Místní PDF prací z arXiv](arxiv/README.md)

Ověřeno 10. 12. 2026 v Blenderu 5.2. Vycházíme z hlavní sestavy v životní velikosti. X+ označuje její mechanicky osazenou stranu v souřadnicích projektu. Protější X− nyní obsahuje druhou osazenou nohu. Původní sken X− lze přepnout ovladačem studie. [Samostatná studie v Blenderu](../design/studie/studie-usazeni-nohy.blend) · [Náhled tří poloh a kolene](../design/nahledy/studie-usazeni-nohy.png)

Schválená mechanika této studie byla 10. 12. 2026 převzata do [hlavní oboustranné sestavy](../design/hlavni-model/osazena-strana.blend). Animaci vstávání a měřicí značky lze dál použít ve zdejší samostatné studii. [Ovládání hlavního modelu a ověření shody](../design/README.md#hlavní-oboustranná-sestava)

## Pánevní výztuha a silová trasa

Oboustranná studie se otevírá s výřezy na X+ i X−, samostatnou zadní výztuhou a čtyřmi místními měniči. Na objektu **FIT X+ | ovládání studie** přepni **Pánev před úpravou** pro porovnání původní geometrie. **Silové vedení bez vík** odkryje DC kanály a pohyblivé smyčky. Snímek 1 je stoj a snímek 40 poloha při začátku vstávání. Ověřeno na znovuotevřeném souboru 10. 12. 2026 v Blenderu 5.2. [Model](../design/studie/studie-usazeni-nohy.blend) · [Náhled před a po](../design/nahledy/panev-rozhrani.png)

Původní síť pánve má 73 493 hran s jiným počtem sousedních ploch než dvě. V samostatné odvozené síti jsou její povrchové trojúhelníky místně oříznuty. U každé kyčle jsou výřez podle oblouku Ø136 mm, navazující okno pro rameno nosiče a průchod horní části výztuhy. Na X+ je navíc lokální výřez pro stávající senzorový rozbočovač. Výrobní tloušťku a olemování otvorů bude určovat skutečný plášť. [Generátor](../design/skripty/panev_rozhrani.py)

| Nejmenší vzdálenost od odvozeného pláště ve stoji | X+ | X− |
|---|---:|---:|
| Pevný vnější kroužek IKO | 7,926 mm | 7,926 mm |
| Nosný přípoj po doplnění vrtání | 9,600 mm | 7,630 mm |
| Nová polovina zadní výztuhy | 3,420 mm | 3,191 mm |

Pro původní sken kontrola opakovaně nalezla křížení trojúhelníků nosiče i IKO na obou stranách. Tabulka pro upravený plášť zahrnuje minimum mezi vrcholem a plochou i mezi hranami dvou trojúhelníků. Při vstávání drží plášť, nosič a zadní výztuha vzájemnou polohu. V devíti geometrických polohách od 0°/0° do 55°/64° nedošlo u těchto dvojic ke křížení. Nejnižší vzorkovaná vzdálenost nové výztuhy od nominální figuríny byla 46,63 mm, u nových silových dílů 49,32 mm. [Měření obou stran](../design/mereni/panev-rozhrani-mereni.csv)

**Uložení a demontáž.** Síly mezi nosiči obou kyčlí má přenášet dvoudílný tuhý oblouk. Každá jeho boční patka dosedá na nosič čtyřmi M4 s otvorovou roztečí 14 × 10 mm, průchody Ø4,5 mm a vnitřní závitovou příložkou. Závity jsou ve studii schematické. Obě poloviny se vzadu spojují příložkou se čtyřmi M5. Přesné materiály, délky závitů, přenos do trupového závěsu, únava, únosnost a přípustné zatížení vyžadují výpočet a zkoušku na stolici.

Pro rozebrání na přípravku po odpojení rozvodu a vyjmutí zadní příložky a bočních šroubů odsuň polovinu **40 mm ven a pak 260 mm vzhůru**. Kontrola porovnala 17 poloh na každé straně s pláštěm, nosičem a ponechanými kabelovými díly. U všech osmi M4 prošla kontrola průchodu vrtem a přístupu osovým nástrojem Ø4,6 mm v délce 35 mm. Vysunutí do strany na jediný dlouhý záběr vede ke křížení s kyčelním kanálem. Přístup k maticím M5 a vyjmutí celé kabelové montáže bude třeba před výrobou ověřit na přípravku. [Servisní zkouška v Blenderu](../design/skripty/servis-panev-rozhrani.py)

**Napájení.** Každá strana má na zadním oblouku odpojitelný přívod jištěné DC větve a dva výstupy pro místní měniče. U/V/W jsou tři oddělené krátké vývody v chráněné kapse mezi motorem a měničem u téže osy. Do měniče vstupuje DC pár v děleném kanálu přes průchodku s vloženým elastomerovým odlehčením tahu. Na pevném přívodu kyčelního motoru nevzniká pohyb mezi pánví a jeho statorem. Druhá DC větev prochází přes kyčel v oddělené kazetě a pak po stehnu do měniče kolene. Stator kolenního motoru se pohybuje se stehnem, takže svazek nekříží kolenní osu. Snímací kanály u obou typů kloubů ustoupily místním axiálním odsazením až 22 mm. [Podklady k napájení a regulátoru](pohony-75kg.md#zapojení-a-montáž-ake90-8)

Měnič má vyhrazený prostor podle vnějších rozměrů dostupného CAD 76,32 × 85,33 × 12,69 mm. Magnet a čip jsou samostatné orientační díly se společnou osou a 1mm jmenovitou mezerou. Před výrobou je nutné na skutečném motoru a desce potvrdit azimut vývodů U/V/W, přesné upevnění PCB, osazení konektorů a chlazení. [Podklady výrobce k montáži](navody/ake90-8-instalace-regulatoru.pdf) · [STEP desky](navody/ake90-8-regulator-step.zip)

Volný DC oblouk má návrhový vnější Ø5,4 mm. V devíti polohách jeho střednice měřila **198,44–198,45 mm** a nejmenší diskrétní poloměr na obratu dosáhl **19,98 mm**. Odchylka na napojeních úseků byla pod 0,005 mm. Kontroly kabelu, kanálů, polohy proti figuríně, původnímu motoru STEP a okolním mechanickým dílům nezjistily v uvedených vzorcích neočekávané křížení. Při kontrole se rozlišila zamýšlená dosednutí podpěr na nosiče. Skutečný kabel zatím není vybraný. Jeho přípustný dynamický poloměr, průřez, oteplení, otěr, síla potřebná k vytržení, vůle po montáži a účinek ochrany při poruše se musí ověřit pro zvolený výrobek. Totéž platí pro mezilehlá upevnění dlouhých kanálů, životnost ohybu, odvod tepla ze čtyř měničů a přístup při dalších postojích. Nejvzdálenější část chráněné trasy vyčnívá **171,76 mm od osy kyčle** na každé straně. Při rozteči os 426 mm představuje v této studii přibližně **770 mm celkové šířky**. [Kontrola pohybu, návaznosti a kolizí](../design/skripty/overit-panev-rozhrani.py)

Reprodukce používá shodný [generátor studie](../design/skripty/studie-usazeni-nohy.py) jako předchozí etapy. Po sestavení spusť Blender na souboru design/studie/studie-usazeni-nohy.blend s argumenty --python-exit-code 1 --python design/overit-panev-rozhrani.py. Archivovaná jednostranná sestava má ověřený SHA-256 04d204a7ee4ea6509e45e9153b42f94e9bd22dab8c54f99af1162fd9f624cbb0.

## Levá noha X−

Soubor se otevírá ve stoji s oběma nohama. **X− označuje levou stranu podle pracovní konvence projektu.** Na objektu **FIT X+ | ovládání studie** nastav **Levá strana X−** na 1 pro osazenou nohu, 2 pro osm původních částí skenu a 0 pro skrytí strany. Na snímku 40 jsou obě nohy v ohybu kyčle 55° a kolene 64°. Ovladače ukázky, výstelek, otevření krytů a servisních pohybů sdílejí obě strany. [Oboustranná studie](../design/studie/studie-usazeni-nohy.blend) · [Stoj a poloha před vstáváním](../design/nahledy/leva-noha-fit.png)

Rovina X = 4 mm vychází z nesymetrického umístění dolních končetin stávající figuríny. V neutrálu leží střed levé mechanické kyčle v XYZ (−209, 32, 824) mm, kolene v (−177, 4, 469) mm a kotníku v (−169, 20,817, 73) mm. Prostorová osa kloubů je rovnoběžná s X. Při současné flexi vypadá pohyb z boku na obou nohách shodně. Vůči společné kladné světové ose X je v kyčli rotace záporná a v koleni relativně k pohybujícímu se stehnu kladná. Vůči lokálním osám směřujícím ven z těla se znaménka na protějších stranách liší. Polaritu a nulu skutečných enkodérů je nutné zjistit na stolici.

X− obsahuje oba nosné moduly IKO s dorazy, pohony a spojkami, nosníky stehna a holeně, kryty, čtyři samostatné dělené manžety s výstelkami, stavitelný kotník, oporu obuvi, vložku se šestnácti zónami, IMU a sedm úseků chráněného signálového vedení. Originální STEP AKE90-8 je v levé kyčli i koleni tuhým otočením téhož dílu o 180° kolem svislé osy v neutrálu. Na levé straně se s ním otočil motorový náboj a sestava šesti výstupních šroubů. Tím se zachovala mírně pootočená rozteč Ø40 mm s fází 0,7073°. Na každém modulu potvrdily osové paprsky proti polygonům STEP osm průchozích poloh M4 statoru a šest M5 náboje včetně sousedního čela. V devíti polohách se motor a pohyblivé rameno ani motor a plovoucí disk nekřížily. Doměření skutečného vývodu U/V/W, instalačního prostoru silového svazku a vstupu na měnič zůstává otevřené. Levá a pravá senzorová trasa končí na vlastním rozbočovači. [Zdroj pohonu z výrobního STEP](navody/ake90-8-pohon-step.zip) · [Generátor](../design/skripty/leva_noha_fit.py)

Levá pánevní elektronika dostala oproti geometrickému zrcadlení posun **26 mm dozadu** a dvě samostatné podložky podle skenu. Při původním zrcadlení plášť, víko i samotná deska protínaly sken. Po přesunu je nejbližší změřený vrchol vany od skenu 17,07 mm, PCB 21,81 mm a podložek 1,13 a 1,48 mm. Podložení a skutečné upevnění do výztuhy pánve vyžadují konstrukční dopracování. Kanál 07 sleduje novou trasu až do výřezu skříně. Mezi povrchem kabelu a kanálu vyšel nejbližší vzorek 0,97 mm. [Výsledky včetně skříně a skenu](../design/mereni/leva-noha-mereni.csv)

V devíti souměrných polohách od stoje do 55°/64° byla dolní mez mezery mezi levou a pravou sestavou **12,19 mm** podle projekce všech viditelných dílů nohou v ose X. Nejblíže ke středu dosáhly horní stehenní pásy. Pro nominální figurínu byla nejmenší vzorkovaná vůle výstelek na X− přibližně **2,75 mm**. Test použil skutečné trojúhelníky textilu, výstelky i obou pevných destiček ve všech čtyřech stanicích. V těchto dvojicích nebyl nalezen průnik. U pevné horní mechaniky vyšly nejbližší vzorky vůči figuríně 38,76 mm na skříni kyčelního motoru, 35,27 mm na vnějším kroužku, 29,93 mm na nosiči pánve a 8,00 mm na bočním víku stehna. Výsledky platí pro zobrazené symetrické vstávání a uvažovanou velikost, nikoli pro střídavou chůzi, tlak pod utaženými pásy nebo dynamické vybočení.

**Historický nález na původním skenu před úpravou.** Levý pevný vnější kroužek IKO a nosný přípoj se protínají s původním povrchovým skenem pánve. Totéž ukazuje kontrola původní X+ strany. Sken nepopisuje skutečný výřez v pánevní výztuze ani zesílená závitová lůžka. Z této sestavy proto nelze převzít výrobní tvar výřezu nebo únosnost uchycení. Na původní X+ navíc zasahují do skenu některé díly rozbočovače. [Položky průniků pro obě strany v každé poloze](../design/mereni/leva-noha-mereni.csv)

Ověřeno v Blenderu 5.2 dne 10. 12. 2026. Geometrie a neutrální transformace pravých konstrukčních skupin daly před přidáním X− i po přestavbě otisk SHA-256 `dd53c0a859167f7cb85126f394b39deed81c9c2373f4fef86af6bd3c77f055e7`. Samostatná kontrola porovnala všech 337 původních objektů se zdrojovou jednostrannou sestavou a ověřila její SHA-256 `04d204a7ee4ea6509e45e9153b42f94e9bd22dab8c54f99af1162fd9f624cbb0`. Obnova oboustranné studie je možná příkazem `blender -b design/archiv/osazena-strana-jednostranna-archiv.blend --python-exit-code 1 --python design/skripty/studie-usazeni-nohy.py`. Pro kontrolu výsledku spusť `blender -b design/studie/studie-usazeni-nohy.blend --python-exit-code 1 --python design/skripty/overit-levou-nohu.py`. [Kontrolní skript](../design/skripty/overit-levou-nohu.py)

## Podkolenní a lýtkový úchyt

Obě manžety osazené strany X+ mají vlastní průřez podle figuríny. Pod kolenem je ve výšce 355 mm vodorovný obvod těla 345,1 mm a šířka × hloubka 99,7 × 120,9 mm. Na lýtku ve výšce 260 mm je obvod 346,2 mm a profil 101,7 × 118,7 mm. Obě úrovně mají podobný obvod, ale liší se tvarem i změnou šířky směrem ke kolenu. Tvar výstelky proto vychází z povrchu přes celou šířku manžety. Ve vlastnostech objektu **FIT X+ | ovládání studie** přepíná volba **Tvarované manžety bérce** nové a původní úchyty nezávisle na stehenních. [Náhled před a po](../design/nahledy/bercove-manzety.png) · [Naměřené průřezy](../design/mereni/studie-usazeni-prurezy.csv)

| Nejbližší vzorek vůči figuríně | Pod kolenem před → po | Lýtko před → po |
|---|---:|---:|
| Vnitřní výstelka | −17,48 → +2,80 mm | původně bez samostatné výstelky → +2,80 mm |
| Textil | −12,34 → +6,79 mm | −14,47 → +4,80 mm |
| Hladká vnitřní přítlačná destička | −4,07 → +6,87 mm | −7,79 → +6,88 mm |
| Vnější přítlačná destička s přípojem | +3,59 → +8,39 mm | −0,18 → +6,40 mm |

Kladné číslo je mezera, záporné hodnota pod povrchem. U podkolenní i lýtkové manžety je měkký lem široký 36 mm, textil 25 mm. Přední překrytí modeluje zapínání. Pár destiček na předoboční straně přidržují čtyři M2 z vnější strany ve slepých otvorech. Vnější destička pokračuje tvarovaným přípojem ke dvěma šroubům M4 na čelisti holenního nosníku. Výstelky od sebe na základní figuríně dělí přibližně 60,2 mm. Podkolenní čelist používá původní osy M4. U lýtka zkrácení jazýčku o 6,5 mm a stejný posun obou děr směrem k nosníku uvolnily prostor pod hlavami šroubů. Osy leží po úpravě v X 165,574 mm při původních výškách Z 252 a 268 mm. Ve studii se původní i nové čelisti se šrouby zobrazují vždy se správným pásem. Jde o alternativní geometrii nového dílu. [Geometrie nové dvojice](../design/skripty/bercove_manzety.py)

V devíti geometrických polohách vstávání od kyčle/kolene 55°/64° do stoje zůstalo u výstelek přibližně 2,8 mm. Při shodných délkách se povrchy bérce u manžet a rám pohybují spolu. Nejbližší vzorek mezi manžetou včetně jejího přípoje a předním krytem je 3,13 mm pod kolenem a 3,45 mm u lýtka. Vzdálenost k samotnému senzorovému vedení vyšla 38,64 a 32,51 mm. U kolene se kontrolovaly viditelné díly a vložená geometrie pohonu STEP. V neutrálu se navíc porovnaly výškové obálky pro pět poloh vysunutí kotníku při −10°, 0° a +10°. Původní vůle 3,098 mm u dolní **stehenní** konzoly byla znovu ověřena. [Vůle po polohách](../design/mereni/bercove-manzety-vule.csv)

Po přidání 20 mm k oběma obvodům těla základní výstelka zasáhla do figuríny o 0,36 a 0,37 mm. Ztenčení výstelky o 1 mm v tomto výpočtu dalo mezeru 0,64 a 0,37 mm. Společný ovladač **Tloušťka výstelky Δ mm** mění výstelky všech tvarovaných manžet. Tlak pod zapnutým pásem, stlačení výstelky, vytržení závitu M2/M4 a průhyb zkráceného jazýčku zůstávají k ověření na přípravku. [Měření proti figuríně](../design/mereni/bercove-manzety-telo.csv)

Při údržbě mimo figurínu vytáhni dvojici M4 a vysuň manžetu dopředu. Pohyb obou úchytů ukazují jejich původní ovladače **Pod kolenem X+ | rozložení úchytu** a **Lýtko X+ | rozložení úchytu**. Kontrola ověřila průchozí i závitové osy, přímý přístup zvenku obálkou Ø4,6 × 22 mm k osmi M2, jedenáct poloh vyjmutí a vysunutí obou polovin holenního krytu v šesti krocích do 80 mm. Ve vzorcích se testované povrchy nekřížily. Ověřeno na uloženém souboru 10. 12. 2026. Reprodukce po vygenerování studie příkazem `blender -b design/studie/studie-usazeni-nohy.blend --python-exit-code 1 --python design/skripty/overit-bercove-manzety.py`. [Servisní vzorky](../design/mereni/bercove-manzety-servis.csv) · [Měřicí skript](../design/skripty/overit-bercove-manzety.py)

## Tvarované stehenní manžety

Studie se otevírá s novými manžetami na X+. Na objektu `FIT X+ | ovládání studie` přepíná volba **Tvarované manžety** původní a přizpůsobené provedení. **Tloušťka výstelky Δ mm** zesílí či ztenčí vnitřní vrstvu až o 1 mm při zachování polohy textilu a úchytu. Rozměry můžeš porovnat ve stoji na snímku 1 a v ohybu na snímku 40. [Náhled původních a nových manžet](../design/nahledy/manzety-fit.png)

Horní manžeta je v čelním pohledu skloněná **14° dolů ke středu těla**. Dolní je **vodorovná, 0°**. Referenční rovina 0° je vodorovná ve stoji. Sklon se mění kolem bočního úchytu a pro každý úhel se nově odvodí tvar z řezu tělem. Textil má šířku 25 mm, přední rozepínatelné překrytí a vlastní obvodový díl zdejší 170cm figuríny. Tyrkysová výstelka široká 36 mm přesahuje okraje textilu. Návrhová tloušťka ve střední části je přibližně 3,9 mm při výchozím nastavení, přibližně 2,9–4,9 mm v celém rozsahu ovladače. Na vnější straně dolního stehna ubývá výstelka až na 1,9 mm ve střednici, aby pod krytem prošel nosný přípoj. Ke krajům se výstelka ztenčuje a její povrch ustupuje od těla. Modelová klidová mezera k figuríně je 2,8 mm. Prostor je určený k porovnání geometrie, předepnutí a stlačení výstelky vyžadují měření na přípravku.

| Nejbližší vzorek k figuríně | Původní horní / dolní | Nová horní / dolní |
|---|---:|---:|
| Vnitřní výstelka | −32,1 / −26,7 mm | +2,8 / +2,8 mm |
| Textil | −31,3 / −26,0 mm | +6,8 / +4,8 mm |
| Hladká vnitřní destička | −15,6 / −17,0 mm | +6,9 / +6,9 mm |
| Vnější destička s přípojem | −8,8 / −9,3 mm | +8,4 / +6,4 mm |

Znaménko minus udává hloubku vzorku pod povrchem. U upravené velikosti se nominální výstelka, textil a destičky nekříží s povrchem figuríny ve třech odpovídajících polohách těla a rámu 0°/0°, 26°/32° a 55°/64°. Při shodných délkách a úhlech se kůže v měřených místech a manžeta pohybují se stejným segmentem modelu. Součástí úplné tabulky jsou také odlišné pózy, obvody a délky. [Měření proti povrchu těla](../design/mereni/manzety-fit-telo.csv)

| Sklon horní při dolní 0° | Mezi výstelkami | K pánevnímu skenu ve stoji | K pánevnímu skenu při 55°/64° |
|---|---:|---:|---:|
| 0° | 94,6 mm | 49,3 mm | 48,6 mm |
| 14° | 57,3 mm | 54,0 mm | 63,9 mm |
| 29° | 12,5 mm | 57,0 mm | 70,2 mm |

Sklon 14° dává při hlubší poloze o 15,3 mm více místa k referenčnímu povrchu pánve než vodorovný horní pás. Další naklopení na 29° přidává 6,3 mm, ale zmenší odstup výstelek o 44,8 mm. U dolní manžety leží nejnižší okraj při sklonech 0°, 14° a 29° postupně 95,8, 68,0 a 36,2 mm nad výškou osy kolene ve stoji. Pro tuto studii jsme ponechali větší prostor nad kolenem. Přínos pro komfort bude záviset na skutečné anatomii a zatížení. [Porovnání úhlů](../design/mereni/manzety-fit-sklony.csv)

Přidání 20 mm k oběma obvodům při 55°/64° už vede k průniku základní výstelky přibližně 0,35 mm na obou stehnech. Na stejném těle ztenčení výstelky o 1 mm dává mezeru 0,66 mm nahoře a 0,35 mm dole. I tenčí výstelka ponechává nasazený pás stejného průměru. Při syntetickém posunu kolene o 10 mm zasahuje základní výstelka dovnitř figuríny přibližně 7,2 a 7,1 mm, při samotném prodloužení bérce o 20 mm jsou hloubky 16,0 a 14,5 mm. Tvarování manžety tedy vyřešilo velký původní přesah pro nominální figurínu. Pro rozdílné délky musí odpovídat i seřízení mechaniky. [Tři tloušťky výstelky](../design/mereni/manzety-fit-vystelka.csv)

Předoboční dvojice hladkých přítlačných destiček zachycuje textil. Čtyři schematické šrouby M2 se montují z vnější strany do slepých otvorů. Vnější destička pokračuje tvarovaným přípojem k původním dvěma šroubům M4 na objímce nosníku. Otvory M4 mají modelovaný průměr 4,44 mm a každá dosedací plocha má v této studii 0,012 mm kreslicí vůle vůči sousední ploše. Výběr závitového řešení v tenké destičce, únosnost zakřiveného přípoje, velikost šicího spoje a fixace konců pásu zůstávají otevřené. V Blenderu je zapínání znázorněno samostatným překrytím vpředu. Jeho odlepování ani tlak měkkých tkání simulace neobsahuje.

Při demontáži mimo figurínu vytáhni dvojici M4 a vyjmi každou manžetu vcelku před vysouváním vnitřní poloviny krytu. Ovladač `Chránič stehna X+ | rozložení → Rozložení` ukazuje tento sled. Nové větší manžety se v průběhu vyjmutí odsunou dopředu o dalších 105 mm. Měření servisní polohy sleduje křížení trojúhelníků s polovinami krytu, nosníkem, objímkami, příslušnými přípojnými M4 a tuhým stehenním kanálem. M2 jsou v modelu schematické obálky s hladkými hlavami a jádry. Pro přístup k jejich hlavám kontrola používá přímý válec Ø4,6 × 22 mm. [Kryty a nosník](../design/mereni/manzety-fit-ram.csv) · [Vzorky servisního pohybu](../design/mereni/manzety-fit-servis.csv)

Zdroj rozměrů a tvaru tvoří původní figurína a montážní rozhraní v hlavním modelu, ověřené lokálně 10. 12. 2026. Centrální generátor studie vytváří obě provedení. Přepínač zachovává původní mechanismus, podkolenní a lýtkový pás. Po vygenerování spusť také `blender -b design/studie/studie-usazeni-nohy.blend --python-exit-code 1 --python design/skripty/overit-manzety-fit.py`. [Geometrie manžet](../design/skripty/manzety_fit.py) · [Kontrola](../design/skripty/overit-manzety-fit.py)

Původní vnitřní kryt dával v sestavené poloze u vnější destičky s nosným přípojem vzorkovanou mezeru 1,16 mm nahoře a 0,76 mm dole. V aktuální tvarované variantě má dolní konzola zaoblené okno s vůlí 3,10 mm. Pevnost M2/M4, skutečné obšití a chování materiálů při zátěži zůstávají neověřené.

## Vůle dolní konzoly k vnitřnímu krytu

Ověřeno 10. 12. 2026 ve znovuotevřené [samostatné studii](../design/studie/studie-usazeni-nohy.blend). Nejmenší vzdálenost mezi konzolou dolní stehenní manžety a krytem se zvětšila **z 0,762 na 3,098 mm**, tedy o 2,337 mm. Pracovním cílem pro studii byly nejméně 3 mm v nezatížené geometrii. Úprava leží na přední hraně stávajícího okna odnímatelného vnitřního krytu. Průřez nosné konzoly, obě původní osy M4, dolní vodorovná manžeta a horní sklon 14° zůstávají podle předchozí studie. Přepínač **Tvarované manžety** zobrazuje příslušný kryt spolu s odpovídajícími pásy. [Stejný pohled před a po, boční detail výřezu](../design/nahledy/dolni-konzola-vule.png)

| Kontrola v nominálních rozměrech | Výsledek |
|---|---:|
| Vůle dolní konzoly k celému novému krytu od stoje po kyčel 55° / koleno 64° | 3,098 mm |
| Nejbližší vzorek u dolní výstelky / textilu vůči tělu | 2,796 / 4,799 mm |
| Nejbližší vzorek u hladké dolní destičky / nosné konzoly vůči tělu | 6,880 / 6,400 mm |
| Vzorek konzola–základ stehenního kanálu / víko kanálu / senzorové vedení | 37,64 / 38,70 / 40,04 mm |
| Nejužší naměřený pás materiálu vpředu u rovné hrany okna, v projekci podél Y | přibližně 3,8 mm |
| Tloušťka zachované stěny přes X v šesti řezech 1 mm před novou hranou | 1,74–2,76 mm |

Generátor při zapnuté tvarované variantě použije kopii předešlého krytu a rozšíří pouze navazující otevřenou část. Zaoblení rohů má poloměr 4 mm. Nástroj zabírá v neutrální poloze X = 160 až 185,8 mm, Y = −25 až +15 mm a Z = 573 až 601 mm. Skutečně odebraný objem tvoří jen průnik tohoto nástroje s původní stěnou. Objem uzavřené sítě krytu klesl ze 48,98 na 48,12 cm³, tedy o 0,86 cm³ (1,76 %). Upravený díl zůstal jedním uzavřeným tělesem. Pás materiálu jsme vzorkovali v Z = 577 až 597 mm po 0,25 mm a v Y po 0,05 mm až k prvnímu sousednímu otvoru nebo kraji. Tloušťka stěny 1 mm před výřezem se v šesti kontrolovaných řezech oproti původní triangulaci liší nejvýše o 0,01 mm. Větší okno lokálně odkryje více prostoru. Pro použitelnou rezervu je třeba vyhodnotit výrobní odchylky, průhyb a tuhost zbývajícího lemu v materiálu prototypu.

Výpočet minima zahrnul vrcholy vůči protějším trojúhelníkům i vnitřní body dvojic jejich hran. U nové varianty leží nejbližší bod konzoly v neutrálním stoji přibližně na X 172,96, Y −22,85, Z 574,45 mm. Na krytu mu odpovídá X 175,92, Y −23,05, Z 573,57 mm. Kontrola devíti nastavení od kyčle/kolene 55°/64° do 0°/0° zahrnuje šest mezilehlých poloh mezi třemi uloženými pózami. V těchto polohách kontrolní skript dočasně zadává skutečným kloubům nové úhly, dopočítá náklon trupu a povrch syntetické figuríny a drží stojné chodidlo. Konzola a kryt jsou na stejném segmentu, proto jejich relativní poloha a geometrická vůle při tomto pohybu zůstávají stejné. [Devět změřených poloh](../design/mereni/dolni-konzola-vule.csv)

Navazující kontrola ověřila průchozí přípoje M4, přístup k osmi M2 a deset poloh demontáže bez průniku sledovaných součástí s rámem, kryty či stehenním kanálem. Srovnání původní geometrie zkontrolovalo 337 objektů a původní SHA-256 hlavního souboru. Všechny výsledky vycházejí z lokální geometrie Blenderu. Zkouška nezahrnovala reálné materiály ani zatížení. [Servisní ověření](../design/mereni/manzety-fit-servis.csv) · [Generátor](../design/skripty/manzety_fit.py) · [Kontrolní výpočet](../design/skripty/overit-vuli-dolni-konzoly.py)

Kontrolní tabulku po regeneraci studie vytvoří `blender -b design/studie/studie-usazeni-nohy.blend --python-exit-code 1 --python design/skripty/overit-vuli-dolni-konzoly.py`.

## Jak použít model

Po otevření je vybraný objekt `FIT X+ | ovládání studie`. V jeho vlastnostech otevři **Vlastní vlastnosti / Custom Properties**. Časová osa přepíná jednotlivé polohy skokem. Snímky 1, 20, 40, 60 a 80 postupně ukazují stoj, klesání, hlubší polohu, vstávání a znovu stoj. Na snímku 40 můžeš přidat 20 mm k délce bérce a z boku porovnat oranžový bod kolene figuríny s tyrkysovým kroužkem mechanické osy. Vzájemný odstup změř v boční rovině YZ.

| Ovladač | Výchozí hodnota a rozsah |
|---|---|
| Póza těla, Póza rámu | −1 sleduje čas. Hodnoty 0, 1, 2 vybírají stoj, mezipolohu nebo hlubší polohu pro každý objekt zvlášť. |
| Délka stehna a bérce | Každá ±30 mm od výchozí vzdálenosti v rovině YZ. Stehno 356,1 mm, bérec 396,4 mm. |
| Šířka pánve | Lokální změna až ±40 mm, plynule ubývající k pasu a hornímu stehnu. |
| Čtyři obvody | Horní/dolní stehno až ±70 mm, pod kolenem/lýtko až ±50 mm. Radiální změna je vážená podle výšky. Zadané číslo se při nekruhovém řezu mírně liší od výsledné změny obvodu. |
| Posun tibie při ohybu | 0–12 mm. Při neutrálu vždy 0, při hlubší poloze dosáhne nastavené hodnoty. Slouží ke zkoušce citlivosti na různou dráhu pomyslného kolene. |

Figurína vychází z místního modelu vysokého 1 700 mm. Volně zvolené značky v neutrálu leží v souřadnicích XYZ v milimetrech. Kyčel má X 96, Y 32 a Z 824. Koleno má X 107, Y 4 a Z 469. Kotník má X 123, Y 20,817 a Z 73. Výchozí poloha porovnávacích značek rámu vzniká projekcí osy kyčle a kolene podél X do příslušné roviny figuríny. Vnější mechanismus leží o 121 a 78 mm stranou. Zobrazený odstup v YZ tak představuje vychýlení od osy. U širší pánve se mění povrch v okolí kyčlí. Zvolený referenční bod kloubu zůstává stejný.

Řetězec figuríny vychází z vlastního kotníku. Mechanika používá vlastní zavedené klouby a oddělený posun pánve, který při třech polohách udrží kotník i sklon chodidla. Kyčel/koleno mají ve stupních 0/0, 26/32, 55/64. Náklon trupu figuríny dopředu je 0°, 12°, 23°. Paže sledují trup, povrch kolene se plynule přechýlí mezi sousedními segmenty. Výchozí společné úhly a délky záměrně srovnávají osy v YZ. Jde o geometrickou analogii části vstávání s předpokládanou polohou chodidla. Židle, kontakt se sedákem, pružnost tkáně a dynamika pohybu v modelu chybí.

## Co změnilo výsledek

Ve stoji i ve dvou nominálních polohách zasahují vrcholy horního a dolního stehenního textilu do povrchu figuríny až **31,3 a 26,0 mm**. U podkolenního a lýtkového pásu je maximum **12,3 a 14,5 mm**. Při stejných délkách a vyrovnaných kloubech se povrch u pásů otáčí společně s příslušným segmentem. Shodu napříč polohami proto vysvětluje zvolený model.

| Samostatná změna ve stoji | Největší přesah horního pásu do figuríny |
|---|---:|
| Výchozí textil a sklon 29° | 31,3 mm |
| Rozměry smyčky v její rovině ×1,12 se stejným středem | 23,5 mm |
| Posun smyčky 20 mm níže po stehně | 30,6 mm |
| Posun celé smyčky 10 mm ven v +X | 33,4 mm |
| Sklon smyčky 20° kolem úchytu | 30,1 mm |
| Zmenšení obvodu figuríny u horního pásu o 50 mm | 24,9 mm |

Čtyři virtuální změny textilu provádí měřicí skript na skutečných vrcholech pásu. Ukládají se jako samostatné řádky CSV. Rozhraní šroubů, dosednutí textilu v destičkách ani vedení pásu kolem polstrování se těmito variantami nepřestavuje. Výsledek dává důvod nejprve přeměřit potřebný obvod, průřez a vzdálenost hladkých destiček od měkké výstelky. Samotné zvětšení popruhu ponechá destičky na původním místě.

Ve stoji sahají vzorky čtyř hladkých destiček dovnitř povrchu o **15,6 / 17,0 / 4,1 / 7,8 mm**, ve stejném pořadí jako pásy. U dolní stehenní destičky je uvnitř všech 729 vrcholů, takže samotný test křížení trojúhelníků by střet přehlédl. U vnitřního stehenního pláště vyšel ve třech výchozích polohách nejbližší z jeho vrcholů 7,86 mm od těla, bez křížení povrchů. U bočního víka v hlubší poloze zbývá k oblasti svěšené ruky pouze 0,34 mm ve vzorku. Při prodloužení stehna o 20 mm se tyto dva povrchy kříží a vzorek sahá 1,42 mm dovnitř. Rozhoduje zde i zjednodušená poloha paže.

| Samostatná změna při 55°/64° | Odstup kolene v YZ | Odstup kyčle v YZ |
|---|---:|---:|
| Výchozí parametry | <0,001 mm | <0,001 mm |
| Bérec +20 mm | 20,0 mm | 20,0 mm |
| Stehno +20 mm | <0,001 mm | 20,0 mm |
| Syntetický posun tibie při ohybu 10 mm | 10,0 mm | 10,0 mm |

Při zvoleném posunu tibie naroste přesah horního pásu z 31,3 na 41,2 mm. Při nezávislé mezipoloze figuríny a hlubší poloze rámu vychází odstup kolen 20,8 mm. Polohy v modelu tak dovolují rozlišit chybu délky bérce, rozměr pásu a předpokládaný posun kolene. Pro rozhodnutí o pohyblivé ose je potřeba skutečná boční dráha anatomických bodů pro dané použití. [Rešerše metod a zdrojové články](nosne-klouby-porovnani.md#rešerše-arxiv-k-usazení-nohy-a-souososti)

## Metoda a reprodukce

- Měření používá vyhodnocenou síť těla a všechny vrcholy obou textilních dílů (776 na pás), čtyř destiček, čtyř krytů a tří dílů nosné konstrukce. Pro každý vzorek se hledá nejbližší trojúhelník těla a strana jeho povrchové normály. Záporné číslo značí vzorek pod povrchem. U pevných dílů je navíc uvedeno křížení celých triangulovaných sítí. Kladné minimum vzorků je horní odhad skutečné nejmenší mezery mezi povrchy. Počet zanořených vrcholů závisí na hustotě sítě. Tlak v kůži, skutečnou kontaktní plochu a potřebnou vůli pro konkrétního člověka z těchto údajů nelze určit. [171 porovnání v devíti scénářích](../design/mereni/studie-usazeni-vysledky.csv)
- Vodorovné řezy ve výškách středů pásů používají 240 paprsků po obvodu. Výchozí profil horního stehna má obvod 530,3 mm při šířce × hloubce 156,5 × 181,2 mm. Při přidání 20 mm k obvodu vyskočil na 550,0 mm. Řez je vodorovný i u nakloněného horního pásu. [Osm řezů a všechny čtyři stanice](../design/mereni/studie-usazeni-prurezy.csv)
- Základem je [archivovaná jednostranná sestava](../design/archiv/osazena-strana-jednostranna-archiv.blend), SHA-256 `04d204a7ee4ea6509e45e9153b42f94e9bd22dab8c54f99af1162fd9f624cbb0`. Kontrola znovu otevřela studii i originál a porovnala geometrii a neutrální světové transformace všech 337 původních objektů. Kontrola ověřila také časovou osu, drivery, kotník, citlivost středu kolene a změnu všech čtyř obvodů. [Generátor](../design/skripty/studie-usazeni-nohy.py) · [Kontrola](../design/skripty/overit-studii-usazeni.py)

Oba příkazy se spouštějí z kořene projektu v Blenderu 5.2.

```powershell
blender -b design/archiv/osazena-strana-jednostranna-archiv.blend --python-exit-code 1 --python design/skripty/studie-usazeni-nohy.py
blender -b design/studie/studie-usazeni-nohy.blend --python-exit-code 1 --python design/skripty/overit-studii-usazeni.py
```
