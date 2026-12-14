# Výrobní posouzení vložky EU 47

Článek 001, varianta 47, zdrojová revize 0.1.0, výrobní revize 0.1.0.1. Nabídky ověřeny 11. 12. 2026. Cenovou jednotkou je pár, výrobní CAD představuje jeden fyzický kus.

| Kandidát | Cena za pár | Dostupnost a záměnnost |
|---|---:|---|
| Svorto 055 Skelet Antibacterial, EU 47 | 290 Kč s DPH | Česká nabídka, produktová stránka uvádí skladový stav bez jistoty pro zvolenou velikost. Délka 316 mm před zastřižením. Přesná šířka, hmotnost, kontaktní profil a záměnnost se senzory nezjištěny. Doprava navíc. [Svorto](https://www.svorto.cz/ortopedicke/141-055-vlozky-skelet-antibacterial-8594023814390.html) |
| Decathlon Active 100, 47–49 | 149 Kč s DPH | Pěnový pár k zastřižení, stránka nabízí přidání do košíku. Konkrétní sklad prodejny a doprava závisejí na výdeji. Levný referenční vzorek pro ověření obrysu a prostoru v botě. [Decathlon](https://www.decathlon.cz/p/lehke-upravitelne-vlozky-do-bot-active-100/_/R-p-377535) |
| Sidas 3Feet Comfort Mid, EU 46–48 | 699 Kč s DPH v katalogovém PDF | Reference se střední klenbou, aktuální sklad a doprava nepotvrzené. [Teamsport](https://www.teamsport.cz/vlozky-sidas-3feet-comfort-mid-eur-46-48/detailpdf.php?dealkat=1&idp=217872) |

Pro tisk počítáme s Prusament TPU 95A za **899 Kč / 500 g**, tedy 1,798 Kč/g. Samotný materiál se vyrovná ceně páru Decathlon při 82,9 g na pár a Svorto při 161,3 g na pár. Doprava filamentu, práce, běh stroje, zmetky a případná dokončovací vrstva jsou další náklady. Rozpočet předpokládá existující tiskárnu. [Prusa](https://www.prusa3d.com/en/product/prusament-tpu-95a-jet-black-500g-nfc/)

Současný virtuální nosič tlakových senzorů má pracovní rozměr 226 × 70 mm. Nová EU 47 se posuzuje vůči této sestavě samostatně. Bez konkrétní boty a přeměření prostoru pod chodidlem nelze katalogové vložky ani tisk schválit jako přímou náhradu. Pro funkční senzorovou sestavu je potřeba ověřit rovnoměrné dosednutí a odezvu tlakových zón na přípravku. [Model a popis senzorové vložky](../../../../../../design/README.md)

## Výsledek výrobního srovnání

| Tisk TPU 95A, odhad PrusaSlicer 2.9.4 | Materiál včetně lemu na kus | Hmotnost po sejmutí lemu na kus | Čas na kus | Materiál na pár |
|---|---:|---:|---:|---:|
| 25% gyroid, 3 obvody, vrstva 0,2 mm | 62,94 g | 62,02 g | 7 h 07 min | 226 Kč |
| 100% přímková výplň | 104,94 g | 104,02 g | 10 h 53 min | 377 Kč |

Pár je odhad dvojnásobku samostatných tisků a předpokládá protilehlý díl se stejnou spotřebou. Pro 25% výplň odpovídá materiál přibližně 226 Kč za pár a 14,23 h strojového času. Stačí dodatečný náklad nad 4,47 Kč na hodinu tisku a cena překročí 290 Kč za Svorto bez započtení dopravy. Ilustrační vnitropodnikový rozpočet při 10 Kč/h za stroj včetně elektřiny a 50 Kč práce na pár je přibližně 419 Kč za pár před zmetky a dopravou. Skutečné sazby, hmotnost kupovaných vložek a parametry reálného výtisku nejsou změřené. Změna výplně v simulaci šetří přibližně 42 g na jeden kus. Její vliv na tuhost, únavu a přenos tlaku zůstává otevřený.

**Rozhodnutí.** Pro běžnou nesenzorovou vložku vzít hotový pár. Svorto je tvarovaná cenová reference, levnější Decathlon slouží jako pěnový vzorek k zastřižení. Tisk má smysl pro zkoušku vlastního tvaru a budoucí přípravu místa pro senzory. Při zarovnání zadní hrany 316mm model přesahuje stávající senzorovou vložku o 90 mm, vnější obuv o 84 mm a nášlapnou podložku o 78 mm. Zasahuje též do vývodu FPC. Integraci proto předchází zaměření obuvi EU 47 a úprava obálky opory a kabelového rozhraní. Hlavní sestava se tímto výrobním posouzením nemění.
