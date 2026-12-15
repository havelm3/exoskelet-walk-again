# Blender podklady exoskeletu

- [Hlavní model](hlavni-model/) obsahuje [aktuální oboustrannou sestavu](hlavni-model/osazena-strana.blend).
- [Studie](studie/) obsahují zdrojovou studii usazení nohy, patní misky EU 47, stolní prototyp a oba stojany pohonu.
- [Archiv](archiv/) obsahuje starší sestavy, nahrazené návrhy a referenční scény včetně starších řešení stehna, nášlapu a pohyblivého štítu.
- [Díly](dily/) obsahují podklady k jednotlivým komponentám.
- [Skripty](skripty/) obsahují generátory, exporty a kontroly modelů.
- [Náhledy](nahledy/) obsahují rendery, detaily a rozpady sestav.
- [Měření](mereni/) obsahují tabulky CSV a výsledky kontrol v JSON.

Po přípravě k publikaci byly z dokumentace odebrány odkazy na chybějící obrazové předlohy. Textové popisy původu předloh a odkazy na dostupné rendery a modely zůstaly v příslušných kapitolách.

Při úklidu bylo do archivu přesunuto 12 scén o celkové velikosti 233,5 MiB. Archiv je ve stejné úrovni jako složka studií, takže relativní odkazy Blenderu na knihovny v `dily/` zůstaly platné. Komprese NTFS uložila 23 archivních scén o přibližně 340 KiB úsporněji podle výpisu `compact.exe`.

Přesun byl ověřen 14. 12. 2026 v Blenderu 5.2 opětovným otevřením všech scén. Cesty k externím knihovnám jsou přepočítané pro nové umístění. Historická měření uvádějí původní kontrolní součty. [Původní a nové SHA-256](mereni/presun-blend-2026-12-14.json).

Samostatná [studie C patních misek EU 47](studie/studie-patni-misky-eu47.blend) obsahuje pravou a levou skořepinu, odnímatelné měkké stélky a vnější boční spoje. [Náhled obou chodidel](nahledy/studie-patni-misky-eu47.png) · [Rozměry, odebraná elektronika a ověření](../docs/studie-patni-misky-eu47.md).

Předchozí [studie B nášlapu EU 47](archiv/studie-naslapu-eu47-bocni.blend) ukládá pravou senzorovou plošku dovnitř boty a napojuje ji na kotník bočně nad límcem. [Rozměry, vrstvy a kontroly](../docs/studie-naslapu-eu47-bocni.md) · [Porovnání a rozpad](nahledy/studie-naslapu-eu47-bocni.png) · [Detail bočního spoje](nahledy/studie-naslapu-eu47-bocni-detail.png). Předchozí [studie A s patním zámkem](archiv/studie-naslapu-eu47.blend) je uložena jako archiv.

## Hlavní oboustranná sestava

