# Nosné části P001 · srovnání tras 0.1.0

[Otevřít samostatnou sestavu](studie.blend) · [Výsledky a návrhová vyložení stanic](varianty.md) · [Strojově čitelné výsledky](vysledky.json)

Jak blízko může nosník vést přímce mezi oběma konci při zachování kloubů, sedel na nosníku a prostoru pro pohyb? Otázka se týká obou nohou osobního produktu P001 v životní velikosti. Varianta C obsahuje osm kompletních tuhých úchytů pro budoucí manžety. A, B a D používají původní pevné stanice. Měkké manžety jsou ze zdrojového produktu dočasně odebrané. Jde o první revizi této samostatné studie.

![Srovnání nosníků ve stejné boční projekci](porovnani-bok.png)

![B a C ze stejné boční kamery, vedle každého srovnávací čelní pohled](porovnani-b-c-bok.png)

Boční pohledy ukazují od kyčle po nášlap pravou nohu v neutrální poloze se čtyřmi tuhými úchyty. B je zelená, C oranžová. Obě mají shodnou boční projekci střednice, protože šestimilimetrové vyhnutí C směřuje do strany podél osy X. Rozdíl je vidět v sousedních čelních pohledech. Zdroj tvoří `studie.blend`, vykresleno 15. 12. 2026 stejnou ortografickou kamerou a ve stejném měřítku pro obě varianty.

![Detail skutečného napojení B a C zepředu](detail-koleno-b-c.png)

Na základě připomínky k místnímu esíčku z 15. 12. 2026 začíná stehenní nosník B i C přímo na 6mm krčku u konce 10mm kolenní příruby. Oba vycházejí ze sedla svisle. Sklon se zvětšuje plynule až do směru přímé části kolem Z = 640,7 mm. Na čtyřech sítích obou nohou ukázalo 41 řezů po 2 mm mezi Z = 573,2 a 653,2 mm nulový zpětný krok a nula změn znaménka křivosti v čelní i boční projekci při rozlišení změny úhlu 0,01°. Naměřená odchylka povrchu pevného kolenního rozhraní byla pod 0,001 mm. [Kontrola skutečných sítí](kontrola.json)

U pravého stehna kleslo celkové natočení v měřeném úseku B ze 127,55° na 15,82° a C ze 135,72° na 35,98°. Tím se vyřešil tvar nad kolenem. B s původními úchyty má ve 21 polohách 18 kolizních dvojic navíc proti A. Starší C s původními úchyty měla 10 navíc. V současném C jsou všechny stanice nově modelované pro upravený nosník.

## Varianta C s tuhými úchyty

**Pro další digitální návrh vychází C s upravenými úchyty.** V obou nohách má C stejné osové vyložení 32,00 mm na stehně a 24,00 mm na holeni. Na každé stanici je jedna dělená objímka, dvě ramena a dva přípoje M4 k symetrické kazetě. Kazeta má blízko obou ok dvě přímé plochy s průchozími zaoblenými štěrbinami 20 × 4 mm. Rozteče přípojných ok jsou shora dolů 86, 78, 72 a 67 mm. [Kusovník a parametry](uchyty-c.md) · [Šikmý detail kazety a sedla](kazeta-c-detail.png)

![Přední, boční a horní pohled na sestavený úchyt C](uchyt-c-pohledy.png)

U všech 56 nových dílů kontrola našla jednu uzavřenou síť bez samoprůniků. V každé z 21 poloh bylo prověřeno 29 876 dvojic zahrnujících nový díl. Vyskytovalo se právě 32 předpokládaných překryvů hladkých dříků M4 s modelovanými jádry jejich vlastních závitů a žádný další průnik. Samostatná kontrola čtyř nosníků nalezla u C i D nula nových kolizních dvojic proti původnímu A. U převzatých stehenních nosníků odpovídají čtyři samoprůnikové dvojice každé strany původnímu modelu, obě holeně jsou bez samoprůniků. [Kontrola pohybu, sítí a zobrazení](kontrola.json)

Výběr C počítá s výměnou všech 56 úchytových dílů. Pokud mají zůstat stávající objímky, jejich sedlům vyhovuje D s odchylkou vůlí pod 0,001 mm. Nejmenší naměřené povrchové odstupy nové vidlice a čelisti vůči skutečnému nosníku C jsou 0,142–0,160 mm. Geometrické měření v nezatíženém stavu neprokazuje účinek předpětí, nosnost ani vhodnost na těle P001.

## Varianty v Blenderu

Objekt **Studie | výběr nosníku A až D** má celočíselnou vlastnost **Varianta**. Hodnoty 0 až 3 zobrazí A až D na obou nohách. Původní ovladač P001 nastavuje polohy kyčlí, kolen a kotníků. Všechny varianty mají vlastní kolekci. Výchozí volba 2 zobrazí C a jeho 56 tuhých dílů. Při výběru A, B či D se na obou nohách automaticky zobrazí odpovídající původní úchyty.

| Volba | Tvar |
|---|---|
| 0 · A | Původní pravý a levý stehenní a holenní nosník z osobní sestavy. |
| 1 · B | Přímý volný úsek. Na stehně začíná společný plynulý náběh na sedle nad kolenní přírubou ve výšce 573,0 mm. Horní konec stehna a oba konce holeně mají 32mm přechody. |
| 2 · C | Stejný náběh nad kolenem jako u B. Teprve nad společným přechodem se stehno plynule vyhne do strany. Na stehně i holeni dosahuje příčná odchylka od B až 6 mm. |
| 3 · D | Minimum součtu čtverců druhé diference a odchylky od přímky v rodině příčně posunutých řezů. Krajní řezy, sedla čelistí a na holeni okolí pouzdra a kolenního kroužku jsou závazné. Charakteristická vyrovnávací délka ve funkcionálu je 36 mm. |

