# Audit přenosu projektu z původní pracovní kopie

## Závěr

Nový repozitář není úplnou kopií původního pracovního projektu `C:\Projekty\moje\exoskelet`. Katalog komponent, osobní lokální konfigurace a úplný pracovní strom `case_study/` jsou přítomné. Počítačové tréninkové studio `trenink/` bylo vyřazeno záměrně kvůli nedostatečné kvalitě a `design/archiv/` kvůli zbytečným nárokům na místo. Dokumentace na tyto dva záměrně odstraněné celky stále odkazuje a je potřeba její odkazy uvést do souladu se zvoleným rozsahem projektu.

Audit rozlišuje koncept poháněného exoskeletu v životní velikosti pro 75kg uživatele s návrhovou celkovou hmotností 110 kg od zmenšeného stolního modelu s XL430.

## Stav přenesených a vyřazených celků

### 1. Konstrukční studie `case_study/`

Adresář byl 15. 12. 2026 doplněn podruhé včetně historie. Obsahuje 568 souborů a všechny pracovní verze čtyř studií:

- `holen-p001/` — verze 0.1.0 až 0.6.0, 102 souborů;
- `kycel-p001/` — verze 0.1.0 až 0.3.0, 168 souborů;
- `patni-misky-eu47/` — verze 0.1.0 až 0.8.0, 70 souborů;
- `uchyceni-trupu/` — verze 0.1.0 a 0.2.0, 228 souborů.

Porovnání s původním `C:\Projekty\moje\exoskelet\cast_study` našlo před normalizací konců řádků stejných 568 relativních cest, žádný soubor navíc ani chybějící soubor a žádný rozdílný SHA-256. Při zařazení do Gitu byly textové soubory sjednoceny na LF, takže jejich bajtové kontrolní součty se následně záměrně změnily; binární obsah zůstal beze změny. Závislosti posledních verzí na předchozích studiích jsou znovu dostupné:

- `holen-p001/0.6.0` čte data, sestavu, composer a matici z `0.5.0`; kontrola vydání porovnává také Blender `0.5.0` a cenový soupis z `0.4.0`;
- `kycel-p001/0.3.0` čte composer, kusovník, měření, pracovní řez a Blender z `0.2.0` a cenový soupis holeně `0.4.0`;
- `patni-misky-eu47/0.8.0/model.py` přímo spouští generátor `0.7.0/model.py` a používá Blender a dokumentaci z `0.6.0`;
- `uchyceni-trupu/0.2.0` odkazuje na inventář zdrojů a předchozí soupis z `0.1.0`.

Také výrobní skripty ART002 a osobní sestavení P001 mohou znovu načíst Blender ze studie patních misek `0.6.0`. Statická kontrola již nenašla žádný odkaz chybějící kvůli neúplnému přenosu `case_study`.

V samotných přenesených podkladech zůstává osm starších neplatných odkazů, které jsou shodně vadné i v původním pracovním stromu. Šest míří na již neexistující historické Blender sestavy holeně 0.1.0 až 0.4.0 v `completation/sestava-002-holen-s08/`. Dva odkazy v `case_study/holen-p001/0.4.0/kusovnik.md` mají chybně zdvojenou část cesty `case_study/holen-p001` k README verzí 0.2.0 a 0.3.0. Tyto vady nejsou ztrátou při aktuálním kopírování, ale mají se opravit při úklidu dokumentace.

#### Název adresáře

Pokud název označuje „případovou studii“, správný anglický termín je `case study` a vhodný název adresáře je `case_study/`. `Cast study` by podle kontextu znamenalo spíše studii odlitku, sádry nebo obsazení. Autor projektu upozornil na překlep 15. 12. 2026. Původní řetězec `cast_study` byl v původním pracovním stromu nalezen ve 480 souborech v 604 jednotlivých výskytech, zejména ve skriptech, dokumentaci, lokálních osobních konfiguracích a pracovních podkladech. Adresář a všechny nalezené textové cesty byly následně atomicky přejmenovány na `case_study`; samostatné přejmenování adresáře bez této aktualizace by rozbilo reprodukční skripty a odkazy.

