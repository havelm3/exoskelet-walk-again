# Patní misky EU 47 · dvě cesty stojiny v obuvi

Studie porovnává vedení pevné stojiny **A přes límec** a **B průchodem boční stěnou**. Obě chodidla mají stejnou nosnou misku, polohu kotníku a konstrukci společného koncového spoje. Pro první prostorovou maketu s neporušenou botou bych zvolil A. B uvolňuje vnitřní boční prostor pod kotníkem, vyžaduje však otvor ve svršku a vyřešení vyjímatelnosti. [Blender s přepínačem tras](bota-a-bocni-uchyceni.blend) · [Dvě sestavení a příčné řezy](porovnani-tras.png)

## Jak číst model

Vybraný objekt **Studie obuvi | varianta a řez** má ve vlastních vlastnostech `Varianta`. Hodnota **0** ukáže spoj z revize 0.2.0 v dodané botě, **1** vede stojinu přes límec a **2** ukazuje boční průchod v upravené kopii STL. `Řez obuvi` přepíná úplnou botu a pohled do paty 28 mm před osou kotníku. Na obou stranách jsou vloženy původní sítě dané boty. Veškeré posuzované díly patří k modelu v životní velikosti. V chodidlech nejsou senzory.

## Co skutečně poskytuje STL

Binární STL má 300 000 trojúhelníků. X+ používá 150 162 a X− 149 838. Každá bota tvoří jednu souvislou síť s nulovým počtem volných hran a hran sdílených více než dvěma stěnami. Límec, horní plocha lůžka paty a část vnitřních stěn jsou v datech přítomny. Paprsek vedený napříč patou protíná na každé straně vnější a vnitřní povrch. Uprostřed přednoží 145 a 200 mm před osou kotníku svislý paprsek protíná jen vršek a spodek vyplněného tělesa. Celou misku délky 316 mm proto ze zasunutí do tohoto modelu nelze posoudit. V přednoží vykazuje společná skořepina průnik v obou konfiguracích. [Kopie vstupního STL](../../../design/dily/Nike_Air_Max_95_Sneakers.stl) · [Topologie a paprsky v původních jednotkách](analyza-stl.json) · [Příčné a podélné sondy v milimetrech](rezy.json)

Soubor neobsahuje skutečnou velikost ani jednotku. Původní délka jedné boty je 1,00990, druhé 1,00997 jednotky. Pracovní předpoklad **340 mm vnější délky** dává společný faktor 336,656 mm na jednotku. Rozměry po zarovnání jsou přibližně **340 × 126,5 × 177,0 mm** na botu. Rozdíl 24 mm proti délce misky připadá po 12 mm před špičku a za patu. Podélnou osu určuje směr od paty ke špičce (v STL +X, u sestavy −Y), svislici původní osa Z a spodní plocha podešve. Příčně odpovídá původních ±0,190 jednotky lokálnímu středu paty X = −54 mm. Výška dutiny v patě kolem původního Z = 0,14222 byla zarovnána na spodní plochu misky Z = −43 mm. Na takto umístěné boty se používá shodná transformace pro obě varianty. [Parametry registrace](bota.py)

## Co ukázalo porovnání

| Otázka | A · přes límec | B · bočním průchodem |
|---|---|---|
| Co se mění na botě | Svršek zůstává uzavřený. Vnitřní stojina stoupá u chodidla a po přechodu přes lem se vrací vně k připojení. | Od paty vede rameno krátce vzhůru a pak ven. Originální i lokálně otevřená síť jsou k porovnání uložené v souboru. |
| Stojina | Průřez 12 × 3 mm se zaoblením. Vnější horní návrat se vyhýbá pouzdru výsuvné lišty posunem až 6 mm ke špičce. | Stejný průřez. Střednice je dlouhá 84,58 mm. V neporušeném STL prochází 17,38 mm materiálu na X+ a 17,30 mm na X−. |
| Boční prostor | Na X+ v řezu 26 mm před čepem činí vzdálenost od vnitřní stěny k nejvnitřnější ploše stojiny přibližně 7,1 mm ve výšce hlav šroubů a 14,0 mm o 28 mm níže. Zahrnuje tloušťku stojiny a pracovní odstup od stěny. | Vodorovná část prochází pod vyšší polstrovanou bočnicí. V modelu má otvor kolem stojiny přidaný 1 mm na obvodu, tedy na rovné části obálku 14 × 5 mm. |
| Servis | Celá patní část může po odpojení kotníku zůstat v botě. Vysunutí přes vypolstrovaný lem za přítomnosti nohy nebylo zkoušeno. | Vnější příruba 23,4 × 15,7 mm je větší než modelované okno. Pro vyjímatelnou misku je třeba navrhnout rozpojitelný přechod nebo otevíratelnou část svršku. |

