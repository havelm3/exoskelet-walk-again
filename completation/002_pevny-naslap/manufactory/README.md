# Výrobní data 002 · Pevný nášlap s bočním úchytem

Pro EU 47 existuje pravý a levý kus. Úchyt vyrůstá přímo z paty nášlapu. Níže uvedené snímky zobrazují samotný výrobní Blender a detail ze znovu načteného STL. Kótování příruby se dvěma slepými dutinami a kapsou je na druhém listu příslušného PDF.

| Varianta · 0.1.0.1 | Samostatný výrobní kus | Detail úchytu | Výrobní výkres |
|---|---|---|---|
| Pravá, X+ | [Blender](varianty/47-prava/0.1.0.1/model-vyrobni.blend) · [STL v mm](varianty/47-prava/0.1.0.1/002-47-prava-0.1.0.1-mm.stl) | [Celý nášlap a detail příruby](varianty/47-prava/0.1.0.1/naslap-s-uchytem.png) | [PDF](varianty/47-prava/0.1.0.1/vykres-vyrobni.pdf) |
| Levá, X− | [Blender](varianty/47-leva/0.1.0.1/model-vyrobni.blend) · [STL v mm](varianty/47-leva/0.1.0.1/002-47-leva-0.1.0.1-mm.stl) | [Celý nášlap a detail příruby](varianty/47-leva/0.1.0.1/naslap-s-uchytem.png) | [PDF](varianty/47-leva/0.1.0.1/vykres-vyrobni.pdf) |

Ověřeno 11. 12. 2026 přímým porovnáním výrobních souborů s původním kusem ve studiích [0.2.0](../../../cast_study/patni-misky-eu47/0.2.0/README.md) a [0.6.0](../../../cast_study/patni-misky-eu47/0.6.0/README.md). V každém výrobním Blenderu se po převodu do souřadnic správné strany shodují všechny původní vrcholy a stěny. U každého STL se shoduje všech 30 270 trojúhelníků schválené triangulace v přesnosti exportu. Počátek zůstává na ose kotníku. Kontrola přímo v Blenderu i po samostatném importu STL naměřila v čele obě dutiny Ø4,14 × 7,50 mm a kapsu klíče 7,40 × 3,40 × 2,55 mm. [Záznam pravá](varianty/47-prava/0.1.0.1/kontrola-uchytu.json) · [Záznam levá](varianty/47-leva/0.1.0.1/kontrola-uchytu.json)

Výrobní geometrie revize **0.1.0.1** byla potvrzena. Doplňkem dokumentace jsou samostatné fotografie CAD a rozcestník. Šrouby, vidlice a čep se zobrazují v samostatných montážních náhledech [pravé](../varianty/47-prava/umisteni.png) a [levé](../varianty/47-leva/umisteni.png) strany. Stav závitů a zástavbového vzorku popisuje [výrobní srovnání](srovnani.md).

Kontrolu lze zopakovat příkazem `blender -b --python-exit-code 1 -P completation/002_pevny-naslap/manufactory/overit-uchyt.py` a náhledy sestavit příkazem `python completation/002_pevny-naslap/manufactory/overit-uchyt.py`. Oba používají stejný pracovní adresář snímků v proměnné prostředí `EXO_002_QA`. [Zdroj kontroly a náhledů](overit-uchyt.py)
