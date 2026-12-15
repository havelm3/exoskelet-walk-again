# Zádový postroj a vyjímatelný akumulátor

## Zástavba v životní velikosti

Od 11. 12. 2026 počítáme s pevným uložením baterie na bederní části rámu po celou dobu provozu. Současný model má pack mechanicky zajištěný v pevném doku a dál umožňuje servisní vyjmutí. Náklon trupu s pánevním rámem vůči stehnům zajišťují pouze kyčelní klouby. [Rozhodnutí po studii předklonu](studie-pohybliveho-stitu.md)

Popis ramenních popruhů níže náleží archivní konfiguraci. V aktuálním modelu je nahradil [pevný štít s dvěma trupovými pásy](stit-torza.md). Baterie nadále využívá původní pevný nosič.

Stav CAD 10. 12. 2026. [Hlavní Blender](../design/hlavni-model/osazena-strana.blend) · [Před a po, otevřený pack](../design/nahledy/baterie-postroj.png) · [Původní oboustranná sestava](../design/archiv/osazena-strana-oboustranna-pred-baterii.blend) · [Elektrická architektura a výdrž](baterie-a-spotreba.md)

Na přední straně pevné desky je samostatná [tvarovaná zádová opěrka s výstelkami](zadova-operka.md).

Dvě svisle nad sebou uložené kazety sdílejí vanu, servisní víko, společný prostor pro 12S BMS, hlavní pojistku a servisní odpojovač. Každá obsahuje šest sériových skupin po třech paralelních článcích. Rozestupy os jsou 23 mm, modelovaná maximální obálka jednoho článku Ø21,6 × 70,2 mm, volný rozestup mezi válci 1,4 mm. Obě části se vyjímají společně přes jediné trakční rozhraní. Model ukazuje prostorovou organizaci článků a elektroniky. Propoje skupin, snímání teplot, balancování, izolaci, vysokoproudé kontakty a provedení obalu musí navrhnout dodavatel kompletního packu. [Datový list článku](navody/molicel-p45b-datovy-list.pdf)

| Rozměr nebo návrhová veličina | Hodnota |
|---|---|
| Jedna vložka s čely, šířka × hloubka × výška | 140 × 74 × 74 mm |
| Rozteč spodní a horní vložky | 78 mm |
| Společná vana s víkem, bez bočních vedení | 148 × 86 × 209 mm |
| Hmotnost 36 článků podle horního údaje 69 g/kus | 2,484 kg |
| Odhad hotové vyjímatelné části | 3–4 kg |
| Poloha středu pole článků vůči středu pánevní příložky | X shodné, Y 36,1 mm dozadu, Z 137 mm nahoru |
| Statický moment při modelové hmotnosti 3–4 kg a stejném rameni Y | 1,06–1,42 N·m |

Poloha článků je symetrická kolem X = 4 mm. Krajní dvojice držáků přenáší hmotnost z polymerového doku do zadní desky a dvou stojin. Dvě dělené objímky sedí kolem kovové pánevní výztuhy po stranách stávající spojovací příložky. Návrhová hmotnost hotového modulu, jeho skutečné těžiště a odolnost rámu, západek a popruhů při rázu vyžadují měření a samostatnou zatěžovací zkoušku.

Přes pevnou část trakčního konektoru vede chráněná trasa dolů do vyhrazeného prostoru pro stykač, přednabíjení a brzdnou větev. Na stranách navazuje na existující dvojici vstupů do rozvodů pánve. Brzdné prvky leží ve spodní samostatné skříni s venkovními žebry. Objem rezervy a žebra neurčují dovolený tepelný výkon. Konektory, proud, zkratová odolnost, přednabíjení, napětí při rekuperaci, potřebné krytí a postup odpojení jsou otevřené. Vyjímatelný obal má jedny společné vodicí lišty a dva zajišťovací čepy.

## Ovládání a kontrola

Na ovladači **Sestava | ovládání obou nohou** posouvej **Vyjmutí baterie** od 0 do 1. Do 0,25 se oba čepy vysunou o 15 mm. Následuje 138 mm přímo dozadu. **Otevřít víko baterie** umožní prohlídku článků a horních servisních objemů. Při fyzickém návrhu je třeba samostatně vyřešit blokování rozpojení pod proudem, ovladatelnost pojistek, volný prostor ruky a provedení úchopové části. Zobrazený servisní pohyb je geometrická zkouška bez proudu.

Oba polstrované ramenní pásy sledují nezávislé paprskové řezy povrchem referenční figuríny. Vpředu je spojuje hrudní přezka, vzadu a pod pažemi se délkově nastavitelné větve sbíhají ke kovové zádové desce. Stoj a předklony 12°/23° přepíná **Póza těla**. Devět kontrolních mezistavů pokrývá párové pozice kyčle 0–55° a kolene 0–64°. Nejmenší naměřená vzdálenost vrcholu pevného příslušenství od povrchu syntetického trupu byla 40,39 mm a textilu od trupu 2,72 mm. Kontrola zahrnovala i průsečíky trojúhelníků textilu, trupu a vany. U zadního pláště pánve vychází nejmenší vzorkovaná vůle 1,21 mm u chráničky přívodu. Oblečení, různé proporce, pružnost pásů, tah, tlak na rameno, rozběh kabelu a přístup rukou nejsou změřené. Zaokrouhlení/výrobní tolerance mohou malou CAD vůli spotřebovat. [Tabulka](../design/mereni/baterie-postroj-mereni.csv)

Archiv schválené vstupní verze má SHA-256 900725ac31d728ab221504ba66d460f8535c95c6de8d47bf753702dd4abfd839. Kontrola porovnává topologii a polohu původních 820 dílů a instancí ve stoji a v ohybu. [Generátor](../design/skripty/zadni_baterie.py) · [Kontrola](../design/skripty/overit-zadni-baterii.py) · [Původní geometrie](../design/skripty/overit-hlavni-oboustrannou.py)
