# Úchyty varianty C · kusovník a rozměry

Na každé stanici je jedna dělená tvarová objímka. Její vnitřní polovina tvoří jeden díl se dvěma rameny. Každé rameno drží samostatný jazyk odnímatelné kazety mezi horní a dolní lícnicí. Dva prostorově oddělené svislé šrouby M4 určují polohu kazety vůči vidlici. Objímka přiléhá k obdélníkovému průřezu nosníku. Dva další šrouby M4 stahují její čelisti vedle nosníku, s předozadní roztečí 39 mm. [Pohledy na stanici](uchyt-c-pohledy.png) · [Detail kazety](kazeta-c-detail.png)

## Kusovník

| Součást | Na stanici | Celkem | Geometrie ve studii |
|---|---:|---:|---|
| Sedlová vidlice s vnitřní čelistí | 1 | 8 | Jedno tvarové sedlo, dvě zaoblená ramena výšky 16 mm a dvě zakončení s dvojicí lícnic. Čtyři jádra pro M4 mají Ø3,3 mm. |
| Vnější čelist | 1 | 8 | Dělicí mezera 0,44 mm v otevřené CAD poloze. Průchozí otvory Ø4,4 mm pro dva svěrné šrouby. |
| Symetrická kazeta se dvěma průvlaky | 1 | 8 | Souvislý obloukový nosník, dva jazyky s otvory Ø4,4 mm a dvě funkční páskové plošky. Každý průvlak má světlost 20 × 4 mm se zaoblenými konci R2. Od osy oka je posunut o 10,5 mm podél obvodu, takže průchod neblokuje jazyk. |
| Svislý přípojný šroub M4 | 2 | 16 | Hladká obálka s vnitřním šestihranem pro klíč, dřík Ø4 mm, modelovaná délka pod hlavou 15,73 mm. Prochází horní lícnicí a jazykem, závitové jádro leží ve spodní lícnici. |
| Vodorovný svěrný šroub M4 | 2 | 16 | Hladká obálka s vnitřním šestihranem, modelovaná délka pod hlavou 17,83 mm. Prochází vnější čelistí do závitového jádra ve vidlici. |
| **Součet** | **7** | **56** | V každé noze jsou čtyři stanice. Textil, polstrování a jeho spojovací součásti nejsou ve studii modelovány. |

Všechny nové součásti mají vlastní název, stranu, stanici, roli a vazbu na původní protikus. Seznam 56 jednotlivých názvů je v části `uchyty_C` v [parametrech sestavy](geometrie.json). Barvy označují role dílů. Materiál ani katalogová verze šroubů nebyly zvoleny. Rozteč závitu a předpětí nejsou modelovány.

## Měření uloženého Blenderu

| Stanice na každé noze | Rozteč ok M4 [mm] | Střed ok od osy nosníku [mm] | Střed ok od povrchu X+ / X− [mm] |
|---|---:|---:|---:|
| Horní stehenní | 86 | 32,00 | 28,50 / 28,50 |
| Dolní stehenní | 78 | 32,00 | 28,95 / 28,95 |
| Podkolenní | 72 | 24,00 | 20,50 / 20,50 |
| Lýtková | 67 | 24,00 | 20,73 / 20,76 |

Nominál 32 mm na stehně a 24 mm na holeni volí blízkou společnou hodnotu k původním stanicím na trase C. Vodorovný odstup se měří od skutečného středu řezu nosníku do poloviny vzdálenosti mezi osami obou svislých šroubů. Rozpětí i směrodatná odchylka na každém segmentu jsou po zaokrouhlení 0,00 mm. Povrchová vzdálenost se liší podle tloušťky a zkosení příslušného řezu.

Přední a zadní strana kazety jsou vzájemně zrcadlové podle roviny procházející středem stanice. Největší vzdálenost zrcadleného vrcholu kazety k protilehlému povrchu byla 0,000008 mm. Při průchodu paprsku průvlakem v jeho radiální ose nestojí v cestě viditelnému otvoru žádný další materiál kazety. Příčné řezy obou přechodů do očí měří 14,00 × 7,90 mm na plném jazyku, plocha 110,60 mm². V ose vrtaného oka zbývá nominální čistá šířka 9,6 mm. Uváděný kontrolní řez není průkazem rovnoměrného mechanického napětí.

Středy obou jazyků a lícnic leží ve výšce osy svěrných spojů objímky s naměřenou vertikální excentricitou 0,000 mm. Jazyk tloušťky 7,90 mm sedí v mezeře 8,36 mm, s digitální vůlí 0,23 mm z obou stran. Sedlo čelisti vychází ze skutečných řezů nosníku varianty C. V podkolenní stanici zahrnuje místní odlehčení pro šířkový skok na Z = 419 mm.

[Samostatné měření dílů a servisních drah](uchyty-c-mereni.json) vychází z uloženého modelu. Po vyšroubování obou svislých přípojů lze kazetu posunout dovnitř. Kontrola sleduje 16 vytažení šroubů a 8 odsunů kazet do vzdálenosti 24 mm v krocích po 1 mm v neutrálu. U všech 32 hlav M4 prošla v neutrálu axiální kontrola přístupu nástroje pomocí devíti rovnoběžných paprsků po délce 40 mm v obrysu o průměru 3 mm. Při odšroubování se v prvních čtyřech milimetrech připouští kontakt dříku se závitovým jádrem vidlice.

Zdroj tvoří rozhodnutí uživatele a digitální sestava osobního P001 0.8.0. Ověřeno 15. 12. 2026 v Blenderu 5.2.0. [Generátor tuhých dílů](uchyty-c.py) · [Ověření geometrie a servisu](overit-uchyty-c.py) · [Kontrola pohybu v 21 polohách](kontrola.json). Zakřivení bérce, okolní tělo, textilní vedení, kontaktní tlaky, materiál, únava, moment dotažení a skutečné zachycení sil vyžadují další vývoj a zkoušku.
