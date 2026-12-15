# 001 · Ergonomická vložka EU 47

Varianta **47** pro stranu **X+**, návrhová revize **0.1.0**, ověřeno 11. 12. 2026. Jednodílná vyjímatelná kontaktní vložka do obuvi k prostorovému a materiálovému ověření na přípravku v životní velikosti. Špička v hlavním modelu míří k −Y, mediální vyvýšení k −X. Spodní plocha leží při tisku v Z = 0. Tvarování tvoří mělká patní miska a podélné vyvýšení pod vnitřní klenbou. Konečný profil chodidla ani kopyta jsme dosud nezměřili.

[Model Blender](model.blend) · [Kótovaný výkres A3 1 : 1](vykres.pdf) · [Zástavba v pracovní projekci](umisteni.png) · [Kontrola modelu v JSON](kontrola.json) · [Plán stolní zkoušky](zatezovy-test.md) · [Výrobní STL v mm](../../manufactory/varianty/47/0.1.0.1/001-47-0.1.0.1-mm.stl) · [Výrobní posouzení](../../manufactory/varianty/47/0.1.0.1/posouzeni.md)

## Podklady a rozměry

Pro délku jsme převzali 316 mm před zastřižením z české nabídky vložky Svorto 055 ve velikosti 47. Velikost EU 47 sama neurčuje použitelný vnitřní obrys konkrétní boty. Šířka, špička, poloha klenby, tloušťka i poloměry přechodů jsou volbou tohoto návrhu. [Svorto 055](https://www.svorto.cz/ortopedicke/141-055-vlozky-skelet-antibacterial-8594023814390.html) · [Délky podle velikostí](https://obuv-boty.spsport.cz/vlozky-do-bot/unisex/svorto-055-vlozky-skelet-antibacterial/)

| Měření | Hodnota |
|---|---:|
| Délka × celková obálka šířky × výška | 316,00 × 108,00 × 9,32 mm |
| Nejmenší tloušťka přední části | 2,80 mm |
| Šířka v řezu 42 / 110 / 219 mm od paty | 70,0 / 57,0 / 107,0 mm |
| Maximum výšky v těchto řezech | 6,45 / 9,32 / 2,81 mm |
| Objem celého geometrického tělesa | 83,033 cm³ |

Šířka 108 mm je vzdálenost rovnoběžných tečen k obrysu. Jejich dotyky leží v různých podélných stanicích. Pro výrobu použij úplný trojrozměrný povrch. Při tisku výkresu vypni přizpůsobení papíru a překontroluj kontrolní úsečku 50 mm.

## Zástavba vůči hlavnímu modelu

Měření vychází z vyhodnocených sítí X+ v [hlavním Blenderu](../../../../design/hlavni-model/osazena-strana.blend). V místních souřadnicích nosiče jsme sjednotili střed paty s X = −54 mm, zadní hranou senzorové vložky Y = +48 mm a rovinou spodku Z = −42,6 mm. Jde o pevnou prostorovou registraci. Pružné přizpůsobení špičky stoupajícímu dnu boty jsme nesimulovali. Obrázek skládá skutečné projekce jednotlivých povrchů. Šedá opora je pod botou, oranžová senzorová vrstva uvnitř.

| Pracovní díl hlavního modelu | Délka × šířka obálky | Přesah nové špičky před díl |
|---|---:|---:|
| Senzorová vložka | 226 × 70 mm | 90 mm |
| Obuv, vnější pracovní obálka | 239 × 85 mm | 84 mm |
| Nosná deska pod obuví | 250 × 98 mm | 78 mm |

Při zvoleném usazení se protínají povrchy nové vložky s nosnou deskou ve stoupající špičce, pracovní botou, původní vložkou a vývodem FPC. S patní miskou jsme průsečík povrchů nezjistili. Vlastní výrobek nemá elektrody, otvory, kabel ani šroubový spoj. Pro zachování 16 zón a jejich kalibrace je třeba přepracovat obrys, vyřešit vývod a zjistit, jak kontaktní vrstva rozvádí tlak. Pro změnu rozměru opory je třeba nejprve získat skutečnou obuv, změřit podešev, polohu paty vůči kotníku a uvnitř boty prostor pro chodidlo. Tuto revizi nelze přímo instalovat do původní sestavy. [Dosavadní mechanické vrstvy a kabeláž](../../../../design/README.md#senzorová-vložka-a-kabeláž-od-chodidla)

SHA-256 hlavního souboru před a po měření: `fc02590c1718942b1a1f0edf4ca1b76bdfc56373fd4b540e9644aa4b32f0cf92`. Porovnání zahrnuje jedinou vzájemnou polohu rigidních povrchů. Vůli skutečné obuvi, tlak a deformaci při kroku musí ověřit přípravek.

## Materiál a tisk

Navržený Prusament TPU 95A lze tisknout jako jeden pružný díl na plochém dně. Výběr umožňuje měnit tuhost zkušebního kusu přes výplň při zachování vnějšího obrysu. Hustota pro výpočet činí 1,25 g/cm³. Hmat, stlačení v klenbě, vliv vrstev, přilnavost i dlouhodobá životnost závisí na skutečném tisku. Po sejmutí lemu zkontrolovat otřepy na obvodu. [Technický list výrobce, revize 1.0](https://storage.googleapis.com/prusa3d-content-prod-14e8-wordpress-blog-prod/2025/05/ba179691-tds-prusament_tpu_95a_en.pdf)

PrusaSlicer 2.9.4 vytvořil pro obě varianty 47 vrstev bez podpěr. Profil počítá s tryskou 0,4 mm, vrstvou 0,2 mm, třemi obvody, třemi spodními a čtyřmi horními vrstvami, 230 °C / 65 °C a opěrným lemem 5 mm. Kontrolní virtuální plocha má 360 × 360 mm. Konkrétní tiskárna a její kalibrace zůstávají otevřené. [Profil](../../manufactory/varianty/47/0.1.0.1/profil.ini) · [Vydání PrusaSliceru](https://github.com/prusa3d/PrusaSlicer/releases/tag/version_2.9.4)

| Výplň | Délka filamentu | Spotřeba včetně lemu | Odhad po odstranění lemu | Čas sliceru |
|---|---:|---:|---:|---:|
| 25 % gyroid | 20,94 m | 62,94 g | 62,02 g | 7 h 06 min 48 s |
| 100 % přímková, srovnání | 34,90 m | 104,94 g | 104,02 g | 10 h 52 min 52 s |

Úspora činí přibližně 42 g na kus při shodném vnějším povrchu. Lem podle relativních extruzí G-code spotřebuje 0,92 g u obou řezů. Hmotnost ani čas nejsou změřené na výtisku.

## Reprodukce

V projektu je uložena také [ověřená třístránková kopie technického listu TPU 95A](../../../../docs/navody/prusament-tpu-95a-tds-en.pdf).

1. Z kořene projektu spusť Blender 5.2 příkazem `blender -b --python-exit-code 1 -P completation/001_ergonomicka-vlozka/varianty/47/sestavit.py -- <pracovni-adresar>`. Výstup zahrnuje oba modely, STL, znovuotevření souborů, kontrolu topologie a porovnání se sestavou. Parametry obrysu a kontaktní plochy jsou v [geometrie.py](geometrie.py).
2. Spusť `python completation/001_ergonomicka-vlozka/varianty/47/podklady.py <pracovni-adresar>/zastavba-site.json` s balíčky Pillow a ReportLab. Výkres a PNG používají písmo Arial z Windows.
3. V adresáři výrobní revize spusť `prusa-slicer-console --load profil.ini --center 180,180 --export-gcode --output kontrola.gcode 001-47-0.1.0.1-mm.stl`. Pro referenční výpočet přidej `--fill-density 100% --fill-pattern rectilinear`. Kontrolní G-code slouží pro rozměrové a ekonomické posouzení. Pro tisk nastav skutečný stroj.

Opětovné otevření zdrojového a výrobního modelu i STL potvrdilo jedinou souvislou uzavřenou síť, 12 878 vrcholů, 25 752 trojúhelníků, konzistentní orientaci stěn a shodu obálky. Znovu načtený STL má objem 83,03264 cm³. Oba PDF byly vyrenderovány pomocí Poppleru a kóty i řezy zkontrolovány.
