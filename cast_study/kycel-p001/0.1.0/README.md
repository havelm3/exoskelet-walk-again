# Co skutečně tvoří pasivní kyčel P001

[Sestava 005 v Blenderu](../../../completation/sestava-005-kycel-s08/0.1.0/sestava.blend) · [Vedený rozpad](../../../completation/sestava-005-kycel-s08/0.1.0/rozpad.png) · [Kusovník](../../../completation/sestava-005-kycel-s08/0.1.0/kusovnik.md) · [Přesné verze dílů](../../../completation/sestava-005-kycel-s08/0.1.0/composer.json) · [Montážní manuál](../../../completation/sestava-005-kycel-s08/0.1.0/manual.pdf).

První vydání, 11. 12. 2026. Výchozí [osobní sestava P001](../../../product/michal-havelec-0.1.0/README.md) má pasivní uložení pro obě nohy. P001 uvádí 180 cm a 116 kg. Otázkou bylo, které díly leží mezi tuhým pánevním obloukem a stehenním nosníkem, co lze převzít z katalogu a které spoje vyžadují úpravu před výrobou.

**Hranice sestavy.** Pevný přípoj ART045 a montážní čtveřice ART047 s příložkou ART046 patří ke kyčli. Pánevní oblouk a stehenní nosník jsou v souboru zkrácené reference pro ustavení. Pohyblivý prst dorazu a příruba unášeče jsou části originálního stehna. Referenční řezy leží 88 mm pod kyčelní osou a na souřadnici Y100 mm pánevního oblouku. Společný systém má osy vpravo (259, 32, 930) a vlevo (−251, 32, 930) mm. Přenos zatížení je navržen z pánevního oblouku přes ART045, vnější kroužek ložiska, válečky, vnitřní kroužek a stehenní unášeč. [Zdrojové názvy a přiřazení](soupis.json).

## Měřené montážní pozice

Ze zdroje bylo nahrazeno všech 48 samostatných hlav ve třech rastrech plnými závitovými šrouby již vydaných ART024 a ART026. Každý rastrový otvor se měřil samostatně na hostiteli a protikusu. Středová a odsazená měřicí přímka rozlišují dno, dosednutí a stěnu. Zasunutí vyjadřuje délku do otvoru. Náběhy, výrobní tolerance a počet plně zatížitelných závitů vyžadují přeměření. [Profily a souřadnice všech 48 os](rastry.json).

| Rozteč | Osazení na jednu kyčel | Sevřený stoh | Zasunutí | Zbývá |
|---:|---|---:|---:|---:|
| Ø65 | 8× M5×12 ART024 do vnitřního kroužku | 2,8 mm | 9,2 mm | 5,8 mm k výstupu |
| Ø105 | 8× M5×16 ART024 do nosiče ART045 | 9,6 mm | 6,4 mm | 2,6 mm ke dnu |
| Ø73,5 | 8× M4×8 ART026 do víka ART025 | 3,5 mm | 4,5 mm | 0,5 mm k vnějšímu čelu |

Každé ložisko IKO je jedna nakupovaná jednotka. Kroužky a 32 schematických válečků uchovávají v modelu původní pohyb. Katalog dokládá Ø55 × 120 × 15 mm, vnitřní M5 na Ø65 a osazené průchozí otvory na Ø105. Geometricky zaměnitelné díly byly porovnány s existujícími modely. U starších měkkých profilů vedou odkazy na odpovídající verzi. [Ložisko ART023](../../../completation/023_zkrizene-lozisko-iko-crbf5515atuu/popis.md) · [Původní audit kolena](../../holen-p001/0.4.0/README.md).

## Změny a otevřené spoje

