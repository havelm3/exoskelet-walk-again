---
name: exoskelet-kompletace
description: Sestaví a verzovaně zdokumentuje celý set exoskeletu v product podle měr, funkčních potřeb a dostupných variant artiklů. Použij při konfiguraci kompletní sestavy pro konkrétní profil.
---

# Kompletace setu exoskeletu

Otevři kořenové `README.md`, `AGENTS.md`, dokumentaci hlavní sestavy a související studie. Rozliš stolní XL430 a provedení v životní velikosti. U druhého ber projektové hodnoty 75 kg uživatel a 110 kg celková hmotnost jako návrhovou referenci. Návrh a Blender předej GPT‑6.2 Astra, pokud je dostupná.

## Vstupní profil

Nejdřív převezmi již známé údaje. Chybějící údaje potřebné pro výběr dílů si vyžádej v jedné skupině. Každý údaj označ jako změřený, sdělený odborníkem, odhad nebo nezjištěný. Zapiš jednotku, měřicí body, polohu těla a levé i pravé hodnoty tam, kde se mohou lišit.

| Oblast | Údaje |
|---|---|
| Postava | Celková výška a hmotnost, konfekční velikost nebo popis proporcí, šířka pánve a délka trupu k plánované horní opoře. |
| Obuv | Velikost boty EU a model obuvi, délka a šířka obou chodidel nebo vyjmutých stélek, výška a volný prostor u límce pro konstrukční vývod. |
| Osy a segmenty | Výška středu kolene a kyčelního kloubu od stejné opěrné roviny na obou stranách. Podle dostupnosti také délka kyčel–koleno a koleno–kotník mezi středy. Uveď, pokud jde o měření vsedě či vleže. Nemíchej hodnoty z různých poloh bez popisu. |
| Pásy a opory | Obvod pasu, boků a hrudníku nebo přes poprsí, vždy s výškou měření. Doplň obvody stehen a lýtek v polohách manžet. Údaj o pohlaví zaznamenej, pokud ho osoba poskytne a je relevantní pro volbu varianty. Geometrii vyber podle skutečných proporcí, například tvarované nebo rovnější boky. |
| Funkční požadavky | Úroveň postižení míchy nebo segment páteře, míra postižení podle sdělení odborníka, pokud je známá. Samostatně zapiš potřebnou oporu trupu, známý rozsah pohybu, ovládání rukama a předpokládanou pomoc při nasazení nebo přesunu. Z úrovně postižení neodvozuj zachovanou funkci ani způsobilost k použití. |

V sestavě a dokumentaci používej ID profilu. Jméno použij pro slug adresáře podle pravidla níže. Ukládej pouze míry a funkční omezení potřebná pro konstrukci. U neznámých údajů připrav předběžnou konfiguraci a označ rozhodnutí, která na nich závisejí.

## Výběr, ověření a balíček

Pro každý konstrukční, elektrický a spojovací díl vyber artikl, variantu, stranu, množství, konstrukční i případnou výrobní revizi. Ověř kompatibilitu v hlavní sestavě nebo ve studii a zapiš mezery v kusovníku. Pokud chybí vhodný díl nebo výrobní verze, odkaž na odpovídající [skill komponenty](../exoskelet-komponenta/SKILL.md), [výrobní skill](../exoskelet-vyroba-komponenty/SKILL.md) nebo [skill studie](../exoskelet-studie/SKILL.md). Zástavbové schválení nerozšiřuj na ověření únosnosti nebo vhodnosti pro použití člověkem.

Ulož set do `product/<slug-jmena>-<verze-produktu>/`, například `product/michal-havelec-0.1.0/`. Slug odvoď z poskytnutého jména malými písmeny bez diakritiky a s pomlčkami mezi slovy. Pokud jméno chybí, vyžádej si jméno nebo zvolený slug. Pro další verze stejné osoby zachovej slug a změň číslo verze. Verze produktu je společná pro celý set a nezávislá na verzích artiklů. Major použij při nekompatibilní změně sestavy, minor při nové konfiguraci nebo změně dílů v kompatibilním rozhraní a fix při opravě dokumentace. Každou novou konfiguraci explicitně přiřaď k ID profilu. Starší složku zachovej.

| Soubor | Obsah |
|---|---|
| `README.md` | Účel, anonymní profil, verze produktu, stav, výchozí sestava a odkazy na výstupy a předchozí verzi. |
| `profil.md` | Rozměry, funkční požadavky, původ údajů, měřicí podmínky a neznámé položky. |
| `kusovnik.md` | Artikl, varianta, strana, počet, revize, zdroj a stav každé položky. Součet hmotnosti a ceny s uvedením položek bez údajů. |
| `sestava.blend`, `umisteni.png` | Uložená konfigurace setu a přehledné pohledy na nastavení a uchycení. Hlavní projektový Blender uprav pouze na výslovnou žádost. |
| `overeni.md` | Osy kloubů, rozsahy a dorazy, kolize a vůle, nasazení a vyjmutí, opory a pásy, přístup k baterii, kabely, zastavení a chování při výpadku. Odděl měření CAD, zkoušku na přípravku a odborné posouzení použití. |

Před předáním otevři sestavu, zkontroluj shodu kusovníku a odkazů a vyznač chybějící ověření. V kořenovém rozcestníku použij jako popisek konfigurace ID profilu nebo verzi a odkaž na její adresář.
