# EU 47 · Pevná ploška uvnitř obuvi a boční připojení ke kotníku

Studie B v životní velikosti, 11. 12. 2026, strana X+. **Chodidlo stojí na měkké vložce, snímací vrstvě a 2,4mm pevné plošce uvnitř boty.** Ploška má u vnějšího okraje zahnutou stojinu, která vystupuje otevřeným límcem. Dvěma bočními šrouby se spojuje s protikusem na pohyblivé vidlici kotníku. Výchozí fotografie vedla k této interpretaci. Skutečné vnitřní provedení, nosnost a rozměry vyfotografovaného výrobku nejsou doložené.

[Otevřít samostatný Blender](../design/studie/studie-naslapu-eu47-bocni.blend) · [Předchozí a nové provedení](../design/nahledy/studie-naslapu-eu47-bocni.png) · [Boční spoj a vývod u límce](../design/nahledy/studie-naslapu-eu47-bocni-detail.png)

## Prostor pod chodidlem

Nová referenční fotografie od uživatele (`codex-clipboard-c58e2634-43d2-4340-856e-57ba21d43f75.png`) ukazuje pravý i levý díl. Oba mají mělkou tvarovanou vložku s vytaženými okraji a boční kovový díl vystupující u paty ke kotníku. Na horní ploše jsou vidět body spoje. Pro další revizi je to podklad pro tvarování pevné plošky do mělké patní misky a kontrolu levé i pravé zástavby. Z fotografie nelze určit, zda jsou viditelné body šrouby nebo nýty, ani zda a jak jsou zapuštěné. Pokud budou spojovací prvky procházet ploškou, prověřit hladkou kontaktní plochu a jejich polohu vůči tlakovým zónám. Rozměry a materiál z fotografie neodvozujeme.

| Od dna boty nahoru | Rozměr v návrhu | Uložení |
|---|---:|---|
| Pevná nosná ploška | **2,40 mm** v nášlapné části, půdorysná obálka **318 × 110 mm** | Rovná spodní plocha dosedá na referenční dno boty. Při vnějším okraji přechází do stojiny. V ploché části nejsou šrouby. |
| Pružný nosič a aktivní vrstva | **0,30 + 0,34 mm** v aktivních polích | Šest tlakových zón v patě, dvě pod klenbou, pět na přednoží a tři pro prsty. Vývod směřuje nahoru u paty. |
| Vyjímatelná měkká vložka | **2,80–9,32 mm** nad snímací vrstvou | Zachovává délku 316 mm a mediální profil článku 001/47. Dva místní výřezy u vnějšího obvodu uvolňují boční ohyb a kabel. |
| Výška po kontaktní plochu | **5,84–12,36 mm** od plochého dna | Zahrnuje plošku a nominální rovinu měřicí vrstvy. Vrchol příruby leží 54 mm nad dnem mimo nášlapný obrys. |

Dvě pružné západky tvoří s TPU jeden studijní díl. Leží v podélných stanicích 78 a 250 mm od paty. Dřík Ø2,48 mm prochází otvorem Ø3,10 mm v nosiči a Ø3,28 mm v plošce. Hlava Ø3,70 mm zapadne do zahloubení Ø4,36 mm zespodu. Konec je zapuštěn 0,18 mm nad spodní rovinu. Vrstva se tím registruje v obou osách. Západky jsou mimo elektrody, s nejbližší půdorysnou mezerou přibližně **2,15 mm**. Před vyjmutím se v modelu stáhnou na průměr přibližně 2,70 mm. Potřebná vytahovací síla, trvalá deformace a počet výměn zůstávají otevřené. [Výchozí jednodílná vložka](../completation/001_ergonomicka-vlozka/varianty/47/popis.md)

## Boční spoj a pohyb

Z plošky jde zatížení přes ohyb s vnitřním poloměrem **3,2 mm** do stojiny a zesíleného zakončení. Dvě místa spojení v rozteči **16 mm** leží nad pracovním límcem, 17,5 mm od jeho horní hrany k osám šroubů. Modelované šrouby M4 mají osazení Ø4 mm, v protikusu otvory Ø4,25 mm a v zesíleném zakončení vedení Ø4,20 mm. Obě osazení omezují pootočení. Šrouby přitahují čela k sobě a brání vysunutí. Slepá jádra závitů mají záda tlustá 1,0 mm směrem k tělu. V detailu spoje jsou skryté měkké vrstvy.

Modrá vidlice používá původní polohu kotníkové osy, čep Ø8 mm a stavitelnou lištu. Původní ohnuté rameno vedoucí pod botou v aktivní studii vystřídalo krátké rameno vyvedené dopředu k boční stojině. Za patou není nový zámek a pod botou není samostatná nosná deska. Šedá geometrie zobrazuje pouze dno a dvě části svršku s orientačním otevřeným límcem.

## Snímače a výměna