### 2. Záměrně vyřazené počítačové tréninkové studio `trenink/`

V nové kopii chybí celý adresář. Autor projektu 15. 12. 2026 potvrdil, že jej nepřenesl záměrně, protože jej považoval za nekvalitní. Nejde tedy o chybu kopírování. Kořenové README však stále odkazuje na `trenink/README.md` a `docs/arxiv/README.md` na `trenink/IMPLEMENTACE.md`; tyto odkazy je potřeba odstranit nebo nahradit vysvětlením, že modul není součástí aktuálního projektu.

Ve staré kopii je přibližně 70 zdrojových nebo dokumentačních souborů mimo zjevné cache, logy, JSONL běhy a lokální Cognia checkpointy. Patří sem HTML/CSS/JavaScript studio, testy, Python servery a studie, `README.md`, `IMPLEMENTACE.md`, deník a milníky P002, spouštěcí PowerShell a přenositelné assety. Adresář `trenink/cognia/` obsahuje převážně lokální generované výsledky a checkpointy; ty se nemají slepě kopírovat. Soubor `trenink/assets/reference.glb`, `reference-gait.json` a `trenink/cognia/*-local/` jsou navíc podle `.gitignore` výslovně lokální.

### 3. Záměrně vyřazené archivní modely `design/archiv/`

V nové kopii chybí všech 23 souborů z tohoto adresáře. Autor projektu 15. 12. 2026 potvrdil, že je nepřenesl záměrně kvůli jejich nárokům na místo. Jde převážně o historické Blender stavy, na které stále odkazují `design/README.md` a tematické poznámky v `docs/`. Chybějí například stavy před integrací elektroniky, bederního pásu, štítu a baterie, jednostranný archiv, dřívější varianty stehna a studie nosných kloubů.

Rozhodnutí archiv nepřenášet snižuje možnost reprodukovat některá historická srovnání „před a po“. Odkazy na odstraněné modely je potřeba nahradit dostupnými náhledy nebo odstranit.

## Co nechybí

- `completation/` obsahuje katalog 94 artiklů a je v nové kopii rozsáhlejší než sledovaný stav starého repozitáře. `python bin/overit-kompatibilitu.py` ověřil 94 souborů a skončil úspěšně; kontrola ukázkového souboru také prošla.
- `product/` má v obou pracovních stromech 28 souborů. Je záměrně ignorovaný Gitem a obsahuje osobní konfigurace, proto se nesmí považovat za veřejně přenositelnou část bez samostatného rozhodnutí.
- `model/` a `foto/` nejsou přítomné ani v původním pracovním stromu. README je správně popisuje jako volitelné lokální podklady, nikoli jako opomenutou část tohoto přenosu.
- Přesunuté aktuální soubory v `design/skripty`, `design/studie`, `design/nahledy`, `design/mereni` a `design/hlavni-model` jsou v nové kopii přítomné; staré cesty přímo pod `design/` proto samy o sobě nedokládají ztrátu.

## Další zjištěné vady nové kopie

### Neplatné lokální odkazy

První kontrola před doplněním tehdejšího `cast_study/` našla 588 výskytů neexistujících lokálních cílů, které představovaly 129 různých cest. Po úplném doplnění zůstává v oblasti nynějšího `case_study` osm neplatných odkazů popsaných výše; žádný z nich nevznikl neúplným přenosem tohoto adresáře. Další neplatné odkazy vedou do záměrně vyřazených `design/archiv/`, `trenink/` a na několik starých cest před reorganizací `design/`. Čísla zahrnují opakované odkazy z mnoha variant komponent a nezahrnují internetové odkazy.

### Nekonzistentní Git LFS historie

