# Holeň P001 od ART005 po koleno · studie 0.1.0

**[Montážní model v Blenderu](../../../completation/sestava-002-holen-s08/sestava.blend) · [čtyři pohledy na rozpad](rozpad.png) · [kusovník s odkazy na jednotlivé články](../../../completation/sestava-002-holen-s08/README.md) · [všech 168 pozic](pozice.md).**

Otázkou bylo, co tvoří oranžově zvýrazněný úsek mezi horním koncem kotníkového pouzdra a pasivním kolenem a co na něm skutečně drží. [Předloha](zadani.png) vyznačuje jeden holenní nosník. Na obrazovém výřezu nelze rozlišit revizi dolního vyosení. Použita byla oboustranná pasivní konfigurace osobní sestavy P001 v aktivní variantě **studie 0.8.0**, protože její pouzdro a svěr už odpovídají vydaným ART005, 011 a 012. V původním samostatném P001 zůstává dřívější průběh holeně. U horního konce nad Z420 mm se zachovává tvar z P001. V 0.8.0 byla dolní objímka posunuta asi o 13,61 mm dopředu a natočena o 9,83°. Zdroj neobsahuje pohon, kotníkové senzory ani nezávislou aretaci stojného kolena. [Výchozí studie](../../patni-misky-eu47/0.8.0/README.md).

## Co je v mechanismu

| Odspodu vzhůru | Fyzická funkce a hranice |
|---|---|
| Horní svěr ART005 | Dole je stávající pouzdro jako referenční díl. Jeho šroub a matice jsou již ART011/012, dolní výsuv vede do předchozí skupiny. |
| ART013 | Nosník s dolním koncem pro svěr a s integrovaným unášečem a pohyblivým prstem dorazu nahoře. Svislá obálka 353,65 mm, na jeho výkrese jsou čtyři skutečné příčné řezy. |
| ART014–022 | Dvě výškové stanice na každé noze. Každá obsahuje dvě mechanické čelisti, dva šrouby dělené objímky, dva přípojné M4, textil a měkkou výstelku, dvě tvarované desky a čtyři šrouby M2. Síla má jít z pásu přes destičku a přípoj do nosníku. |
| ART023–026 | Na koleno jedno IKO CRBF5515ATUU, kružnice unášeče a vnějšího uložení M5 a vnější víko s kružnicí M4. Vnitřní a vnější kroužek a 32 schematických válečků jsou počítány jako jeden nákupní celek. |
| ART027–044 | Tělová clona, patky se šrouby, měkké hrany, rotující překryv, zadní kapsa a její koncové přepážky včetně lepených a pružných mezivrstev. Každý doložený díl má samostatný článek, opakované díly stejného profilu společné ID. |
| Pevný protikus u stehna | Pevné dorazové plochy a nosič vnějšího kroužku jsou součástí ramene na straně stehenního nosníku. V grafice jsou znázorněny řezem původního dílu 82 mm nad osou kolena. Rozsah nových článků na stehno nepokračuje. |

**Podstatná mezera v montážních datech.** Šestnáct pozic M5 a osm M4 na každé koleno má ve skutečném zdroji jen hlavy s vybráním pro klíč. Nové evidenční ART024 a ART026 dokumentují očekávaný účel a dostupný prostor. Před objednáním je nutné vyřešit délku, plný závit, skutečné sedlo a záběr u obou kružnic. U dvou malých šroubů ochranné clony na koleno už model obsahoval zvlášť hlavu i dřík s překrytím 0,01 mm. Pro rozpad byly spojeny do skutečných samostatných šroubů ART030, matice se v těchto místech ve zdroji nevyskytuje. Protikus tvoří patka ART028.

## Výsledky kontroly

- Znovu otevřeno **52 variant pro 32 ID ART013–044**. Každý vlastní díl má jedinou uzavřenou spojenou síť. Nakupované IKO má v jednom evidenčním modelu 34 samostatných uzavřených sítí, které společně představují dodávané ložisko. Ve zdrojové a zveřejněné sestavě se póza změří podle původního pohybu kroužků. Skutečné valení jednotlivých válečků se nesimuluje.
- V nové sestavě je 238 CAD objektů s plochou: 168 montážních pozic, navíc 66 vnitřních částí reprezentace obou ložisek a čtyři referenční díly či řezy. Rozpad se vrací do sestavené polohy, největší ilustrativní odsun činí 153 mm.
- V polohách 0°, 45° a 90° byl největší rozdíl poloh přímo převzatých vrcholů proti skutečnému zdrojovému Blenderu **0,00014 mm**. U nově sjednocených šroubů clony se obálky liší nejvýše o 0,00007 mm. Hlavní, osobní a původní studijní sestavy mají shodné SHA-256 jako před vydáním.
- Na každé straně bylo zkontrolováno po 5° od 0° do 90° osm konkrétních párů ploch. Sedm dvojic zahrnujících nosník, čelní clonu, vratný lem, vnější kroužek, přední lem a rotující překryv nemělo průsečík trojúhelníků. Osmá dvojice, nosník proti pevnému protikusu s dorazy, má kontakt v krajích 0° a 90° a ve vzorkovaných mezilehlých polohách zůstala bez průsečíku. Kontrola neměří kontaktní tlak, vůle po tolerancích, zachycení prstů nebo schopnost nést člověka. P001 o 116 kg přesahuje dřívější návrhovou celkovou hmotnost 110 kg. [Strojově čitelný výsledek](overeni.json).
- Všech 52 jednotlivých PDF výkresů a 52 náhledů patří k příslušným variantám. Rozměry jsou nominální pro zástavbu. Jediným doloženým katalogovým celkem v této skupině je uvedené IKO. Materiály zakázkových dílů jsou pracovními předpoklady. [Hmotnostní a cenový mezisoučet](../../../completation/sestava-002-holen-s08/README.md).

## Reprodukce

První vydání této studie. Výchozí zdroj [S08](../../patni-misky-eu47/0.8.0/prima-holen-p001.blend) má SHA-256 020FF3E2837A8B06E59D93DA7D275E117E60AC356AD4EE3D242389673412C685. [Úplný soupis zdrojových meshů a výměr](data.json) · [výběr viditelné geometrie](rozsah.py) · [generátor](model.py) · [kontrola po otevření](overit.py) · [vykreslení záběrů](nahledy.py) · [kótování a PNG](vykresy.py) · [tvorba dokumentace](dokumentace.py).

Z kořene projektu postupně spustit Blender s argumenty `-b --python-exit-code 1 -P` a skripty v této složce v pořadí `rozsah.py`, `model.py`, `overit.py`, `nahledy.py`. Pak v Pythonu s NumPy, Pillow, ReportLab a pypdf spustit `vykresy.py`, `dokumentace.py`, `kontrola-pdf.py` (vyžaduje Poppler). V rozpadovém Blenderu jsou zachovány jednotlivé ovladače **Rozpad** a **Koleno °**. Lokální zdroj P001 může být potřeba dodat vzhledem k pravidlům verzování osobních modelů.
