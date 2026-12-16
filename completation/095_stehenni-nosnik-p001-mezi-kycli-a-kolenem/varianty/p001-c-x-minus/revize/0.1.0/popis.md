<!-- Zdroj: completation/audit-p001/vydat.py -->
# ART095 · Stehenní nosník P001 mezi kyčlí a kolenem

Varianta **p001-c-x-minus** · konstrukční verze **0.1.0**.

[Model jednoho kusu](model.blend) · [Kótovaný výkres](vykres.pdf) · [Umístění v sestavě](umisteni.png)

## Účel, orientace a rozhraní

Připojení pevné a pohyblivé strany sousedních kloubů podle sestavy P001. Vnější tvar přijímá obě určené objímky segmentu.

Osy X, Y, Z zachovávají směr os produktu P001. Počátek izolovaného modelu je ve středu jeho obálky.

## Rozměry a materiál

Rozměry obálky ve směrech X × Y × Z jsou 54,60 × 159,50 × 526,78 mm.

- Osová vzdálenost Z kloubů · 420.00 mm
- Příčný oblouk studie · 6 mm
- Vyložení stanic od osy · 32.00 mm
- Plocha středního řezu · 174.41 mm²

**Materiál.** Návrhově obráběná konstrukční slitina. Konkrétní materiál, povrch a dovolená napětí jsou otevřené.

**Výroba.** Obrobit tvar podle prostorového modelu, začistit hrany a před sestavením ověřit sedla na zkušebním protikusu.

## Zdroj a ověření

Geometrie pochází z [osobního produktu P001](../../../../../../product/michal-havelec-0.8.0/sestava.blend) v životní velikosti. SHA-256 zdroje `7cc2d6a091da4118b9c22590763dd6893d1842780ad3b443172733de341f7bdf`. Ověřeno 2026-12-16.

Reprezentant fyzického kusu: `C | FIT X− | A | stehenní nosník mezi oběma klouby`.

Znovunačtení uloženého modelu ověřilo počet sítí, jednotky a souřadnice vrcholů. Výrobní tolerance a fyzické zkoušky zde nejsou doložené.

[Generátor vydání](../../../../../audit-p001/vydat.py)