Obvod stojiny A neprotíná žádnou z neporušených bot, její konstrukční střednice měří 145,03 mm. U B mají nulový průnik obě boty po odečtení průchodu. Obě stojiny mají při tomto usazení nejslabší naměřenou prostorovou rezervu metodou vrchol–plocha asi 0,84 mm na X+ a 0,95 mm na X−. Při kontrole lišty a jejího pouzdra ve všech pěti výškách a v úhlech −10°, 0° a +10° nedošlo k průniku ani jedné z upravených stojin. Mezilehlé úhly se v této revizi neověřovaly.

Společná styčná rovina příruby je posunuta z X = −6,5 mm na X = +8,5 mm, tedy o **15 mm vně**. Původní oba šrouby i vidlice zasahují do modelu boty. V nové poloze nevykazuje závitová příruba žádný průnik se svrškem, metoda vrchol–plocha dává odstup zhruba 2 mm. Původní polohu společného pasivního čepu jsme zachovali. Dolní vnitřní roh vidlice v lokálních souřadnicích **X = −8,5, Y = −12, Z = −27 mm** stále proniká do objemu paty přibližně **3,15 mm na X+ a 3,23 mm na X−** podle nejhlubšího testovaného vrcholu. Tento bod souvisí s vidlicí v obou trasách. Obě konfigurace proto zůstávají prostorovou studií.

Průniky se určovaly testem trojúhelníků znovuotevřeného modelu a průchod objemem byl ověřený paprsky. Soubor měření rozlišuje šířku materiálu podél střednice, orientační vzdálenost vrchol–plocha, počty průniků a vzorkovanou hloubku. Vůli skutečné nohy, tlak, skluz, pevnost stojiny, změny obuvi při zatížení ani přístup nástroje tyto metriky neposuzují. [Výsledky pro obě boty](mereni.json)

## Co změřit na skutečné botě

1. Délku vnější podešve, délku vyjmuté stélky a její šířku v patě, pod klenbou a v přednoží. Srovnat s délkou misky 316 mm.
2. S otevřenou botou určit polohu plánovaného čepu vůči vnitřnímu patnímu dorazu a lůžku paty. V kolmici **26 a 28 mm před osou čepu** získat šířku uvnitř, vně a výšku bočního lemu vzhledem k nášlapu. Zaznamenat zvlášť levé a pravé chodidlo.
3. V místě varianty B změřit skutečnou vrstvenou stěnu. Střed navrženého průchodu je **17,5 mm nad spodní plochou misky**. Zaznamenat polohu švů, patní výztuhy a přechodu k podešvi, aby bylo zřejmé, čím by okno procházelo.
4. Pro A změřit využitelný prostor mezi nohou a bočnicí při zavázané botě, výšku lemování a prostor k vrácení stojiny před pouzdrem lišty. Pro obě varianty zaměřit vnější patu přímo pod čepem v místě uvedeného průniku. První kontrolu geometrie lze provést tuhou šablonou na kopytu a odstupovými měrkami bez člověka.

## Konfigurace a reprodukce

| Prvek | Identifikace |
|---|---|
| Výchozí sestava | [Patní misky EU 47, revize 0.2.0](../0.2.0/patni-misky-eu47.blend), SHA-256 `341AFA9C721EBC456BA333220CC0F9003D81B9ABA522F265E522693D765DFFED`. |
| Půdorys a měkká vrstva | Vycházejí z článku 001, varianta 47, výchozí zdrojová revize 0.1.0, s návaznou pasivní stélkou ve studii patních misek. |
| Stojiny A/B, předsazená příruba a vidlice | Studijní díly 0.3.0 bez samostatného čísla článku. Geometrie obou variant je v [generátoru](model.py). |
| Obuv | Uživatelem dodaný pár `Nike_Air_Max_95_Sneakers.stl`, SHA-256 `C4C535362DA87F1D7E7FCAEE8FD3EC187A416D3A015EBAE402D97B3A502A8476`. Jméno souboru je jediná informace o typu. |

Ověřeno 11. 12. 2026 v Blenderu 5.2. Z adresáře revize spusťte `blender -b --python-exit-code 1 -P bota.py`, postupně stejným způsobem `model.py`, `overeni.py` a `nahled.py`. Pak spusťte `python nahled.py` s Pillow a NumPy. Předchozí studii a hlavní model kontroluje skript podle jejich SHA-256. [Kontrola](overeni.py) · [Zdroj náhledu](nahled.py) · [Předchozí revize](../0.2.0/README.md)