- **Boční přípoj k pánvi.** Jeden ART047 spojuje původní oddělené kresby hlavy a dříku. Každá příložka ART046 má plochu 28 × 20 mm, tloušťku 3,5 mm a čtyři hladké otvory Ø4,0 mm na rastru 14 × 10 mm. Zdrojový model tím nezajišťuje plný závit pro M4. Před zatěžováním je nutné navrhnout vhodné jádro nebo vložku, ověřit délku šroubu, otlačení a odolnost proti vytržení. Vydané ART046/047 zachycují současný stav a umožňují rozměrovou kontrolu.
- **Kryt dorazů.** U kyčle jsou koncové směry prstu 28° a 88° podle průřezu zdroje. Přenesení celého kolenního krytu pro rozsah 90° by vytvořilo jiný oblouk. Nová komora ART034 `kycel-60` spojuje deset původních pevných prvků na jedné noze v jediném tělese. Zahrnuje vratný lem, obě přepážky, spojky, sedla a vnější patky. Krček spoje je rozšířený z 0,40 na 1,10 mm. V šesti radiálních řezech na každé noze prochází paprsek na R60,98 souvislým materiálem od u15,1 do 21,5 mm.
- **Pružné a lepené části.** ART037/038 a měkká pata ART042 jsou ve zdrojovém kyčelním tvaru, měkká pata je na konci B. Retence měkkých profilů ani ukotvení původního lemu ART031 nejsou v této revizi fyzicky prokázány. Komora má čtyři navržené lepicí styky. Pro pohyblivý překryv se zachovává původní tloušťka filmu ART033 verze 0.1.0. Je potřeba změřit spáry po sestavení, ověřit materiál, smyk, odtrh a ochranu v mezeře. Nové kryty byly prověřeny digitálně.
- **Čelní clona.** ART048 je samostatně pravá a levá. Dva nízké celistvé šrouby ART030 v každé cloně používají katalogovou variantu M2,5 × 0,45 s délkou pod hlavou 3,2 mm. Hostitelem jsou dvě lepené patky ART028. Je nutné přeměřit hloubku skutečného závitu a ověřit přenos momentu nízkým imbusem.

## Ověření a reprodukce

Každý ze sedmi nových modelů dílů po otevření obsahoval jednu souvislou uzavřenou síť. Pravá zdrojová síť ART045 měla u kolineární hrany dvě zdvojené protisměrné trojúhelníkové plochy nulové plochy. Při exportu byly odstraněny. Rozměry a měřené dosedací plochy zůstaly zachované.

V obou kyčlích dohromady je 104 fyzických kusů a 174 zobrazených sítí včetně obou referencí na každou stranu a vnitřků ložisek. Při 13 polohách 0–60° po 5° se kontrolovaly páry s relativním pohybem na stejné straně. Z 13 390 uvažovaných dvojic mělo 1 604 blízké obálky a prošlo kontrolou průsečíků povrchů. Zjištěny byly jen čtyři krajní kontakty prstu na nosiči při 0° a 60° na obou nohách. Rozestup projekcí X mezi zobrazenými levými a pravými díly a oříznutými protikusy činil minimálně 452 mm. Kontrola nepokrývá spojitý pohyb mezi vzorky, plně vnořené díly bez průsečíku povrchů, vůle po dotažení, tkáně, nárazy ani únosnost. [Protokol s kontrolními součty a kontakty](overeni.json).

Na všech čtyřech pozicích čelní clony bylo naměřeno zasunutí ART030 do patky 2,10 mm a rezerva ke dnu 0,80 mm. Na všech osmi pozicích ART047 vychází průchod celou příložkou 3,50 mm a čelo šroubu lícuje s jejím vnitřním povrchem. Únosný závit v této hladké díře chybí.

Zdroj osobní sestavy `product/michal-havelec-0.1.0/sestava.blend` má SHA-256 `707D02BB94B050F2EAA226838BE7844FE03D6D70B5147871D11110CFB81172AE`. Hlavní `design/hlavni-model/osazena-strana.blend` má SHA-256 `FC02590C1718942B1A1F0EDF4CA1B76BDFC56373FD4B540E9644AA4B32F0CF92`. Oba součty byly ověřeny po vydání samostatné montáže.

Z kořene projektu spusť v Blenderu 5.2 pomocí `-b --python-exit-code 1 -P` v pořadí [zaměření](rastry.py), [sestavení](sestavit.py), [kontrolu](overit.py) a [náhledy](nahledy.py). Poté spusť v Pythonu s NumPy, Pillow a ReportLab [publikaci](publikovat.py) a [převod manuálu do PDF](manual-pdf.py). Generátor čte existující katalog položek a historické verze, jejich přesnou spotřebu uvádí composer sestavy 005. Pro přepočet je nutná dostupná osobní zdrojová sestava.

[Kontrola přesných verzí, oboustranných počtů a dokumentace](overit-katalog.py). Sedm pracovních variant vzniklých při porovnání dílů má v adresářích samostatný štítek mezimodelu. Spojení podle `composer.json` používá definitivní soubory.
