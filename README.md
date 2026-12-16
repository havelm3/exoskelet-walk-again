# Exoskelet Walk Again

**Konfigurátor modulárních exoskeletů dolních končetin pro lidi s tělesným postižením.** Cílem je sestavit konkrétní provedení podle rozměrů člověka, potřebné opory trupu a způsobu ovládání. Jeden návrh tak může mít různé délky nosníků, velikosti manžet, nášlapy podle obuvi a pasivní nebo poháněné klouby.

Dnes konfigurátor tvoří katalog dílů, modely v Blenderu, verzované studie a postup pro sestavení kusovníku podle vstupního profilu. Při změně dílu lze dohledat jeho přesnou variantu, výkres, výrobní podklady a důvod, proč se do sestavy vybral.

![Aktuální stehenní a holenní nosníky P001 s osmi tuhými úchyty budoucích manžet](completation/sestava-007-nosniky-a-uchyty-manzet-p001-s08/0.1.0/umisteni.png)

## Stav projektu

Aktuální osobní konfigurace P001 0.8.0 používá nosníky s mělkým obloukem bez lokální S-vlny, osm tuhých úchytů budoucích manžet a přímé kotvy bederního pásu nad kyčlemi. Katalogový audit přiřazuje všech 528 sítí modelu ke 343 fyzickým kusům. V Blenderu ověřujeme pohyb, vůle, kolize a montáž. Nosnost, chování při výpadku napájení a bezpečnost použití na člověku dosud nejsou ověřené. Výkresy slouží pro návrh a výrobu zkušebních dílů.

![Přímé kyčelní kotvy s obloukovým vedením bederního pásu](completation/sestava-008-prime-bederni-kotvy-p001-s08/0.1.0/umisteni.png)

## Hledáme spolupracovníky

- **Mechanika a výroba** — návrh kloubů, pevnostní výpočty, CNC a 3D tisk zkušebních dílů.
- **Elektronika a řízení** — CAN, řízení pohonů, napájení a ověření zastavení na přípravku.
- **Ortotika, rehabilitace a zkušenost s používáním pomůcek** — zpětná vazba k nasazování, oporám, nastavitelnosti a tomu, co má sestava v praxi umožnit.
- **Blender a dokumentace** — parametrické modely, výkresy, kusovníky a opakovatelné kontroly sestav.

