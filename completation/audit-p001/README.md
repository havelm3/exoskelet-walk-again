# Katalogový audit osobního produktu P001 0.8.0

K 16. 12. 2026 odpovídá všech **528 sítí v Blenderu 343 osazeným fyzickým kusům**. Kusovník rozlišuje 60 artiklů a 107 kombinací artiklu, varianty a revize. Na X+ je 171 kusů, na X− rovněž 171 a uprostřed jeden. Jde o osobní sestavu v životní velikosti. [Kompletní mapa každé sítě a každého kusu](mapovani.json) · [Kusovník produktu](../../product/michal-havelec-0.8.0/kusovnik.md) · [Ověření a seznam nových souborů](overeni.json).

Do součtu se započítává zakoupené ložisko IKO jako jeden fyzický kus, přestože má v CAD dva kroužky a 32 schematických válečků. Čtyři taková ložiska tedy představují 136 sítí. Obdobně se spojují samostatně modelované hlavy a dříky šroubů a úseky jedné souvislé textilní větve. Rozdělení vychází z kusových soupisů [kyčle](../../case_study/kycel-p001/0.1.0/soupis.json), [kolene](../../case_study/holen-p001/0.1.0/data.json) a [trupu](../../case_study/uchyceni-trupu/0.1.0/pozice.json). Strany v mapě určují osy X uloženého produktu, které zůstávají jednoznačné i u starších různě pojmenovaných variant.

## Výsledky porovnání

**262 kusů** odkazuje na dříve vydanou geometrii. Pro **81 osazených kusů** bylo vydáno 50 konkrétních variant. Při přiřazení rodiny se ověřoval účel, zdrojová montážní pozice, strana i geometrie ve srovnání s 277 původními modely ART001–094. U téměř shodných reprezentací dokládá geometrický audit metodu i odchylku. Archivní modely se kontrolovaly včetně obsahu SHA-256. [Geometrie a zdrojové hashe](geometrie.json) · [Měřené obálky a porovnání fyzických pozic](fyzicke.json).

| Nový artikl | Co se vydalo |
|---|---|
| [095 · Stehenní nosník P001](../095_stehenni-nosnik-p001-mezi-kycli-a-kolenem/README.md) | Dva protilehlé nosníky C s mělkým příčným obloukem 6 mm. |
| [096 · Sedlová vidlice](../096_sedlova-vidlice-manzetove-stanice-se-dvema-rameny/README.md) | Dvě ramena přijímají odnímatelnou kazetu. Osm poloh na obou nohách. |
| [097 · Vnější čelist](../097_vnejsi-celist-sedlove-vidlice-p001/README.md) | Osm konkrétních sedel odpovídajících řezu nosníku. |
| [098 · Kazeta se dvěma průvlaky](../098_odnimatelna-kazeta-se-dvema-pruvlaky/README.md) | Čtyři rozteče na každé straně. Kazetu upevňují dva svislé M4. |
| [099 · Přímá kyčelní kotva s vedením pásu](../099_prima-kycelni-kotva-s-obloukovym-vedenim-pasu/README.md) | Kotva pro každou stranu včetně dráhy vozíku 60/40. |
| [100 · Vyjímatelná stélka C47](../100_vyjimatelna-mekka-stelka-patni-misky-c47/README.md) | Produktová stélka má obálku 92,19 × 309,93 × 15,76 mm. ART001 pro EU 47 má 108 × 316 × 9,32 mm. |

Další vydání využívají stávající ID. ART013 obsahuje dva holenní nosníky C, ART016/017 obě délky šroubů a ART045 zkrácené nosiče kyčle. Tvarová komora ART034 má proti původní rekonstruované variantě lokální změnu vnějšího povrchu přibližně 0,752 mm při stejné obálce. Její nová varianta odpovídá skupině deseti sítí skutečného produktu. Pánevní příložka ART050 má v produktu šířku 164 mm oproti 80 mm u referenční postavy. Výztuha, polstrování, kontaktní plocha, nášivka, tahová větev a polovina přezky pásu mají konkrétní osobní varianty v ART086/087/088/090/091/093. [Kótované výkresy přes přesný kusovník](../../product/michal-havelec-0.8.0/kusovnik.md).

