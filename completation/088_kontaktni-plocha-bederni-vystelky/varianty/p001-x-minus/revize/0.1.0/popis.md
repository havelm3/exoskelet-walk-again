<!-- Zdroj: completation/audit-p001/vydat.py -->
# ART088 · Kontaktní plocha bederní výstelky

Varianta **p001-x-minus** · konstrukční verze **0.1.0**.

[Model jednoho kusu](model.blend) · [Kótovaný výkres](vykres.pdf) · [Umístění v sestavě](umisteni.png)

## Účel, orientace a rozhraní

Protikusy 086/087. Dvě modelové kontaktní plochy na každém křídle. Představují polohu spojených textilních protikusů; rozpis materiálu otevřený.

Osy X, Y, Z zachovávají směr os produktu P001. Počátek izolovaného modelu je ve středu jeho obálky.

## Rozměry a materiál

Rozměry obálky ve směrech X × Y × Z jsou 6,32 × 13,92 × 14,00 mm.

- Protikusy · 086/087
- Obálka v ose X · 6.324 mm
- Obálka v ose Y · 13.916 mm
- Obálka v ose Z · 14.000 mm

**Materiál.** Návrhově kontaktní textil, u polstrování s pěnovým jádrem. Tuhost, tření, složení a povrch jsou otevřené.

**Výroba.** Převzít neutrální prostorovou geometrii P001 a připravit rozvin i vzorek. Švy a stlačení vyžadují ověření.

## Zdroj a ověření

Geometrie pochází z [osobního produktu P001](../../../../../../product/michal-havelec-0.8.0/sestava.blend) v životní velikosti. SHA-256 zdroje `7cc2d6a091da4118b9c22590763dd6893d1842780ad3b443172733de341f7bdf`. Ověřeno 2026-12-16.

Reprezentant fyzického kusu: `Bedra | plocha spoje výstelky P.001`.

Znovunačtení uloženého modelu ověřilo počet sítí, jednotky a souřadnice vrcholů. Výrobní tolerance a fyzické zkoušky zde nejsou doložené.

[Generátor vydání](../../../../../audit-p001/vydat.py)
