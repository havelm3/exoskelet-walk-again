# 0.7.0 · Nosné sedlo nášlapu pod oboustranným kotníkovým čepem

**[Otevřít samostatný Blender se dvěma variantami](sedlo-pod-cepem.blend)** · [Stejný pohled před a po a příčný řez čepem](pred-po.png) · [Měřicí protokol obou stran](mereni.json)

Dole na obou nohách P001 nahrazuje předsazené spojení tvarovaná opora vyrůstající přímo z krajního lemu patní misky. Nízké sedlo podpírá spodní čelo vidlice pod osou kotníku. Na každé straně oka nadále zůstává jedna lícnice a původní průběžný čep. Nový tvar má smysl **jako vzorek ke zkoušce kořene sedla na přípravku**. Zmenšuje moment svislé reakce vůči čepu, zároveň zvětšuje její příčné rameno vůči patnímu okraji.

## Geometrie a zdroje

| Část | Výchozí P001 | Studie 0.7.0 |
|---|---|---|
| Rigidní nášlap | Registrovaný 002, konstrukční 0.1.0, varianty 47-prava a 47-leva. Výrobní verze 0.1.0.1 představuje rozměrový vzorek. | Samostatná nová miska **S07** na obou stranách s původním profilem pod chodidlem. Rozšíření až pod vidlici zvýšilo maximální šířku samotné misky přibližně ze 108 na 114,5 mm při stejné délce 316 mm. |
| Vidlice | Dvoulícní C47 z osobního setu, přední příruba se smykovým klíčem. | Nová S07. Přední okraj vidlice se přiblížil z Y = −37,9 na −11,3 mm k rovině čepu. Dolní čelo sestoupilo z Z = −27 na −30,5 mm. |
| Rozhraní | Dvě boční polohy M4 před osou. Lokální svislý přenos po vymezení vůle klíče, případně též třením ve staženém čele. | Dva delší příčné zápustné šrouby M4, Y = ±6 mm, Z = −24 mm. Svislá reakce má při zatížení nášlapu směrem vzhůru přecházet přes spodní plošné sedlo. Šrouby přitahují boční čelo a zachycují rozpojení. Volba vložek/závitu, předpětí, dotažení a únosnost při opačném směru zatížení jsou otevřené. |
| Čep, oko lišty, měkká vložka | Součásti přímo z [osobní sestavy](../../../product/michal-havelec-0.1.0/README.md). | Zůstávají na stejných osách. Zbytek nohou a ovladače P001 jsou součástí srovnávacího souboru. |

Předchozí přímá stojina 0.4.0 používala jednostranné oko. Zde se používá dvojice průchozích lícnic podle P001. S07 nemá přidělený výrobní artikl. Nesmí se zaměnit se soubory 002. [Registr 002](../../../completation/002_pevny-naslap/README.md) · [Dřívější přímá stojina 0.4.0](../0.4.0/README.md) · [Zdrojová studie obuvi 0.6.0](../0.6.0/README.md).

## Jaké rameno se skutečně zmenšilo

Na obou variantách je počátek uprostřed čepu v ose oka lišty, X směřuje pro výpočty lokálně ven, Y dozadu a Z vzhůru. Porovnáváme **stejnou svislou sílu působící v geometrickém středu příslušné navržené nosné plochy** při rovnoměrném kontaktním tlaku. Kolmé rameno ke středu čepu je e = √(X² + Y²). Součin e × F představuje velikost příslušného místního momentu. Kolem osy kotníku X působí pouze složka F × Y. Přenos třením, přenos přes šrouby a skutečné rozdělení tlaku nejsou výsledek simulace.

Z otevřených sítí se s krokem 0,2 mm vzorkovaly spodní nosná ploška starého klíče s protikusem a nová plocha opřená o sedlo. Původní jmenovitá vůle ve svislém směru je 0,20 mm; nová rovinná plocha sedí v modelu přímo. Odhad společné projekce měřených spodních plošek je 11,88 a 286,32 mm². Údaj o kontaktním tlaku nebo rozdělení sil mezi šrouby z této plochy nevychází.

| Sklon chodidla kolem čepu, bérec svisle | Původní lokální rameno | Nové lokální rameno | Nové podélné vyosení Y |
|---|---:|---:|---:|
| −10° | 27,23 mm | 5,30 mm | −5,30 mm |
| 0° | 27,09 mm | přibližně 0,03 mm | přibližně 0 mm |
| +10° | 26,19 mm | 5,30 mm | +5,30 mm |

