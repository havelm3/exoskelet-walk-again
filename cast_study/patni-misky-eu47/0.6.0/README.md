# Průchod bočnicí v místě červené šipky

**Ano, v místě nově označené bočnice jde skrz stěnu samotná stojina.** Ve vyznačeném příčném řezu pravé boty kříží její vnější líc u kořene ve výšce přibližně 46–47 mm a pod přírubou ve výšce 66–71 mm nad spodkem podešve. Vidlice i hlavy obou M4 jsou už venku. Pokud se stejně posune celá bočnice až dolů, prostor ztratí také široká patní část nášlapky. Pro původní mechaniku proto vychází průchod s přechodem k původní šířce podešve. [Ukázka šipky, obou řezů a montáže](pruchod-v-rezu.png) · [Blender s oběma nohama](pruchod-oznacenou-stenou.blend)

## Význam čar

V původním výkresu je jedna plná šedá čára v místě spoje. Zachycuje první povrch zvenčí v dodaném STL. V uživatelově kopii je původní šedá čára vpravo a šipka ukazuje na další souvislou čáru vlevo. Rozestup obou čar při osmi odečtech původních pixelů vychází přibližně 54–59 px. Výkres byl vykreslen v měřítku 3,35 px/mm. Pro novou stěnu studie používá posun 16,7 mm dovnitř. Šipka označuje její profil. Vlastní průchod leží výše nad hrotem šipky. Oranžové přerušované čáry představují odhady vnitřních stěn. Tyrkysová je mechanická nášlapka se stojinou a modrá je vidlice. [Označení od uživatele](oznacena-stena.png) · [Původní řez 0.5.0](../0.5.0/usazeni-a-vystup.png)

Příčný řez leží přibližně 88 mm před zadní hranou obuvi, tedy 44 mm před předchozím měřicím místem u paty. Výšky se vztahují k nejnižšímu bodu vnější podešve. Jmenovité usazení a předpokládaná vnější délka boty 340 mm jsou stejné jako v revizi 0.5.0. Šířku, skutečný vnitřek a podšívku dodané STL neurčuje. Celá modelová bočnice má pracovní tloušťku 5 mm ve směru příčné osy. [Registrace vůči podešvi a vstupní data](../0.5.0/README.md)

| Test původní stojiny, příčný řez | X+ | X− |
|---|---:|---:|
| Výšková pásma průniku s nově nakresleným vnějším lícem | 45,6–47,3 a 65,6–71,0 mm | 46,1–47,6 a 66,0–71,8 mm |
| Výšková pásma překryvu se stejnou bočnicí při tloušťce 5 mm | 41,1–47,3 a 65,6–71,0 mm | 41,5–47,6 a 66,0–71,8 mm |
| Vnější líc varianty s přechodem u podešve před vytvořením otvoru | 55,9–57,8 a 65,6–71,0 mm | 55,9–57,9 a 66,0–71,8 mm |

První zásah na vnější povrch byl přenesen na lokální síť v kroku 1 mm v podélném a svislém směru. Pásma v tabulce pocházejí z paprsků přes uložený model s krokem 0,1 mm ve výšce. Souhrnné zkoušky použily trojúhelníky celého místního panelu, který je dlouhý 108 mm a vysoký 83 mm.

## Který otvor funguje

Vybraný ovladač **Bočnice podle šipky | ovládání** nabízí čtyři hodnoty vlastnosti **Stěna**.

| Hodnota | Co je vidět | Výsledek |
|---:|---|---|
| 0 | Originální boty ve scéně 0.5.0 | Předchozí řez a usazení. |
| 1 | Plná bočnice posunutá dovnitř o 16,7 mm | Původní nášlapka protíná stěnu, včetně nižší části mimo stojinu. Průnik dosáhne obou podélných okrajů testovaného panelu. |
| 2 | Stejná bočnice s pokusným oknem 63 × 51 mm | Otvor odkryje viditelnou horní část spoje, ale níže přetrvá průnik misky přibližně do výšky 53 mm. |
| 3 | Bočnice s místním přechodem a servisním oknem 55 × 53 mm | Horní část u spoje sleduje čáru ze šipky, dolní kopíruje původní šířku podešve. Místní model vychází průchozí i pro vytažení příruby do nitra boty. |

