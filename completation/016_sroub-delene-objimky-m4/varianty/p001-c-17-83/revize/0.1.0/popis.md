<!-- Zdroj: completation/audit-p001/vydat.py -->
# ART016 · Šroub dělené objímky M4

Varianta **p001-c-17-83** · konstrukční verze **0.1.0**.

[Model jednoho kusu](model.blend) · [Kótovaný výkres](vykres.pdf) · [Umístění v sestavě](umisteni.png)

## Účel, orientace a rozhraní

Svěr čelisti s vidlicí.

Osy X, Y, Z zachovávají směr os produktu P001. Počátek izolovaného modelu je ve středu jeho obálky.

## Rozměry a materiál

Rozměry obálky ve směrech X × Y × Z jsou 21,83 × 7,00 × 7,00 mm.

- Délka pod hlavou · 17,83 mm
- Dřík · Ø4 mm
- Hlava · Ø7 × 4 mm
- Otvor protikusu · Ø4,4 mm

**Materiál.** Návrhově kovový šroub M4. Pevnostní třídu a normovaný objednací rozměr ověřit.

**Výroba.** Zvolit dodavatelský nebo soustružený kus podle ověřené délky záběru. Produkt modeluje hladkou obálku závitu.

## Zdroj a ověření

Geometrie pochází z [osobního produktu P001](../../../../../../product/michal-havelec-0.8.0/sestava.blend) v životní velikosti. SHA-256 zdroje `7cc2d6a091da4118b9c22590763dd6893d1842780ad3b443172733de341f7bdf`. Ověřeno 2026-12-16.

Reprezentant fyzického kusu: `C X+ | horní | přední M4 objímky`.

Znovunačtení uloženého modelu ověřilo počet sítí, jednotky a souřadnice vrcholů. Výrobní tolerance a fyzické zkoušky zde nejsou doložené.

[Generátor vydání](../../../../../audit-p001/vydat.py)
