---
name: exoskelet-komponenta
description: Vytvoří nebo aktualizuje jeden fyzický díl exoskeletu a jeho varianty v completation včetně modelu, kótovaného výkresu, materiálu, verze, obrázku zástavby a případné zatěžovací zkoušky.
---

# Komponenta exoskeletu

Otevři kořenové `README.md`, `AGENTS.md` a příslušnou projektovou poznámku. Ověř, zda jde o stolní model XL430 nebo sestavu v životní velikosti. Urči montážní rozhraní a zdroje rozměrů. Kreslení, návrh a úpravy modelů předej GPT‑6.2 Astra, pokud je dostupná. Předej jí výchozí sestavu, rozhraní a požadované varianty. Hlavní model uprav jen tehdy, když úkol zahrnuje integraci.

Komponenta je jeden fyzický kus. Samostatnou výstelku, šroub nebo protikus eviduj pod vlastním ID a propoj odkazy v popisu. Použij `completation/<id_article>_<slug_nazvu_komponenty>`. Při revizi zachovej ID a slug. Pokud ID nebylo zadáno a projekt nemá jiné pravidlo, použij další volné číselné ID. Slug piš malými písmeny bez diakritiky a se spojovníky.

## Podklady

Pro skupinu více artiklů použij samostatný montážní adresář `completation/sestava-<cislo>-<nazev>-<serie>/`, například `completation/sestava-001-kotnik-s08/`. Číslo je samostatné ID sestavy. Název piš jako slug a sérií označ příslušnou konstrukční řadu. Eviduj kusovník s počty, variantami a revizemi, montážní model a součet hmotnosti a ceny. Rozliš naceněné položky, modelové odhady a otevřené náklady. Při přejmenování oprav odkazy i příkazy ke spuštění zdrojových skriptů.

Kořen sestavy obsahuje `README.md` s odkazy na aktuální i předchozí revize. Model, kusovník, náhled či rozpad, příslušné zdroje, ověření a dostupný rozpočet patří do podadresáře konkrétní revize `<major.minor.fix>/`, například `0.1.0/`. Do každé vydané revize přidej `manual.md` s pořadím montáže a demontáže, stranami dílů, montážními rozhraními, spojovacím materiálem a kontrolou po montáži. Neuvedené momenty utažení ani ověření nosnosti nedoplňuj odhadem.

Do každé vydané revize sestavy ulož také `composer.json` a odkaž na něj z rozcestníku. Formát má `schema_version`, `assembly_id`, `assembly`, `version`, `scope`, `total_quantity` a seznam `components`. Každý záznam obsahuje `article_id` jako řetězec se zachovanými úvodními nulami, `name`, `variant`, přesnou konstrukční `version`, `quantity` a relativní cestu `model`. U bilaterální sestavy uveď i počty `right` a `left`. Výrobní revizi `manufacturing_version` uveď, pokud je pro daný díl doložená. Protikusy a referenční geometrie patří do `external_interfaces`; do počtu kusů započítej jen skutečné položky sestavy. Zkontroluj shodu s kusovníkem, součty, unikátní dvojici ID a varianty i dostupnost odkazovaných modelů.

| Soubor | Obsah |
|---|---|
| `popis.md` | ID, varianta, verze `major.minor.fix`, účel, montážní orientace, rozhraní, materiál s důvodem volby, výrobní postup a relevantní omezení. Uveď zdroje rozměrů, odhady a stav ověření. |
| `model.blend` nebo nativní editovatelný CAD | Jeden díl ve skutečném měřítku. Podle výrobního postupu doplň ověřený STEP nebo STL. |
| `vykres.pdf` | Potřebné pohledy a řezy, jednotky, kóty pro výrobu a montáž, ID, varianta, materiál a verze. Neznámé kritické tolerance označ jako otevřené. |
| `umisteni.png` | Pohled na hlavní sestavu s vyznačeným dílem a orientací. Pokud je návrh vložený jen do pracovní kopie, uveď to v popisu. |
| `zatezovy-test.md` | Povinný při požadavku na pevnost, tuhost nebo odolnost. Zapiš zdroj zatížení, scénáře, uchycení, měřené veličiny a kritéria. Rozliš plán, výpočet, simulaci a provedenou zkoušku. Jestliže zkouška dosud neproběhla, označ díl jako neověřený. |

## Verze a varianty

První návrhová verze je typicky `0.1.0`. Zvyš major při nekompatibilním rozhraní, minor při kompatibilní konstrukční změně a fix u opravy dokumentace bez změny fyzického dílu. Dříve vydanou revizi před nahrazením uchovej. ID, varianta a revize musejí souhlasit ve všech podkladech.

Bez variant ulož podklady přímo do adresáře součástky. Pro více variant použij podadresáře `varianty/<id_varianty>/` a společný `README.md` s porovnáním a odkazy. Každá varianta má vlastní verzi a kompletní podklady. Například `varianty/47/` obsahuje vložku pro obuv velikosti 47. Pro úchyt v pase použij například `tvarovane-boky` a `rovne-boky` a zapiš konkrétní rozměry a rozsah usazení.

Před předáním otevři model a ověř jeden fyzický kus, jednotky a shodu kritických kót s výkresem. Zkontroluj čitelnost zástavbového obrázku a rozdíly mezi variantami. Výrobní připravenost přiznej až podle doložených rozměrů, tolerancí a relevantních zkoušek. Ulož rozhodnutí do příslušné projektové poznámky a nový typ podkladu přidej do kořenového rozcestníku.
