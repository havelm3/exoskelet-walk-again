# 002 / 47-prava · První výrobní revize 0.1.0.1

[Samotný výrobní nášlap a detail jeho úchytu v načteném STL](naslap-s-uchytem.png) · [Měření obou dutin a kapsy ve výrobním Blenderu i STL](kontrola-uchytu.json) · [Obě strany ve výrobě](../../../README.md)

Vydáno 11. 12. 2026 ze zdrojové verze 0.1.0. Doporučená výroba jednoho pravého rozměrového vzorku je SLS z PA12. Výrobní model a STL zachovávají místní uložení a tvar původní misky. Identifikátor dílu i strana jsou uloženy v Blenderu, ve výkresu a v hlavičce binárního STL. [Editovatelný výrobní model](model-vyrobni.blend) · [Export STL v mm](002-47-prava-0.1.0.1-mm.stl) · [Výrobní výkres](vykres-vyrobni.pdf)

| Kontrola a rozpočet | Výsledek pro 1 kus |
|---|---|
| Digitální přejímka | 1 souvislá uzavřená síť, 30 270 trojúhelníků, rozměry 316 × 108 × 53,2 mm, orientovaný objem 61,902 cm³ |
| SLS PA12 | **57,6 g** podle referenční hustoty hotového dílu 0,93 g/cm³. Orientačně 1 114 Kč při 18 Kč/cm³, bez potvrzení dokončení, expedice a DPH. |
| FFF PETG, alternativní kontrolní řez | Přibližně **59,40 g po sejmutí podpor**, 74,78 g materiálu celkem, 6 h 46 min 55 s s předpoklady virtuálního stroje. |
| CNC alternativa v Al | Při 2,70 g/cm³ asi 167,1 g v hotovém tvaru; nutná individuální nabídka a řešení přístupu nástroje, podpory skořepiny a obrábění montážního čela. |

U SLS musí dodavatel potvrdit skutečný dostupný prostor pro délku 316 mm, orientaci pro deformaci a přesnost, chemii konkrétního PA12, čištění kapsy a obou slepých otvorů. [Výrobní možnosti, konečná cena a podmínky, odlehčení a zdroje](../../../srovnani.md) · [Záznam kontrolního FFF řezu](kontrola-rezu.txt)

Vyvoláním výrobního vzorku nevzniknou nosné závity. Kontrola přímosti, dosednutí a průchodu místním CAD oknem z původního dílu platí na úrovni nominální geometrie. Toleranční složení, stav po výrobě, úplné vyjmutí z konkrétní boty a odolnost jsou otevřené. [Zdrojová varianta](../../../../varianty/47-prava/popis.md) · [Plán přejímky a budoucí zkoušky](../../../../varianty/47-prava/zatezovy-test.md)