Modely B až D jsou studijní díly této revize bez samostatného výrobního artiklu. V každé konfiguraci jsou viditelné čtyři nosníky, 502 společných dalších dílů a sada 56 úchytových součástí. Vybraný aktivní celek má 562 sítí. Názvy přesných zdrojových dílů, strany a odpovídající variantní objekty jsou v [geometrickém přehledu](geometrie.json). Původní rozhraní hlezenního vedení a konstrukce kolem kloubů zůstávají na výchozích místech.

![Překryv střednic v čelním a bočním pohledu](prekryv-strednic.png)

## Jak číst měření

Střednice je sled středů obálky skutečného vodorovného řezu sítí po 2 mm. Mezi ložiskovými domky se měří výšky 577,2–889,2 mm na stehně a 220,2–468,2 mm na holeni. Uvnitř rozšířených kruhových přírub by střed obálky popisoval těleso kloubu. Proto jsou vedle sebe vykázány dva samostatné údaje.

- Tětiva spojuje krajní měřené řezy volné části. Její délka je referencí prodloužení, maximálního a RMS odstupu.
- Spojnice pojmenovaných středů kloubů sahá na stehně od kolene po kyčel a na holeni od kotníku po koleno. Kolmá vzdálenost k této prostorové přímce slouží jako geometrický odhad excentricity působení síly vedené mezi zvolenými body. Vnější příčné polohy těchto bodů ovlivňují hodnotu.

Součet úhlů mezi po sobě jdoucími úseky po 8 mm vyjadřuje celkovou absolutní křivost. Maximální lokální křivost vychází z úhlu a průměrné délky dvou sousedních úseků. Počet změn znaménka se měří zvlášť v čelní a boční rovině, po vynechání změn pod 0,1° na krok. Na trojúhelníkové síti jde o vzorkovaný popis střednice. Hodnota minimálního poloměru není poloměrem frézování ani hranového zaoblení. Pro A jsou koncové oblasti společným 32mm srovnávacím oknem, pro B a C skutečnou délkou náběhu uvnitř společného měřicího rozsahu (u kolene od Z 577,2 mm) a pro D oblastí od krajního měřicího řezu ke krajní stanici.

Geometrická změna překládá vodorovné řezy v X/Y. Zachovává v těchto řezech původní obrys i otvorové detaily. Průřez kolmý k nové střednici se může mírně lišit. Objemová proxy pro stejný výrobní průřez a skutečný objem kompletního modelu jsou proto vykázány odděleně.

U stanic sledujeme střed mezi osami dvou přípojných M4 v pracovní vodorovné rovině os svěrných šroubů příslušné vidlice. Měří se vzdálenost k ose nosníku ve stejné výšce a vyložení od jeho skutečného povrchu. Dvě hodnoty na segment tvoří rozpětí a populační směrodatnou odchylku. Společný návrhový nominál započítává oba segmenty stejného typu na obou nohách. [Tabulka všech stanic](stanice.png)

## Reprodukce

Z kořene repozitáře spusť příkazy po sobě. Náhledy vyžadují běžný Python s Pillow. V Blenderu lze otevřít hotovou studii i bez regenerace. Řešení vyžaduje místní zdroj P001 a porovnávací funkce v produktové řadě verze 0.7.0. Všechny souřadnice v datech mají jednotku mm.

~~~powershell
blender -b --python-exit-code 1 -P case_study/nosne-casti-p001/0.1.0/sestavit.py
blender -b --python-exit-code 1 -P case_study/nosne-casti-p001/0.1.0/overit.py
blender -b --python-exit-code 1 -P case_study/nosne-casti-p001/0.1.0/overit-uchyty-c.py
python case_study/nosne-casti-p001/0.1.0/vyhodnotit.py
python case_study/nosne-casti-p001/0.1.0/nahled.py --blender blender
~~~

Po schválení C a jejím převzetí do produktu 15. 12. 2026 se původní porovnávací vstup nachází v [archivu produktu před převzetím](../../../product/michal-havelec-0.8.0/design/zdroje/pred-prevzetim-c/sestava.blend). Má SHA-256 `e370f817e53116ea492c27e4fb1a706fa1a2a0ea156cf5b5f0e9a91ff6a30553`. [Hlavní Blender](../../../design/hlavni-model/osazena-strana.blend) má `e75333a885a45a74022a6976522a6e361b3b9f1c76cc518a3c48954f5a842de6`. Oba kontrolní součty byly ověřeny 15. 12. 2026 před vytvořením studie i po něm.

[Digitální kontrola 21 poloh](kontrola.json) zaznamenává průniky povrchů, převzaté kontakty, samoprůniky a vzorkované vůle. Nedokládá chování mezi vzorkovanými úhly. Pro skutečné mechanické optimum je zapotřebí zvolit materiál, průřez a výrobní postup, určit zatěžovací stavy včetně excentrického zatížení a ověřit napětí, deformace i únavu výpočtem a fyzickou zkouškou. Součástí této studie není FEM ani zatěžovací zkouška.

![Vybraná konfigurace na celé noze](cela-noha.png)