V neutrálu vychází geometrický střed starého přenosu X/Y/Z = −7,60/−26,00/−3,15 mm, nový −0,026/0,00/−30,50 mm. Hodnota 0,03 mm souvisí se vzorkováním; při výrobě a skutečném nerovnoměrném tlaku nelze takové vystředění předpokládat. Číselné hodnoty ramen v mm odpovídají také momentu v N·m při zvolené síle 1 kN. Při jiném celkovém sklonu bérce vůči svislici je nutné znovu promítnout polohu bodu vůči vektoru síly.

**Přenos dále do misky má jiný výsledek.** V témže podélném řezu je příčná vzdálenost mezi vnějším patním okrajem a středem přenosu 10,58 mm u původního řešení a 18,55 mm u nového. Místní příčná páka vůči okraji tak roste o 7,97 mm. Širší, plynule navazující kořen vyžaduje kontrolu ohybu, únavy a odtržení z tenké základny. Kdyby výslednice od chodidla ležela například 54 mm mediálně od čepu ve stejné příčné rovině, při 1 kN by v obou konstrukcích dávala 54 N·m. Změna vidlice neposouvá centrum tlaku skutečného chodidla.

## Podpora, obuv a servis

- Příčný řez uloženými tělesy na obou nohách ukazuje v X lícnice od −8,5 do −4 a od +4 do +8,5 mm, šířka každé činí **4,5 mm**. Mezi nimi je oko původní lišty široké **7 mm** a nominální boční mezera **0,5 mm na každé straně**. Řez dává otvor Ø8,2 mm v lícnicích i oku a průměr čepu 8,0 mm, tedy 0,1 mm nominální radiální vůle. Průběžný čep dosahuje přes obě lícnice a oko. Jde o geometricky oboustranné uložení. Průhyb čepu a podíl zatížení jedné a druhé lícnice vyžadují měření na přípravku.
- Vzorkovali jsme 21 poloh kotníku od −10 do +10° po 1°, na každé noze zvlášť. Na testovaných površích nové misky, vidlice a obou šroubů nevznikl průnik s výsuvnou lištou nebo s pouzdrem. Stejná kontrola proběhla pro stěnu nového panelu. Obuv i nášlap se otáčejí společně, zatímco lišta a pouzdro sledují bérec. Ověření platí pro osobní střední polohu výsuvné lišty. Kontaktní sedlo mezi tuhou miskou a měkkou vložkou je převzato; po virtuálním zdvihu samotné výstelky o 0,2 mm průnik jejich sítí mizí.
- **Samostatný test nezměněného vnějšího STL** zjistil na X− průnik lišty do pláště při −9° a −10°. Zasažené trojúhelníky leží přibližně v Y = −18,8 až −14,9 mm a Z = 86,9 až 90,1 mm v souřadnicích boty, tedy nad horním okrajem nového otvoru. Pouhé rozšíření otvoru v úrovni sedla neřeší místo kolem límce. Dříve navržený tvarovaný panel právě zde ustupuje dovnitř; jeho skutečnou dosažitelnost musí potvrdit měření levé boty. X+ při všech 21 vzorcích a pouzdra na obou stranách byla vůči původnímu plášti bez nalezeného průniku. Tento test porovnává vnější plochy, vnitřní polstrování ve skenu není doložené. [Rozvinutý pohled na polohu okna a dotčeného místa](bocnice.png).
- Staré místní okno **55 × 53 mm** se s novou miskou protíná na obou nohách. Nové okno má **55 × 38 mm**, v soustavě referenční boty je Y = −35 až +20 mm a Z = 39 až 77 mm nad spodkem podešve. Vzorky při zasunutí a vytažení i posunu registrace o ±4 mm určily potřebný společný rozsah Y = −32 až +16 a Z = 42 až 73 mm. Nejmenší rezerva vůči krajní obsazené síťové buňce je tak 3 mm v projekci Y/Z. Jde o místní průchod v uvažovaném 5mm panelu. Spodní hranice se přibližuje lůžku nohy. Před úpravou reálné boty je třeba znát skutečnou podešev, švy, výztuhy, tloušťku lemování a možnost náhradní konstrukce bočnice.
- Při rozebrání se nejprve odlehčí chodidlo a vyjmou oba boční šrouby. Test jejich příčného vysunutí po 1 mm až do 28 mm zahrnul okolní misku a místní otvor. Poté lze ve studii uvolnit vodorovné sedlo a svislé boční čelo současným zdvihem a odsunem vidlice, první úsek má 1 mm v obou směrech, potom následuje boční odsun do celkových 28 mm. V kontrolovaných polohách této dráhy nebyl průnik s miskou ani novým panelem. Osový přímý boční posun drží sedlo v kontaktu až na prvních přibližně 15 mm. Výsledek pro jednotlivé dráhy je v [protokolu](mereni.json). Model dále zkouší samotnou misku při zasouvání/vyjímání do boku přes místní otvor po odstranění vidlice. Vytažení celé 316mm misky límcem, místo pro nástroj a obsluha v reálné botě zůstávají otevřené.

