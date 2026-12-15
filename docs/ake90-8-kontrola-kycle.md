# Dosednutí a otáčení adaptéru AKE90-8 na kyčli X+

**Oprava z 9. 12. 2026.** Na kyčli i koleni X+ je nyní šest hlav M5 zapuštěno do adaptéru. K přilehlé spojce mají **1,00 mm jmenovité axiální vůle**. Šest průchozích otvorů Ø5,5 i zahloubení Ø9 × 6 mm mají fázi +0,707311571° v rovině X/Z podle originálního STEP. Při montáži se M5 dotahují axiálně od vnějšího čela před nasazením samostatné spojky. Pevnost, závitové zapojení, výroba a připevnění samotné spojky vyžadují další ověření.

Kontrola se týká kyčle X+ v [osazeném modelu v životní velikosti](../design/hlavni-model/osazena-strana.blend). Souřadnice jsou v mm v lokální soustavě CubeMars. Osa otáčení je Y a záporné Y směřuje ven ke spojce. Pro motor jsem použil [originální STEP CubeMars](../docs/navody/ake90-8-pohon-step.zip). V Blenderu jsem otevřel uloženou sestavu, převedl vrcholy adaptéru, příruby a spojky do souřadnic kyčle a změřil jejich obálky.

## Čelo výstupu a otvory

V sestaveném STEP má výstup (třetí solid v pořadí průchodu Open CASCADE) v rovině **Y = −11,00 mm** rovinné mezikruží **Ø23 až Ø52 mm**. Plochu přerušuje šest kruhových ústí Ø5,05 a tři Ø4. Její čistá plocha podle `BRepGProp.SurfaceProperties` činí **1 550,36 mm²**. Vnější poloměr adaptéru je 27 mm a přibližně 1 mm vnějšího okraje přesahuje dosedací čelo. Na straně skříně má pevné čelo v Y = −10,00 mm vnitřní Ø66 a vnější Ø81 mm. Rozdíl axiálních úrovní čel je 1,00 mm.

Z čelních polygonů skutečného Blender adaptéru jsem vybral sedm uzavřených obrysů v rovině Y = −11 mm. V Open CASCADE jsem z nich vytvořil rovinnou plochu s šesti otvory a vypočetl její průnik s čelem výstupu operací `BRepAlgoAPI_Common`. Po srovnání otvorů vychází překryv **1 528,09 mm²**, asi 98,6 % dostupného čela motoru. Před opravou činil 1 527,89 mm². Skutečné rozložení tlaku závisí na rovinnosti, dotažení a deformacích.

Ve výchozí poloze STEP je střed prvního otvoru na rozteči Ø40 v (X, Z) = (19,998476; 0,246892) mm. Původní Blender model používal (20; 0) mm. Nový rastr přebírá úhlovou polohu ze sestaveného STEP, další otvory následují po 60°. Funkci tří otvorů Ø4 a způsob přesného vystředění potvrdit podle podkladů výrobce.

V lokální soustavě CAD leží vnější čelo adaptéru na Y = −26 mm, sedla hlav M5 na Y = −20 mm a vnější plocha každé hlavy na Y = −25 mm. Za sedlem zůstává 9 mm materiálu k čelu motoru. Mezi zahloubením a obvodem kotouče zbývá jmenovitě 2,5 mm materiálu. Mezi hlavou Ø8,5 a válcovou stěnou zahloubení Ø9 je radiálně 0,25 mm. Pro zobrazenou variantu jsou předpokládány šrouby bez podložek.

## Vůle po celém otočení

Model nyní zobrazuje samostatné hlavy s vnitřním šestihranem, u pevného rastru M4 Ø7 × 4 mm a u pohyblivého M5 Ø8,5 × 5 mm. Dříky a závity budou vycházet z volby délky šroubu a použitelné hloubky závitu v pohonu. [Rozměrový list Bossard](navody/bossard-bn3-iso4762.pdf)

