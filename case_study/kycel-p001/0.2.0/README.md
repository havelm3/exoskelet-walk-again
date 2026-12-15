# Kyčle P001 · uchycení nosiče a krytů

[Montáž obou stran v Blenderu](../../../completation/sestava-005-kycel-s08/0.2.0/sestava.blend) · [Rozpad a pohled od těla](../../../completation/sestava-005-kycel-s08/0.2.0/rozpad.png) · [Montážní manuál PDF](../../../completation/sestava-005-kycel-s08/0.2.0/manual.pdf) · [Matice všech 104 pozic](matice.md) · [Co je společné s kolenem](srovnani.md).

Dne 11. 12. 2026 jsme přenesli způsob jištění dílů z kolena série S08 do obou pasivních kyčlí osobní sestavy P001. V každé kyčli je 52 fyzických kusů. U 88 ze 104 kusů používáme přesně tentýž katalogový model, variantu i revizi jako u kolena. Změnily se čtyři artikly. Pro obě strany vydáváme šest modelů a kótovaných výkresů. Pravá noha leží v X+, levá v X−. [Kusovník](../../../completation/sestava-005-kycel-s08/0.2.0/kusovnik.md) · [Přesné verze dílů](../../../completation/sestava-005-kycel-s08/0.2.0/composer.json).

## Drobné díly v rozpadu

[Označený rozpad a skutečný řez složeným spojem](drobne-dily-rozpad-a-slozeno.png) · [Identifikace, dosednutí a chybějící profil závitu v patce 028](drobne-dily.md).

## Nosné rozhraní k pánvi

Čtyři pravé šrouby ART047 M4×16 na každé straně procházejí pod hlavou přes 6 mm existujícího pánevního oblouku a 6 mm nosiče ART045 do samostatné ocelové příložky ART046. Rastr 14 × 10 mm se nezměnil. Příložka má rozměr 28 × 20 × 5,50 mm. Přidali jsme 2 mm na tělovou stranu a vytvořili čtyři skutečné pravé šroubovice M4 × 0,70. Geometrické zasunutí je 4,00 mm, tedy 5,71 stoupání včetně okrajových profilů, k protilehlému čelu zbývá 1,50 mm. Hlava Ø7 × 4 mm má imbus AF3 hluboký 2 mm. Pod hlavami a na obou přechodech byl měřen celý stoh ve čtyřech odsazených řezech u každého šroubu. Průchod obou stávajících členů již vyhovuje. [Řezy, průměry průchodů a záznam vysunutí](servis.json).

Znovuotevřená geometrie měla v testovaných profilech nejmenší radiální mezeru závitu 0,065 mm. Při posunu o půl stoupání bez otočení se boky závitů blokují. Odpovídající vyšroubování se stoupáním 0,70 mm na otáčku prošlo digitální kontrolou. Hlava a závit brání oddělení, dotažené kontaktní plochy mají přenášet příčnou sílu a moment třením. Po prokluzu nastává styk dříků s průchody. Na vzorku je třeba určit plný závit, skutečné předpětí, jištění proti povolení, vytržení, skluz a únavu. [Výkres příložky](../../../completation/046_zavitova-prilozka-panevniho-pripoje/revize/0.2.0/vykres.pdf) · [Výkres šroubu](../../../completation/047_sroub-pripoje-panevniho-oblouku-m4/revize/0.2.0/vykres.pdf).

## Ochranné součásti a servis

Čelní clona 048 drží pružný lem 031 na šesti podříznutých hlavách. Komora 034 zachycuje stírací břity 037, těsnění 038 a jedinou patu 042 na konci B. Dvanáct klíčů lemu a deset kořenů měkkých částí bylo ověřeno na skutečných sítích. Pružné vložení, vytržení a deformace klíčů čekají na vzorek. Pánevní nosič drží komoru prostřednictvím čtyř navržených lepených sedel 041/044. Patky clony jsou lepené přes 029, otočný překryv přes 033. Bez odpovídající adheze tyto díly držet nebudou. Na čtrnácti filmech obou kyčlí byly na obou stranách prověřeny plochy. Největší vzdálenost vzorkovaného krajního bodu od sedla byla 0,050 mm u 041. [Měření obou ploch filmů a řezů zámky](overeni.json).

