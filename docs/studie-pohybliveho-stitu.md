# Pohyblivá opora pasivního trupu

**Rozhodnutí 11. 12. 2026.** Samostatná studie zůstává archivním porovnáním. Pro další návrh je trup fixovaný v tuhém celku se štítem, bederní opěrkou a pánevním rámem. Předklon celého tohoto celku vzhledem ke stehnům vychází pouze z pohybu v poháněných kyčlích. Baterie je za provozu pevně zajištěna vůči bedernímu nosiči. Do hlavního modelu se další kloub ani pohon štítu nepřebírá. Předchozí srovnání s nezávislým předklonem figuríny vůči pánvi je historické a nepopisuje cílovou kinematiku.

Samostatná studie z 11. prosince 2026 přidává řízený předklon **0–23°**. Pohon přemísťuje celý nosný rám trupu včetně předních pásů, bočních vložek, zadního štítu a bederní zádové opory. Pasivnímu trupu model nepřiřazuje svalový moment. Původní dva pásy proto během pohybu nemění délku. [Studie v Blenderu](../design/studie/studie-pohybliveho-stitu.blend) · [Čtyři pohledy na uložený model](../design/nahledy/pohyblivy-stit.png)

## Uložení a ovládání

Dvě pevné zakřivené dráhy vedou po dvou zachycených kladkách na každé straně. Jejich pracovní poloměr 320 mm vychází z virtuální příčné osy při Y = 32 mm, Z = 824 mm v souřadnicích pánve. Tuto osu používají tři původní syntetické polohy trupu. Vedení ji napodobuje bez hřídele procházejícího tělem. Dvojice kladek každého vozíku svírá z virtuálního středu 12°. Jmenovitá radiální mezera od kladky Ø12 mm k dráze je 0,45 mm na každou stranu. Dvojice příložek zachycuje vozík bočně.

Zátěž ze zádové skořepiny, bočních opor a předních polstrovaných textilních ploch vede do tuhých bočních nosníků. Nosníky jsou na vnitřních stranách vozíků propojené příčníkem. Kladky předávají příčné reakce do oblouků a pevné vzpěry na původní kovové stojiny a jejich upevnění do pánevního rámu. Jeden sklopný šroubový pohon mezi spodní vidlicí rámu a příčníkem nastavuje úhel a přenáší příslušnou momentovou reakci. Dvojí boční vedení a jeden společný pohon snižují počet samostatně řízených os. Souosost vedení a případné křížení rámu pod zatížením vyžadují toleranční a pevnostní analýzu.

Model rozlišuje dva kontakty v dorazech, provozní držení šroubovým pohonem a záložní sevření výstupní tyče pružinově zavíranými, elektricky uvolňovanými čelistmi. Při ztrátě napětí má svěrka uzavřít tyč a přenést sílu přes své těleso do pevné vidlice. Dvě protilehlé čelisti a pružiny jsou samostatné objekty. Přepínač **Inspekce sevření brzdy** ukazuje posun čelistí o 0,45 mm do nominálního dosednutí. Slider úhlu je geometrický nástroj. Čas výpadku, případný nouzový pohyb a držení zatíženého trupu software nesimuluje. Vybraná komerční brzda, její způsobilost zachytit pohyb, zajištění při poruše výstupní tyče či čepu a řízené vyproštění zbývají otevřené. Třecí samosvornost šroubu není předpokladem studie.

## Co se při předklonu děje

| Poloha trupu | Vzdálenost čepů pohonu | Účinné rameno síly pohonu | Větve dolního pásu P / L | Větve horního pásu P / L |
|---|---:|---:|---:|---:|
| 0° | 235,88 mm | 295,48 mm | 258,91 / 248,60 mm | 274,02 / 263,70 mm |
| 12° | 296,36 mm | 281,55 mm | 258,91 / 248,60 mm | 274,02 / 263,70 mm |
| 23° | 348,97 mm | 266,06 mm | 258,91 / 248,60 mm | 274,02 / 263,70 mm |

Model potřebuje **113,09 mm zdvihu** mezi dorazy. Pro orientační přepočet čistého momentu platí síla = moment / kolmá vzdálenost osy tyče od virtuální osy. Při libovolně zvolených 100 N·m vychází v krajní poloze přibližně **376 N** bez tření a dynamiky. Jde o geometrický převod. Určení skutečného návrhového zatížení potřebuje rozložení hmotnosti trupu, počáteční polohu těžiště, zrychlení, nesymetrické zatížení, vůle a případný ráz při nouzovém zastavení. Pohon, svěrka a nosníky jsou koncepční obálky bez deklarované únosnosti.

V zapnuté konfiguraci mají vzorky vystouplých předních měkkých podpor k povrchu syntetického těla přibližně 1,85 mm, měkké boční/zádové vložky 1,85 mm a bederní zádové výstelky 1,35 mm ve všech třech hlavních polohách. Čísla vyjadřují nezatížený geometrický přídavek. Tíha by nejprve uzavřela tyto mezery a zatížila textil a pěnu. Držení hlavy, sklouznutí trupu pod pásy, rozložení tlaku, dýchání a boční zhroucení nejsou v syntetické figuríně simulované. Uvolnění obou spon je v této studii servisní poloha pro odlehčenou sestavu.