## Co ověřit na přípravku

P001 uvádí 116 kg bez zařízení. Tíha samotného člověka odpovídá přibližně 1,14 kN. Při rovnoměrném statickém stoji by na jedno chodidlo připadalo 0,57 kN, při plném přenosu této tíhy na jednu nohu 1,14 kN. Jaká část z toho prochází přes exoskelet a boční sedlo, zatím nebylo stanoveno. Chybí hmotnost stroje, dynamické špičky, poloha výslednice tlaku, boční síly a reakce při odlehčení chodidla. Projektová hodnota 110 kg dříve znamenala **celek včetně zařízení**. Pro rozhodnutí o dílu je nutno určit skutečné zatěžovací případy a na přípravku ověřit kořen sedla, únosnost čepu a lícnic, opakovaný styk, vytržení obou závitů a odolnost opory v botě. V této revizi neproběhlo fyzické zatížení ani zkoušení na člověku.

Konkrétní skutečné boty P001 nebyly měřené. Vnější STL pochází z předchozí studie, kde je délka boty odhadnuta na 340 mm. Modelovaná vnitřní stěna a lůžko nevycházejí z vnitřního skenu. U špičky původní registrace přetrvává překryv vnějšího běhounu přibližně 2,0/2,45 mm. Lokální zlepšení pod čepem tento samostatný problém neřeší. [Podmínky a geometrie předchozího měření](../0.6.0/README.md).

## Otevření a reprodukce

Vybraný objekt **Studie | nosné sedlo a obuv** přepíná vlastností **Varianta** původní P001 (0) a S07 (1). Vlastnost **Obuv** zobrazuje volné díly (0), nový místní panel (1), starý panel (2), celý původní vnější plášť boty bez výřezu (3) nebo plný modelový místní panel (4). Úhel každé nohy lze měnit na původním ovladači P001. Výchozí poloha souboru ukazuje nové sedlo ve stoji.

Blender 5.2.0, ověřeno 11. 12. 2026. **[Generátor](model.py)** · [Kontrola](overit.py) · [Vykreslení](nahled.py) · [Složení náhledu](slozit.py) · [Mapa bočnice](mapa.py). Spuštění z kořene projektu:

~~~powershell
blender -b --python-exit-code 1 -P case_study/patni-misky-eu47/0.7.0/model.py
blender -b --python-exit-code 1 -P case_study/patni-misky-eu47/0.7.0/overit.py
blender -b --python-exit-code 1 -P case_study/patni-misky-eu47/0.7.0/nahled.py
python case_study/patni-misky-eu47/0.7.0/slozit.py
python case_study/patni-misky-eu47/0.7.0/mapa.py
~~~

Zdroj [P001](../../../product/michal-havelec-0.1.0/sestava.blend) má SHA-256 707D02BB94B050F2EAA226838BE7844FE03D6D70B5147871D11110CFB81172AE. [Studie 0.6.0](../0.6.0/pruchod-oznacenou-stenou.blend) má SHA-256 F82DEC745462FB323A8CA4E534352C1EA0BB4154DD08FBC8DBB6C23478885A7F. [Hlavní model](../../../design/hlavni-model/osazena-strana.blend) má SHA-256 FC02590C1718942B1A1F0EDF4CA1B76BDFC56373FD4B540E9644AA4B32F0CF92.



