# Nášlap EU 47 se snímatelným patním spojem

Samostatná studie X+ v životní velikosti, 11. 12. 2026. **Měkkou vložku drží za patou samostatná pevná kotva.** Její tvarovaný jazýček zapadá do modré zásuvky na nášlapné desce. Vyjímatelný příčný šroubový čep M3 brání vysunutí. Zásuvka má boční vedení, zadní stěnu a dva přední dorazy, které omezují pootočení. [Otevřít studii](../design/archiv/studie-naslapu-eu47.blend) · [Předchozí a nový nášlap](../design/nahledy/studie-naslapu-eu47.png) · [Spoj a jeho rozebrání](../design/nahledy/studie-naslapu-eu47-spoj.png)

## Od chodidla k patnímu třmenu

| Díly v pořadí od chodidla | Funkce a rozhraní |
|---|---|
| TPU vložka 316 × 108 mm s patní kotvou | Původní tvar článku 001/47 má mělkou patní misku a vyšší mediální okraj. Ve studii získal tvarovou kapsu, dvě spojovací příčky TPU a místní odlehčení u vývodu. |
| Pevná patka, oranžová v detailu | Jeden souvislý díl s plochou 1,70mm kotevní částí a dvěma otvory Ø4 mm pro zalití do TPU. Patka zůstává s vložkou během uživatelské výměny. Její obálka má 24 × 41 × 9,65 mm. Přilnavost materiálů, opakované ohýbání a vytržení z TPU vyžadují vzorek. |
| Zásuvka za patou | Dvě kotvy M3 drží samostatnou zásuvku v polici desky. Jazýček široký 14,0 mm vede otvor 14,8 mm. V předozadním směru má zástavba 0,4 mm vůle vpředu a 0,5 mm vzadu. Čep Ø3 v otvoru Ø3,4 mm má radiálně 0,20 mm. Konec se zašroubuje do protější lícnice. CAD zobrazuje jádra závitů a obálky spojovacích dílů. |
| Odnímatelná měřicí vrstva | Samostatný nosič tloušťky 0,30 mm, na něm 16 polí o tloušťce 0,34 mm. Rozložení zahrnuje 6 patních, 2 pod klenbou, 5 na přednoží a 3 u prstů. Měkká vložka přenáší tlak z chodidla na jednotlivá pole. |
| Podešev a nízké patní bočnice účelové boty | Dno umisťuje měřicí vrstvu 7,18 mm nad deskou. Obvod má nominální přídavek 3,2 mm a po stranách paty jsou modelované bočnice s otevřeným vývodem pro flex. Vzadu je otvor pro jazýček. Svršek, tvar kopyta a chodidlo velikosti 47 nebyly změřeny. |
| Vnější nášlapná deska | Obálka 341,0 × 122,0 × 5,0 mm, včetně prodloužené patní police. Otvory pro původní zapuštěné hlavy leží 40 mm od sebe v místních X = −74 a −34 mm, Y = 0. Deska sedí na stávajícím patním třmenu, který je spojen s přesuvnou lištou kotníku přes původní čep. |

Proti pracovní desce 250 × 98 mm narostla obálka o 91 mm podélně a 24 mm do šířky. Z původní revize **001/47 0.1.0** zůstaly nezměněny její soubory včetně výrobního STL. Pro tuto studii vznikla samostatná geometrie TPU a pevné patky. Samotný výtisk původního článku nemá rozhraní pro patní čep. [Výchozí článek a výkres](../completation/001_ergonomicka-vlozka/varianty/47/popis.md)

## Kabeláž a rozebrání