## Baterie, telefon, kabely a ověření

Pack, jeho výsuv, řídicí jednotka, USB a pravý rámový držák telefonu zůstávají na pevné zadní konstrukci. Pohybuje se pouze rám opor. Boční nosníky obcházejí již zakreslené obě větve CAN. Zdvih může řídit samostatný měnič a nezávislý obvod uvolnění brzdy. Ve studii jsou obálky motoru a uvolňovacího elektromagnetu. Přívod ke kývajícímu se tělesu pohonu, jeho jištění, bezpečnostní řízení a konektory vyžadují vlastní elektroprojekt.

- Ve vzorcích při 0–23° byla nejmenší vzdálenost nově přidaných dílů od vany, její rukojeti a vybraných pevných vedení baterie **4,12 mm**, mezi pevným napojením vzpěry a vanou. Od ověřených dílů kyčlí včetně obou instancí původního CAD motoru a nosných kroužků činila nejmenší vzorkovaná vzdálenost **185,81 mm**. Hodnoty vycházejí z bodů a povrchů vybraných dílů v uvedených polohách. Přídavek na výrobu, vůle a průhyb do 4,12 mm dosud nebyl stanoven.
- Při stojné mechanice se měří otočení štítu vůči pánvi. V originálních třech polohách vstávání se zároveň přestaví nohy i figurína. Tyto tři modely polohy těla jsou uloženy nezávisle na novém pohonu. Mezipolohy ve stoji používají tuhé otočení trupu s přechodem u pánve. Délka každé ze čtyř zapnutých větví zůstala v toleranci 0,01 mm. Pro porovnání původní **pevný** štít potřeboval při 23° prodloužit jednotlivé pásy o 126–150 mm. [Předchozí kontrola pevného štítu](stit-torza.md)
- Zkouška povrchů zahrnuje horní i dolní dorazy, pohyblivý rám, čelisti vozíků, nové podpory proti figuríně a ostatním zobrazeným součástem. V kontrolních polohách se zkouší plně vyjmutý pack a telefon, přední spony otevřené na odlehčené figuríně a samostatně dílčí výsuvy packu v rozmezí 0–100 %. Odkryté dráhy, vozíky, vyložení za pánví a spodní pohon mají přístupná místa sevření; krytování a vůli k židli nebo vozíku je třeba vyřešit před funkčním prototypem. Studie je určená pro další ověření na přípravku bez člověka. [Kontrola pohybu](../design/skripty/overit-pohyblivy-stit.py) · [Měření uložení a pohonu](../design/skripty/overit-pohon-stitu.py)

## Jak studii otevřít a zopakovat

Závěrečná kontrola 19 konfigurací zahrnula 13 úhlů při stojné mechanice (0°, 0,05°, 1°, 3°, 6°, 9°, 12°, 15°, 18°, 21°, 22°, 22,95° a 23°) a tři dvojice zapnuté / servisní konfigurace v původních nezávislých polohách figuríny. Z nových pohyblivých dílů měl plošný kontakt s pevným rámem pouze určený pár dorazů v obou koncích. Mezi pevnými novými a stávajícími díly se potkaly nosné přípoje s původními stojinami. Při 0,05° od krajů byl vzorkovaný odstup dorazového prstu od pevného dorazu na obou stranách větší než 0,18 mm. Orientace motorové obálky a šířka horní vidlice byly po počátečním kolizním nálezu opraveny. Samostatná kontrola znovu otevřeného souboru prošla i pro otáčení tělesa pohonu a průchod tyče mezi uchy vidlice.

Na vybraném objektu **Sestava | ovládání obou nohou** posuň **Řízený předklon štítu °** na 0–23°. V neutrálu nastav **Kontrolní úhel figuríny °** na −1 pro společné zobrazení, nebo na 0–23° pro porovnání odlišného úhlu těla a opory. Původní nezávislé polohy vstávání jsou dostupné volbou **Póza rámu / Póza těla** 0 / 1 / 2. Mechanismus nastav odpovídajícím způsobem na 0° / 12° / 23°. Výstelky a spony mají původní ovladače otevření a servisu.

Kopie vychází z hlavního souboru se SHA-256 `0d378ec344d12c5c9d51a441c0e0fe3880aea6cc5a12b4cdedb7ddd7f1de45c7`. Generátor odmítne jiný výchozí stav a uloží samostatný soubor. [Generátor](../design/skripty/studie-pohybliveho-stitu.py) · [Kamera náhledu](../design/skripty/nahled-pohybliveho-stitu.py)

```powershell
blender -b design/hlavni-model/osazena-strana.blend --python-exit-code 1 --python design/skripty/studie-pohybliveho-stitu.py
blender -b design/studie/studie-pohybliveho-stitu.blend --python-exit-code 1 --python design/skripty/overit-pohyblivy-stit.py
blender -b design/studie/studie-pohybliveho-stitu.blend --python-exit-code 1 --python design/skripty/overit-pohon-stitu.py
```