Přispět se dá i malým, dobře doloženým výsledkem. Třeba u [šroubu kolenního ložiska ART024](completation/024_upevneni-krouzku-a-unasece-m5/README.md) máme podle obou montážních rastrů navržené M5×12 a M5×16. Na fyzickém nosiči ještě potřebujeme změřit hloubku plného závitu a ověřit předpětí. Nápad, připomínku nebo výsledek měření můžeš přidat přes [GitHub Issues](https://github.com/havelm3/exoskelet-walk-again/issues). Hotovou změnu můžeš poslat jako pull request.

## Modely, studie a podklady

[Kompatibilita artiklů](completation/kompatibilita.md) popisuje, jak evidovat protikusy, varianty a rozsahy jejich verzí v `compatibility.json`.

3D modely v repozitáři používají Git LFS. Osobní sestavy v `product/` a původní lokální podklady v `model/` a `foto/` zůstávají mimo verzování. Některé reprodukční skripty potřebují tyto podklady nebo samostatně dodaný model obuvi.

Projekt zkoumá aktivní exoskelet s poháněnými kyčlemi a koleny. Pro koncept v životní velikosti počítáme se 75kg uživatelem a předběžnou hmotností 110 kg včetně zařízení. Zmenšená jedna noha s XL430 slouží pro stolní zkoušky bez člověka. AKE90-8 je kandidát pro samostatnou zatěžovací zkoušku pohonu v životní velikosti.

| Co hledáš | Kam se podívat |
|---|---|
| Úplnost přenosu ze starší pracovní kopie | [Audit chybějících celků a doporučený postup doplnění](docs/audit-prenosu-projektu-2026-12-15.md) |
| Počítačové tréninkové studio | [Aplikace a implementační etapy](trenink/README.md) |
| Kompletace setu podle měr a funkčních požadavků | [Skill exoskelet-kompletace](skills/exoskelet-kompletace/SKILL.md) |
| Optimální zakřivení stehenních a holenních nosníků P001 | [Case study čtyř tras A–D](case_study/nosne-casti-p001/README.md) · [Výsledky 0.1.0](case_study/nosne-casti-p001/0.1.0/README.md) · [Porovnání variant](case_study/nosne-casti-p001/0.1.0/porovnani-bok.png) |
| Přímé uchycení bederního pásu na pevné straně kyčle P001 | [Studie 0.2.0 s rozdělením zdvihu 60/40](case_study/prime-uchyceni-pasu-kycel-p001/0.2.0/README.md) · [Převzetí do lokálního produktu P001 0.8.0](product/michal-havelec-0.8.0/README.md) · [Porovnání s původními vzpěrami](case_study/prime-uchyceni-pasu-kycel-p001/0.1.0/silova-cesta.png) |
| Osobní konfigurace v životní velikosti | [Lokální adresář produktů](product/) · osobní profily a balíčky zůstávají mimo veřejný repozitář. |
| Cena kompletního poháněného prototypu | [Předběžný rozpočet](docs/rozpocet-pohaneneho-exoskeletu.md) |
| Oboustranné patní misky EU 47 s bočním uchycením | [Verzovaná studie](case_study/patni-misky-eu47/README.md) · [Přímější holenní kost k původnímu 002](case_study/patni-misky-eu47/0.8.0/README.md) · [Nosné sedlo P001 pod čepem](case_study/patni-misky-eu47/0.7.0/README.md) · [Průchod bočnicí v místě šipky](case_study/patni-misky-eu47/0.6.0/README.md) · [Usazení podle vnější podešve](case_study/patni-misky-eu47/0.5.0/README.md) · [Přímá stojina na ose kotníku](case_study/patni-misky-eu47/0.4.0/README.md) · [Srovnání tras v obuvi](case_study/patni-misky-eu47/0.3.0/README.md) |
| Vypracování a verzování studie | [Skill exoskelet-studie](skills/exoskelet-studie/SKILL.md) |
| Studie nášlapu EU 47 uvnitř boty s bočním spojem | [Blender](design/studie/studie-naslapu-eu47-bocni.blend) · [Detail spoje](design/nahledy/studie-naslapu-eu47-bocni-detail.png) · [Rozměry a kontroly](docs/studie-naslapu-eu47-bocni.md) |
| Vytvoření jednotlivé součástky, výkres, verze a varianty | [Skill exoskelet-komponenta](skills/exoskelet-komponenta/SKILL.md) |
| Nákup, výroba, odlehčení a výrobní revize součástky | [Skill exoskelet-vyroba-komponenty](skills/exoskelet-vyroba-komponenty/SKILL.md) |
| Komponenta 001, ergonomická vložka EU 47 | [Výkres a model](completation/001_ergonomicka-vlozka/varianty/47/popis.md) · [Nákup a výroba](completation/001_ergonomicka-vlozka/manufactory/varianty/47/0.1.0.1/posouzeni.md) |
| Komponenta 002, pevný nášlap s bočním úchytem EU 47 | [Výroba: pravý a levý Blender, STL a detail úchytu](completation/002_pevny-naslap/manufactory/README.md) · [Zdrojové modely a zástavba](completation/002_pevny-naslap/README.md) · [Cena a hmotnost](completation/002_pevny-naslap/manufactory/srovnani.md) |
| Kotníková vidlice, lišta, pouzdro, čep a spojovací materiál ART003–012 | [Montážní detail a katalog 10 dílů](completation/sestava-001-kotnik-s08/README.md) · [Blender s rozpadem](completation/sestava-001-kotnik-s08/0.1.0/sestava-artiklu.blend) |
| Holeň, pasivní koleno a manžety P001, ART013–044 | [Společná patka kyčle a kolena 002/0.6.0](case_study/holen-p001/0.6.0/README.md) · [Oddělení manžet a tři montáže](case_study/holen-p001/0.5.0/README.md) · [Holeň 002](completation/sestava-002-holen-s08/README.md) · [Podkolenní manžeta 003](completation/sestava-003-podkolenni-manzeta-s08/README.md) · [Lýtková manžeta 004](completation/sestava-004-lytkova-manzeta-s08/README.md) · [Matice uchycení 002/0.6.0](case_study/holen-p001/0.6.0/matice.md) · [Šrouby víka M4×8](case_study/holen-p001/0.3.0/README.md) |
| Pasivní kyčle P001, sestava 005 | [Blender obou kyčlí](completation/sestava-005-kycel-s08/0.3.0/sestava.blend) · [Rozpad](completation/sestava-005-kycel-s08/0.3.0/rozpad.png) · [Kusovník](completation/sestava-005-kycel-s08/0.3.0/kusovnik.md) · [Manuál](completation/sestava-005-kycel-s08/0.3.0/manual.pdf) · [Řez šroubovanou patkou](case_study/kycel-p001/0.3.0/patka-pred-a-po.png) · [Studie a ověření](case_study/kycel-p001/README.md) |
| P001 0.8.0 · skutečné katalogové pozice, nosníky C a přímé bederní kotvy | [Audit všech 528 sítí](completation/audit-p001/README.md) · [Katalog](completation/README.md) · [Sestava nosníků 007](completation/sestava-007-nosniky-a-uchyty-manzet-p001-s08/README.md) · [Bederní kotvy 008](completation/sestava-008-prime-bederni-kotvy-p001-s08/README.md) |
| Pevné uchycení trupu bez elektroniky, sestava 006 | [Model a rozpad 0.2.0](completation/sestava-006-uchyceni-trupu-s08/0.2.0/README.md) · [149 pozic ART049–094](completation/sestava-006-uchyceni-trupu-s08/0.2.0/kusovnik.md) · [Zachycení dílů, montážní vůle a otevřené spoje](case_study/uchyceni-trupu/0.2.0/README.md) |
| Pevný trup, přední polstrování a předklon v kyčlích | [Ovládání a měření](docs/stit-torza.md#aktuální-hlavní-sestava-se-dvěma-předními-oporami) · [Stoj, předklon a rozepnutí](design/nahledy/pevny-trup.png) |
| Archivní studie pohyblivého štítu a rozhodnutí o pevném trupu | [Rozhodnutí a měření](docs/studie-pohybliveho-stitu.md) · [Samostatný Blender](design/studie/studie-pohybliveho-stitu.blend) |
| Nosný bederní pás s výstelkami a přední přezkou | [Uchycení do pánve a měření](docs/nosny-bederni-pas.md) · [Pás a kotva zblízka](design/nahledy/bederni-pas.png) |
| Zadní štít torza, boční pásy a pravý rámový dok telefonu | [Uchycení, rozsah seřízení a výsledky](docs/stit-torza.md) · [Čtyři pohledy](design/nahledy/stit-torza.png) |
| Tvarovaná zádová opěrka, výstelky a mezera při předklonu | [Rozměry a měření](docs/zadova-operka.md) · [Čtyři pohledy](design/nahledy/zadova-operka.png) |
| Zadní postroj, baterie, dodavatelé a výpočet výdrže | [Zástavba v Blenderu](docs/baterie-postroj-cad.md) · [Baterie a spotřeba](docs/baterie-a-spotreba.md) |
| Android, EEG, sběrnice senzorů a řízení motorů | [Zapojení, součástky a zkoušky](docs/elektronika-a-rizeni.md) · [Aktuální zástavba](docs/stit-torza.md) · [Náhled](design/nahledy/stit-torza.png) |
| Vnitřní chrániče kyčlí a kolen, dorazy a kontrola přístupu | [Rozměry a ověření](docs/vnitrni-kryty-kloubu.md) |
| **Hlavní oboustranná sestava v životní velikosti** | [Otevřít Blender](design/hlavni-model/osazena-strana.blend) · [Pohled zepředu a zezadu](design/nahledy/osazena-strana.png) · [Ovládání a kontrola sestavy](design/README.md#hlavní-oboustranná-sestava) |
| Pánevní výřezy, rozebíratelná výztuha a přívody čtyř pohonů | [Schválená zdrojová studie](design/studie/studie-usazeni-nohy.blend) · [Před a po](design/nahledy/panev-rozhrani.png) · [Vůle a servisní dráha](docs/studie-usazeni-nohy.md#pánevní-výztuha-a-silová-trasa) |
| Levá X− a pravá X+ sestavené na společné pánvi | [Oboustranný Blender](design/studie/studie-usazeni-nohy.blend) · [Stoj a vstávání](design/nahledy/leva-noha-fit.png) · [Rozměry před úpravou pánve](docs/studie-usazeni-nohy.md#levá-noha-x) |
| Podkolenní a lýtkové manžety ve studii usazení | [Porovnání před a po](design/nahledy/bercove-manzety.png) · [Rozměry, vůle a servis](docs/studie-usazeni-nohy.md#podkolenní-a-lýtkový-úchyt) |
| Dolní stehenní konzola a zaoblené okno s vůlí 3,10 mm | [Detail před a po](design/nahledy/dolni-konzola-vule.png) · [Rozměry a devět poloh vstávání](docs/studie-usazeni-nohy.md#vůle-dolní-konzoly-k-vnitřnímu-krytu) |
| Tvarované stehenní manžety s výstelkou a porovnání sklonů | [Před a po](design/nahledy/manzety-fit.png) · [Ovládání a vůle](docs/studie-usazeni-nohy.md#tvarované-stehenní-manžety) |
| Nastavitelné proporce figuríny, usazení pásů a dráha kolene při vstávání | [Samostatný Blender](design/studie/studie-usazeni-nohy.blend) · [Náhled](design/nahledy/studie-usazeni-nohy.png) · [Ovládání a výsledky](docs/studie-usazeni-nohy.md) |
| Práce z arXiv k usazení nohy, popruhům a souososti kolene | [Rešerše a návrh ověření](docs/nosne-klouby-porovnani.md#rešerše-arxiv-k-usazení-nohy-a-souososti) |
| Aktuální kandidáti na skelet, celý HKAFO/RGO a kontakty | [Kyčelní modul a dodavatelé](docs/ortoticky-kycelni-kloub.md) |
| Pohony v životní velikosti, ceny, montáž, elektrika a návrh baterie | [Pohony a napájení](docs/pohony-75kg.md) |
| Samostatné nosné uložení kyčle a kolene, IKO a čep ve vidlici | [Porovnání v Blenderu](docs/nosne-klouby-porovnani.md) |
| Figurína vysoká 170 cm uvnitř rámu, poloha kolene a záběr pásů | [Hlavní Blender s figurínou](design/hlavni-model/osazena-strana.blend) · [Náhled figuríny a kolene](design/nahledy/figurina-170.png) · [Rozměry a průniky](design/README.md#figurína-170-cm-v-neutrálním-stoji) |
| Archiv jednostranné nohy X+ s čelním esíčkem, horním pásem se sklonem 29°, nízkoprofilovými klouby a vedením od vložky | [Jednostranný Blender](design/archiv/osazena-strana-jednostranna-archiv.blend) · [Tehdejší náhled](design/nahledy/osazena-strana-jednostranna-archiv.png) · [Rozměry a kontrola](docs/nosne-klouby-porovnani.md#nízkoprofilová-varianta-s-přímým-uchycením-skříně-ake90) |
| Mechanické dorazy kyčle a kolene X+ | [Čtyři kontakty v CAD](design/nahledy/dorazy-iko.png) · [Úhly, přenos reakce a ověření](docs/nosne-klouby-porovnani.md#mechanické-dorazy-kyčle-a-kolene-x) |
| Samostatná studie přímého nosiče a srovnání s dřívějším uložením motoru | [Studie v Blenderu](design/studie/iko-nizkoprofilovy.blend) · [Náhled obou provedení](design/nahledy/iko-nizkoprofilovy.png) |
| Upínky obou stehenních pásů, podkolenního a lýtkového pásu | [Podkolenní úchyt](design/nahledy/podkolenni-pas.png) · [Čelní porovnání odsazení](design/nahledy/popruhy-odsazeni-porovnani.png) · [Náhled sestav a rozpadu](design/nahledy/pasove-upinky.png) · [Rozměry, pohyb a ověření](design/README.md#stehenní-a-lýtkové-upínky) |
| Sklon horního pásu X+ směrem ke středu | [Čelní srovnání a detail úchytu](design/nahledy/horni-pas-sklon.png) · [Rozměry, přístup a mezery](design/README.md#sklon-horního-stehenního-pásu) |
| Zdrojová studie kratší konzoly s vodorovným pásem | [Blender](design/studie/stehno-kratsi-konzola.blend) · [Čelní srovnání s krytem a bez krytu](design/nahledy/stehno-kratsi-konzola.png) · [Rozměry a obálky těla](design/README.md#kratší-konzola-horního-stehenního-pásu) |
| Stehno X+ s původním esíčkem zepředu a přímým vedením z boku | [Blender](design/studie/stehno-esicko.blend) · [Čelní a boční pohled před a po](design/nahledy/stehno-esicko.png) · [Geometrie studie](design/README.md#stehno-s-čelním-esíčkem-a-přímým-bočním-průběhem) |
| Studie rovného stehna, dvou příček a oddělených vík X+ | [Blender](design/studie/stehno-redesign.blend) · [Srovnávací náhled](design/nahledy/stehno-redesign.png) · [Rozměry a ověření](design/README.md#studie-rovného-stehenního-nosníku-x) |
| Kusovník, výpočty a stav zmenšeného prototypu | [Stolní prototyp XL430](docs/stolni-prototyp.md) |
| Stažené manuály, výkresy a originální STEP archivy | [Přehled návodů](docs/navody/README.md) |
| Sestavy, samostatné díly a způsob jejich připojení v Blenderu | [3D návrh](design/README.md) |
| Oboustranný koncept v životní velikosti podle referenční fotografie | [Cílová sestava](design/README.md#cílová-sestava-v-životní-velikosti) |
| Samostatné nosné uložení kyčle a kolene, dvě varianty | [Porovnání v Blenderu](design/studie/nosne-klouby-porovnani.blend) |
| Výchozí koncepce | [Původní technický návrh](exoskelet_technicky_navrh.pdf) |

Průběžná zjištění, rozhodnutí, zdroje, ceny a otevřené otázky patří do příslušné projektové poznámky. Cena bez potvrzení dodavatele zůstává označená jako odhad nebo nezjištěná. Pro hledání začni tady.