`.gitattributes` požaduje Git LFS pro `*.blend`, `*.stl`, `*.glb` a `*.zip`, ale `git lfs fsck` našel v aktuální historii 307 objektů, které měly být LFS ukazatele a byly commitnuté jako běžné Git objekty. Pracovní soubory jsou dostupné, nejde tedy o chybějící obsah v checkoutu, ale nová historie neplní deklarovaný způsob uložení a repozitář bude zbytečně velký. Náprava přepisuje historii a má se dělat až po samostatném rozhodnutí a záloze.

Dne 15. 12. 2026 bylo všech těchto 307 souborů v aktuální revizi (304 souborů `.blend` a 3 soubory `.stl`) znovu zařazeno přes aktivní Git LFS filtry. Nový commit proto ukládá jejich LFS ukazatele místo plných binárních objektů. Tato změna napravuje uložení od nové revize dále, ale neodstraňuje plné binární objekty ze starších commitů; úplné zmenšení repozitáře by stále vyžadovalo samostatně schválený přepis historie.

### Přenesené studie jsou ve větvi

Adresář byl pod původním názvem `cast_study/` dne 15. 12. 2026 přidán do větve `design-and-parts` v commitu `f2fe4cd` spolu s auditní poznámkou a pravidly LF. Následně byl přejmenován na `case_study/` a přejmenování včetně aktualizace odkazů bylo uloženo v samostatném navazujícím commitu. Vzdálené odeslání commitů nebylo v rámci tohoto auditu ověřeno. `trenink/` zůstává vyřazený záměrně.

## Doporučený bezpečný postup doplnění

1. Opravit osm zděděných neplatných odkazů v oblasti `case_study`; u šesti odstraněných historických Blenderů rozhodnout, zda odkaz odstranit, nebo modely obnovit z jiné zálohy.
2. Po přejmenování `cast_study/` na `case_study/` zkontrolovat všechny odkazy a reprodukční skripty a změnu commitnout jako jeden celek.
3. Odstranit nebo nahradit odkazy na záměrně vyřazené `trenink/` a `design/archiv/`. Samotné adresáře znovu nepřenášet, dokud autor projektu toto rozhodnutí nezmění.
4. Při další změně studií spustit kontrolu odkazů, katalogový validátor a příslušné reprodukční skripty v Blenderu.
5. Migraci LFS řešit odděleně od doplnění chybějících souborů, protože vyžaduje přepis historie a koordinaci s každým klonem repozitáře.

## Zdroj, datum a omezení

- Ověřeno 15. 12. 2026 porovnáním pracovních stromů `C:\Projekty\moje\exoskelet-upstream` a `C:\Projekty\moje\exoskelet`, kořenových README, `.gitignore`, `.gitattributes`, seznamu větví, lokálních Markdown odkazů, katalogového validátoru a `git lfs fsck`.
- Původní pracovní strom je výrazně nečistý: obsahuje modifikované, odstraněné i nesledované soubory. Audit proto říká, co je dostupné v jeho pracovním stavu k datu ověření; neurčuje automaticky, co má být veřejně publikováno.
- Nebyl proveden síťový dotaz na GitHub. Závěry o větvích vycházejí z lokálních referencí, jejichž aktuálnost vůči serveru nebyla ověřena.
- Nebyla prováděna funkční zkouška Blender modelů ani tréninkového studia. Audit kontroluje přítomnost, vazby a základní validátory, nikoli konstrukční správnost nebo bezpečnost použití na člověku.
- Rozhodnutí o záměrném vyřazení `trenink/` a `design/archiv/` potvrdil autor projektu v chatu 15. 12. 2026; technická kvalita tréninkového modulu ani úspora místa nebyly v rámci tohoto auditu nezávisle hodnoceny.
- Úplné doplnění tehdejšího `cast_study/` potvrdil autor projektu v chatu 15. 12. 2026. Shoda byla před normalizací LF ověřena seznamem relativních cest a SHA-256 všech 568 souborů proti původnímu pracovnímu stromu. Blender reprodukční skripty nebyly znovu spuštěny; audit potvrzuje úplnost přenosu, nikoli novou funkční validaci každé historické verze.
