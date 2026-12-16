# Kompatibilita artiklů

Každý artikl má v kořeni adresáře `compatibility.json`. Soubor obsahuje `schema_version` (aktuálně `1`), vlastní `article_id` a pole `compatible_with`. Prázdné pole znamená, že kompatibilita zatím není evidovaná. Kusovník konkrétní sestavy zůstává v jejím `composer.json`.

Každá položka v poli popisuje jednu dvojici rozhraní. Následující příklad používá smyšlené artikly.

```json
{
  "schema_version": 1,
  "article_id": "998",
  "compatible_with": [
    {
      "version": "0.2.0",
      "variant": null,
      "article_id": "999",
      "target_variant": "prava",
      "min_version": "0.3.0",
      "before_version": "0.4.0",
      "interface": "Boční montážní rozhraní",
      "evidence": "Odkaz na výkres nebo protokol ověření"
    }
  ]
}
```

- `version` určuje přesnou konstrukční verzi vlastního artiklu. ID obou artiklů jsou řetězce se zachovanými úvodními nulami.
- `variant` a `target_variant` jsou názvy příslušných variant. Hodnotu `null` použij u artiklu bez variant.
- `min_version` je první zahrnutá verze protikusu. Volitelné `before_version` je první vyloučená verze. Horní mez vynech jen tehdy, pokud je otevřený rozsah záměrný. Pro jedinou doloženou verzi `0.3.0` nastav `min_version` na `0.3.0` a `before_version` na `0.3.1`.
- `interface` pojmenovává spoj a `evidence` uvádí zdroj a rozsah ověření. Uveď, pokud šlo pouze o kontrolu geometrie v CAD. Při evidenci stejného spoje z obou stran udržuj záznamy ve shodě.

Evidence byla založena 15. 12. 2026 z adresářů katalogu. Počáteční soubory mají prázdné seznamy. Záznam o montážním rozhraní sám o sobě nedokládá nosnost celku.

## Návaznosti podle konfigurace

Pole `dependencies` eviduje artikly, které lze ke komponentě přidat nebo které daná konfigurace vyžaduje. Prázdné či chybějící pole znamená, že návaznosti zatím nejsou evidované. Formát zůstává ve verzi 1 a starší soubory lze číst stejným způsobem.

[Ukázkový soubor](compatibility.example.json) obsahuje tři smyšlené návaznosti: volitelný motor pro poháněné provedení, povinnou výstelku pro polstrovanou manžetu v prostředí s vlhkostí a volitelný kryt bez podmínky.

- `when` je volitelný objekt. Jeho klíče a hodnoty odpovídají parametrům sestavy. Podmínka platí, když všechny uvedené parametry existují a mají přesně uvedené hodnoty. Hodnotou může být řetězec, číslo nebo boolean. Vynechaný či prázdný objekt znamená návaznost bez podmínky.
- `required` určuje, zda je položka povinná v konfiguraci, pro kterou návaznost platí. Hodnota `false` ji ponechá volitelnou.

- ID, verze, varianty a podklady k ověření mají stejný význam jako v `compatible_with`. Zvolený artikl zapiš do `composer.json` konkrétní sestavy s přesnou verzí a počtem kusů.

Pole bylo doplněno do katalogu 15. 12. 2026. Zatím slouží k evidenci pro návrh sestav. Automatická kontrola návazností v konfigurátoru nebyla přidána.

## Kontrola katalogu

Z kořene projektu spusť [kontrolní skript](../bin/overit-kompatibilitu.py).

```powershell
python bin/overit-kompatibilitu.py
python bin/overit-kompatibilitu.py --example
```

První příkaz ověří přítomnost souborů artiklů, formát JSON, odkazy na protikusy a varianty, formát a pořadí verzí i typy hodnot v `when` a `required`. Druhý ověří formát ukázky se smyšlenými ID. Skript vypíše soubor a pozici chybného záznamu a při chybě skončí s návratovým kódem 1. Kontrola ověřuje evidenci v katalogu. Zkouška montáže a vyhodnocení podmínek nad konkrétní sestavou se provádějí samostatně.

### Kontrola jednoho artiklu v PHP

[PHP skript](../bin/overit-kompatibilitu.php) potřebuje PHP 8.0 nebo novější. Spouští se z adresáře artiklu a načte místní `compatibility.json`. Protikusy a varianty hledá v katalogu vedle složky `bin`.

```powershell
cd completation/024_upevneni-krouzku-a-unasece-m5
php ../../bin/overit-kompatibilitu.php
```

Přepínač `--example` ověří formát ukázkového souboru z libovolného adresáře.

### Vyřazení provedení z konkrétního produktu

Od 16. 12. 2026 soubor `status-p001.json` u dotčené rodiny vymezuje označení **DEPRECATED** přesným artiklem, variantou, revizí, produktem a datem rozhodnutí. Obsahuje důvod, vydanou náhradu a geometrický důkaz na archivním kusu. Stav patří jen vypsaným provedením a instalaci P001. Ostatní instalace dál používají vlastní kusovník. [Seznam všech takových rozhodnutí](audit-p001/nahrady.json).