Trup, štít a zasunutá baterie jsou pevně spojeny s pánví. Pro předklon na stojících nohách nastav **Póza rámu = 3**, zapni **Zobrazit figurínu** a změň **Kyčel ručně °**. Příklad na obrázku používá 23°. Dvě přední výstelky doplňují zadní a boční vedení. [Hlavní soubor](hlavni-model/osazena-strana.blend) · [Náhled](nahledy/pevny-trup.png) · [Ověření a archiv před změnou](../docs/stit-torza.md#aktuální-hlavní-sestava-se-dvěma-předními-oporami)

Samostatná studie přidává pohyb celého trupového štítu 0–23°, kladkové vedení, šroubový pohon a zajištění jeho výstupní tyče. [Studie pohyblivého štítu](archiv/studie-pohybliveho-stitu.blend) · [Výsledky, meze a ovládání](../docs/studie-pohybliveho-stitu.md) · [Náhled](nahledy/pohyblivy-stit.png)

Dvě polstrovaná křídla kolem boků tvoří jeden bederní pás. Přezka je ve svislém středu jejich předních úchytů, v neutrálu ve výšce 954,56 mm. Šedý plát pod pásem byl odstraněn. Přezku rozepíná **Rozepnout bederní pás** a volnou délku nastavuje **Obvod bederního pásu mm**. Pás má vlastní sedla na kovovém pánevním rámu. [Čelní srovnání a předklon](nahledy/bederni-pas.png) · [Rozměry a ověření](../docs/nosny-bederni-pas.md) · [Archiv před zvednutím přezky](archiv/osazena-strana-pred-zvednutim-prezky.blend)

[Otevřít hlavní Blender](hlavni-model/osazena-strana.blend) · [Pohled zepředu a zezadu](nahledy/osazena-strana.png) · [Samostatná studie s animací a figurínou](studie/studie-usazeni-nohy.blend) · [Historická jednostranná sestava](archiv/osazena-strana-jednostranna-archiv.blend)

Mezi zády a pevnou nosnou deskou jsou dvě tvarovaná křídla s výměnnými výstelkami. Hlavní ovladač obsahuje **Sejmout zádové výstelky** a **Přídavek výstelky mm**. [Náhled ve stoji, předklonu a při servisu](nahledy/zadova-operka.png) · [Rozměry, uchycení a ověření](../docs/zadova-operka.md)

Pevný štít podpírá horní část zad a má dva přední rozepínatelné trupové pásy. Android drží na samostatném nosníku na anatomicky pravé straně (X−). Hlavní ovladač nabízí **Rozepnout trupové pásy**, **Vyjmout telefon** a **Zobrazit elektroniku pod víky**. [Čtyři pohledy](nahledy/stit-torza.png) · [Nová sestava, vůle a servis](../docs/stit-torza.md) · [Archiv s ramenními popruhy](archiv/osazena-strana-pred-stitem.blend)

Zadní sestava nese vyjímatelný 12S3P pack a řídicí jednotku. Na hlavním ovladači jsou **Vyjmutí baterie**, **Otevřít víko baterie** a **Sejmout vnitřní kryty** čtyř kloubů. [Postroj a baterie v CAD](../docs/baterie-postroj-cad.md) · [Vnitřní kryty a jejich ověření](../docs/vnitrni-kryty-kloubu.md) · [Boční uzávěr a rozpad sestavy](nahledy/bocni-kryt.png) · [Archiv před instalací](archiv/osazena-strana-oboustranna-pred-baterii.blend)

Obě strany mají nosné kyčle a kolena s pohony AKE90-8, čtyři tvarované manžety na každé noze, stavitelné kotníky, senzorové vložky, pánevní výřezy, dvoudílnou nosnou výztuhu a chráněné silové i signálové trasy. Horní stehenní manžety mají sklon 14°, dolní 0°. Hlavní model se otevírá jako sestavená mechanika ve stoji. Na vybraném objektu **Sestava | ovládání obou nohou** zapni **Zobrazit figurínu** pro orientační 170cm tělo. Anatomické měřicí značky jsou v samostatné vypnuté kolekci.

**Ruční ovládání** pracuje s oběma nohama souměrně. Ponech **Póza rámu = −1** a nastav **Kyčel ručně °**, **Koleno ručně °** a případně **Kotník ručně °**. Rozsah ovladačů je 0–60°, 0–90° a −10° až +10°. Ve výchozím ručním režimu zůstává pánev na místě. Pro stoj, mezifázi nebo hlubší postavení nastav **Póza rámu** na 0, 1 nebo 2. Figurína čte skutečnou polohu mechanických kloubů. Přepínače **Silové vedení bez vík**, **Pánev před úpravou** a **Levá strana X−** jsou dále dostupné. Časová animace se přehrává v samostatné studii.

**Ověření 10. 12. 2026 v Blenderu 5.2.** Po znovuotevření obou souborů se shodovala mechanická geometrie 820 objektů včetně instancí, z toho 716 viditelných ve výchozí konfiguraci. U viditelných sítí se porovnávaly také vyhodnocené vrcholy a topologie včetně modifikátorů a původních STEP motorů. Maximální rozdíl světových souřadnic byl 0,000 mm ve stoji i při kyčli 55° a koleni 64°. Ověření zahrnulo ruční ovladače, přepnutí přednastavených poloh, viditelnost figuríny a otevření krytů. Na hlavním souboru znovu proběhlo devět vzorků vstávání, srovnání rastrů obou motorů X− a 17 poloh vyjmutí pánevní výztuhy na každé straně. Na uloženém hlavním modelu prošly i samostatné zkoušky stehenních, podkolenních a lýtkových manžet včetně servisních pohybů. Vůle dolní stehenní konzoly je 3,098 mm, vůle mezi vnějším kroužkem IKO a pláštěm 7,926 mm na každé straně. Nejmenší vůle nové výztuhy k pánevnímu plášti činí 3,191 mm. Se silovými trasami měří sestava přibližně 770 mm na šířku. Zkoušky na stolici musí ověřit únosnost, upevnění, skladbu a ohyb kabelu, chlazení i funkci pod zatížením. [Porovnání souborů a ovladačů](skripty/overit-hlavni-oboustrannou.py) · [Vůle a servis pánve](../docs/studie-usazeni-nohy.md#pánevní-výztuha-a-silová-trasa)

Hlavní soubor se sestaví ze schválené samostatné studie. Pro nové vygenerování samotné studie je vstupem archiv jednostranné sestavy. Archiv má původní SHA-256 04d204a7ee4ea6509e45e9153b42f94e9bd22dab8c54f99af1162fd9f624cbb0. Schválená studie má SHA-256 4734406f18c578862a133ded30c736e5a0719a2c078ff206df012739e8f9763e.

```powershell
blender -b design/studie/studie-usazeni-nohy.blend --python-exit-code 1 --python design/skripty/osazena-strana.py
blender -b design/hlavni-model/osazena-strana.blend --python-exit-code 1 --python design/skripty/overit-hlavni-oboustrannou.py
blender -b design/hlavni-model/osazena-strana.blend --python-exit-code 1 --python design/skripty/overit-panev-rozhrani.py
```

[Aktuální oboustranná studie](studie/studie-usazeni-nohy.blend) obsahuje místní výřezy pláště, dvoudílnou pánevní výztuhu a silové kanály ke čtyřem místním měničům. [Náhled před a po](nahledy/panev-rozhrani.png) · [Měření, servis a omezení](../docs/studie-usazeni-nohy.md#pánevní-výztuha-a-silová-trasa)

[Oboustranná studie na figuríně](studie/studie-usazeni-nohy.blend) obsahuje poháněnou levou X− a pravou X+. [Pohled ve stoji a ohybu](nahledy/leva-noha-fit.png) · [Ovládání, rozměry a kontakty u pánve](../docs/studie-usazeni-nohy.md#levá-noha-x)

[Podkolenní a lýtkový úchyt před a po](nahledy/bercove-manzety.png) lze porovnat ve [studii usazení](studie/studie-usazeni-nohy.blend). [Tvar, uložení a změřené vůle](../docs/studie-usazeni-nohy.md#podkolenní-a-lýtkový-úchyt)

[Zaoblené okno pro dolní stehenní konzolu](nahledy/dolni-konzola-vule.png) je součástí [studie usazení](studie/studie-usazeni-nohy.blend). [Vůle při vstávání a zbylý průřez krytu](../docs/studie-usazeni-nohy.md#vůle-dolní-konzoly-k-vnitřnímu-krytu)

[Původní a tvarované stehenní manžety](nahledy/manzety-fit.png) lze přepnout ve [studii usazení](studie/studie-usazeni-nohy.blend). [Úhlové varianty, výstelka a rozhraní na rám](../docs/studie-usazeni-nohy.md#tvarované-stehenní-manžety)

[Studie usazení osazené nohy](studie/studie-usazeni-nohy.blend) má samostatné ovládání proporcí figuríny a polohy rámu. [Náhled tří poloh](nahledy/studie-usazeni-nohy.png) · [Měření pásů, pevných dílů a dráhy kolene](../docs/studie-usazeni-nohy.md)

Pro převzetí dodaného 3D modelu je preferovaný jeden soubor GLB se samostatnými pojmenovanými objekty. Exportovat 1:1, připojit jeden ověřený rozměr v mm a podle možností umístit počátky pohyblivých objektů do os kloubů nebo osy označit zvlášť. Pro rozměry otvorů a dosedacích ploch přiložit i STEP, pokud je k dispozici.

## Cílová sestava v životní velikosti

[Archivovaný jednostranný model](archiv/osazena-strana-jednostranna-archiv.blend) používá v kyčli i koleni X+ nízkoprofilový nosič skříně AKE90-8 a vnějšího kroužku ložiska IKO. Každý modul s kabelovou kazetou má v ose kloubu 86,4 mm. Stehno tvoří v čelním pohledu esíčko, z boku má přímý střed a horní upínka s výstelkou a pásem klesá v čelním pohledu o 29° směrem ke středu těla. Sestava zahrnuje čtyři pásy, dělené kryty, stavitelný kotník, chodidlovou vložku a chráněné senzorové vedení do pánve. [Aktuální úhel a vůle kolem horního pásu](#sklon-horního-stehenního-pásu). [Náhled tehdejší nohy](nahledy/osazena-strana-jednostranna-archiv.png) · [Srovnání rozměrů a kontrola STEP](../docs/nosne-klouby-porovnani.md#nízkoprofilová-varianta-s-přímým-uchycením-skříně-ake90).

Samostatná [vývojová studie](archiv/iko-nizkoprofilovy.blend) dokumentuje geometrii převzatou 10. 12. 2026 do hlavního modelu. [Boční pohled před a po změně nosiče](nahledy/iko-nizkoprofilovy.png).

### Figurína 170 cm v neutrálním stoji

V [archivu jednostranného modelu](archiv/osazena-strana-jednostranna-archiv.blend) je samostatná kolekce **Figurína 170 cm | neutrální stoj**, po otevření viditelná. Oko u kolekce v Outlineru skryje celé tělo pro prohlídku samotné mechaniky. Tělo je součástí souboru. [Celá postava, průhledový pohled na pásy a označené koleno X+](nahledy/figurina-170.png).

Figurína představuje jednu zvolenou dospělou postavu v klidném stoji. Má souvislý povrch se tvarovanou pánví, stehny, čéškami, lýtky, klenbou chodidel, trupem, pažemi a hlavou. Chodidla míří k −Y a paže jsou mírně předsunuté před boční pohony. Při změně úhlu mechanických kloubů figurína zůstává stát. Výška od nejnižšího bodu chodidel k temeni je 1 700 mm. Při neutrálním kotníku v poloze 2 leží chodidla od Z = 32,4 mm a temeno v Z = 1 732,4 mm. Společná opěrná výška obou chodidel je modelový předpoklad. Skenovaná levá opora má jiný profil než konstruovaná pravá vložka.

Zvolený střed kolene X+ leží v X/Y/Z = 107 / 4 / 469 mm, střed mechanického kloubu v 185 / 4 / 469 mm. Vnější kloub tedy vychází ve stejné výšce a o 78 mm dále od středu těla. Výška středu kolene nad chodidlem je 436,6 mm. Tato poloha byla při stavbě figuríny zadána podle osy rámu. Skutečná poloha středu kloubu konkrétního člověka potřebuje vlastní měření.

Obvody změřené na síti v příčných řezech jsou 51,9 cm na stehně při Z = 650 mm a 38,6 cm na lýtku při Z = 309 mm. Volbu řádově kontrolují publikované americké údaje NHANES 2003–2006. Například průměry u mužů od 20 let byly 53,8 cm v polovině stehna a 39,5 cm pro maximální obvod lýtka. Modelové roviny nejsou individuálně zaměřenými antropometrickými body. Hmotnost ani pohlaví figuríny nebyly kalibrovány. Podklad ověřen 10. 12. 2026. [CDC/NCHS, tabulky 35 a 41](https://stacks.cdc.gov/view/cdc/5147).

**Zkouška prostoru v neutrální poloze, 10. 12. 2026.** U této postavy kříží povrch těla všechny čtyři oblasti upevnění X+. Horní pás a část jeho destiček procházejí do stehna. Dolní stehenní textil i část jeho příslušenství jsou uvnitř obrysu. Pod kolenem a na lýtku zasahují do modelu těla pásy i některé tuhé díly. U nejhlouběji uložených vrcholů textilu vyšla vzdálenost k povrchu těla 31,3 mm pro horní stehno, 26,0 mm pro dolní stehno, 12,3 mm pod kolenem a 14,5 mm na lýtku. Jde o geometrický překryv dvou těles. Síť nezachycuje stlačitelnost tkání ani tlak pásu. Dřívější úzká kontrolní obálka stehna zůstává samostatným historickým podkladem.

Průnik se objevil také u společného pánevního skenu, u skenované strany X− a na X+ v oblasti pracovního modelu obuvi, přední části vložky, tří tlakových zón prstů a vývodu FPC. Oba originální CAD modely pohonů se s povrchem figuríny ve stoji neprotínaly. Kontrola pracovala s 294 viditelnými sítěmi dosavadní sestavy a s instancemi motorů. Otisk všech 336 dosavadních objektů odpovídá stavu před přidáním figuríny. Samostatnou pohybující se postavu, převod otlaků na síly ani individuální usazení tento výstup neověřuje. [Generátor těla](skripty/figurina.py) · [Digitální kontrola a výpis dotčených dílů](skripty/overit-figurinu.py).

### Ovládání sestavy

V kolekcích kloubů vyber `Kyčel IKO | pevná osa` nebo `Koleno IKO | pevná osa` a uprav vlastní vlastnost **Úhel** ve stupních. Po otevření je úhel obou kloubů 0°. Dvě pevné čelisti a pohyblivý prst omezují flexi kyčle na 0–60° a kolene na 0–90°. [Pohled na čtyři kontakty dorazů](nahledy/dorazy-iko.png) · [Mechanická zástavba a ověření](../docs/nosne-klouby-porovnani.md#mechanické-dorazy-kyčle-a-kolene-x). Na objektu `Senzory X+ | inspekce vedení` zapni **Otevřít kryty** pro zobrazení obou kabelových smyček. Původní **Rozložení** na chrániči stehna a **Poloha** na stavitelném kotníku zůstávají samostatné. Historické odstavce níže o výstupním adaptéru a nosné přírubě Ø94 popisují výchozí sestavu před integrací A, uloženou také ve scéně 0 porovnávacího souboru.

Pro kontrolu předchozí jednostranné verze spusť `blender -b design/archiv/osazena-strana-jednostranna-archiv.blend --python-exit-code 1 --python design/skripty/overit-iko-nizkoprofilovy.py`. Test zahrnuje sedla, obě osy, navazující díly, senzorovou trasu, pohyb kotníku a demontáž krytů.

Hmotnosti, rozměry a odhad ceny tištěných krytů dále na této stránce patří k předchozí geometrii před zkrácením a přidáním kloubových komor. Pro nákup filamentu je třeba odděleně ocenit aktuální díly.

Při převzetí kratší konzoly 10. 12. 2026 měl horní pás ještě vodorovnou polohu. [Kontrola kratší konzoly](skripty/overit-kratsi-konzolu.py) porovnala všech 335 objektů se samostatnou schválenou studií včetně obou stran, rodičovství, transformací, sítí, kabelových křivek, řídicích výrazů a výchozí viditelnosti. Ověření průřezu i kóty 33,65 mm používá jako srovnávací podklad předchozí esíčko. Na hlavním souboru prošly také kontroly kloubů, kabelů, [čtyř upínek a jejich rozložení](skripty/overit-pasove-upinky.py). Obálky těla jsou po otevření skryté. Původní [výchozí soubor pro reprodukci historických studií](archiv/osazena-strana-pred-zkracenim.blend) zachovává geometrii před oběma úpravami stehna.

**Samostatná nosná kyčel a koleno X+.** [Porovnávací Blender](archiv/nosne-klouby-porovnani.blend) obsahuje scénu s křížovým ložiskem IKO a scénu s čepem ve vidlici. Motor AKE90-8 přenáší moment přes plovoucí spojku. Z původní sestavy vznikla samostatná srovnávací studie. [Náhled obou variant](nahledy/nosne-klouby-porovnani.png) · [Zástavba, naměřené rozměry a omezení](../docs/nosne-klouby-porovnani.md).

**Plynulá stehenní spojka X+.** Podle [náčrtu uživatele](nahledy/stehno-reference-prechod.png) vede od výstupu kyčle jediný díl se dvěma plynulými ohyby. Na spodním konci do něj přechází pevná příruba kolene Ø94. Prvních 80 mm pod osou kyčle je spojka svislá s průřezem 32 × 8 mm. Odsazení 49,5 mm v X a 28 mm v Y překonává ve výškovém úseku 175 mm. Křivka pátého stupně má v obou napojeních na svislé konce nulovou příčnou směrnici i druhou derivaci. Střední průřez je 31 × 12 mm. Poslední svislý úsek začíná 100 mm nad osou kolene a do tloušťky příruby vstupuje průřezem 30 × 4,8 mm. [Boční pohled na sestavu](nahledy/stehno-plynuly-prechod.png).

Kontrola uloženého souboru potvrdila jednu spojitou uzavřenou síť, průchodnost osmi montážních otvorů M4 v přírubě a na obou výstupech vůli 1 mm ke hlavám M5. Připevnění horního konce spojky k adaptéru, materiál, únosnost a způsob výroby zůstávají otevřené. [Ověřovací skript](skripty/overit-zahloubeni-ake90-8.py).

**Plynulá holenní spojka X+.** Podle náčrtu uživatele vede od výstupu kolene jediný díl se svislým horním koncem a šikmým středem. Prvních 60 mm od osy má průřez 32 × 8 mm. Střed se plynule rozšiřuje do tloušťky přibližně 12 mm. Spodní konec s průřezem 26 × 9 mm navazuje na horní povrch samostatného kotníkového dílu. [Boční pohled na sestavu](nahledy/holen-plynuly-prechod.png).

Původní koncový bod odvozený od počátku objektu kotníku byl od nejbližšího povrchu přibližně 18 mm. Generátor nyní promítá obvod a střed spodního čela svisle na dodanou referenční síť. V uložené scéně vyšla na vrcholech, středech hran a těžištích 20 koncových trojúhelníků výšková odchylka −0,034 až +0,015 mm. Jde o geometrickou návaznost na odhadovaný vnější tvar. Osa, montážní plochy, vlastní spojení s kotníkem a jeho únosnost vyžadují změřený díl. Kontrola ověřila spojitost sítě holeně, vůli 1 mm u hlav M5 a shodu geometrie stehna, referenční strany X−, kotníku a opory chodidla s předchozí verzí.

Referenční fotografie od uživatele (9. 12. 2026) ukazuje oboustranný rám s pánevní oporou, bočními klouby, manžetami na stehnech a holeních a oporami chodidel. Typ pohonu, konstrukci uvnitř krytů a rozměry fotografie nedokládá.

Dodaná [GLB reference](../model/base_basic_shaded.glb) se v Blenderu načetla jako jeden objekt s 5 000 trojúhelníky. Varianta PBR v původním ZIP má stejný počet trojúhelníků a shodnou obálku. Blender po importu ukazuje obálku přibližně 864 × 518 × 1 890 mm. Skutečné měřítko čeká na ověření podle známé kóty. Model vystihuje tvar pánevní opory, krytů a manžet. Pro konstrukční práci mají přednost samostatné objekty rámu, pevné a otočné části kloubů, vyznačené osy a skutečné rozteče. Pro první detail stačí jedna strana kyčle s dosedacími plochami a montážním rastrem. Přezky a povrchy lze ponechat orientační.

Podrobnější reference ze [druhého ZIPu](../model/924b8cdb-eb2e-4eb8-a835-4804c2cb05f0.zip) má v obou variantách 250 000 trojúhelníků a jeden objekt. [Rozbalený GLB](../model/reference-detail-shaded.glb) se v Blenderu načetl s obálkou 894 × 542 × 1 903 mm. V náhledu jsou proti prvnímu modelu lépe čitelné opory chodidel, oblast kotníků, přezky a obrysy kloubů. Pro pracovní překrytí s cílovou výškou 1 140 mm vychází jednotné měřítko 0,599. Měřítko má stále jen oporu ve fotografickém odhadu. Pro další práci použít detailnější model jako vizuální předlohu a doplnit samostatné objekty a referenční osy nejprve na jedné kyčli.

[Cílová sestava v Blenderu](archiv/cilova-sestava.blend) navazuje na zástavbu čtyř odkazovaných AKE90-8. Přidává samostatné kolekce pro pánev, levý a pravý rám, manžety a opory chodidel. Obálka baterie a elektroniky je pracovně za pánví. Kotníky jsou zakreslené jako obálky pro dosud nerozhodnuté mechanické řešení. Zvolené ukázkové rozteče jsou 400 mm mezi mechanickými osami vpravo a vlevo, 400 mm mezi kyčlí a kolenem a 420 mm mezi kolenem a kotníkem. [Generátor](skripty/cilova-sestava.py) spouštět nad souborem `zastavba-pohonu.blend`.

První konstrukční krok je navrhnout jedno rozhraní pánev → pevná část kyčle → otočná část → stehenní profil. Zaměřit šířku pánve a polohy kyčelních, kolenních a kotníkových os, převzít dosedací plochy z CAD pohonu a zkontrolovat přístup ke šroubům, prostor pro manžetu a průchod kabelu v rozsahu pohybu. Po ověření lze stejné rozhraní zrcadlit na druhou stranu. V modelu zatím chybí výrobní spoje, kryty a ověření kolizí i únosnosti. Návrhová hmotnost 110 kg je vstup pro pozdější výpočet zatížení.

### Sklon horního stehenního pásu

V [archivované noze X+](archiv/osazena-strana-jednostranna-archiv.blend) klesá horní stehenní pás od bočního nosníku ke středu o **29° od vodorovné roviny**, měřeno zepředu na střednici skutečné sítě. Obě tlakové desky, čtyři M3, textil a podložení mají stejný sklon. V čelním průmětu má střednice mezi krajními řezy výškový rozdíl 81,1 mm. Volbu úhlu určují dvě červené čáry v náčrtu uživatele, přibližně 28° vlevo a 29° vpravo. Horní hrana nepravidelného referenčního skenu X− má v prostřední části odhad 24,1°. Referenční měření použilo 98. percentil výšky v řezech širokých 10 mm od X = −150 do −20 mm. [Původní a aktuální pás při stejné kameře, detail upevnění](nahledy/horni-pas-sklon.png).

Horní objímka zůstává na nosníku ve výšce 715 mm. Zúžené žebro spojuje šikmou upínku s rovným montážním jazýčkem. Osy jeho dvou M4 jsou souběžné s Y a proti [vodorovné studii](archiv/stehno-kratsi-konzola.blend) leží o 2,6 mm dále od těla. Šikmá kazeta je osazena o 8 mm níže vůči natočení kolem horního okraje, aby šly utáhnout spodní šrouby. Ve směru X leží osy M4 24,85 mm od středu hladké plochy šikmé desky. V rovině pásu jsou návrhové poloosy textilu 80 a 66 mm. Světový střed této elipsy je X/Y/Z = 101,50 / 14,44 / 671,06 mm. Prostor pro tkaninu mezi deskami má v jejich společné normále 1,4 mm. Spodní zadní M3 prochází při demontáži vybráním Ø6,4 mm. Kontrola sleduje 24 podélných paprsků na Ø5,6 mm přes délku 23 mm.

Digitální zkoušky na znovuotevřeném souboru z 10. 12. 2026 sledují kyčel od 0 do 60° po 5°. Svislá mezera mezi pásy včetně obou výstelek je v neutrálu 18,0 mm. Nejmenší naměřené prostorové vzdálenosti vrchol–povrch jsou 25,8 mm k dolní manžetě včetně upínek, 76,2 mm k referenčnímu skenu pánve a 45,4 mm k odhadované obálce pánve. Tuhé desky mají k odhadované obálce stehna nejblíže 6,0 mm, textil s výstelkou 1,2 mm. Test upínek ověřil zachycení tkaniny, přístup ke šroubům a šestnáct kroků demontáže. Otisk 322 ostatních objektů se shoduje s předchozí sestavou včetně strany X−, nosníku, dorazů a senzorového vedení. Výsledky popisují tuhé digitální díly a vzorkované polohy. Skutečné stlačení měkkých částí, pohodlí obepnutí a držení pásu pod zátěží vyžadují vlastní ověření. [Měření obou úhlů a mezer](skripty/overit-sklon-pasu.py) · [Pásy, hlavy šroubů a servisní polohy](skripty/overit-pasove-upinky.py).

### Kratší konzola horního stehenního pásu

[Studie kratší konzoly X+ s vodorovným horním pásem](archiv/stehno-kratsi-konzola.blend) sloužila jako výchozí podklad pro pozdější naklonění upínky v hlavní sestavě. Využívá prostor označený na náčrtu uživatele. Volný konec ramena kyčelního unášeče je přiblížen o 18 mm k noze. Na něj navazuje užší čelní esíčko. Vstup na ložisko IKO, pohon AKE90-8, kovové dorazy a pevná rozhraní kolene odpovídají výchozí [studii esíčka](archiv/stehno-esicko.blend). Čelní snímky vycházejí ze stejné kamery a měřítka. [Srovnání s krytem a po jeho sejmutí](nahledy/stehno-kratsi-konzola.png).

| Horní stanice ve výšce 715 mm, rozměry v X | Před úpravou | Kratší konzola |
|---|---:|---:|
| Střed nosníku | 247,38 mm | 229,42 mm |
| Průřez nosníku v této výšce, X × Y | 7,00 × 27,00 mm | 7,00 × 27,00 mm |
| Vnitřní plocha krytu v řezu při Y = 49 mm | 222,00 mm | 204,00 mm |
| Hladký líc upínky směrem ke stehnu | 160,25 mm | 160,25 mm |
| Dosah od líce upínky k vnitřní hraně nosníku | 83,64 mm | 65,68 mm |
| Dosah od líce upínky k ose přípojných M4 | 51,62 mm | 33,65 mm |

Příčný dosah ke šroubům se zkrátil o 34,8 %. Je to geometrický vstup pro pozdější výpočet momentu. Skutečné zatížení bude záviset na směru tahu pásu, sevření, materiálu a poddajnosti konzoly. Dvoudílný kryt, svěrky i chráněná trasa na stehnu sledují změněný nosník. Společný plochý vnitřní líc krytu prochází původní polohou v úrovni dolního pásu. Střed horního pásu zůstal X/Y/Z = 96,05 / 14,44 / 715 mm. Změna bočního průběhu nosníku byla v 676 řezech menší než 0,002 mm.

V kolekci **Studie X+ | kontrolní obálky s výstelkou** jsou dvě skryté drátové obálky. Zviditelnit je lze symbolem oka u obou objektů. Pro obálku stehna vycházejí centra řezů z obou pásů. Poloosy u dolního pásu jsou 44 × 49 mm, u horního 59 × 61 mm. Největší modelové poloosy pánve jsou 190 × 92 mm. V každé poloose je zahrnut předpokládaný přídavek 6 mm na výstelku. Rozměry jsou odhadem pro kontrolu zástavby v životní velikosti. Uložení na konkrétní tělo vyžaduje zaměření těla, výstelky i pánve.

Kontrola znovuotevřeného modelu 10. 12. 2026 ve 13 polohách kyčle po 5° nenašla průnik povrchů obálek s 20 sledovanými tuhými díly. Nejbližší změřené vzorky vzdálenosti vrchol–povrch byly 3,62 mm ke hladké desce horního pásu pro stehno a 34,66 mm k nosníku pro pánev. Skutečné minimum mezi libovolnými hranami a libovolnými úhly může být menší. Sestavovací test prošel deseti kombinacemi kyčle a kolene, patnácti polohami kotníku a koncovými dorazy. Test upínek zahrnul osm postojů, podkolenní pás při 19 úhlech a šestnáct kroků demontáže. Otisk vybraných dílů porovnal X−, kloubové díly mimo změněný integrální krček, textil a spodní pásy s předchozí studií. Pevnost zkráceného krčku, konzoly ani únavová životnost se v těchto zkouškách nevyhodnocovaly.

V sestavené poloze ověřilo pět paprsků přístup k oběma přípojným M4 ve směru −Y v délce 60 mm, v ose a na čtyřech krajích dříku Ø4 mm. Obrys rukojeti nástroje a prostor pro ruce zůstávají k ověření.

Z kořene projektu studii sestaví `blender -b design/archiv/kycel-ake90-8.blend --python-exit-code 1 --python design/skripty/stehno-kratsi-konzola.py`. [Parametry a obálky](skripty/stehno-kratsi-konzola.py) · [Měření proti předchozí studii a zkouška prostoru](skripty/overit-kratsi-konzolu.py) · [Test kloubů a vedení](skripty/overit-iko-nizkoprofilovy.py) · [Test upínek](skripty/overit-pasove-upinky.py).

### Stehno s čelním esíčkem a přímým bočním průběhem

**Prostor na vnitřní straně nad horním úchytem.** Čelní náčrt uživatele označuje klín mezi vnitřním čelem kyčle a horní částí stehenního nosníku, který se zužuje k dolnímu úchytu. Nabízí se prověřit, zda se horní část nosníku nebo její připojení k unášeči dají přiblížit ke středu a zkrátit horní distanční konzolu při zachování polohy manžety. Nejdřív zakreslit obálku stehna a pánve, přičíst polstrování a ověřit prostor v rozsahu kyčle 0–60° včetně vedení kabelu a přístupu ke šroubům. Rozsah vyznačený na fotce je 2D průmět v jedné poloze. Využitelný objem zatím není proměřený.

V [samostatné studii v Blenderu](archiv/stehno-esicko.blend) zůstává esíčko nosníku vidět zepředu. Při pohledu z boku vede střed téměř přímo od pevného nosiče kolene k otočnému unášeči kyčle. Volba čelní roviny X/Z pro původní zakřivení a boční roviny Y/Z pro napřímení je interpretací zadání. Podkladem byla [verze hlavní nohy před úpravou stehna](archiv/osazena-strana-pred-zkracenim.blend). [Srovnání původní a nové sítě ve stejných dvou kamerách](nahledy/stehno-esicko.png).

| Znak v neutrální poloze | Původní nosník | Studie |
|---|---:|---:|
| Střed od kolene po kyčel v čelním směru X | 194 až 247,5 mm | 194 až 247,5 mm |
| Výška koncových řezů Z | 564 a 733 mm | 564 a 733 mm |
| Předozadní souřadnice konců Y | 4 a 32 mm | 4 a 32 mm |
| Největší změřená vzdálenost středu od přímé spojnice ve směru Y | 4,271 mm | 0,344 mm |

Boční přímka má sklon 9,41° od svislice. Střed leží na přímce v úseku dlouhém 147,875 mm svisle. Na každém konci má 10,5625 mm výšky pro plynulé napojení do svislého sedla. Přechod v generátoru má na sedle nulovou první i druhou derivaci. Svěrky, oblé poloviny krytu a přilehlá senzorová trasa sledují nový boční průběh. Vnitřní stěna krytu si zachovává společnou rovinu a oba popruhy původní polohu. Středy pásů v pořadí X/Y/Z jsou přibližně 96,05 / 14,44 / 715 a 106,33 / 4,19 / 585 mm. Obě poloviny krytu lze v modelu rozložit ovladačem **Rozložení**.

Ověřeno 10. 12. 2026 měřením obou uložených souborů v 676 řezech po 0,25 mm. Hrany čelního obrysu se lišily nejvýše o 0,000031 mm. Střed sítě v přímé části měl největší odchylku 0,000012 mm od spojnice, v koncových přechodech se síť lišila od hladkého návrhu nejvýše o 0,0034 mm. Největší posun středu vůči původnímu dílu byl 4,271 mm. Kontrolní otisk sítí a poloh vybraných dílů porovnal referenci X−, oba kloubové moduly a textil pásů. Sestavovací test prošel deseti kombinacemi úhlů kyčle a kolene, patnácti polohami kotníku a koncovými kontakty dorazů. Test čtyř upínek kontroluje osm postojů, podkolenní pás po 5° v rozsahu 0–90° a šestnáct kroků demontáže. Výsledky se vztahují na zkoumanou CAD geometrii. Únosnost, únavu změněného nosníku a usazení na konkrétní tělo musí ověřit samostatné zkoušky.

Z kořene projektu studii sestaví `blender -b design/archiv/kycel-ake90-8.blend --python-exit-code 1 --python design/skripty/stehno-esicko.py`. [Parametry boční křivky](skripty/stehno-esicko.py) · [Měření obou průmětů](skripty/overit-stehno-esicko.py) · [Kontrola kloubů a vedení](skripty/overit-iko-nizkoprofilovy.py) · [Kontrola upínek a servisu](skripty/overit-pasove-upinky.py).

### Studie rovného stehenního nosníku X+

[Samostatný soubor studie](archiv/stehno-redesign.blend) vychází z [archivované osazené nohy](archiv/osazena-strana-pred-zkracenim.blend) se čtyřmi pásy X+ a mechanickými dorazy. [Náčrt uživatele](nahledy/stehno-redesign-reference.png) ukazuje rovnější tělo mezi kyčlí a kolenem a dvě přímé příčky k pásům. [Čelní porovnání původní sestavy a studie při stejné kameře](nahledy/stehno-redesign.png).

| Měřený znak | Archivovaná sestava před změnami stehna | Studie rovného nosníku |
|---|---:|---:|
| Střed nosníku mezi koncovými úchyty | Přechod z X 247,5 na 194 mm | Střed přímého profilu na X 220 mm |
| Průřez nosného středu | Přechází z 7 × 27 na 6 × 27 mm | 8 × 28 mm |
| Kryt v řezu Z = 650 mm, boční šířka × předozadní hloubka | 43,5 × 92,4 mm | 37 × 52 mm |
| Krajní X obou plášťů v celé délce | 169,3 až 270,5 mm | 199 až 236 mm |
| Upevnění pásu k nosníku na stanici | 2 svěrné M4 a 2 přípojné M4 | 2 příčné M4 přímo skrz nosník do konzoly |
| Všechny šrouby obou stehenních upínek a krytu dohromady | 20 | 16 |
| Počet samostatných sítí v kolekci chrániče, včetně textilu a podložek | 36 | 32 |

Střední profil je v čelním pohledu rovný. V předozadní ose sleduje přímku mezi centry pásů. Model jej vytváří dvěma shodnými průřezy v Z = 567 a 731,6 mm. Dvě krátká příčná ramena na koncích, každé s návrhovou výškou 14 mm, přenášejí boční i předozadní odsazení do původních částí kloubů. Ramena, profil, otočný unášeč kyčle a pevný nosič kolene tvoří jednu souvislou síť. Mezi zesílenými konci byl rovný úsek ověřen v Z = 578 až 722 mm. Původní tvar představovalo celkem 33 modelových průřezů včetně konců. Počet průřezů je vlastnost generátoru, nikoliv počet dílů kusovníku.

Z vnitřní plochy nosníku X = 216 mm vedou k pásům dvě přímé příčky průřezu přibližně 11 × 16 mm se sraženými rohy. Každá tvoří jeden díl se zadní deskou upínky. Horní hladký líc leží ve vzdálenosti 55,75 mm od nosníku, dolní 61,47 mm. Dva příčné M4 s roztečí 9 mm procházejí nosníkem od rámu a přitahují příčku do čela. Polohy středů pásů jsou shodné s hlavním modelem, horní X/Y/Z = 96,05 / 14,44 / 715 mm a dolní 106,33 / 4,19 / 585 mm. Čtyři původní upínací M3 na každé stanici mají hladkou souvislou plochu směrem k noze, jmenovitá spára pro textil je 1,4 mm.

Kryt od Z = 577,8 do 722,2 mm tvoří odnímatelný vnější profil U se stěnou 2,2 mm a rovný vnitřní panel tloušťky 2,3 mm. Vnější podélné ohyby mají R4 a na volných hranách je aplikováno modelové zaoblení do 0,5 mm. Obě poloviny dosedají na čtyři samostatné sedlové podložky 0,4 mm. Nízká hlava panelových M3 je návrhová obálka o výšce 1 mm; konkrétní šroub a případná úprava zahloubení vyžadují výběr podle výkresu. Uvnitř leží podél zadního okraje samostatný dělený kanál se dvěma otevřenými příchytkami. Pracovní radiální mezera od svazku ke kanálu je 1,05 mm a mezi kanálem a příchytkou 0,35 mm. Krátká koncová ramena zůstávají viditelná mimo kratší plášť. Překrytí těchto míst a riziko zachycení vyžadují posouzení před výrobou.

Na objektu `Chránič stehna X+ | rozložení` jsou dva samostatné ovladače:

- **Víka** povolí čtyři M3 panelů. Vnější víko se vysune o 85 mm od těla. Vnitřní panel po uvolnění dosednutí o 1,2 mm odjíždí o 75 mm dozadu v +Y. Dvě otevřené drážky mu dovolí minout příčky osazených pásů.
- **Rozložení** vyjme kotevní šrouby M4 přes přístupové otvory ve vnějším plášti. Po vyvléknutí tkaniny se příčky odsunou o 38 mm dovnitř a 70 mm vpřed. Pak se na vyjmuté kazetě odšroubují čtyři upínací M3 a odstraní se přítlačná deska. Inspekce kabeláže používá původní volbu **Otevřít kryty**.

Studie zachovává geometrii referenční strany, obou pohonů, ložisek, koncových dorazů, podkolenní a lýtkové sestavy i obou stehenních pásů s podložením. Digitální kontrola ze dne 10. 12. 2026 sleduje uzavřenost sítí nosníku, panelů a upínek, přístup Ø4 mm ke čtyřem kotevním M4 a uložení pásu ve 24 bodech. Dále kontroluje 44 vzorků nezávislého sejmutí krytů a konzol s protější sestavou v obou krajních stavech. Kontrola celkové sestavy porovnává kabeláž v deseti zvolených postojích, mechanické dorazy kyčle 0–60° a kolene 0–90° a patnáct kombinací kotníku. Otvorům M4 v profilu, přechodům krátkých ramen, materiálu a příčkám zatíženým na ohyb chybí pevnostní a únavové ověření. Předpětí, spolehlivost uchycení tkaniny, výrobní vůle a dynamická deformace kabeláže zůstávají otevřené.

Studie se vytváří z kořene projektu příkazem `blender -b design/archiv/osazena-strana-pred-zkracenim.blend --python-exit-code 1 --python design/skripty/stehno-redesign.py`. Výstupem je výhradně samostatná studie. [Generátor](skripty/stehno-redesign.py) · [Kontrola samotného stehna](skripty/overit-stehno-redesign.py) · [Kontrola kloubů a senzorové trasy](skripty/overit-iko-nizkoprofilovy.py).

### Snímatelný stehenní chránič X+ a uchycení popruhů

#### Stehenní a lýtkové upínky

V [archivované jednostranné sestavě](archiv/osazena-strana-jednostranna-archiv.blend) jsou na straně X+ čtyři upínky s hladkou přítlačnou deskou k noze. Na stehně nahrazují horní i dolní průchozí oko. Pod kolenem je samostatný nový pás s přední výstelkou a níže zůstává druhý pás lýtka. U všech čtyř vede síla z nosné desky do objímky přímo kolem nosníku. [Původní oko](nahledy/popruh-ocko-reference.png) · [Starší snímek tří míst a rozpadu dolní stehenní upínky](nahledy/pasove-upinky.png) · [Parametrický zdroj](skripty/pasove_upinky.py).

| Rozměr v sestaveném modelu | Horní stehno | Dolní stehno | Pod kolenem | Lýtko |
|---|---:|---:|---:|---:|
| Návrhový střed manžety X, Y, Z v mm | 96,05 / 14,44 / 715 | 106,33 / 4,19 / 585 | 101,91 / −2,46 / 355 | 99,47 / 7,56 / 260 |
| Výchozí poloosy oválu v X a Y | 64 × 66 mm | 48 × 53 mm | 49 × 52 mm | 46 × 49 mm |
| Obrys obou ploch upínky v Y × Z | 24 × 42 mm | 24 × 42 mm | 24 × 42 mm | 24 × 42 mm |
| Pás a jmenovitá spára mezi deskami | 25 × 1,6 mm, spára 1,4 mm | stejné | stejné | stejné |

**Podkolenní pás X+, 10. 12. 2026.** Nová sestava v hlavní noze nahrazuje celý referenční objekt `Přední opěra a holenní manžeta | X+`. Ten byl ze scény odstraněn. V původní síti sahal od Z = 290,1 do 416,3 mm. Jako stanici jsme zvolili Z = 355 mm poblíž výškového středu reference, tedy 114 mm pod osou kolene a 95 mm nad původním lýtkovým pásem. Jde o výchozí polohu odvozenou z modelu. Shoda s konkrétní nohou není změřená. Na X− zůstává původní opěra. [Podkolenní a lýtkový pás, nosná objímka a detail hladké desky](nahledy/podkolenni-pas.png).

Dvě čelisti kopírují profil holenního nosníku a stahují je dva M4 mimo jeho boční hrany. Další dva příčné M4 spojují snímatelnou nosnou desku s jazýčkem objímky. Skrz lokální otvor ve švu holenního pláště prochází tento jazýček. Otvor má v Z 31 mm, v Y přibližně 12,3 mm. Tah pásu přechází do nosníku. Podkolenní manžeta má samostatnou tvarovanou přední výstelku v Z 337–373 mm; uprostřed dosahuje radiální tloušťky přibližně 4,7 mm. K vrchnímu okraji dolního lýtkového pásu vychází od výstelky 64,5 mm a mezi okraji obou textilních pásů 70 mm. Tvar výstelky, její spojení s textilem, místní tlak a sílu potřebnou k vytažení pásu je potřeba ověřit na měřicím přípravku.

Na objektu `Pod kolenem X+ | rozložení úchytu` se vlastností **Rozložení** ukazuje vyjmutí nové kazety. Po vyvléknutí pásu a vyjmutí výstelky se uvolní dva příčné M4, konzola se vysune 72 mm dopředu a její desky se mohou rozebrat. Před vyjmutím obou částí holenního krytu se stejným způsobem uvolní také dolní lýtková kazeta. Ø4mm dřík nástroje má k hlavám podkolenních přípojných M4 v modelu průchod délky 50 mm. V otevřeném souboru kontrola porovnává novou stanici s okolím při devatenácti polohách kolene po 5° od 0 do 90°, vedle osmi společných postojů obou kloubů. [Kontrola upevnění, dotyku a demontáže](skripty/overit-pasove-upinky.py).

Na straně nohy je zaoblená, souvislá plocha. Čtyři M3 se utahují z opačné strany do slepých otvorů. Hlava zůstává 0,2 mm pod vnějším lícem. Na vnitřní straně zůstává před dnem vrtání 2,4 mm materiálu a mezi špičkou šroubu a lícem 2,9 mm. Středy šroubů leží nad a pod páskou, takže žádný šroub neprochází tkaninou. Dva konce pásu vstupují každý 10,5 mm pod přítlačnou plochu a jejich konce dělí mezera 3 mm. V přední části manžety je znázorněno otevíratelné překrytí pásů. Typ zapínání a jeho únosnost zůstávají otevřené. Držení konců mezi deskami závisí na tření a předpětí.

**Čelní poloha manžet podle náčrtu, 10. 12. 2026.** V čelní projekci přibývá X ze středu modelu k pravé části obrázku. V uživatelské předloze leží středová osa u x ≈ 244 px a střed pravé boty u x ≈ 324 px. Střed pracovní obálky obuvi v modelu má X = 123 mm. Z toho vychází přibližně 0,65 px/mm. Uprostřed každého pravého pásu byl odečten průměr mezi oběma červenými hranami. Rozlišení, tloušťka čáry, oděv a neznámé nastavení kamery omezují přesnost na několik milimetrů. [Čelní porovnání před a po úpravě](nahledy/popruhy-odsazeni-porovnani.png).

| Stanice X+ | Původní střed X | Střed podle skici | Nový střed X | Přidaná distance od rámu |
|---|---:|---:|---:|---:|
| Horní stehno, řádek obrazu ≈ 298 px | 134,05 mm | cca 96 mm | 96,05 mm | 38 mm |
| Dolní stehno, řádek obrazu ≈ 382 px | 122,33 mm | cca 107 mm | 106,33 mm | 16 mm |
| Lýtko, řádek obrazu ≈ 585 px | 99,47 mm | cca 117 mm | 99,47 mm | 0 mm |

Hlavní souvislé části levých stehenních manžet X− mají při zrcadlení kolem X = 0 vodorovné středy obálek přibližně 92–94 mm. Jejich šikmé pásy a překrývající se přezky dovolují porovnat polohu jen orientačně. V úrovni modelovaného lýtkového pásu Z = 260 mm levá síť nemá odpovídající pás. Pravý lýtkový pás leží již přibližně 18 mm směrem ke středu od osy načrtnuté nohy. Další odsazení od rámu by tuto odchylku zvětšilo. Jeho výchozí polohu proto návrh ponechává k ověření měřením na přípravku.

Na stehně se společně posunuly pás, podložení a dvojice desek, ve směrech Y a Z zůstala původní poloha. Původní poloosy manžet zůstaly zachovány. Horní odnímatelná nosná deska má prodloužené zužující se žebro a dolní delší ploché rameno s jazýčkem. Obě se připojují ke stávajícím čelistem stejnými dvěma příčnými M4. Hodnoty `SPACER_EXTENSION_MM` v generátoru určují výměnné provedení každé nosné desky. V Blenderu je délka navíc uvedena ve vlastnostech desky. Změna vyžaduje novou kontrolu kolizí a tuhosti. Klouby, sklon chodidla a rozteč os zůstaly ve stejné poloze. S rostoucím vyložením roste ohybový moment na objímce. Hladký líc leží v každé stanici 0,2 mm vně místní návrhové tečny pásu.

Dolní nosná deska má na konci distančního ramena jazýček připojený dvěma příčnými M4 do lůžka ve vnitřní čelisti. Přístup k M4 zepředu poskytují místní otvory Ø8,4 mm. Uprostřed vnitřního krytu má spodní okno výšku 46 mm a šířku 25,6 mm. Dvě zaoblená rozšíření pro výběh pásku dávají v dolní části okna celkovou šířku 49 mm. Poloha dosednutí jazýčku a šroubů ve vnitřní čelisti při prodloužení ramene zůstala zachovaná. Ve výchozí poloze daly kontrolní vzorky vzdálenosti vrcholů k povrchům sousedních sítí 10,95 mm mezi spodní tkaninou a krytem, 3,86 mm mezi spodní nosnou deskou a krytem a 0,57 mm mezi koncem jazýčku a stehenním nosníkem. U těchto malých mezer je třeba ověřit výrobní tolerance a průhyb pod zatížením.

Pro stehenní a dolní lýtkový pás zvol **Rozložení** na objektu `Chránič stehna X+ | rozložení` nebo `Lýtko X+ | rozložení úchytu`. U dolního stehna se po otevření a vyvléknutí pásku obě přípojné M4 nejprve odsunou dopředu o 22 mm. Desky s jazýčkem projdou oknem 26 mm směrem od rámu k uvolněné straně manžety a poté 72 mm dopředu. Teprve pak se rozevřou poloviny krytu. Čtyři upínací M3 se na vyjmuté sestavě stáhnou o 16 mm a hladká přítlačná deska se oddělí o 12 mm. Horní a lýtková konzola zachovávají přímý servisní pohyb 72 mm dopředu. Pohyb uvažuje sejmutou nohu a vyvlečenou tkaninu.

Kontrola znovuotevřeného modelu 10. 12. 2026 měří spáru i sevření tkaniny ve 48 bodech a slepé otvory a polohu všech 16 M3. Porovnává čtyři stanice s okolními plášti, přední výstelkou, vedením sběrnice a kanály při osmi kombinacích úhlu kyčle a kolene. Kontroluje pět poloh kotníku u lýtka, šestnáct kroků rozložení každého úchytu, sedm odsazení každé poloviny holenního krytu a prostor pro 20mm dřík Ø4 po vyjmutí sestavy. Pro oba dolní přípojné M4 se zvlášť kontroluje 60mm dráha nástroje Ø4 ke hlavě a materiál čelisti kolem pilotního vrtání. Skutečné držení tkaniny, zatížení a vytržení závitů, tuhost jazýčku a tlak na nohu jsou otevřené. [Kontrola upínek](skripty/overit-pasove-upinky.py).

**Předchozí provedení se stehenními oky.** Následující rozměry a starší snímky popisují vývoj chrániče a jeho dřívější uchycení. Pro provedení obou pásů v hlavním modelu platí údaje výše.

V [osazeném modelu](hlavni-model/osazena-strana.blend) obepínají stehenní nosník dva samostatné pláště. Vnější víko sleduje uživatelův boční náčrt od hlavice nad kyčelním pohonem až před přírubu kolene. Vnitřní díl začíná pod kyčelním pohonem a má dvě okna pro připojení popruhů. [Sestava, rozpad a detail průvlaku](nahledy/stehno-chranic-nahled.png) · [Parametrický zdroj](skripty/stehno_chranic.py).

**Rovná stěna k noze.** Vnitřní plášť má přes obě pásové stanice jedinou společnou rovinu širokou **60 mm**. Dolní hrana je ve světové výšce 562 mm, horní v 739 mm. Rozsah **177 mm** je svislý průmět. Plocha je v ose X skloněná podle tvaru nosníku, ve směru předozadní šířky je rovná. Zaoblení pokračuje do podélných lemů a k oběma koncům krytu. Stěna mimo nálitky má kolmo k rovině tloušťku **2,5 mm**. Dvě okna 46 × 12 mm dávají průchod nosným úchytům. Obě vnitřní hlavy M3 jsou v zahloubeních Ø6,4 mm. Nejbližší bod hlavy leží 0,45 mm za lícem. Oka s objímkami přenášejí tah do nosníku. [Pohled od nohy a detail roviny](nahledy/stehno-vnitrni-rovina.png).

Po otevření skutečné sestavy v Blenderu 10. 12. 2026 proběhlo měření 577 bodů po šířce a výšce nové plochy. Největší numerická odchylka od roviny činila 0,00002 mm. Jde o výsledek na digitální síti. Rovinnost vytištěného dílu a deformace při dotažení čekají na měření. Kontroly potvrdily průchodnost obou oken, zachování geometrie vnějšího víka, pásů a horní distanční konzoly a opětovně také demontáž v 16 polohách.

**Odsazení horního pásu.** Dolní pás je základem pro polohu obou manžet. Střed horního pásu je na přímce vedené středem dolního pásu rovnoběžně se spojnicí mechanických os kyčle a kolene. Sklon této spojnice vůči svislici je v modelu 6,83°. Dolní a horní pás mají rozdílnou velikost, proto se porovnávají jejich středy. Tvar vnějšího víka i obě okna pro úchyty jsou zachovány.

| Střed pásu v souřadnicích sestavy | X | Y | Z |
|---|---:|---:|---:|
| Horní před úpravou | 153,77 mm | 31,02 mm | 715,00 mm |
| Horní s odsazeným okem | 134,05 mm | 14,44 mm | 715,00 mm |
| Dolní, stejný v obou verzích | 122,33 mm | 4,19 mm | 585,00 mm |

Horní oko i celý pás se posunuly o 19,72 mm směrem k tělu (−X) a o 16,58 mm v ose −Y. Celkové odsazení je 25,77 mm. Odnímatelná zahnutá konzola je dvěma šrouby M4 připojena k jazýčku vnitřní čelisti. Dolní oko je součástí spodní čelisti. Tah obou pásů tak přechází do objímek a nosníku. Otvor každého oka je 28 × 6 mm pro pás šířky 25 mm a tloušťky 1,6 mm. Každý pás má na vnitřní části obvodu samostatnou tvarovanou vložku šířky až 32 mm.

Polohy objímek 109 a 239 mm pod osou kyčle nastavuje v generátoru `MOUNTS`, poloosy pásů `BELT_RADII_MM` (horní 64 × 66 mm, dolní 48 × 53 mm) a hloubku dolního oka `LOWER_EYE_INSET_MM`. Z nových parametrů generátor přepočítá potřebné prostorové odsazení. Při změně rozměrů zopakuj kontrolu všech poloh demontáže a provlečení. Původní skenovaná manžeta X+ je dostupná jako skrytá reference.

**Rozebrání v Blenderu.** Vyber `Chránič stehna X+ | rozložení` a otevři **Object Properties → Custom Properties → Rozložení**. Hodnota 0 ukazuje sestavené pásy. Po vyvléknutí pásů se v rozmezí 0–0,10 vysunou oba šrouby M4 horní konzoly. Do 0,38 se konzola stáhne o 72 mm v ose −Y. Při posunu od 0,38 do 1 se obě víka vysunou o 85 mm do stran. Každé víko má dva vlastní šrouby M3, které se před sejmutím vyšroubují. Objímky i oba klouby při tomto postupu zůstanou sestavené.

**Ověření na uloženém souboru 10. 12. 2026.** Rozdíl obou poloos vnějšího a vnitřního průřezu vík činí 2,5 mm a mezi podélnými lemy je spára 1,6 mm. Kontrola triangulovaných sítí prošla v 16 polohách demontáže. Ověřila průchod obou pásů oky, dosednutí konzoly na jazýček, souosost dvou děr pro M4, oddělení konzoly od čelisti a průchod vík kolem mechanických částí v zobrazené poloze nohy. Ke čtyřem hlavám M3 vede přímý přístup z příslušné strany na délce 40 mm v ose šroubu. Rozdíl mezi změřenou spojnicí středů pásů a vypočteným posunem rovnoběžným s přímkou kyčel–koleno je pod 0,001 mm. Kontrolní součet geometrie, polohy a viditelnosti referenční strany X− zůstal shodný. [Ověřovací skript](skripty/overit-zahloubeni-ake90-8.py)

Přímka je konstrukční pomůcka pro porovnání dílů v neutrální poloze. Vhodnost na konkrétní stehno, rozložení tlaku, tvar polstrování a způsob rychlého uvolnění pásů čekají na ověření. U konzoly je třeba posoudit ohyb od odsazeného oka, únosnost závitů a odolnost objímek proti skluzu. Kontrola sestavy nepokrývá pohyb celé nohy ani zatížení člověkem.

### Android jako řídicí jednotka

Rozhodnutí uživatele 10. 12. 2026. **Vyjímatelný telefon s Androidem je hlavní výpočetní jednotka obleku.** Aplikace spojuje měření, zobrazuje stav, zaznamenává data a v pozdější etapě počítá požadovaný pohyb. Sběrná deska čte senzory, časově označuje údaje, předává je telefonu a zprostředkovává sběrnici CAN k regulátorům CubeMars. Rychlé regulační smyčky motorů zajišťují jejich vlastní regulátory.

| Část | Rozhraní a zástavba |
|---|---|
| Senzory v krytech | Krátké místní I²C/SPI pro IMU a ToF, UART pro případný jednobodový LiDAR, převodník u analogových snímačů. Pro delší kabeláž přes pohyblivé klouby prověřit místní uzly a diferenciální sběrnici. Zaznamenávat čas měření u zdroje, pořadí vzorku a příznak platnosti. |
| Sběrná deska ↔ telefon | První kandidát je kabelové USB s telefonem v roli hostitele. Ověřit konkrétní telefon, přístup aplikace k USB zařízení, chování po odpojení a opětovném připojení a současné napájení telefonu s datovým přenosem. [Android USB host](https://developer.android.com/develop/connectivity/usb/host). |
| Vyjímatelný držák | Pracovní umístění u pánve kvůli přístupu k displeji, konektoru a krátké trase ke sběrné desce. Telefon drží mechanická západka a USB kabel má vlastní odlehčení. Rozměry vycházejí až ze zvoleného telefonu včetně pouzdra a zasunutého kabelu. |
| Dohled a odpojení | Kontrolu stáří povelů a ztráty spojení řešit lokálně na desce. Samostatné hardwarové odpojení ověřit na stojanu včetně chování rámu při ztrátě momentu. Připojení telefonu nebo restart aplikace vyžaduje nové povolení pohybu. |

První ověření bez člověka. Telefon přes USB zaznamená časově označené údaje IMU, ToF a telemetrii z CAN. Pak vyzkoušet odpojení kabelu, uspání telefonu a restart aplikace. Rozhodnutí o konkrétním telefonu, sběrné desce a nabíjení padne podle těchto zkoušek.

#### Výzkum EEG čelenky pro Android

Kandidát od uživatele 10. 12. 2026 je [čelenka AliExpress 1005004962556655](https://www.aliexpress.com/item/1005004962556655.html). Nabídku se nepodařilo otevřít a z identifikátoru se nepodařilo spolehlivě ověřit model, cenu, počet a polohu elektrod ani podporu Androidu. Pro integraci vyžadujeme přístup k surovému EEG z vlastní aplikace, popis protokolu nebo SDK, vzorkovací frekvenci a možnost poznat odpojení nebo nekvalitní signál. Samotné skóre pozornosti v aplikaci prodejce k ověření povelu nestačí.

Srovnávací kandidát **Muse 2** má zdokumentovaný příklad čtení EEG a akcelerometru přes BLE na Androidu v projektu BrainFlow. **NeuroSky MindWave Mobile 2** výrobce uvádí se surovým EEG 512 Hz a podporou Androidu. U obou ověřit konkrétní telefon a dostupnost dat bez proprietární obrazovky. Ani jeden z těchto dokladů nepotvrzuje spolehlivé rozpoznání záměru k chůzi. [Android příklad BrainFlow](https://github.com/brainflow-dev/BrainFlowAndroidTest) · [NeuroSky](https://neurosky.com/neurosky-products/mindwave-headset/).

První integrace bude čelenka → Android → záznam EEG a zobrazení kandidátního povelu bez připojených pohonů. Ověřit podíl správně rozpoznaných pokusů, falešné aktivace za minutu během klidu, mluvení, mrkání a pohybu hlavy, zpoždění a reakci při výpadku. Trénink a ověření dělit mezi samostatná sezení, aby se změřila opakovatelnost. Teprve podle výsledků uvažovat o jednoduchém požadavku typu „připravit krok“ s nezávislým potvrzením. Řízení jednotlivých kloubů i nouzové zastavení zůstávají na stávajícím řízení. [Přehled EEG a exoskeletů](https://pmc.ncbi.nlm.nih.gov/articles/PMC6211123/) · [Přehled pohybových artefaktů](https://pmc.ncbi.nlm.nih.gov/articles/PMC10619676/).

**Inspirace z modelu auta.** Návod používá MindFlex s čipem NeuroSky, Arduino Uno a knihovnu Brain pro příjem dat. Samostatný gyroskop přidává další vstup a volitelný svalový snímač přidává EMG. Autor uvádí individuálně nastavené prahy. Ověřeno ze šesti veřejných strukturovaných souhrnů kroků. Úplný zdrojový kód auta jsem neověřil. Návod je samostatný příklad a neidentifikuje čelenku z AliExpressu. [Návod](https://www.instructables.com/Telekinesis-Inspired-Brain-Controlled-Car/) · [Knihovna Brain](https://github.com/kitschpatrol/Brain).

- Z knihovny převzít princip záznamu kvality kontaktu a oddělení příjmu EEG od vyhodnocení. Brain nabízí ukazatel kvality signálu, eSense metriky a výkon pásem. Pro náš experiment vedle nich hledat přístup k surovému EEG.
- V aplikaci Android zobrazit zvlášť EEG a pohyb hlavy. Pokud má čelenka vlastní IMU, použít ji pro označování pohybových úseků k následné kontrole. IMU stehna a holeně dál měří rám. Případné EMG je samostatný vstup na porovnání a předem s ním nepočítat.
- Praktický první experiment je při kvalitním signálu zobrazit „kandidátní povel“ na displeji nebo LED sběrné desky. Zaznamenat čas, kvalitu, skóre a očekávaný výsledek pro úseky klidu, záměru a rušivých pohybů. Kalibrovat na jednom sezení, vyhodnotit falešné aktivace a zpoždění na jiném. Neplatný nebo starý vzorek nevyvolá událost. Při zkoušce EEG zůstávají pohony odpojené.

**Vybraný model pro první test: InteraXon Muse 2.** Čtyři surové EEG kanály TP9, AF7, AF8 a TP10 při 256 Hz a tříosý akcelerometr přibližně 52 Hz. Telefon přijímá EEG přímo přes Bluetooth LE. Sběrná deska dál obsluhuje snímače skeletu přes USB. Český prodejce Bloominds 10. 12. 2026 uváděl **7 460 Kč včetně DPH**, předprodej na objednávku s lhůtou **4–6 týdnů**. Druhý český prodejce BFBtrainer uváděl **8 200 Kč**, skladový stav nebyl uveden. Cena a lhůta dodání jsou údaje z nabídek, objednávka nebyla provedena. [Výrobce](https://choosemuse.com/products/muse-2) · [Bloominds](https://www.bloominds.cz/produkt/celenka-muse-2/) · [BFBtrainer](https://www.bfbtrainer.com/p/muse-2/).

1. Na fyzickém telefonu s BLE a Androidem 12 nebo novějším sestavit ukázkovou aplikaci BrainFlow. Zapnout nabitou Muse 2, ukončit oficiální Muse aplikaci, povolit aplikaci skenování a připojení Bluetooth a v nabídce vybrat **Muse 2**. Ukázka podporuje tento model; zveřejněný detail poslední hardwarové validace se týká Muse S Athena. Připojení s naším telefonem a Muse 2 zatím čeká na ověření. [Oficiální ukázka BrainFlow](https://github.com/brainflow-dev/BrainFlowAndroidTest) · [Stažený návod](../docs/navody/brainflow-android-muse-readme.md).
2. Do naší aplikace převzít AAR a rozhraní Java `BoardShim` s `BoardIds.MUSE_2_BOARD`. Na pracovním vlákně otevřít a spustit BLE relaci. EEG číst z `DEFAULT_PRESET` a akcelerometr z `AUXILIARY_PRESET`. Indexy kanálů a vzorkovací frekvence číst z metadat BrainFlow. Při ukončení zastavit přenos a uvolnit relaci. [Podporované desky a datové sady](https://github.com/brainflow-dev/brainflow/blob/master/docs/SupportedBoards.rst).
3. První běh bez připojené sběrné desky a motorů. Uložit minutový záznam s časem, čtyřmi kanály v µV, akcelerometrem a příznaky výpadku. Při 256 Hz očekáváme přibližně **15 360 vzorků na kanál za 60 s**. Z načtených časových značek ověřit délku, mezery a pořadí vzorků. Označit úseky klidu, mrknutí, zatnutí čelisti a pohybu hlavy pro pozdější kontrolu artefaktů.
4. Vypnout čelenku během záznamu. Aplikace má označit data jako neaktuální, zneplatnit indikátor povelu a po opětovném připojení začít nový úsek. Potom zopakovat totéž se zapojenou sběrnou deskou přes USB a s vypnutou výkonovou částí. Ověřit souběžný záznam BLE a USB a porovnat časové značky obou zdrojů. Případný výstup této etapy je indikátor v aplikaci.

### Senzory integrované do krytů

Analýza 10. 12. 2026 pro osazenou stranu X+ v životní velikosti. Cílem první iterace je záznam pohybu, zatížení a stavu sestavy na stojanu bez člověka. Desky a konektory budou pod snímatelnými víky. Referenční plochy snímačů pohybu patří na nosné díly, aby sejmutí krytu nezměnilo nulovou polohu ani kalibraci.

| Priorita a počet na X+ | Co zjistíme | Umístění a kandidát |
|---|---|---|
| Základ: 2 existující snímače pohonů | Poloha a stav kyčle a kolene. Z dostupné telemetrie zaznamenat také rychlost, proud, teplotu a chyby, pokud je přesná verze regulátoru poskytuje v použitém režimu. | Snímač a magnet každého AKE90-8 podle montáže CubeMars. Na stojanu ověřit, zda publikovaná poloha reprezentuje mechanický výstup, jak se chová nula po restartu a co hlásí konkrétní firmware. [Návod desky](../docs/navody/ake90-8-instalace-regulatoru.pdf) · [Příručka CubeMars](../docs/navody/cubemars-ak-v3-prirucka.pdf). |
| Základ: 2 šestiosé IMU | Natočení a pohyb segmentů vůči gravitaci. Umožní porovnat pohyb rámu s úhly pohonů. | Jedna pod stehenním a jedna pod holenním krytem. Obě přišroubovat přes zástavbovou desku k nosníkům a zaznamenat orientaci os. Kandidát Bosch BMI270, čip 2,5 × 3,0 × 0,8 mm. Pro rozšíření přidat jednu společnou IMU na pánev. [Bosch BMI270](https://www.bosch-sensortec.com/en/products/motion-sensors/imus/bmi270). |
| Základ pro chůzi: 2 kontaktní čidla | Kontakt paty a přední části chodidla. Po kalibraci také relativní přenos zatížení. | Tenké čidlo pod patou a pod přední částí nášlapné desky. V holenním krytu bude vyhodnocení a servisní konektor. Kandidát Tekscan A201 má tloušťku 0,203 mm a variantu 445 N. Rozsah vybrat podle lokální síly a roznášecí vrstvy. Signál ze dvou bodů nestačí pro přesné vážení ani určení celého rozložení tlaku. [Tekscan A201](https://www.tekscan.com/products-solutions/force-sensors/flexiforce-a201-sensor). |
| Základ pro zakrytované pohony: 2 teplotní sondy | Teplota povrchu obou motorů a změna po uzavření krytu. | Po jedné sondě na stacionární části skříně každého pohonu, tepelně připojené k povrchu. Kandidát 10k NTC Vishay. Při zkoušce oddělit povrchovou teplotu od případné teploty hlášené pohonem. [Vishay NTCLE100E3](https://www.vishay.com/en/product/29049/). |
| Doporučeno: 1 snímač pasivního kotníku | Úhel nášlapné desky vůči holeni při pohybu. | U kotníkové osy spojit čip s vidlicí a magnet s patním třmenem. Obě části se mají při změně délky posouvat společně. Kandidát TI TMAG5170. Ověřit vzduchovou mezeru, souosost a vliv pole motoru. [TI TMAG5170](https://www.ti.com/lit/ds/symlink/tmag5170.pdf). |
| Později: 2 nezávislé snímače výstupního úhlu a měření síly jednoho popruhu | Porovnání řídicí polohy se skutečným výstupem. Změření síly mezi rámem a stehnem při laboratorní simulaci. | Výstupní čidlo by mělo vlastní uchycení na obou stranách mechanického spoje. Sílu snímat v dráze tahu mezi okem a objímkou, kde je možné přípravek zatížit známou silou. Proud motoru slouží jako indikátor zatížení a sám neurčuje sílu popruhu. |

**Zástavba do stehenního pouzdra.** Využít prostor na vnější straně nosníku mezi objímkami. Zachovat vnitřní rovinu pro popruhy a přístup ke šroubům M3/M4. Pro první CAD studii rezervovat pracovní obálku **35 × 25 × 12 mm** pro desku na odnímatelném držáku a zvlášť zakreslit zasunutý konektor. Na holeni rezervovat stejnou obálku. U kotníku vést kabel mimo posuvnou dráhu a kloub. Zkontrolovat délku i sevření kabelu ve všech pěti výškových polohách. Přívody oddělit od fází motorů a stáhnout k pevnému rámu, aby se při sejmutí víka nepřenášel tah na konektor. Velikost desky, místo pro kabel a konkrétní interface jsou zatím návrhové.

**První ověření.** Na jedné straně nejdřív porovnat oba kloubové úhly s referenčním úhloměrem. Pak přidat IMU, dvě kontaktní čidla a teplotu se společnými časovými značkami. Pro první záznam zvolit 100 Hz pro pohyb a kontakt a 5 Hz pro teplotu, poté změřit zpoždění a ztráty dat. Ověřit pořadí kontaktů pata/přední část, návrat nuly po restartu, rušení při běhu motorů a oteplení s víkem. Na bezpečnostní funkce zatím vyhradit nezávislé odpojení pohonů a mechanické dorazy. Běžná čidla a software v této iteraci slouží k měření a diagnostice.

#### Senzorová vložka a kabeláž od chodidla

Uživatelova ilustrace rozložením a popisky odpovídá vložce **Moticon OpenGo**. Výrobce uvádí 16 kapacitních tlakových zón na každou nohu, šestiosou IMU, režimy 10/25/50/100 Hz a vlastní bezdrátový přenos BLE. Jeden kanál měří tlak kolmo na vložku. Výrobce uvádí 0–50 N/cm² a rozlišení 0,25 N/cm². Z dat lze po kalibraci sledovat došlap, přenos tlaku z paty na přední část a polohu středu tlaku. Kabelová varianta v našem modelu je vlastní návrh. Originální OpenGo lze porovnat přes BLE a SDK s dostupností podle licence. [Výrobce](https://moticon.com/opengo/sensor-insoles) · [Předloha](nahledy/vlozka-senzory-reference.png) · [Specifikace a mapa zón](../docs/navody/moticon-opengo-vlozka-specifikace.pdf) · [Dokumentace rozhraní](../docs/navody/moticon-opengo-programmers-guide.pdf).

**Mechanické vrstvy.** Patní třmen a nášlapná deska pod botou přenášejí zatížení do skeletu. Uvnitř boty je samostatná vyjímatelná měřicí vložka s tenkou tlakovou vrstvou a měkkou kontaktní plochou. Tuhé pouzdro elektroniky a odpojitelný konektor patří na vnější stranu paty, mimo oblast přímého tlaku chodidla. Tenký vývod má odlehčení u výstupu z boty i na třmenu. IMU upevnit k části, která se pohybuje s chodidlem. Změřený tlak pod chodidlem a síla nesená nosným třmenem jsou různé veličiny. Pokud chceme měřit zatížení celé nohy včetně síly, která vložku obchází, doplnit zkušební siloměr v nosné cestě nebo externí silovou desku.

**Zapojení.** U vlastní vložky vyvést senzory krátkým plochým vývodem k místnímu vyhodnocení. Druh snímače určí analogové rozhraní. Například kapacitní vrstva potřebuje převod kapacity, zatímco odporová vrstva používá jiné buzení a ADC. Po noze vést jeden digitální svazek s krouceným diferenciálním párem a samostatnými napájecími vodiči. Kandidát je oddělená senzorová sběrnice CAN nebo RS‑485 do agregátoru u pánve a potom USB do Androidu. Při 100 Hz dává 16 tlaků a 6 os IMU po 16 bitech **4,4 kB/s na jednu nohu** před přidáním času, pořadí a režie. Rozhodnutí o sběrnici musí zohlednit průchod zatáčkami i vytížení stávající motorové CAN.

**Vedení.** Uvnitř jednotlivých krytů vést kabel upevněným kanálkem s místem pro rozpojitelné konektory. U kotníku ponechat rezervu pro všech 32 mm nastavení délky a pohyb kloubu. V místě kolena a kyčle musí mít pohyblivá část svazku vlastní odlehčení na obou koncích a kryt mimo dráhu čepu a pohonu. Použít zvláštní trasu od výkonových vodičů. Kryt má být zvenku uzavřený, uvnitř dutý a přístupný po sejmutí víka. Minimální poloměr ohybu, krajní rozsahy, potřebný přesah kabelu a odolnost proti opakovanému ohybu se ověří až s konkrétním kabelem na stojanu.

**První zkouška bez pohonů.** Zatěžovat známou silou patu, střed a přední část vložky. Zkontrolovat mapu kanálů, opakovatelnost, saturaci a nulový posun. Pak ručně projít polohy kotníku a kloubů a průběžně zaznamenávat výpadky nebo nekorektní data.

#### LiDAR a ToF pro terén před nohou

Průzkum 10. 12. 2026. Jednobodový LiDAR poskytuje jednu vzdálenost v úzkém kuželu. Vícezónové ToF dává hrubou hloubkovou mapu, která umožní porovnat podlahu, hranu a čelo schodu v jednom snímku. Ceny jsou zobrazené maloobchodní nabídky v ČR bez dopravy.

| Modul | Měření a zástavba | Cena |
|---|---|---:|
| **ST VL53L5CX na desce Pololu 3417** | 8 × 8 zón při 15 Hz nebo 4 × 4 při 60 Hz. Typicky 45° × 45°, katalogově až 4 m podle terče a světla. I²C. Prodejce uvádí 13 × 18 × 2 mm bez konektoru. První kandidát na schody a hrany uvnitř. [Výrobce desky](https://www.pololu.com/product/3417) · [ST](https://www.st.com/en/imaging-and-photonics-solutions/vl53l5cx) | [875 Kč u TME](https://www.tme.eu/cz/details/pololu-3417/cidla-vzdalenosti/pololu/vl53l5cx-time-of-flight-8-8-zone-distanc/) |
| **Benewake TFmini Plus** | Jeden bod, zorné pole 3,6°, nominálně 0,1–12 m, 35 × 18,5 × 21 mm, 5 V, UART/I²C. IP65 platí pro modul. Kandidát na porovnávací měření v ose dopředu nebo šikmo k zemi při venkovním osvětlení. [Benewake](https://ai.benewake.com/en/products/tfmini-plus/) | [asi 1 180 Kč u Botlandu](https://botland.cz/vyrobce/285-benewake) |
| **Benewake TF-Luna** | Jeden bod, nominálně 0,2–8 m, podle produktové stránky výrobce 35 × 21,25 × 13,5 mm, 5 V, UART/I²C. Levný první dálkoměr na zkoušky na stole. [Benewake](https://en.benewake.com/Product/index.html) | [534 Kč u Botlandu](https://botland.cz/vyrobce/285-benewake) |
| **SLAMTEC RPLIDAR A1M8** | Rotační 2D sken 360°, tělo asi 98,5 × 70 × 60 mm. Porovnávací možnost pro stojan nebo samostatnou montáž u pánve s volným výhledem. | [asi 2 700 Kč u RPishopu](https://rpishop.cz/lidary/1631-rplidar-a1m8-360stupnovy-laserovy-scanner-kit-dosah-12m.html) |

První modul osadit na přední stranu **horní části holenního krytu X+**, referenční držák připevnit k nosníku. Úhel vyzkoušet na jedné noze na stojanu. Při výšce 450 mm a sklonu 30° pod vodorovnou osou míří středový paprsek přibližně 780 mm před čidlo. Výška a sklon jsou výchozí předpoklady, nikoli odečty z modelu. Při pohybu holeně párovat snímky s IMU a úhlem kolena. Pro stabilnější výhled mimo dráhu nohy prověřit také pánevní uchycení.

V neprůhledném PA11-CF krytu nechat optický otvor nebo navrhnout vhodné IR okno s přepážkou podle ST AN5856 a provést kalibraci až v sestaveném krytu. První test má porovnat rovinu, schod a sestupnou hranu při více úhlech, v interiéru i na slunci, na tmavém a lesklém povrchu. Zaznamenat neplatné zóny, výpadky a zpoždění. Čidlo sleduje terén před krokem, kontaktní čidla v nášlapné desce zůstávají pro potvrzení došlapu. [Lokální technický list ST](../docs/navody/tof-vl53l5cx-datovy-list.pdf) · [Návod k optickému oknu](../docs/navody/tof-vl53l5cx-opticke-okno.pdf) · [Technický list TFmini Plus](../docs/navody/lidar-tfmini-plus-datovy-list.pdf).

### Tisk krytů z Prusament PA11-CF

Prusament PA11 Carbon Fiber Black je FFF filament z polyamidu 11 s nasekanými uhlíkovými vlákny. Prusa uvádí hustotu 1,11 g/cm³ a u zkušebních výtisků mez kluzu v tahu 42 ± 1 MPa a 49 ± 2 MPa pro dvě zkoušené orientace. Mezivrstvá přilnavost je uvedena samostatně jako 20 ± 5 MPa. Hodnoty zkušebních těles nejsou návrhové únosnosti skutečných součástí. [Český technický list](https://prusament.com/wp-content/uploads/2022/08/TDS_PA11CFB-cs.pdf) · [Lokální anglický technický list](../docs/navody/prusament-pa11-cf-tds-en.pdf).

Výchozí profil výrobce má trysku 285 ± 10 °C a podložku 110 ± 10 °C. Prusa doporučuje tvrzenou trysku 0,4 mm se standardním průtokem, PA Nylon plát a vysušení filamentu při 90 °C po dobu 6 hodin. Použít větrané pracoviště nebo aktivní filtraci podle pokynů výrobce. [Produkt a profil Prusa](https://www.prusa3d.com/cs/produkt/prusament-pa11-carbon-fiber-black-800g-4/?country=CZ&currency=czk) · [Sušení](https://help.prusa3d.com/cs/article/suseni-filamentu_332086) · [Lokální bezpečnostní list](../docs/navody/prusament-pa11-cf-sds.pdf).

| Díly v osazeném modelu | Návrh pro první vzorky |
|---|---|
| Vnitřní plášť a vnější stehenní víko | První kandidáti pro PA11-CF. Ověřit spáru plášťů, okna pro popruhy a nálitky M3 na vzorku v měřítku 1:1, včetně opakovaného rozebrání. |
| Objímky, průvlaky a horní distanční konzola | Prozatím zkušební výtisky bez člověka. Tah popruhu se přenáší do nosníku přes objímku a odsazení horního oka namáhá konzolu v ohybu. Ověřit skluz, vytržení šroubového spoje a únavu na přípravku. |
| Pohybové adaptéry, nosníky stehna a holeně, kotníkový výsuv a čep, patní třmen a nášlapná deska | Nosné součásti potřebují samostatný návrh a ověření únosnosti. Stávající Blender geometrie je podklad pro zástavbu a rozměrové vzorky. |

Odečet z Blenderu 10. 12. 2026 dává tělesu vnějšího víka obálku **76,5 × 134 × 350 mm** a vnitřnímu plášti **76,9 × 120,2 × 223 mm**. Před exportem ověřit tiskový prostor konkrétního stroje a polohu dílů v PrusaSliceru včetně podpor a límce. Objemy uzavřených sítí jsou 98,73 cm³ pro vnější víko a 62,16 cm³ pro vnitřní plášť. Při hustotě z technického listu vychází geometrický odhad spotřeby **179 g** za oba pláště bez podpor, límce a odpadu. Cívka 800 g byla v ověřených nabídkách za **3 590 Kč** (4,49 Kč/g), což odpovídá přibližně **801 Kč za materiál plášťů**. Spotřebu a cenu přepočítat po naslicování. [Cena Prusa](https://www.prusa3d.com/cs/produkt/prusament-pa11-carbon-fiber-black-800g-4/?country=CZ&currency=czk) · [Český prodejce](https://3dstisk.cz/produkt/prusament-pa11-carbon-fiber-black-800g/).

### Vyjímatelná tlaková vložka X+ a vedení k pánvi

V [osazeném modelu](hlavni-model/osazena-strana.blend) leží ohebná vložka uvnitř duté obálky boty nad jejím dnem. Pod botou zůstávají pevná nášlapná deska a patní třmen. Vložka má pracovní délku 226 mm, maximální šířku 70 mm a tloušťku nosiče 1,6 mm. Šestnáct samostatných ploch je rozděleno na tři pod prsty, pět pod přednožím, dvě v oblasti klenby a šest v zadní části chodidla. Každá plocha má v Blenderu číslo kanálu. Obrys vychází z naší pracovní boty. Rozměry jsou návrhové. [Detail vložky, zavřená sestava a odkryté vedení](nahledy/senzorova-vlozka-vedeni.png) · [Parametrický zdroj](skripty/senzory_vlozka.py).

**Zobrazení vedení.** V Outlineru vyber objekt `Senzory X+ | inspekce vedení` a v **Object Properties → Custom Properties** zapni **Otevřít kryty**. Odkryjí se kanály, pohony a vnitřek boty. V režimu kontroly zůstává sedm oranžových úseků sběrnice viditelných. Nastavení délky najdeš na `Kotník X+ | nastavení délky` ve vlastnosti **Poloha**. Oba ovladače jsou nezávislé.

| Úsek | Navržené provedení |
|---|---|
| Vložka → pata | Plochý vývod stoupá uvnitř boty a prochází boční štěrbinou nad patní miskou. Odpojitelný jazýček zapadá do zásuvky u místního převodníku. Na stejné destičce je šestiosá IMU (tři osy zrychlení, tři osy úhlové rychlosti). Elektronika se otáčí s chodidlem. Pouzdro má vnější obálku 17 × 29 × 28 mm. |
| Pata → holeň | Kabel s pracovní obálkou Ø2,7 mm vstupuje za kotníkovým čepem přes posuvnou clonu do komory. Spodní oblouk smyčky se při změně délky a úhlu posunuje. Horní vývod je pevný vůči holeni. |
| Holeň → koleno → stehno | Vedení prochází dutým dvoudílným holenním pláštěm. U kolene obchází pohon ve vlastním širším zakrytém oblouku. Na stehnu pokračuje v uzavíratelné drážce uvnitř dosavadního krytu. |
| Kyčel → pánev | Širší oblouk s příčnou rezervou vede kolem kyčelního pohonu. Zakrytý přívod končí u zásuvky rozbočovače na pánevním rámu. Oba pohony mají samostatný plášť se servisním víkem a průchody pro nosníky. |

**Kontrola skutečně uloženého modelu 10. 12. 2026.** Ve všech pěti délkách kotníku při −10°, 0° a +10° navazovalo sedm úseků s odchylkou konců do 0,001 mm. Délka modelované osy kotníkové smyčky vyšla 165,95 mm. U vzorků smyčky vyšla nejmenší mezera od povrchu kabelu k vybraným dílům kotníku 1,85 mm. Kontrola ověřila také průchod plochého vývodu botou a průchodkou a vzájemné oddělení všech šestnácti zón. U pevných úseků kontrola nezjistila průnik s modelovanými kanály. Nejmenší vzorkovaná mezera povrchu kabelu vůči kontrolovaným dílům sestavy (nosníky, kryty, pohony a pánev) v zobrazené poloze vyšla 2,12 mm. Vůči otevřeným referenčním sítím lze hodnotit jen vzdálenost k existujícímu povrchu. [Opakovatelná kontrola](skripty/overit-senzorovou-vlozku.py).

Zapojení používá vlastní kabelovou koncepci odvozenou z uživatelovy ilustrace. Rozvržení elektrod, vícevrstvý plošný spoj, konkrétní konektory, elektrické protokoly a kalibrace jsou otevřené. Zvolený kabel i plochý vývod potřebují doložený poloměr ohybu, odlehčení tahu a opakovanou zkoušku pohybu. Kyčelní a kolenní průchody vyžadují kontrolu v celém rozsahu kloubů. U obuvi zbývá ověřit místo pod chodidlem, tlak na nohu, skutečnou demontáž přes límec a odolnost proti potu a vodě. Modelované uzavření krytů neurčuje jejich krytí IP.

### Výškově stavitelný kotník a pata X+

V [osazené sestavě](hlavni-model/osazena-strana.blend) spojuje původní hladkou holeň s patou dělená objímka s vodicím pouzdrem, výsuvná lišta a pasivní kloub s příčným čepem. Patní třmen je jeden díl se dvěma rameny vidlice. Dole podpírá samostatnou desku pod obuví. Šedá bota ukazuje prostorovou obálku. Obrys desky 250 × 98 mm a tloušťka 5 mm jsou prozatímní návrhové rozměry. Tvary vycházejí z nového návrhu a rozložení mechanismu z uživatelovy fotografie. [Detail sestavy](nahledy/kotnik-stavitelny-nahled.png) · [Parametrický zdroj](skripty/kotnik_stavitelny.py).

**Změna délky v Blenderu.** V Outlineru vyber objekt `Kotník X+ | nastavení délky`. V **Object Properties → Custom Properties → Poloha** zadej celé číslo od 0 do 4. Výsuvník, čep i pata se posunou společně. Soubor se otevírá ve střední poloze 2. Pro pootočení chodidla kolem čepu vyber `Kotník X+ | osa pasivního kloubu` a změň jeho místní natočení X.

| Poloha | Výška středu kotníkového čepu Z | Svislá vzdálenost os kolene a kotníku | Zasunutí lišty do pouzdra |
|---|---:|---:|---:|
| 0 (nejkratší) | 89 mm | 380 mm | 52 mm |
| 1 | 81 mm | 388 mm | 44 mm |
| 2 | 73 mm | 396 mm | 36 mm |
| 3 | 65 mm | 404 mm | 28 mm |
| 4 (nejdelší) | 57 mm | 412 mm | 20 mm |

Osy pěti děr Ø5,2 mm pro aretační čep Ø5 mm mají rozteč 8 mm. Celkový rozsah je 32 mm. Vodicí průřez lišty 7 × 20 mm se zasouvá do otvoru 7,5 × 20,6 mm. Jmenovitá boční mezera je tedy 0,25 mm a 0,30 mm na každou stranu v příslušném směru. Vidlice má mezi rameny 8 mm pro oko tloušťky 7 mm. Kotníkový čep Ø8 mm prochází otvory Ø8,2 mm.

**Geometrické ověření 10. 12. 2026.** Po opětovném otevření souboru v Blenderu 5.2 vyšly ve všech pěti polohách souosé průchozí otvory pro aretaci i pro čep kotníku. Kontrola průniků povrchů pouzdra, lišty a třmenu prošla pro natočení −10°, 0° a +10° v každé poloze. V nejkratší poloze s vodorovnou oporou zůstává mezi horní hranou vidlice a spodkem pouzdra 6 mm. Spojka stehna i holeně prošla předchozími kontrolami a u zapuštěných hlav M5 u obou pohonů vyšla vůle 1 mm. [Ověřovací skript](skripty/overit-zahloubeni-ake90-8.py).

Před výrobou zbývá určit materiály, tolerance a jištění obou čepů, navrhnout dorazy a doložit pevnost a únavovou životnost objímky, vidlice a 20mm krajního zasunutí. Pro skutečnou obuv je potřeba zaměřit obrys podrážky, polohu paty a odpovídající osu kotníku. Kontrola pokrývá vybrané geometrické polohy digitálního modelu v životní velikosti. Únosnost pro návrhových 110 kg zůstává otevřená.

### Rozpad dodané 3D reference

[Rozpad v Blenderu](archiv/rozpad-reference.blend) dělí detailní GLB prostorově do 17 samostatných objektů. Pro každou stranu zvlášť jsou k dispozici kyčelní oblast, stehenní kryt, stehenní manžety, kolenní oblast, holenní kryt, přední kolenní opěra s holenní manžetou, kotníkový díl a opora chodidla. Pánev je společný objekt. Snímek 1 zobrazuje složený model s původními 250 000 trojúhelníky při pracovním měřítku 0,60. Snímek 40 zobrazuje rozpad. [Generátor](skripty/rozpad-reference.py) pracuje s detailním GLB a zařazuje trojúhelníky podle jejich středu v čelním pohledu.

Hranice objektů vycházejí z vnějšího tvaru. Řezy mohou ponechat otevřené hrany a některé popruhy či kabely zůstávají u sousedních krytů. Počátky objektů slouží k manipulaci. Pro další konstrukční práci je potřeba vyznačit mechanické osy a použít samostatné CAD díly pohonu a adaptérů.

### Kyčel X+ s pohonem AKE90-8

[Kontrola dosednutí a kolizí AKE90-8](../docs/ake90-8-kontrola-kycle.md) porovnává originální STEP s geometrií adaptéru v jednostranně osazeném modelu.

[Studie osazení v Blenderu](archiv/kycel-ake90-8.blend) používá detailní rozpad reference ve složené poloze a externě odkazuje geometrii výrobce převedenou ze STEP. Ověřená obálka pohonu je 107,5 × 43,5 × 107,5 mm v lokálních osách CAD. Osa prochází bodem (217, 32, 824) mm ve směru světové osy X. Bod je odhadnutý z obálky kyčle X+ v přepočtené referenci a obě montážní čela jsou orientována ven. Dva objekty referenčního krytu jsou ve scéně skryté pro lepší přístup k pohonu. [Generátor](skripty/kycel-ake90-8.py) spouštět nad souborem `rozpad-reference.blend`.

| Spoj | Navržené rozhraní |
|---|---|
| Skříň pohonu → pánev | Modrá příruba Ø94 × 5 mm má otvor Ø60 a osm průchozích Ø4,5 na kružnici Ø73,5 pro použití se závity M4 motoru. Dosedá na lokální rovinu Y = −10 mm převzatou ze zkušebního držáku výrobce. Modrá konzola je obálka napojení na tuhý pánevní rám. |
| Výstup → stehno | Oranžový adaptér Ø54 × 15 mm má šest průchozích Ø5,5 se zahloubením Ø9 × 6 mm na kružnici Ø40, natočené o +0,707311571° podle sestaveného STEP. Hlavy M5 jsou 1 mm pod vnější rovinou adaptéru. Samostatnou spojku nasadit až po dotažení M5. |

Kontrola rovinných ploch v Open CASCADE potvrdila pevné čelo v Y = −10 mm a výstupní mezikruží Ø23 až Ø52 mm s otvory v Y = −11 mm. Po srovnání rastru činí geometrický překryv adaptéru s výstupním čelem přibližně 1 528,09 mm². [Originální STEP](../docs/navody/ake90-8-pohon-step.zip).

Nominální radiální mezera mezi Ø54 a Ø60 je 3 mm na stranu. Spojka míjí pevnou přírubu axiálně o 11 mm, její hlavy M4 o 7 mm a zapuštěné hlavy výstupu M5 o 1 mm. Před výrobním návrhem ověřit tolerance, pevnost po zahloubení, délku šroubů a zapojení závitů, přesné vystředění, upevnění spojky, dráhu kabelů a přenos bočních sil. [Kontrola upravených sítí v Blenderu](skripty/overit-zahloubeni-ake90-8.py) · [STEP zkušebního držáku](../docs/navody/ake90-8-drzak-step.zip).

### Odhad rozměrů z fotografie

Fotografie při chůzi, výška osoby přibližně 170 cm podle uživatele. V náhledu 438 × 654 px je rozdíl mezi temenem (Y ≈ 21 px) a spodkem přední boty (Y ≈ 625 px) přibližně 604 px. Orientační převod vychází 1 700 / 604 ≈ 2,8 mm/px. Na straně vpravo v obrázku jsou odhadnuté středy kyčle (296, 310), kolena (278, 442) a kotníku (255, 580) v px. Středy jsou odhadnuté podle krytů a jejich spojů.

| Rozměr | Středový odhad | Pracovní rozsah pro zástavbu |
|---|---:|---:|
| Kyčel–koleno | 375 mm | 340–420 mm |
| Koleno–kotník | 395 mm | 360–440 mm |
| Mezi vnějšími středy kyčelních kloubů | 420 mm | 380–460 mm |
| Od horního okraje viditelného pánevního pásu k podlaze | 1 140 mm | 1 050–1 220 mm |

Pracovní rozsahy jsou orientační. Perspektiva, krok a zakryté osy mohou zkreslit každý rozměr jinak. Současné rozteče Blender sestavy 400 / 420 mm podél nohy a 400 mm napříč kyčlemi spadají do těchto rozsahů. Pro pracovní překrytí GLB o výšce 1 890 mm zkusit jednotné měřítko přibližně 0,60. Před použitím ověřit, zda konce obálky GLB odpovídají horní hraně pásu a úrovni chodidla. Zdrojový GLB ani sestava se podle fotky nepřeměřovaly.

### Komponenty podle popsané fotografie

Zdroj je popsaná fotografie dodaná uživatelem 9. 12. 2026. Množství níže odpovídají plánované oboustranné sestavě. Fotografie neuvádí typová čísla, rozměry ani únosnost.

| Komponenta | Počet | Stav v našem návrhu |
|---|---:|---|
| Dálkový ovladač | 1 | Samostatný modul. Ovládání a rozhraní otevřené. |
| Řídicí jednotka a baterie | 1 sestava | V Blenderu společná pracovní obálka za pánví. Umístění a výběr dílů otevřené. |
| Pánevní popruh | 1 | Pracovní obálka předního pásu. Doplnit vedení a kotevní body na rámu. |
| Rychloupínací popruhy | Sada | V modelu jsou obálky manžet. Doplnit samostatné popruhy a body uchycení. |
| Motorické kyčelní a kolenní klouby | 2 + 2 | Zástavba používá AKE90-8 jako kandidáta. Rozpracovat pevnou a otočnou část, adaptéry a uložení. |
| Přední kolenní opěra (front knee bracket) | 2 | Přidat jako samostatný díl. Z popisku nelze určit její mechanické propojení s kloubem. |
| Nastavitelný kotníkový kloub | 2 | V modelu pracovní obálka. Doplnit osu, způsob nastavení a napojení na holenní profil a oporu chodidla. |

[Stolní prototyp XL430](studie/stolni-prototyp.blend) slouží k vývoji zmenšeného zkušebního mechanismu.

[Stojan pro jeden AKE90-8](studie/stojan-ake90-8.blend) obsahuje pět obálek profilů 45 × 90 mm, obálku držáku a odkazovaný pohon. Ve zvláštní kolekci je obálka snímače Zemic H3 a svislé rameno pro statické měření. Vodorovná přímka síly leží 250 mm pod osou motoru. Jde o pracovní zástavbu. Adaptéry, spoje, kotvení, záchyt a kryt zbývá navrhnout. [Generátor](skripty/stojan-ake90-8.py) · [Kusovník a pracovní rozměry](../docs/pohony-75kg.md#předběžný-kusovník-stojanu-s-jedním-ake90-8).

[Varianta stojanu s originální skříní](studie/stojan-ake90-8-cad.blend) odkazuje na motor a dvě tělesa zkušebního držáku CubeMars. Po doplnění zadní části by původní poloha zasáhla do obálky příčníku o 13,5 mm. Posun sestavy o 20 mm dopředu vytvořil **6,5 mm** jmenovité mezery. Ještě ověřit kabely, konektory a montážní adaptér. Poloha snímače je převzatá z původní studie a jeho spojení s výstupem se musí upravit podle nového čela.

V této poloze je přední rovina skříně na **Y = 20 mm**, pevná montážní rovina na **Y = 25 mm** a krajní bod tělesa s rastrem Ø40 na **Y = 24 mm**. Výstup je tedy i v nejvíc vystouplém bodě zapuštěný nejméně **4 mm** za přední rovinou skříně. Pohyblivý adaptér bude muset projít otvorem Ø60 přes přední stěnu. Čtyři milimetry jsou geometrické minimum podle obálek, délka osazení se stanoví podle vlastní dosedací plochy, tolerancí, hlav šroubů a volnosti při rotaci.

[Šablona os skeletu](archiv/osy-skeletu.blend) obsahuje samostatné značky pro anatomické orientační body a mechanické osy kyčlí, kolen a kotníků. Souřadnice jsou ukázkové a lze je upravit ručně nebo v [generátoru](skripty/osy-skeletu.py). Osa X vede do stran, Y předozadně a Z vzhůru od podlahy. Rozměry pro skutečnou sestavu převezmeme ze zaměření a dodavatelského výkresu.

## Knihovna součástí

[Zástavbový model čtyř pohonů](archiv/zastavba-pohonu.blend) používá čtyři instance jediné odkazované kolekce AKE90-8. Pohony dědí polohu od mechanických značek kyčlí a kolen. Ukázková poloha předpokládá, že obálka pohonu vybíhá ven. Orientaci čel a tloušťku adaptérů ověříme proti originální CAD sestavě. [Generátor osazení](skripty/osadit-pohony.py).

| Díl | Soubor | Kolekce |
|---|---|---|
| Pohon CubeMars AKE90-8 KV35 | [ake90-8-kv35.blend](dily/ake90-8-kv35.blend) | `Pohon \| CubeMars AKE90-8 KV35` |
| AKE90-8 KV35 z originálního STEP | [ake90-8-kv35-cad.blend](dily/ake90-8-kv35-cad.blend) | `Pohon \| AKE90-8 \| CAD CubeMars`. Osa Y dle originálu. |
| AKE90-8 se zkušební skříní výrobce | [ake90-8-kv35-drzak-cad.blend](dily/ake90-8-kv35-drzak-cad.blend) | Motor a dvě tělesa držáku v oddělených kolekcích a původních CAD souřadnicích. |
| Katalogové obálky kyčelních kloubů | [kycelni-reference.blend](dily/kycelni-reference.blend) | Samostatné kolekce Becker 2020-A6SP a Fokus 1-D ex-groß |
| Křížové ložisko IKO CRBF5515ATUU, rozměrová reference | [iko-crbf5515.blend](dily/iko-crbf5515.blend) | `Opěra kloubu \| IKO CRBF5515ATUU` |

Každý samostatný díl ukládej do složky `dily` v měřítku 1:1. Pro AKE90-8 prochází lokální osa Z středem pohonu a počátek leží na ose v rovině čela s montážními otvory. Zdrojový model generuje [ake90-8.py](skripty/ake90-8.py). Jeho primární Blender soubor je soubor v knihovně dílů.

V budoucí sestavě zvol **File → Link**, otevři soubor dílu a v sekci **Collection** vyber jeho kolekci. Každé umístění pohonu řeš instancí kolekce. Změny samotného dílu se pak spravují v jednom souboru.

## Podklady pro ověření montáže AKE90-8

- [STEP pohonu](../docs/navody/ake90-8-pohon-step.zip) obsahuje `AKE90-8-KV35-3D.STEP` ve formátu AP203.
- [STEP zkušebního držáku](../docs/navody/ake90-8-drzak-step.zip) obsahuje sestavu výrobce ve formátu AP214. Z ní ověřit, které čelo drží tělo, které patří výstupu a kde je snímací magnet vůči desce.
- [STEP regulátoru](../docs/navody/ake90-8-regulator-step.zip) použít pro polohu čipu, konektorů a otvorů. [Návod k montáži regulátoru](../docs/navody/ake90-8-instalace-regulatoru.pdf) doplňuje požadavky na mezeru a souosost snímače.

Při převodu do Blenderu nejprve porovnat obálku s Ø107,5 × 43,5 mm a zarovnat rotační osu a montážní čelo ke konvenci knihovny. Existující díl byl sestaven podle 2D výkresu a zůstává pracovní referencí do ověření geometrií ze STEP.

### Identifikace dílů v originálním CAD

V STEP modelu pohonu jsou samostatně pojmenované přední víko (`前盖`), zadní víko (`后盖`), vstupní hřídel (`输入轴`) a spodní planetový unašeč (`下行星架`). STEP zkušebního držáku obsahuje i desku označenou `AK-DRV-12S-30A_V1.00`, shodnou s označením hardwaru v instalačním návodu. Identifikace vychází z názvů objektů v lokálních archivech. Před převodem vlastní geometrie použít zkušební sestavu k potvrzení pevné a pohyblivé strany, protože samotné názvy součástí polohu montážních ploch nedokládají.

### Převod STEP

Zkušební držák CubeMars potvrzuje praktické přiřazení vnějšího rastru. V prvním tělese držáku je osm průchozích ploch **Ø4,5 na Ø73,5 mm** ve stejných souřadnicích X/Z jako otvory pro M4 motoru. Jejich strana u pohonu končí v **Y = −10 mm**, což odpovídá čelu tělesa s vnějším rastrem. Tímto rastrem výrobce ve zkušebním uspořádání upevňuje motor ke skříni. Středový otvor držáku **Ø60 mm** mezi Y −15 a −10 mm uvolňuje osazení pohonu Ø53. Pro pracovní sestavu tedy použít Y = −10 mm jako referenční rovinu pevného uchycení a středový rastr Ø40 jako kandidáta pro připojení pohyblivého výstupu. Zkontrolovat přístup šroubů a volnost výstupu v celé dráze. [Originální STEP zkušebního držáku](../docs/navody/ake90-8-drzak-step.zip).

Rozlišení nositelů otvorů v originálním STEP motoru: `--solid-index 1 --report-cylinders` identifikuje všech osm otvorů pro M4 na Ø73,5 na tělese s vnější částí Ø82. `--solid-index 3 --report-cylinders` identifikuje šest otvorů pro M5 a tři Ø4 na rozteči Ø40 na samostatném tělese s osazením Ø53. Vnější plášť Ø107,5 je další těleso (index 6) a rozteč Ø73,5 na něm neleží. Pro ověření rotačních vazeb porovnat tyto části s upevněním ve zkušebním držáku.

Analýza válcových ploch pohonu (volba `--report-cylinders`) potvrdila, že větší a menší montážní rastr leží na téže straně s negativní souřadnicí Y, ale v různých axiálních úrovních. CAD pro Ø73,5 obsahuje osm válcových ploch Ø3,3 mm až k Y = −2 mm, což odpovídá jádru závitu M4 z výkresu. Pro Ø40 uvádí výkres šest M5 a tři Ø4. Jejich CAD plochy jsou hlouběji směrem k Y = −11 mm. Středicí válec Ø53 leží v rozsahu Y −10,5 až −5 mm a Ø82 v rozsahu −9,5 až −6 mm. Dosavadní zjednodušená obálka se v axiálním uspořádání liší. Pro adaptéry používat originální geometrii a společně s držákem ještě ověřit, které těleso je pevné vůči skeletu.

Analýza samostatných CAD těles (volba `--report-solids`): pohon obsahuje mimo jiné osově souměrné těleso **Ø53 mm** s rozsahem Y **−11 až +2,5 mm**, těleso **Ø82 mm** s rozsahem Y **−10 až +25 mm** a vnější plochy **Ø107,5 mm**. Hodnoty jsou obálky celých těles, takže samy neříkají, kde přesně je dosedací plocha. Zkušební STEP má dvě rozpoznaná uzavřená tělesa. Rozsah prvního je Y −15 až +33 mm a druhého +31 až +51 mm. Elektronika může být v CAD tvořena i otevřenými plochami. Pro ověření vztahu montážních čel a enkodéru je další krok vypsat souosé rovinné a válcové plochy a porovnat je s výkresem.

Z originálů byly dále převedeny [zkušební sestava](dily/ake90-8-testovaci-sestava-cad.stl) s obálkou **128 × 66 × 128 mm** v osách XYZ a [deska regulátoru](dily/ake90-8-regulator-cad.stl) s vypočtenou CAD obálkou **76,32 × 85,33 × 12,69 mm** včetně osazení. Při importu použít měřítko 0,001. Každý STL slučuje součásti a při převodu byly vynechány některé netriangulovatelné plochy. Pro rozlišení montážních čel a přesné měření použít originální STEP nebo export jednotlivých komponent, nikoli odhad podle spojené sítě.

Originální STEP motoru se podařilo převést nástrojem [step-na-stl.py](skripty/step-na-stl.py) přes balíček [cadquery-ocp-novtk 8.0.1.1.0](https://pypi.org/project/cadquery-ocp-novtk/). [Výstupní STL](dily/ake90-8-cad.stl) zachovává původní milimetry a má rotační osu Y. CAD obálka v ose Y sahá od −11 do +32,5 mm a v osách X/Z od −53,75 do +53,75 mm. Import v Blenderu při měřítku 0,001 potvrdil obálku 107,5 × 43,5 × 107,5 mm. STL je referenční síť celé geometrie v původních souřadnicích. Odkazovaný Blender díl zachovává svou původní orientaci a nastavení. Další krok je rozlišit pevné a pohyblivé díly podle STEP sestavy a zarovnat CAD k montážnímu čelu.

V čistém Blenderu 5.2 jsem ověřil dostupnost importu STL a OBJ. Přímý import STEP v této instalaci není. Jako převodník lze použít FreeCAD, který umí načíst STEP a exportovat síť STL. Pro kontrolu montáže převést tělo, výstup a desku samostatně ve společném souřadném systému. U STL zkontrolovat jednotky, protože soubor měřítko neukládá. Při importu zdrojové sítě v milimetrech do metrové scény použít měřítko 0,001 a ověřit vnější průměr pohonu. Originální STEP zůstává podkladem pro přesné montážní kóty. [Formáty FreeCAD](https://github.com/FreeCAD/FreeCAD-documentation/blob/main/wiki/Import_Export.md).