Osmimilimetrový plochý vývod vede od zadního okraje měřicí vrstvy bočním výřezem boty do děleného kanálu. V zesílené oblasti u konektoru přidržují pásek dvě modelované elastomerové čelisti. Víko jistí dva šrouby M2. Pevná část kanálu a stojina podpírají původní modul ADC/IMU a jsou kotveny do desky dvěma M2,5. Konec pásku se zasouvá do modelované zásuvky ZIF. Z modulu pokračuje původní chráněná digitální větev a kompenzační smyčka kolem kotníku. Jednotlivé měděné spoje uvnitř vícevrstvého nosiče, typ snímačů, katalogové konektory a minimální povolený poloměr ohybu zůstávají otevřené. [Původní senzorová koncepce](../design/README.md#senzorová-vložka-a-kabeláž-od-chodidla)

Na vybraném objektu **EU47 | ovládání rozebrání** lze změnit parametr **Rozpad** od 0 do 1. V neutrálním stoji se nejprve vysunou boční šroubový čep a šrouby krytu, následuje víko kanálu, uvolnění koncovky ZIF o 4 mm a zvednutí TPU s pevnou patkou o 85 mm. Poslední část zdvihá odpojenou měřicí vrstvu o 42 mm. Pro samotné vyjmutí měkké vložky lze po vytažení patního čepu ponechat samostatnou měřicí vrstvu zapojenou. FPC mění během ukázky tvar modelovým klíčem. Délka a deformace skutečných vodičů ani pohyb západky katalogového ZIF nejsou odměřeny. Přístup rukou závisí na neznámém střihu svršku.

## Digitální kontrola

Měření pracuje s opětovně otevřeným Blenderem. Kontroluje souvislost a uzavřenost sítí studijních dílů, průsečíky jejich povrchů a příslušnost bodů k vnitřku. U vzdáleností počítá bod proti trojúhelníku v obou směrech. Minimum mezi dvěma hranami může být menší než tento číselný odhad. [Strojově čitelná měření všech poloh](../design/mereni/studie-naslapu-eu47-mereni.json)

- Aktivní plochy jsou oddělené. Nejmenší naměřená mezera elektrod je **1,38 mm**. Žádné pole nepřekrývá půdorys pevné patky. Od elektrod k patce, zásuvce a čepu vychází mezera nejméně **3,06 mm**.
- Mezi měkkou TPU vložkou a patní zásuvkou vychází **3,12 mm**, u patní bočnice účelové obuvi k zásuvce nejméně **0,70 mm**. Vůle pod páskem v rovině podešve je nominálně **0,15 mm**. Rozměrová rezerva pro sériovou výrobu a síla sevření měkkých čelistí vyžadují ověření.
- U pevného i odnímatelného dílu kanálu vychází vůle kabelu ve složené poloze přibližně **0,38 mm**. Pružné kontaktní čelisti se kabelu záměrně dotýkají. V devíti polohách rozpadu od 0 do 1 byl nejmenší odečet mezi jazýčkem a zásuvkou **0,40 mm**, mezi páskem a pevnou částí kanálu **0,38 mm**. Šroubový čep se vysune bočně o **34 mm**.
- U kotníku bylo vyhodnoceno všech **pět poloh lišty** a vždy skutečný úhel **−10°, −5°, 0°, +5°, +10°**, celkem 25 konfigurací. K liště, jejímu pouzdru a dvěma částem krytu byla nejmenší odečtená vzdálenost **18,63 mm**, mezi novými díly a dynamickou smyčkou **28,15 mm**. U původního chodidlového kabelu činila **16,30 mm**. Konce chodidlové větve a smyčky v těchto polohách navazují s odchylkou pod 0,002 mm.
- Stav protější strany po znovuotevření souhlasí v neutrální poloze s výchozí sestavou. Otisk pokrývá souřadnice sítí, světové transformace a příznaky viditelnosti **411 objektů X−**. Původní díly X+ zůstávají ve skryté referenční kolekci, protože protější strana používá jejich transformace.

Hlavní soubor má před i po práci SHA-256 `fc02590c1718942b1a1f0edf4ca1b76bdfc56373fd4b540e9644aa4b32f0cf92`. Studie řeší zástavbu. Pro nosnou desku zatím chybí materiálová specifikace, výpočet ohybu při zatížení špičky a měření únosnosti původních dvou kotev. Rozložení tlaků, tvrdost pevné vložky pod patou, dlouhodobý účinek na signály, jízdní dráha vůči zemi a skutečný střih boty čekají na ověření na přípravku.

## Reprodukce

1. Z kořene projektu spusť `blender -b --python-exit-code 1 -P design/skripty/studie-naslapu-eu47.py`. Generátor otevře hlavní soubor jako zdroj a zapíše vedle něj samostatný studijní soubor.
2. Spusť `blender -b design/archiv/studie-naslapu-eu47.blend --python-exit-code 1 -P design/skripty/overit-naslap-eu47.py`. Výstupní JSON obsahuje výsledky geometrie, pohybu i vzorků rozebrání.
3. Použij `blender -b -P design/skripty/nahled-naslap-eu47.py -- <adresar-pro-snimky>` a `python design/skripty/popisky-naslap-eu47.py <adresar-pro-snimky>` pro oba náhledy.
