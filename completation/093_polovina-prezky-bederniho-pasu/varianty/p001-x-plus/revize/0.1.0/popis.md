<!-- Zdroj: completation/audit-p001/vydat.py -->
# ART093 · Polovina přezky bederního pásu

Varianta **p001-x-plus** · konstrukční verze **0.1.0**.

[Model jednoho kusu](model.blend) · [Kótovaný výkres](vykres.pdf) · [Umístění v sestavě](umisteni.png)

## Účel, orientace a rozhraní

Protikusy 091 a protilehlá 093. Spona má dvě samostatné poloviny s průvleky a vratnými můstky. Výběr skutečného uzávěru a jištění proti rozepnutí je otevřený.

Osy X, Y, Z zachovávají směr os produktu P001. Počátek izolovaného modelu je ve středu jeho obálky.

## Rozměry a materiál

Rozměry obálky ve směrech X × Y × Z jsou 37,01 × 17,81 × 41,20 mm.

- Protikusy · 091 a protilehlá 093
- Obálka v ose X · 37.009 mm
- Obálka v ose Y · 17.807 mm
- Obálka v ose Z · 41.200 mm

**Materiál.** Návrhově polymer pro tvarový prototyp. Výběr uzávěru a konkrétního materiálu je otevřený.

**Výroba.** Vyzkoušet obě poloviny se skutečnou šířkou textilu. Retence, západka a boční vůle vyžadují prototyp.

## Zdroj a ověření

Geometrie pochází z [osobního produktu P001](../../../../../../product/michal-havelec-0.8.0/sestava.blend) v životní velikosti. SHA-256 zdroje `7cc2d6a091da4118b9c22590763dd6893d1842780ad3b443172733de341f7bdf`. Ověřeno 2026-12-16.

Reprezentant fyzického kusu: `Bedra | spona L`, `Bedra | horní okraj L`, `Bedra | dolní okraj L`, `Bedra | čelo spony L`, `Bedra | záda spony L`, `Bedra | okraj průvleku L`, `Bedra | okraj průvleku L.001`, `Bedra | stavěcí můstek L`, `Bedra | stavěcí můstek L.001`.

Znovunačtení uloženého modelu ověřilo počet sítí, jednotky a souřadnice vrcholů. Výrobní tolerance a fyzické zkoušky zde nejsou doložené.

[Generátor vydání](../../../../../audit-p001/vydat.py)
