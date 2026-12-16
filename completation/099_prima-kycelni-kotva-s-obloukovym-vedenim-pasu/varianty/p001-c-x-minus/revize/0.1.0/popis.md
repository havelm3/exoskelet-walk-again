<!-- Zdroj: completation/audit-p001/vydat.py -->
# ART099 · Přímá kyčelní kotva s obloukovým vedením pásu

Varianta **p001-c-x-minus** · konstrukční verze **0.1.0**.

[Model jednoho kusu](model.blend) · [Kótovaný výkres](vykres.pdf) · [Umístění v sestavě](umisteni.png)

## Účel, orientace a rozhraní

Patka navazuje na čtyři M4 pevné kyčle. V drážce se pohybuje původní dvojice kladek Ø8.

Osy X, Y, Z zachovávají směr os produktu P001. Počátek izolovaného modelu je ve středu jeho obálky.

## Rozměry a materiál

Rozměry obálky ve směrech X × Y × Z jsou 18,00 × 109,31 × 48,99 mm.

- Rozteč čtyř M4 · 14 × 10 mm
- Otvor příložky · Ø4 mm
- Poloměr kladek po dráze · 126 mm
- Šířka drážky · 8,8 mm
- Úhlové konce drážky · −22,118° / +16,682°

**Materiál.** Návrhově obráběná konstrukční slitina. Konkrétní materiál, povrch a dovolená napětí jsou otevřené.

**Výroba.** Obrobit tvar podle prostorového modelu, začistit hrany a před sestavením ověřit sedla na zkušebním protikusu.

## Zdroj a ověření

Geometrie pochází z [osobního produktu P001](../../../../../../product/michal-havelec-0.8.0/sestava.blend) v životní velikosti. SHA-256 zdroje `7cc2d6a091da4118b9c22590763dd6893d1842780ad3b443172733de341f7bdf`. Ověřeno 2026-12-16.

Reprezentant fyzického kusu: `C | P | přímá kotva s vedením`.

Znovunačtení uloženého modelu ověřilo počet sítí, jednotky a souřadnice vrcholů. Výrobní tolerance a fyzické zkoušky zde nejsou doložené.

[Generátor vydání](../../../../../audit-p001/vydat.py)