U první přenesené verze komory narazil koncový lem do 045 při prvních 0,12 mm servisního vysunutí. Místní úleva lemu na R60,70 mm na obou koncích uvolnila dráhu a ponechala plochy pro lepení. Tři servisní zkoušky na každé straně prošly bez nalezeného průniku v deseti vzdálenostech 0,12 až 32 mm směrem k tělu. Zkoušely se příložka po vyjmutí čtyř 047, čelo s lemem po vyjmutí 030 a zadní komora až po rozebrání a odloučení filmů. Zkouší se samotný modul na odstrojeném přípravku. Mezery na celém těle a sousední původní kabeláži tato kontrola nepokrývá. [Přesná posloupnost a vektory](servis.json).

## Rozsah digitálního ověření

- Uložený Blender byl znovu otevřen v sestavené poloze. Ovladače výchozího stavu mají **Rozpad = 0** a **Kyčel ° = 0**. Při rozpadu do krajní polohy jsou ovladače funkční. Každý ze šesti vydaných katalogových modelů byl samostatně otevřen a ověřen jako jediná souvislá uzavřená síť s odpovídajícími rozměry.
- Dvě kyčle, úhly 0–60° po 5°, celkem 13 390 párových kontrol pohyblivých proti pevným součástem. Čtyři dotyky patřily integrálnímu stehennímu prstu a nosným dorazům při 0° a 60°. Nejmenší odstup obálek pravé a levé oblasti ve směru X byl 452 mm. Test pohybu používá průsečíky trojúhelníků a kontrolu transformací v uvedených polohách. Souvislou dráhu mezi vzorky, deformaci, otlaky a ochranu proti skřípnutí je nutné zkoušet na fyzickém přípravku.
- Pro 60 montážních hlav na obou stranách prošlo směrové těleso nástroje dlouhé 30 mm v příslušném servisním kroku. Po každé demontáži se předepsané vyměnitelné filmy obnovují. Reálné obálky rukojeti, ruky a přesné utahovací momenty jsou mimo tuto zkoušku.
- Původní osobní sestava P001 pro uživatele 116 kg a hlavní model mají původní kontrolní součty. Zástavbový model neprokazuje únosnost 116 kg; schválení lepidel, tělesných mezer a všech nosných částí vyžaduje zkoušky bez člověka. [Kontrolní součty a strojové výsledky](overeni.json).

## Reprodukce

Z kořene projektu spusť v Blenderu 5.2 na pozadí v tomto pořadí skripty v této složce. Použij přepínače `-b --python-exit-code 1 -P` a cestu ke skriptu.

1. [upravit.py](upravit.py) vytvoří 005/0.2.0 a šest samostatných CAD dílů z montáže 005/0.1.0 a kolena 002/0.5.0. [zavit.py](zavit.py) generuje společný pravý profil příložky a šroubu.
2. [overit.py](overit.py) a [servis.py](servis.py) kontrolují přímo uloženou sestavu, montážní plochy, dostupnost nástroje a servisní dráhy. [nahled.py](nahled.py) vykreslí sestavené a rozložené pozice do pracovní složky.
3. Běžným Pythonem s NumPy, Pillow a reportlab spusť [publikovat.py](publikovat.py), [matice.py](matice.py) a [manual-pdf.py](manual-pdf.py). Poslední skript použije pypdf a Poppler pro kontrolu vyrenderovaných stran. [overit-vydani.py](overit-vydani.py) ověří pozice, verze, odkazy, PDF a kontrolní součty.
