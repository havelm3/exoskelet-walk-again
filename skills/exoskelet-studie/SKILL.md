---
name: exoskelet-studie
description: Zakládá a reviduje samostatné studie exoskeletu v case_study. Použij při porovnání dílů, montážních rozhraní, záměn artiklů nebo variant sestavy.
---

# Studie exoskeletu

Otevři kořenové `README.md`, `AGENTS.md` a příslušnou poznámku. Nejdřív vyhledej podobnou studii i její starší výsledky. Rozliš stolní XL430 a provedení v životní velikosti. Kreslení, návrh a úpravy modelů předej GPT‑6.2 Astra, pokud je dostupná.

Použij `case_study/<slug-studie>/` a jeho `README.md` jako rozcestník s cílem, stavem a historií. Ukládej výsledky do `<major.minor.fix>/`. Staré revize zachovej. Starší materiál z jiného adresáře lze zaindexovat přes odkazy bez kopírování. Verzi studie veď nezávisle na revizích komponent. Začni typicky na `0.1.0`, změnu koncepce založ jako major, další variantu nebo konstrukční iteraci jako minor, opravu zápisu bez změny výsledku jako fix.

V každé revizi ulož `README.md` s otázkou, předpoklady, referencemi, výchozí sestavou a odkazem na předchozí revizi. U výchozího Blender souboru zapiš cestu a kontrolní součet. Přidej přehled testovaných konfigurací, včetně ID artiklu, varianty a revize každého vyměněného dílu. Studijní díl bez článku označ názvem a lokálním souborem. Samostatnou sestavu, zdroje, snímek a měření ulož spolu s revizí nebo na ně odkaž.

Při záměně zachovej srovnatelné podmínky, nebo zaznamenej jejich změnu. Zapiš výsledky včetně neúspěšných možností, důvod výběru a otevřené otázky. Při další iteraci zopakuj kontroly dotčené změnou a odkaž na platná starší měření. Rozliš digitální kontrolu, odhad a fyzickou zkoušku. Hlavní model měň až na žádost o převzetí. U samostatné studie ověř, že jeho kontrolní součet zůstal shodný. Aktualizuj rozcestník studie i projektu.
