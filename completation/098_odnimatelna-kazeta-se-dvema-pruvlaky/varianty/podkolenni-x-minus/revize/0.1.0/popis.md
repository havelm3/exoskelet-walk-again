<!-- Zdroj: completation/audit-p001/vydat.py -->
# ART098 · Odnímatelná kazeta se dvěma průvlaky

Varianta **podkolenni-x-minus** · konstrukční verze **0.1.0**.

[Model jednoho kusu](model.blend) · [Kótovaný výkres](vykres.pdf) · [Umístění v sestavě](umisteni.png)

## Účel, orientace a rozhraní

Odnímatelná dvě oka pro svislé M4, oboustranné průvlaky; měkká manžeta je odložena.

Osy X, Y, Z zachovávají směr os produktu P001. Počátek izolovaného modelu je ve středu jeho obálky.

## Rozměry a materiál

Rozměry obálky ve směrech X × Y × Z jsou 34,07 × 107,00 × 30,00 mm.

- Rozteč přípoje · 72 mm
- Světlost vidlice · 8,36 mm
- Tloušťka jazyka kazety · 7,9 mm
- Vrtání přípoje · Ø4,4 mm
- Dva průvlaky · 20 × 4 mm

**Materiál.** Návrhově obráběná konstrukční slitina. Konkrétní materiál, povrch a dovolená napětí jsou otevřené.

**Výroba.** Obrobit tvar podle prostorového modelu, začistit hrany a před sestavením ověřit sedla na zkušebním protikusu.

## Zdroj a ověření

Geometrie pochází z [osobního produktu P001](../../../../../../product/michal-havelec-0.8.0/sestava.blend) v životní velikosti. SHA-256 zdroje `7cc2d6a091da4118b9c22590763dd6893d1842780ad3b443172733de341f7bdf`. Ověřeno 2026-12-16.

Reprezentant fyzického kusu: `C X− | podkolenní | symetrická kazeta s průvlaky`.

Znovunačtení uloženého modelu ověřilo počet sítí, jednotky a souřadnice vrcholů. Výrobní tolerance a fyzické zkoušky zde nejsou doložené.

[Generátor vydání](../../../../../audit-p001/vydat.py)