V průchozí variantě se bočnice začíná zužovat 9 mm nad pracovní rovinou lůžka. Na dalších 18 mm výšky plynule dosáhne plného posunu. V podélném směru změna zaniká před a za spojem. Okno sahá přibližně 52–107 mm před zadní hranu a 46–99 mm nad spodkem podešve. Obdélníkový otvor popisuje kontrolní geometrii. U skutečné obuvi je potřeba vyřešit zakončení a zaoblení otvoru podle švů, polstrování a výztuh. Rozsah panelu je lokální. Zbylý obvod celé boty je převzatý odhad a nebyl rekonstruován.

## Rozebrání a meze ověření

Nejprve se zvenku povolí oba M4 a oddálí se vidlice se skeletem. Nášlapka může zůstat v botě. Samostatně byl ověřen místní příčný průchod celé pevné nášlapky a její široké příruby dovnitř. Test použil 29 vzájemných příčných poloh od 0 do 28 mm po 1 mm. Pro nášlapku se pohyb simuluje dovnitř, pro každý šroub a vidlici ven. Při výšce usazení −4, 0 a +4 mm žádný ze čtyř dílů na žádné straně neprotnul plochy panelu s finálním servisním otvorem. To odpovídá 696 kontrolám průniku sítí. [Výsledky z otevřeného souboru](mereni.json) · [Rozsahy průniků před vystřižením otvoru](sweep.json)

Vytažení tuhé nášlapky v plné délce přes jazyk a límec zůstává otevřené. Vyžaduje skutečnou šířku rozšněrovaného límce, poloměr vytočení, vnitřní šířku a poddajnost boty. V jmenovité výšce dále platí předchozí nález u špičky, kde podélný profil nášlapky zasahuje téměř 2,0 mm (X+) a 2,45 mm (X−) přes vnější běhoun. Zda existuje použitelná konkrétní bota s potřebnou vnitřní výškou či možností takto tvarovaného otvoru zůstává k ověření. Studie neposuzuje přenos síly přes obuv, odolnost lemů ani tlak na chodidlo.

## Původ a reprodukce

Ověřeno 11. prosince 2026 v Blenderu 5.2.0. Výchozí sestava je [revize 0.5.0](../0.5.0/puvodni-naslap-v-bote.blend), SHA-256 `D2870C15879567D6E299F9BAB7F6D845A1B3FFEBCCF726F291678EFEC507D0F3`. Kontrola při znovuotevření porovnala geometrii a polohu všech 16 původních objektů s označením C47 X+ nebo X−. Pevná nášlapka, stojina, vidlice a spojovací materiál pocházejí z [0.2.0](../0.2.0/README.md). Měkký díl vychází z [artiklu 001, varianta 47, revize 0.1.0](../../../completation/001_ergonomicka-vlozka/README.md). Jedinou novou studijní součástí je místní model bočnice ve třech provedeních. Hlavní model má původní SHA-256 `FC02590C1718942B1A1F0EDF4CA1B76BDFC56373FD4B540E9644AA4B32F0CF92`.

Z kořene projektu se spouštějí [generátor](model.py), [kontrola](overeni.py) a [vykreslení](nahled.py). Poslední příkaz používá Python s Pillow a NumPy.

```powershell
blender -b --python-exit-code 1 -P cast_study/patni-misky-eu47/0.6.0/model.py
blender -b --python-exit-code 1 -P cast_study/patni-misky-eu47/0.6.0/overeni.py
blender -b --python-exit-code 1 -P cast_study/patni-misky-eu47/0.6.0/nahled.py
python cast_study/patni-misky-eu47/0.6.0/nahled.py
```