| Dvojice | Výsledek při souosém otáčení |
|---|---|
| Kotouč adaptéru a pevná příruba | Nominální radiální vůle **3,00 mm** z (60 − 54) / 2. Konzervativní mez pro 96boké sítě v Blenderu je **2,98 mm**, vypočtená jako 30 cos(π/96) − 27. |
| Kotouč a nejbližší hrana pevné hlavy M4 | Radiálně **6,25 mm** z 36,75 − 3,5 − 27. |
| Stehenní spojka a čelo pevné příruby kyčle | V rozsahu poloměru příruby axiálně **11 mm** mezi Y = −26 a −15. |
| Stehenní spojka a pevné hlavy M4 kyčle | V rozsahu hlav axiálně **7 mm** mezi Y = −26 a −19. |
| Pohyblivé hlavy M5 a pevná příruba | Axiálně nejméně **5 mm** mezi Y = −20 a −15. |
| Pohyblivé hlavy M5 a přilehlá spojka | **1 mm** mezi Y = −25 a −26. Hlavy a spojka se otáčejí společně. |

Tyto meze vyplývají z poloměrů a axiálních intervalů. Platí spojitě pro 0–360° při zachované souososti. Přesah šroubů do motoru, házení, výrobní tolerance, průhyby při zatížení a ostatní části exoskeletu tato lokální zkouška nepokrývá.

## Původní kolize před opravou

Spojka v sestavě zabírá **X −16 až +16, Y −34 až −26, Z −144 až 0 mm**. V původní variantě bez zahloubení by hlavy na čele adaptéru obsadily **Y −31 až −26 mm**. Průnik jsem ověřil booleovskou operací Open CASCADE mezi každou válcovou obálkou a kvádrem spojky. Při fázi děr z originálního STEP vyšly tyto skupiny.

| Poloha středu v X/Z | Průnik s obálkou spojky |
|---|---|
| Dvě spodní hlavy poblíž (±10; −17,3) mm | Celá válcová obálka obou hlav zasahuje do spojky v hloubce **5 mm**. |
| Dvě boční hlavy poblíž (±20; 0) mm | Malý průnik hranou obálky. Přesah hlavy přes boční hranu spojky dosahuje přibližně **0,25 mm**. Přesný lokální tvar závisí na provedení hlavy. |
| Dvě horní hlavy poblíž (±10; +17,3) mm | Bez průniku. |

## Opakování kontroly

V Blenderu 5.2 spustit [ověřovací skript](../design/skripty/overit-zahloubeni-ake90-8.py) nad uloženým [modelem osazené strany](../design/hlavni-model/osazena-strana.blend). U obou os skript porovnává středy hlav s šesti středy otvorů naměřenými v sestaveném STEP, paprsky ověřuje průchozí vrtání i úroveň sedla ve čtyřech směrech a z vrcholů sítě hlavy a spojky ověřuje mezeru 1 mm. Po regeneraci byly navíc porovnány vrcholy, trojúhelníky, polohy a viditelnost referenčních objektů strany X− s předchozí verzí. Porovnání na snímku 1 vyšlo shodně.

Po zapracování plynulého stehenního přechodu kontrola měří vůli spojky u oběžné oblasti hlav. Spodní konec stejného dílu nyní zahrnuje pevnou kolenní přírubu. Kontrola ověřuje její průchozí rastr M4, roviny −10 a −15 mm a volný střed pro kotouč adaptéru Ø54. Výstupní sestava kolene, holenní profil a vizuální reference X− vyšly při porovnání s předchozí verzí shodně. [Podoba plynulého dílu](../design/nahledy/stehno-plynuly-prechod.png).

Po navazující úpravě vede od pohyblivého výstupu kolene samostatná plynulá holenní spojka. V lokální oblasti hlav M5 zůstává mezi Y = −25 a −26 mm jmenovitá vůle 1 mm. Po otevření přegenerovaného modelu prošla stejná kontrola obou os a všechny zkoušky předchozí stehenní spojky. [Boční pohled na holenní spojku](../design/nahledy/holen-plynuly-prechod.png).
