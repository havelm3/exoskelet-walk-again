# Vyjímatelný Android, řídicí deska a kabeláž v hlavní sestavě

**Aktuální hlavní model má telefon na pravém pevném rámu.** Ramenní popruhy a jejich kabelová trasa byly vyjmuty. Následující rozměry a měření uchovává archiv. [Aktuální zástavba a ověření](stit-torza.md) · [Archiv s ramenním postrojem](../design/archiv/osazena-strana-pred-stitem.blend)

**Zástavbová studie pro exoskelet v životní velikosti, 10. 12. 2026.** [Hlavní sestava](../design/hlavni-model/osazena-strana.blend) · [Čtyři pohledy na skutečný model](../design/nahledy/android-rizeni.png) · [Elektronika, protokoly a technické zdroje](elektronika-a-rizeni.md).

## Kde hledat jednotlivé přípojky

- Telefon leží na šířku ve vlastním ramenovém držáku pod hrudní přezkou. Zařízení má návrhovou obálku 170 × 85 × 15 mm. Most drží na obou ramenních popruzích. Kloub na horním okraji dovoluje sklopit displej k očím až o 65°. V pracovní poloze je sklon 12°. Model kreslí na pravém okraji telefonu přístupný USB-C a vlastní otvor pro koncovku. Umístění portu a pouzdra se upřesní podle vybraného telefonu.
- Hlavní ovladač obsahuje **Vyklopení displeje °**, **Vyjmout telefon** a **Zobrazit elektroniku pod víky**. Prvních 30 % servisního pohybu uvolní dvě západky o 12 mm a kabelovou koncovku o 15 mm. Ve zbytku se telefon vysune o 90 mm kolmo k displeji. Kryty řídicí desky, dvou kyčelních datových komor a zásoby USB lze odkrýt společně. Konektor i západky jsou samostatné díly. Sekvence předpokládá odpojení uživatelem.
- USB vede od konektoru ohebnou propojkou do pouzdra na pravém ramenním popruhu, přes zadní seřizovací pás do zásobníku a odtud do skříně na pevném pánevním nosiči. Kabelová zásoba má tvar U s poloměrem osy 14 mm. Zadní vyměnitelný pack se vysouvá pod skříní. Mezi horní hranou vyjímaného celku a dolní hranou skříně je ve zkoušených polohách nejméně 26 mm svisle.
- Skříň **110 × 75 × 32 mm** zahrnuje nosnou desku, obálku Teensy 4.1, dvě rozhraní CAN, pánevní IMU, vyhrazený prostor DC/DC s přepážkou a šest spodních portů. Tyrkysová je USB, fialová motorová CAN, zelená senzorová CAN. Další porty přijímají jištěný vstup napájení, zpětnou vazbu nezávislého STOP a přídavné zařízení AUX. Předběžná obálka plošného spoje a poloha konektorů vyžadují výběr konkrétních dílů.
- Motorový kmen prochází přes oba kyčelní měniče k oběma kolenním měničům. Každá kyčel má vlastní pohyblivou vratnou smyčku CAN a odnímatelné víko na přední straně stávající kabelové roviny. Na koleni CAN končí u řídicí desky na stehenní straně. K přesunu výkonu přes osu slouží dříve modelovaný přívod. U všech čtyř měničů CAD obsahuje oddělený nový datový vstup Ø5 mm. Senzorová CAN vede do obou stávajících pánevních rozbočovačů. Dva průchody Ø4,8 mm leží kvůli asymetrii výztuhy na různých souřadnicích. Navazují původní kabely k bércům a vložkám s 16 tlakovými místy a IMU chodidla.
- V pevné distribuční skříni byly doplněny dva vstupy Ø5,2 mm pro jištěnou odbočku a stav STOP. Výkonové DC a motorové fáze zůstávají na původních trasách. Zpětná vazba STOP na desce slouží pro stavovou informaci. Elektrický nezávislý vypínací obvod je popsán v poznámce k řízení. EEG se připojuje k telefonu přes Bluetooth LE. AUX je zakončeno odnímatelnou krytkou pro případnou dálkoměrnou periferii.

## Ověření v otevřené sestavě