[Sestava 007](../sestava-007-nosniky-a-uchyty-manzet-p001-s08/0.1.0/README.md) zahrnuje čtyři nosníky a 56 dílů osmi stanic. [Sestava 008](../sestava-008-prime-bederni-kotvy-p001-s08/0.1.0/README.md) obsahuje dva nosiče, dvě přímé kotvy a osm šroubů ART047. Těchto 12 kusů odpovídá 20 sítím. V obou modelech lze ovládat rozpad. Soubory `composer.json` uvádějí všechna čísla dílů, strany i množství.

## Starší provedení

Stav **DEPRECATED** se zapisuje pro konkrétní katalogovou variantu a revizi v instalaci P001. Každý záznam má historické pozice, důvod, datum a cestu ke skutečné náhradě. U šroubů sedel a přítlačných destiček jde o vyřazení jejich původní montážní pozice. O použití obecného šroubu nebo komponenty ve starší či jiné sestavě rozhoduje její vlastní kusovník. [Seznam nahrazených variant a lokálních mezikroků](nahrady.json) · [Pravidla katalogu](../kompatibilita.md).

U měkkých částí ART018 a ART019 je evidováno dočasné vyjmutí. Staré individuální úchyty, pro které geometrie nepotvrdila dřívější publikaci, jsou popsány jménem a cílovou pozicí v mapě zástavbových změn. Archivní individuální vodicí desky ART081 nebyly při porovnání doloženy jako shodné s vydanou referenční variantou pro 170cm postavu. Dřívější geometrie, u které nikdy nevznikl vydaný artikl, zůstává reprodukovatelná v původních zdrojových snímcích.

## Ověření a reprodukce

Zdrojový Blender P001 měl před i po auditu SHA-256 `7cc2d6a091da4118b9c22590763dd6893d1842780ad3b443172733de341f7bdf`. U hlavního modelu jde o `e75333a885a45a74022a6976522a6e361b3b9f1c76cc518a3c48954f5a842de6`. P001, hlavní model, tři historické snímky a izolované katalogové modely se otevírají pro čtení. Generování vyžaduje místní Blender 5.2, Python, Pillow, reportlab a pypdfium2. Samotné závěrečné ověření lze od 16. 12. 2026 spustit i bez Pillow; v takovém případě kontroluje u PNG hlavičku, rozměry a neprázdnost. Bez pypdfium2 použije dostupný nástroj `pdfinfo` a u PDF ověří formát, počet stran a neprázdnost namísto kontrastu vyrenderovaných pixelů. Spouští se z kořene repozitáře s Blenderem na PATH; přepínač `--blender` přijímá i plnou cestu k programu.

```powershell
blender -b --python-exit-code 1 --python completation/audit-p001/geometrie.py
blender -b --python-exit-code 1 --python completation/audit-p001/fyzicke.py
python completation/audit-p001/mapovat.py
python completation/audit-p001/vydat.py --blender blender
blender -b --python-exit-code 1 --python completation/audit-p001/sestavy.py
python completation/audit-p001/sestavy.py --manualy
python completation/audit-p001/zivotni-cyklus.py
python product/michal-havelec-0.8.0/integrovat-katalog.py
python bin/overit-kompatibilitu.py
python completation/audit-p001/overit.py
```

U ART024 a ART026 je část závitového spoje v původním produktu znázorněna pouze hlavou. Kusovník používá odpovídající katalogovou obálku. U nových variant dílů jsou otevřené výrobní tolerance, konkrétní materiály, pevnostní třídy a zatěžovací zkoušky. Z geometrických shod nelze odvodit dovolené zatížení nebo cenu. Výsledky dřívějších zkoušek pohybu, kolizí a servisu jsou v [ověření zdrojového produktu](../../product/michal-havelec-0.8.0/overeni.md).
