# Android, sběr senzorů a řízení pohonů

Návrh pro čtyři pohony AKE90-8 s lokálními měniči CubeMars AK80-4830-1C-A4, 10. 12. 2026. Hlavní aplikace běží na vyjímatelném Androidu. Sběrná deska odděluje provoz senzorů od povelů pro motory a na místě hlídá stáří dat, platnost stavu a výpadek komunikace.

## Místní nástroj pro skenování podkladů

Na pracovním počítači je k 11. 12. 2026 nainstalován **Canon IJ Scan Utility 2.0.1.2** v `C:\Program Files (x86)\Canon\IJ Scan Utility`. Současně jsou nainstalovány **Canon Network Scanner Selector EX2 2.1.0.2**, ovladač **Canon GX1000 series 1.05** a Canon Quick Utility Toolbox 2.6.7. Zdroj: místní instalační záznamy Windows v registrech HKLM/HKCU, ověřeno 11. 12. 2026; seznam balíčků Microsoft Store se nepodařilo načíst kvůli odepřenému přístupu, takže kontrola nevylučuje další skenovací aplikaci instalovanou pouze jako AppX/MSIX. Přehled aplikací Windows současně ukázal aktivní zařízení nebo okno řady Canon GX1000.

```mermaid
flowchart LR
  EEG["Muse 2"] -->|BLE| A["Android"]
  A <-->|USB-C, USB CDC| G["Zadní řídicí deska"]
  S["Levá a pravá vložka, IMU, volitelný ToF"] <-->|CAN senzorů| G
  G <-->|CAN pohonů| D["4× CubeMars"]
  D -->|místní U/V/W| M["4× AKE90-8"]
  E["Kabelové STOP"] --> H["Nezávislý obvod zastavení"]
  H --> D
  H --> G
```

