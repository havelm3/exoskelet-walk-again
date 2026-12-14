---
name: exoskelet-vyroba-komponenty
description: Posoudí nákup nebo výrobu konkrétního dílu exoskeletu, porovná dostupnost, cenu a konečnou hmotnost, navrhne kompatibilní odlehčení a uloží výrobní podklady do manufactory.
---

# Výroba komponenty exoskeletu

Otevři kořenové `README.md`, `AGENTS.md` a podklady konkrétního dílu v `completation/<id_article>_<slug_nazvu_komponenty>`. Zapiš výchozí variantu, verzi, model, zástavbu, materiál a známé požadavky na zatížení. Pokud výchozí díl chybí, použij [skill komponenty](../exoskelet-komponenta/SKILL.md). Úpravy geometrie, návrh a kreslení předej GPT‑6.2 Astra, pokud je dostupná.

## Nákup a výroba

- Hledej hotový průmyslový díl podle rozhraní a požadovaných vlastností. Upřednostni ČR a Evropu, potom Čínu. Nabídky z USA a Latinské Ameriky vynech. Ověř přesné katalogové číslo, výkres, cenu a měnu, dostupnost, dopravu do ČR, dodací lhůtu a minimální množství. Uveď datum a přímý odkaz na nabídku nebo výrobce. Odděl ověřenou cenu od odhadu či poptávky. Do porovnání zahrň dopravu, daň, clo podle potřeby a případné nutné dokončení. Rozměrovou kompatibilitu ověř podle konkrétní varianty.
- Porovnej smysluplné výrobní postupy pro daný tvar a počet kusů. Zvaž tisk, laserový výpal s následným ohybem, obrábění nebo využití polotovaru. U plechu posuď přístup nástroje, poloměr a pořadí ohybů, přídavek a polohu otvorů u ohybů. Výpalek a ohybový výkres označ jako ověřené až po potvrzení rozvinu pro konkrétní materiál, tloušťku a nástroj.
- Je-li díl vhodný k tisku, dodej model připravený k tisku ve skutečném měřítku, například 3MF nebo STL s uvedenými jednotkami. Ověř uzavřenou síť, průchod slicerem, orientaci, podpěry a kritické stěny. Zapiš materiál, podmínky tisku a případné dokončení. U funkčních dílů posuď vliv směru vrstev a výrobních tolerancí.
- Pokud je hmotnost významná, navrhni odlehčení mimo funkční plochy a místa přenosu sil. U nosných dílů posuď kapsy, dutiny či změnu průřezu podle zatížení, tuhosti, únavy a výrobní proveditelnosti. Zaznamenej původní a výslednou hmotnost za stejných předpokladů, materiál, hustotu a způsob zjištění. Odliš odhad z CAD či sliceru od vážení hotového kusu.
- Porovnej **konečnou hmotnost, celkovou cenu za kus, dostupnost a míru ověření** pro jednoznačně uvedené množství. Zahrň materiál, zmetkovost pokud je známá, seřízení, výrobu a dokončení. Doporuč nejvhodnější cestu a uveď hlavní důvod a podmínku, která by výběr změnila. Nabídky pouze zkoumej, objednávku ani poptávku neposílej bez autorizace.

## Kompatibilita a revize

Ověř přímou záměnnost s původním dílem v sestavě. Porovnej montážní plochy, osy, otvory a závity, sousední díly, funkční obálku v pohybu, servisní přístup i tolerance a vlastnosti důležité pro funkci. Odchylku vyžadující změnu jiného dílu nebo montážního rozhraní označ jako návrh změny původní komponenty. Nosnou výrobní variantu nepovažuj za ověřenou bez odpovídajícího ověření pro výslednou geometrii, materiál a výrobní proces.

Výrobní verze je `major.minor.fix.industry`. První tři čísla musejí přesně odpovídat zdrojovému dílu a jeho variantě. Čtvrtá část je samostatná číselná revize výroby. Začni hodnotou `1` a zvyšuj ji při změně výrobních podkladů nad stejným základem. Při změně zdrojové verze kompatibilitu ověř znovu a pro nový základ začni od `1`. Například variantě 47 ve verzi `1.2.3` odpovídá první výrobní revize `1.2.3.1`.

## Výstupy

Pod adresářem článku založ `manufactory/`. Výstupy ulož do `manufactory/<vyrobni_verze>/`, u článku s variantami do `manufactory/varianty/<id_varianty>/<vyrobni_verze>/`. Starší revize zachovej a z popisu článku nebo jeho rozcestníku odkaž na platný výstup.

- `posouzeni.md` obsahuje identifikaci zdroje, tabulku možností, odkazy a datum ověření, doporučení, konečnou hmotnost a cenu, závěr o záměnnosti a otevřené zkoušky.
- Pro doporučenou výrobu přidej editovatelný výrobní model a potřebný kótovaný výkres. Podle technologie ulož ověřený tiskový export nebo DXF rozvin a ohybový výkres. Pro doporučený nákup ulož odkaz, objednací kód a dostupný výrobní výkres nebo datový list.
- Připoj stav ověření pevnosti, tuhosti nebo odolnosti, pokud je pro díl relevantní. Uveď, které existující zkoušky se vztahují i na výrobní provedení a co je nutné zopakovat. Před předáním ověř, že se výrobní soubory otevřou a nesou správné ID, variantu a výrobní verzi.
