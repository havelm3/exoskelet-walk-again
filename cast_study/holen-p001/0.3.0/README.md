# ART026 · Šrouby víka kolena M4 × 8 · studie 0.3.0

[Otevřít montáž 0.3.0](../../../completation/sestava-002-holen-s08/0.3.0/sestava.blend) · [rozpad](rozpad.png) · [model a výkres ART026](../../../completation/026_upevneni-vnejsiho-pasivniho-vika-m4/README.md) · [úplný kusovník](../../../completation/sestava-002-holen-s08/README.md) · [předchozí studie M5](../0.2.0/README.md).

Na obou kolenou P001 / S08 jsme proměřili 16 existujících pozic ART026 na Ø73,5. Starší revize 0.1.0 evidovala pouze hlavu. Nová společná varianta šroubu 0.2.0 je **ISO 4762 M4 × 8, M4 × 0,7**. Osazuje se od tělové strany přes pevný nosič do vnějšího víka ART025. Pro obě nohy je použit stejný pravotočivý šroub po tuhém otočení. Zdrojová montáž 0.2.0 má SHA-256 F9FB2DEACD3923A7806992530477F9CD5CD310EB931E0349EAA72237DC9A4E47.

| Veličina | Modelová hodnota |
|---|---:|
| Místní čelo pevného nosiče / sedlo hlavy, měřeno od osové referenční roviny směrem od těla | 33,0 / 35,5 mm |
| Otvor pro hlavu / průchod dříku | Ø7,5 / Ø4,5 mm |
| Hlava Ø7 × 4 v zahloubení hloubky 2,5 | přesah 1,5 mm k ložisku |
| Pevný nosič pod hlavou | 3,5 mm |
| Víko s průchozím pilotem Ø3,3 pro M4, obě čela | 39,0–44,0 mm |
| Špička šroubu / zasunutí do víka / rezerva k vnějšímu čelu | 43,5 / 4,5 / 0,5 mm |

Řez prochází skutečnou sítí nosiče a víka; osový paprsek projde pilotem Ø3,3 ven z víka. V původní kartě ART026 bylo mylně uvedeno slepé dno. Na rozdíl od slepého závitu není potřeba rezervovat místo pro závitník u dna. Uvedená rezerva 0,5 mm chrání před vyčníváním špičky a vyžaduje toleranční ověření. Všechny pozice byly proměřeny i 12 radiálními paprsky v šesti osových rovinách. Kvůli polygonálním plochám vycházejí průřezy v řádu setin mm pod jmenovitou hodnotou. [Řezy 16 otvorů](rastr.json) · [kótovaný řez](../../../completation/026_upevneni-vnejsiho-pasivniho-vika-m4/vykres.pdf).

**Volba délky.** M4×6 by dosáhl 2,5 mm do víka. M4×10 by po sestavení vyčníval 1,5 mm z vnějšího čela. M4×8 ponechá 0,5 mm pod čelem bez změny geometrie víka nebo nosiče. Zasunutí 4,5 mm zahrnuje náběh šroubu a sražení závitové díry. Například při rezervě jednoho stoupání 0,7 mm za sražení vstupu a dalšího 0,7 mm za náběh šroubu zbývá 3,1 mm překrytí plných profilů, zhruba 4,4 otáčky. Toto je modelová tolerance k prověření. Skutečná délka plně zabírajícího závitu vyžaduje proměření vzorku, výrobního procesu a účinných průměrů. Těsnění, podložka ani vložka nejsou v modelovém stohu.

**Přístup a pohyb.** Po znovuotevření Blenderu potvrdila kontrola jeden uzavřený spojený díl v článku a všech 16 původních sedel. Kolena se zkontrolovala v 19 polohách od 0° do 90° po 5°, celkem 304 poloh šroubu a 304 kandidátních dvojic s ostatními díly bez neočekávaného průniku. Vlastní hladký pilot a nosič byly kontrolovány zvlášť proti skutečným řezům. Přístupová osa klíče se ve všech 16 případech setká s vnitřním kroužkem IKO **2,5 mm před ústím imbusu**. Nejprve připevnit víko k nosiči a až pak osadit ložisko. V plně sestaveném kolenu vyžaduje servis demontáž ložiskové sestavy. Ověřen je první blokující díl, šířka reálného klíče a další kroky vyžadují montáž na přípravku. Hlava má k celému rozsahu ložiska osovou vůli nejméně 2,5 mm ve všech měřených polohách. [Výsledek ověření](overeni.json).

V montáži je upraven pouze artikl ART026 a směr jeho názorného rozložení směrem k tělu o 153 mm. Geometrie původních **222 ostatních sítí**, včetně všech 32 šroubů M5, byla porovnána po vrcholech a trojúhelnících ve výchozí pozici. Hlavní, osobní a zdrojové modely mají shodné kontrolní součty. Pohyb rozpadu ukazuje vazby. Pro skutečnou montáž je určující uvedené pořadí. Použitá ocel šroubu 12.9 a EN AW-6082-T6 pro víko jsou konstrukční předpoklady. Předpětí, únosnost, těsnost a cyklická odolnost nebyly zkoušeny. [Plán zkoušky na přípravku](../../../completation/026_upevneni-vnejsiho-pasivniho-vika-m4/zatezovy-test.md).

**Reprodukce.** Od kořene projektu postupně spustit Blender 5.2 s parametry `-b --python-exit-code 1 -P` a s cestami k souborům [mereni.py](mereni.py), [osadit.py](osadit.py), [overit.py](overit.py) a [nahled.py](nahled.py). V běžném Pythonu s ReportLabem, Pillow, NumPy a pypdf spustit [vykres.py](vykres.py). Nástroj pdftoppm vyrenderuje PDF pro vizuální kontrolu. Datum ověření 11. 12. 2026. [Rozměry šroubu](../../../completation/026_upevneni-vnejsiho-pasivniho-vika-m4/popis.md).
