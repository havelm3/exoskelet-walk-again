<!-- Zdroj: completation/audit-p001/vydat.py -->
# ART097 · Vnější čelist sedlové vidlice P001

Varianta **podkolenni-x-minus** · konstrukční verze **0.1.0**.

[Model jednoho kusu](model.blend) · [Kótovaný výkres](vykres.pdf) · [Umístění v sestavě](umisteni.png)

## Účel, orientace a rozhraní

Vnější tvarové sedlo pro příslušný nosník a dvě příčné M4 proti vidlici.

Osy X, Y, Z zachovávají směr os produktu P001. Počátek izolovaného modelu je ve středu jeho obálky.

## Rozměry a materiál

Rozměry obálky ve směrech X × Y × Z jsou 9,78 × 48,60 × 16,00 mm.

- Rozteč svěrných šroubů · 39 mm
- Vrtání · Ø4,4 mm
- Výška · 16 mm

**Materiál.** Návrhově obráběná konstrukční slitina. Konkrétní materiál, povrch a dovolená napětí jsou otevřené.

**Výroba.** Obrobit tvar podle prostorového modelu, začistit hrany a před sestavením ověřit sedla na zkušebním protikusu.

## Zdroj a ověření

Geometrie pochází z [osobního produktu P001](../../../../../../product/michal-havelec-0.8.0/sestava.blend) v životní velikosti. SHA-256 zdroje `7cc2d6a091da4118b9c22590763dd6893d1842780ad3b443172733de341f7bdf`. Ověřeno 2026-12-16.

Reprezentant fyzického kusu: `C X− | podkolenní | vnější čelist`.

Znovunačtení uloženého modelu ověřilo počet sítí, jednotky a souřadnice vrcholů. Výrobní tolerance a fyzické zkoušky zde nejsou doložené.

[Generátor vydání](../../../../../audit-p001/vydat.py)