Plochý FPC šířky 8 mm stoupá u vnější paty nad referenční límec a sestupuje ke stávajícímu konektoru ZIF modulu ADC/IMU. Lokální dvoudílné vedení a elastomerové čelisti u konce chrání pásek před hranou límce. Dva M2 jistí víko, další M2 připevňuje patku vodítka k vnější konzole modulu. Od modulu pokračuje dosavadní chráněná digitální větev a kompenzační smyčka kolem kotníku. Střednice pásku měří 77,83 mm. Tečné oblouky mají návrhový poloměr 3,00 mm, na hotové síti nejméně 2,995 mm. Povolený statický a opakovaný ohyb závisí na skladbě skutečného pásku. Individuální měděné spoje uvnitř měřicího nosiče a katalogové provedení zámku ZIF nejsou rozkresleny.

V Blenderu vyber **EU47 | ovládání rozebrání**. Přepínač **Řez obuvi** ovládá šedou obálku. Posuvník **Rozpad** ve stoji ukazuje dostupné díly ve společné servisní ukázce.

1. Z vnější strany vyjmout dva šrouby M4 pro oddělení obuvi od vidlice. Přes měkkou kontaktní plochu se nešroubuje.
2. K výměně výstelky uvolnit dvě pružné západky a zvednout TPU. Senzorový nosič může při samostatné výměně výstelky zůstat připojený.
3. K servisování senzorů otevřít kryt, uvolnit uchycení vodítka a západku konektoru. Po sejmutí TPU má nosič prostor pro posun 4 mm ke středu boty. Nosič, pásek a jeho odlehčení se posunují společně, takže koncovka vyjde ze ZIF. Pak lze měřicí vrstvu a přidruženou část vedení zvednout.
4. V rozloženém zobrazení se objeví samostatná ploška se stojinou a vidlice s protikusem. Volný prostor ruky a nástroje ve svršku konkrétní boty tento návrh neověřuje.

## Rozsah ověření

Kontrola po otevření souboru porovnává trojúhelníkové plochy, uzavřenost sítí, jejich souvislost a stav protější strany. Odhady mezer používají nejbližší vrchol proti trojúhelníku v obou směrech. Mezera mezi dvěma hranami může být menší. Protokol rozlišuje pracovní vůle od zamýšleného kontaktu mezi vrstvami a spojovacími čely. [Výstup měření](../design/mereni/studie-naslapu-eu47-bocni-mereni.json)

- Pro všech pět nastavení délky kotníku a úhly −10°, −5°, 0°, +5°, +10° proběhlo **25 kontrol**. Nejmenší odečet od nového nášlapu k vybraným dílům bérce je **4,04 mm**. Byl nalezen mezi boční stojinou a pouzdrem lišty v nejkratší poloze při −10°. U stávajícího dvojstřižného uložení má vidlice k liště nominálně **0,50 mm**. Smyčka kotníku zůstala v kontrolovaných polohách od zkoumaných nových součástí vzdálená alespoň **29,93 mm** podle stejné metody.
- Ve složené poloze má ploška vůči pracovním bočnicím boty přibližně **1,57 mm mediálně** a **1,78 mm laterálně**. Vývod má od laterálního límce **5,53 mm** a od pevných stěn vlastního vedení přibližně **0,43 mm**. Mezi ochranou vývodu a odlehčeným okrajem TPU jsou **2,20 mm**. Odstup mezi sousedními aktivními poli činí nejméně **1,38 mm**.
- Při šestnácti polohách rozpadu zůstalo mezi odjištěným vodítkem a pracovním límcem nejméně **0,44 mm**. Při odpojení ZIF se senzorový nosič i celé vedení posunou souběžně o **4 mm**. Nejmenší vypočtený odstup kabelu od límce byl **1,53 mm**. Tato malá rezerva vodítka vyžaduje kontrolu s reálným svrškem během výměny. Tření a chování pružných západek je třeba změřit na vzorku.
- Výchozí obuv je syntetická. Studie vyžaduje otevřený boční a patní límec ve správné výšce a potřebný objem pro chodidlo i vnitřní vrstvy. Tlak v místě stojiny, přerozdělení tlaků v TPU, povolený poloměr a životnost konkrétního FPC, tloušťka ponožky, síla potřebná pro západky, únavová pevnost stojiny, únosnost M4 a průhyb plošky pod přednožím vyžadují skutečné díly, návrh materiálů a stolní zkoušky.

V souboru zůstal zachován neutrální otisk 411 objektů X−. Referenční [hlavní model](../design/hlavni-model/osazena-strana.blend) má SHA-256 `fc02590c1718942b1a1f0edf4ca1b76bdfc56373fd4b540e9644aa4b32f0cf92`. [Archiv studie A s patním zámkem](../design/archiv/studie-naslapu-eu47.blend) má SHA-256 `d1eb0c5d16e3cc749ded2de91a85110af1b4ed33a6c1d454af896aa5915006d8`. [Původní dokumentace studie A](studie-naslapu-eu47.md)

### Reprodukce

- `blender -b --python-exit-code 1 -P design/skripty/studie-naslapu-eu47-bocni.py` vytvoří studii B z archivu.
- `blender -b design/studie/studie-naslapu-eu47-bocni.blend --python-exit-code 1 -P design/skripty/overit-naslap-eu47-bocni.py` obnoví měření.
- `blender -b -P design/skripty/nahled-naslap-eu47-bocni.py -- <adresar>` a `python design/skripty/popisky-naslap-eu47-bocni.py <adresar>` připraví celkové pohledy a detail.
