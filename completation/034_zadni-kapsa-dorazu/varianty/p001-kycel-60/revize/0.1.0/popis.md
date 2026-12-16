<!-- Zdroj: completation/audit-p001/vydat.py -->
# ART034 · Zadní kapsa dorazu

Varianta **p001-kycel-60** · konstrukční verze **0.1.0**.

[Model jednoho kusu](model.blend) · [Kótovaný výkres](vykres.pdf) · [Umístění v sestavě](umisteni.png)

## Účel, orientace a rozhraní

Sestava pevné kyčelní komory pro 60° s oběma sedly, přepážkami a patkami. Mezi původní sítí a rekonstruovanou variantou kycel-60 se místní povrchy liší.

Osy X, Y, Z zachovávají směr os produktu P001. Počátek izolovaného modelu je ve středu jeho obálky.

## Rozměry a materiál

Rozměry obálky ve směrech X × Y × Z jsou 15,20 × 61,41 × 88,17 mm.

- Rozsah kyčle · 60°
- Obvodová stěna · R60,55–75,60 mm
- Obálka v ose X · 15.200 mm
- Obálka v ose Y · 61.408 mm
- Obálka v ose Z · 88.171 mm

**Materiál.** Pro tvarový vzorek návrhově PA12. Materiál a energii nárazu potvrdit na přípravku.

**Výroba.** Před výrobou sjednotit styky deseti částí CAD pláště; rozhodnout způsob spojení odlišných konstrukčních prvků komory.

## Zdroj a ověření

Geometrie pochází z [osobního produktu P001](../../../../../../product/michal-havelec-0.8.0/sestava.blend) v životní velikosti. SHA-256 zdroje `7cc2d6a091da4118b9c22590763dd6893d1842780ad3b443172733de341f7bdf`. Ověřeno 2026-12-16.

Reprezentant fyzického kusu: `Kyčel P | zadní kapsa`, `Kyčel P | vratný lem zadní kapsy`, `Kyčel P | přepážka zadní kapsy A`, `Kyčel P | spoj přepážky zadní kapsy A`, `Kyčel P | sedlo přepážky zadní kapsy A`, `Kyčel P | patka zadní kapsy A`, `Kyčel P | přepážka zadní kapsy B`, `Kyčel P | spoj přepážky zadní kapsy B`, `Kyčel P | sedlo přepážky zadní kapsy B`, `Kyčel P | patka zadní kapsy B`.

Znovunačtení uloženého modelu ověřilo počet sítí, jednotky a souřadnice vrcholů. Výrobní tolerance a fyzické zkoušky zde nejsou doložené.

[Generátor vydání](../../../../../audit-p001/vydat.py)