Šipka z obvodu zastavení k pohonům značí funkční požadavek. Zvolený měnič nemá v instalačním návodu doložený vstup STO. Provoz na člověku vyžaduje samostatný návrh bezpečného zastavení a opory při poruše, včetně selhání baterie, BMS nebo komunikace. Odpojení momentu v zatíženém postoji může způsobit podklesnutí. [Instalace měniče, str. 5–8](navody/ake90-8-instalace-regulatoru.pdf#page=5)

## Telefon a zadní rozvaděč

[Poloha držáku, konektorů a výsledky kontroly v Blenderu](android-a-rizeni-cad.md)

Android je **USB host**, deska se hlásí jako USB zařízení CDC ACM s jedním datovým rozhraním. Aplikace požádá přes Android UsbManager o přístup a čte datové rámce. Firmware a aplikace mají sdílenou verzi protokolu, časovou značku, pořadí, stav platnosti a definici chování po restartu. Pro první test provozovat telefon z jeho baterie a ověřit datový USB-C kabel na konkrétním telefonu. Pro současné napájení telefonu ověřit zvlášť kombinaci USB host + USB-C PD dock, datovou roli a chování při odpojení. USB VBUS nepropojovat s vlastním zdrojem bez řešení zpětného napájení. [Android USB host](https://developer.android.com/develop/connectivity/usb/host) · [PJRC schéma a oddělení VIN/VUSB](https://www.pjrc.com/teensy/schematic.html)

Kandidát zadní prototypové desky je **Teensy 4.1 + vlastní nosná deska**, dva oddělené CAN transceivery, například ADM3055E (ověřit návrh napájení a EMC), ochrany rozhraní a vstupy pro potvrzení a stav nezávislého obvodu STOP. Logická větev má vlastní jištění a DC/DC; pro napájení elektroniky je kandidát **Traco THN 15-4811WI, 18–75 V → 5 V / 3 A**, se samostatnou regulací pro 3,3V periferie. Výkon telefonu přes PD a proud periferií započítat před výběrem zdroje, aktuální kandidát pokrývá návrhovou větev elektroniky. Z hlavní baterie nevede trakční napětí k telefonu. [Teensy 4.1](https://www.pjrc.com/store/teensy41.html) · [ADM3055E](https://www.analog.com/en/products/ADM3055E.html) · [Traco](https://www.tracopower.com/int/model/thn-15-4811wi)

Telefon je v dosahu na přední části postroje, s obrazovkou čitelnou pro obsluhu a s odpojitelným konektorem s odlehčením tahu. Zástavbová obálka telefonu je návrhově 170 × 85 × 15 mm. Kabel USB vede podél ramenního popruhu do samostatné nízkonapěťové krabičky vzadu. Zadní konektory jsou označené **USB, CAN MOTOR, CAN SENSOR, AUX, STOP**. Fyzicky je odlišit a zajistit, aby trakční konektor nešel zaměnit se signálovým. Prostor krabičky je mimo dráhu vytažení baterie a oddělen od stykače a brzdného odporu. Konečné typy zásuvek a kabelů závisí na zkoušce konektorů i telefonu.

## Periferie a rozhraní

| Zařízení a umístění | Přípoj a doplňková elektronika |
|---|---|
| Muse 2 na hlavě | Vlastní baterie, BLE přímo do Androidu. BrainFlow `MUSE_2_BOARD`; příklad čte EEG 256 Hz a akcelerometr 52 Hz. Android 12+ vyžaduje příslušná oprávnění Bluetooth. Zpracovat ztrátu kontaktu, pohybové artefakty a odpojení. [Android příklad](navody/brainflow-android-muse-readme.md) · [BrainFlow](https://www.brainflow.org/) · [Oprávnění Bluetooth](https://developer.android.com/develop/connectivity/bluetooth/bt-permissions) |
| 2× vložka, 16 tlakových zón na nohu | Krátký odpojitelný přívod od vložky k místní desce v chráněném prostoru bérce. U pasivní rezistivní vložky použít vhodné buzení, měřicí děliče a filtraci, např. 16kanálový ADC **TI ADS7953** přes SPI. Pokud hotová vložka poskytuje digitální data, použít její nativní rozhraní. Dosavadní obrázek vložky neurčuje technologii ani pinout. Místní MCU kandidát STM32G0B1 s transceiverem CAN. [TI](https://www.ti.com/product/ADS7953) · [ST](https://www.st.com/en/microcontrollers-microprocessors/stm32g0b1cb.html) |
| IMU obou chodidel, případně holeně/stehna, IMU pánve | IMU chodidla pevně spojit s dílem, který sleduje chodidlo; krátké SPI/I²C na místní desku dle konkrétního modulu. Pánevní IMU dát na pevnou desku u zadní elektroniky, další segmentové IMU integrovat do nejbližšího uzlu. Kalibrovat orientace a čas. Digitální moduly a jejich 3,3/5 V úrovně ověřit podle typu. |
| Volitelný ToF/LiDAR v místě s výhledem vpřed a k podložce | **VL53L5CX** pro matici 8 × 8 přes krátké I²C; při více na jednom kontroléru oddělené I²C nebo řízené LPn a unikátní adresy. **TFmini Plus** pro jednotlivou vzdálenost, místní 5 V a UART nebo I²C podle nastavení. U vzdálených hlav použít místní řídicí uzel, který data převádí na CAN. Ověřit zorné pole v chůzi, odrazy od krytu i okolní světlo. [ST návod](https://www.st.com/resource/en/user_manual/dm00797144-a-guide-to-using-the-vl53l5cx-multizone-timeofflight-ranging-sensor-with-wide-field-of-view-ultra-lite-driver-uld-stmicroelectronics.pdf) · [Benewake](https://ai.benewake.com/en/resources/technical-documents/tfmini-plus-datasheet/) |
| Čtyři enkodéry kloubů a měniče | Každý motor má vlastní měnič v modelu u motoru, lokální měření přes magnet a krátké U/V/W. Dlouhý spoj řídicí desky k měničům vede po CAN. Ověřit shodný firmware, potvrzování stavu, formát telemetrie, jednotky a chování po ztrátě povelů na skutečné sestavě. [CubeMars kabely](https://www.cubemars.com/product/cables.html) · [Instalační návod](navody/ake90-8-instalace-regulatoru.pdf#page=5) |

První návrh je **motorový CAN 1 Mbit/s klasický CAN** se čtyřmi unikátními ID. Použít průběžnou kroucenou dvojlinku s krátkými odbočkami a zakončením jen na dvou koncích, typicky 120 Ω na každém, ověřit terminaci uvnitř desek. U CubeMars jsou v návodu na 4pin konektoru CAN_L piny 1 a 4 a CAN_H 2 a 3. Před zapojením ověřit orientaci a revizi. **Senzorový CAN** navrhnout jako samostatnou průběžnou linku od jednoho koncového uzlu přes pánev k druhému, s čísly uzlů a vlastními zakončeními. Výchozí test 500 kbit/s klasický CAN; při větším streamu přejít na CAN FD v kompatibilní sestavě nebo posílat předzpracované příznaky. Protože u běžného CAN může mít rámec s hlavičkou kolem 135–160 bitů, dvě nohy × 100 Hz × 8 rámců znamenají přibližně 216–256 kbit/s ještě bez dalších uzlů a opakování. Přenos kompletních ToF map přidávat až po změření rezervy. Na motorové sběrnici by 4 motory × povel i odpověď × 100 Hz × 160 bitů zabraly orientačně 128 kbit/s, avšak skutečný plán rámců určí firmware. Při zkoušce měřit čas odezvy a ztráty pod plným zatížením obou sítí. [CubeMars CAN](navody/ake90-8-instalace-regulatoru.pdf#page=8)

## Povel k pohybu a ověření

[Místní softwarový návod CubeMars AK V3](navody/cubemars-ak-v3-protokol-softwarovy-navod.pdf) · [Datový list ADC](navody/ads7953-datovy-list.pdf) · [Datový list mikrokontroléru senzorového uzlu](navody/stm32g0b1cb-datovy-list.pdf)

Telefon spojuje a zobrazuje data, zaznamenává měření a zadává vyšší cíl, například přípravu k jednomu kroku. Čelenka dodá pouze kandidátní záměr. Pohyb potvrdí oddělené fyzické tlačítko a přechod musí projít kontrolou stavu obou nohou, čerstvosti údajů a povolení obsluhy na místní řídicí desce. Telefon může později počítat trajektorie. Místní deska hlídá dovolené úhly, rychlosti a momenty a zprostředkuje vykonání. Rychlá regulační smyčka patří každému měniči. Firmware Teensy ani datová linka Android sama o sobě nezaručuje bezpečnost. Kabelové STOP musí být nezávislé na aplikaci a běžném CAN, s ručním potvrzením opětovného povolení. Konkrétní řešení stykače, podpory zatíženého kloubu a odvodu brzdné energie se musí ověřit zvlášť.

1. Připojit telefon k desce přes USB a Muse 2 přes BLE. Zaznamenat surové EEG, časování, ztracené vzorky a kandidátní povely. Zkoušet v klidu, při mrkání, mluvení a pohybu, v oddělených tréninkových a testovacích sezeních. Motory fyzicky odpojené. Nepředpokládat, že čelenka spolehlivě rozezná záměr k chůzi.
2. Připojit oba uzly vložek a IMU. Zobrazit tlaky a orientaci, ověřit záměnu levé/pravé a ztrátu jednotlivých uzlů. Přidat volitelný ToF a ověřit datovou rezervu. Otestovat výpadek USB, restart telefonu a rozpojení čelenky.
3. Na nezatíženém přípravku ověřit identitu, směr, nulu, limity, telemetrii a chování při výpadku komunikace nejprve u jedné osy. Potom na přípravku ověřit souběh, jištění, zastavení a opětovné povolení bez automatického pokračování. Bezpečné odstavení při zátěži vyžaduje samostatnou mechanickou a elektrickou validaci.

## Kde pořídit Muse 2

Ověřeno 12. 12. 2026 z veřejných nabídek. [Bloominds ČR](https://www.bloominds.cz/produkt/celenka-muse-2/) uvádí 7 460 Kč s DPH, na objednávku s dodáním 4–6 týdnů. [Půjčovna Bloominds](https://www.bloominds.cz/en/produkt/celenka-muse-2-2/) uvádí 75 Kč za den. Termín a podmínky výpůjčky ověřit u prodejce. [Evropský obchod výrobce](https://eu.choosemuse.com/products/muse-2) nabízí samotnou čelenku za 269,99 EUR. Doručení na konkrétní českou adresu a konečná cena nebyly ověřeny v pokladně. Pro záznam ve studiu je určená samotná Muse 2 přes BrainFlow, předplatné Muse Premium adaptér nevyužívá.

Levnější kandidát z dřívějšího zadání je [položka AliExpress 1005004962556655](https://www.aliexpress.com/item/1005004962556655.html). Uživatel si vybavuje cenu okolo 750 Kč. Dne 12. 12. 2026 se nabídku nepodařilo otevřít ani dohledat podle ID. Aktuální cena, přesný model, dostupnost a přístup k surovému EEG zůstávají neověřené. Počítačové studio má adaptér pro Muse 2. U této položky je nutné nejdřív zjistit, jaké údaje poskytuje a přes jaké rozhraní.

Aktualizace 13. 12. 2026. Bloominds ČR a evropský obchod Muse znovu uvádějí 7 460 Kč (4–6 týdnů na objednávku) a 269,99 EUR. Výpůjčku za dříve uváděných 75 Kč/den se dnes nepodařilo znovu ověřit. Stránku původní položky AliExpress se opět nepodařilo otevřít. Pro první ověření povelů ve virtuálním studiu má Muse 2 připravený adaptér a [BrainFlow popisuje připojení surového EEG do vlastní aplikace na Androidu](https://brainflow.org/2026-09-26-brainflow-android-tutorial/).

Druhá možnost je NeuroSky MindWave Mobile 2. Má jeden čelní EEG kanál se surovými vzorky při 512 Hz a vlastní Android SDK. Cena, dostupnost a doručení do ČR nebyly potvrzeny. Studio pro ni zatím nemá integraci. [RobotShop EU](https://eu.robotshop.com/products/neurosky-mindwave-mobile-2-eeg-sensor-starter-kit) · [Parametry výrobce](https://neurosky.com/neurosky-products/mindwave-headset/) · [Android SDK](https://neurosky.com/app-item/android-developer-tools-4-2/).