| Co bylo změřeno | Výsledek |
|---|---|
| Vyjmutí telefonu | Tři párové pozice těla a rámu, sklon držáku 0 / 32,5 / 65° a pět poloh vysunutí. Celkem 45 kombinací. Vyhodnocení zkontrolovalo zásuvný jazýček, spojitost kabelu na obou koncích, průnik povrchu obálky telefonu s figurínou a hrudními díly postroje. |
| Zadní USB při náklonu trupu 0 / 12 / 23° | Délka proměnného úseku na pásu 71,20 / 145,61 / 216,31 mm. V zásobníku zbývá 201,97 / 127,56 / 56,86 mm. Součet v každé ze tří póz je 273,17 mm. Přední propojka potřebuje podle polohy 85,06 až 94,14 mm. Montáž vyžaduje minimálně tento rozdíl délky navíc v pružném pouzdře. |
| Pohyb obou kyčelních CAN | Konce navazují na pevnou a pohyblivou větev při 0–60° po 5°. Délka modelované osy vychází 122,597–122,603 mm. |
| Sousední díly | Ve stoji, ve dvou fázích vstávání a při ruční poloze kyčle 60° / kolene 90° porovnání trojúhelníků nové zástavby s původními viditelnými sítěmi a křivkami nalezlo pouze vyjmenované montážní kontakty. Zahrnují objímky na popruzích, patky, můstky komor a zakončení u elektroniky měničů. Samostatná kontrola telefonu vůči figuríně pracuje ve třech párových pózách. |
| Původní mechanika | 1023 původních polygonových dílů má proti archivu shodné vrcholy a topologii. Sedm změněných sítí tvoří čtyři vany měničů, dvě senzorová víka a pevná distribuční skříň. Z dřívější studijní sestavy souhlasí 814 testovaných dílů a instancí ve stoji i ohybu, největší souřadnicová odchylka 0,00 mm. |

Zkouška průniků používá povrchové trojúhelníky ve vzorkovaných polohách. Minimální odstup ve všech spojitých pohybech, objemová kontrola rozměrových tolerancí, pohyb paží/rukou, síla potřebná pro vysunutí, přístup v rukavicích a individuální dosah zůstávají k ověření. Před osazením je třeba vybrat skutečný ohebný USB kabel, změřit poloměr a životnost v zásobníku i u závěsu, ověřit úplné délky, usazení chrániček a rozteče jejich příchytek, typy konektorů a zakončení CAN, teplo měničů a elektromagnetickou odolnost. Fyzicky oddělené modelované větve samy neurčují přípustné elektromagnetické odstupy. Změny skříní představují návrh na stolní ověření; výrobní data, těsnost a montáž do konkrétních výrobků vyžadují kontrolu.

## Reprodukce

Z kořene projektu v Blenderu 5.2 lze spustit následující příkazy. První příkaz přegeneruje hlavní model. Zbylé kontrolují znovuotevřený soubor.

```powershell
blender -b design/studie/studie-usazeni-nohy.blend --python-exit-code 1 --python design/skripty/osazena-strana.py
blender -b design/hlavni-model/osazena-strana.blend --python-exit-code 1 --python design/skripty/overit-android-funkce.py
blender -b design/hlavni-model/osazena-strana.blend --python-exit-code 1 --python design/skripty/overit-android-kolize.py
blender -b design/hlavni-model/osazena-strana.blend --python-exit-code 1 --python design/skripty/overit-hlavni-oboustrannou.py
```

[Držák, USB a řídicí skříň](../design/skripty/rizeni_android.py) · [Rozvody sběrnic a rozhraní](../design/skripty/rizeni_sbernice.py) · [Kamera a servisní pohledy](../design/skripty/nahled-android.py) · [Archiv před přidáním elektroniky](../design/archiv/osazena-strana-pred-elektronikou.blend). SHA-256 archivu je `A1019BC0294BE4D68AD64913649DE236B053163DC547AB78536518441CAC5C41`. Zdrojem uvedených rozměrů a výsledků je zde uložená zástavba a kontrolní skripty. Odkazy na výrobce a předběžnou selekci elektroniky jsou v [elektrotechnické poznámce](elektronika-a-rizeni.md).
