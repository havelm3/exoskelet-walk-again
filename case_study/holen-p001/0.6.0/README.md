# Jedna patka pro kyčel i koleno · 002 / 0.6.0

Do obou pasivních kolen lze vložit shodnou šroubovanou patku ART028 z kyčle 005/0.3.0. Na každé straně jsou dvě. Původní šrouby ART030 a jejich polohy zůstávají. V kolenu se M4 šroubuje přímo do spodního konce stehenního nosníku. Na oba jeho stranové řezové modely přibyly dvě slepé závitové díry. Ověření v Blenderu 11. 12. 2026. [Sestava](../../../completation/sestava-002-holen-s08/0.6.0/README.md) · [Přesný vydaný artikl](../../../completation/028_kotevni-patka-vnitrni-clony/varianty/kycel-svornik-m4/revize/0.2.0/popis.md) · [Původní ověření kyčle](../../kycel-p001/0.3.0/README.md).

![Obě strany, rozpad a osový řez ve složeném stavu](patka-koleno.png)

## Zásah do stehenního rozhraní

Dosedací plochy jsou 27,60 mm před protější stěnou v ose každého šroubu. Slepý otvor hluboký 6,50 mm ponechává za dnem 21,10 mm. Do 002 vstupují výřezy stehenního nosníku jako externí rozhraní. V úplném stehenním nosníku se při návazné výrobě musí upravit tatáž místa. Na ART013 se nevrtá. Osové souřadnice v následující tabulce vycházejí ze středu příslušného kolena, v rovině světových Y a Z. Osy vrtání míří od těla ven. [Pravý výkres](../../../completation/sestava-002-holen-s08/0.6.0/rozhrani/stehno/prava/0.2.0/vykres.pdf) · [Levý výkres](../../../completation/sestava-002-holen-s08/0.6.0/rozhrani/stehno/leva/0.2.0/vykres.pdf).

| Poloha | ΔY / ΔZ, mm | Nejmenší radiální stěna X+ / X−, mm | Vzdálenost k nejbližší ose vnější M5 / vnitřní M5 / M4 víka, mm |
|---|---:|---:|---:|
| Horní | −51,73 / +39,69 | 2,2375 / 2,2367 | 14,83 / 33,25 / 29,16 |
| Dolní | −20,69 / −61,83 | 2,2371 / 2,2675 | 22,70 / 35,89 / 32,51 |

Vzdálenosti sousedních os jsou průměty do roviny Y/Z. U všech čtyř děr se radiální tloušťka základního kovu měřila v 60 směrech ve čtyřech hloubkách na skutečné síti protikusu. Menší lokální tloušťku mezi těmito vzorky nelze vyloučit. [Původní tělesa a sousední vrtání](podklad.json) · [Naměřená místa](overeni.json).

## Čtyři shodné spoje

| Závit | Zasunutí | Plný společný profil bez náběhů | Rezerva ke slepému dnu |
|---|---:|---:|---:|
| ART030 do patky, pravý M2,5 × 0,45 | 2,09 mm | 1,47 mm, 3,27 otáčky | 0,80 mm |
| Patka do stehna, pravý M4 × 0,70 | 5,00 mm | 4,02 mm, 5,74 otáčky | 1,50 mm |

Hlava 030 sedí v osazení 027, clona dosedá na čelo patky a rameno AF6 na stehenní kov. Všechny tři spáry vyšly při přesnosti řezu 0,001 mm nulové. Kontrola přímo načetla vydaný model 028 a porovnala jej se čtyřmi kusy v znovuotevřené montáži. Mají shodné indexy trojúhelníků a největší souřadnicová odchylka po zpětné tuhé transformaci je 0,000031 mm. Na levou nohu se přenesl pravý závit prostorovým otočením.

V každém z osmi spojení byly zkontrolovány boky v 29 × 19 vzorcích zasunutého závitu. Radiální světlost začíná přibližně na 0,033 mm u M2,5 a 0,057 mm u M4. Při posunu bez otočení o půl stoupání se geometrie zachytí. Při 16 kombinacích povolení a odpovídajícího axiálního posuvu vyšly všechny vzorky s kladnou vůlí. [Osový řez](rez-patkou.png) · [Všechna měření](overeni.json).

## Pohyb a servis

Na obou stranách proběhl znovuotevřený test při 0–90° po 5°. Mezi díly s různým pohybem se kontrolovalo 19 912 dvojic triangulovaných sítí. Čtyři zjištěné dotyky patří původním koncovým dorazům ART013 a stehenního protikusu v 0° a 90°. Stejné kontakty byly zpětně nalezeny v 0.5.0. Poloha mezi vzorky a vnitřní valení katalogového ložiska vyžadují jiné ověření.

Při 0°, 45° a 90° prošel osový přístup nástavce pro imbus 030 (obálka Ø2 × 30 mm, vnitřní šestihran AF1,70) a při sejmuté cloně hlavice AF6 (obálka Ø8,4 × 27 mm). Po odstranění obou 030 prošel výsuv 027 s lemem 031 směrem k tělu v deseti polohách 0,12 až 32 mm na stranu a kontrolní úhel. Zkouška nezahrnuje okolní tělo, ruku ani ráčnu. [60 servisních poloh a ověření tvaru](servis.json) · [Montážní pořadí](../../../completation/sestava-002-holen-s08/0.6.0/manual.md).

## Hranice ověření

Po odstranění čtyř filmů ART029 má pár kolen 90 kusů. U 158 ostatních sítí byly souřadnice a triangulace shodné. Změnily se pouze čtyři patky a oba výřezy stehna. Geometrie poskytuje podklad pro zkoušku na přípravku. Před nasazením je třeba na zvoleném materiálu ověřit kalibrem délku plného závitu, vytržení, odolnost tenké stěny, napětí a únavu stehenního profilu a odolnost spoje při opakovaném povolování 030. Zajištění M4 vůči servisnímu povolení M2,5 vyžaduje ověřený rozdíl povolovacích momentů. Konstrukční varianta připouští LOCTITE 243 pouze na vnějším M4 podle podkladu a zkoušky na shodných materiálech. Hmotnost P001 116 kg neurčuje nosnost této montáže. [Popis zkoušky patky](../../../completation/028_kotevni-patka-vnitrni-clony/varianty/kycel-svornik-m4/revize/0.2.0/zatezovy-test.md) · [Podklad pro zajištění závitů](../../../docs/navody/henkel-loctite-243-tds.pdf).

## Reprodukce

Z kořene projektu spustit v pořadí skripty v Blenderu pomocí `blender -b --python-exit-code 1 --python case_study/holen-p001/0.6.0/NAZEV.py`. Pořadí je [podklad-kolene.py](podklad-kolene.py), [sestavit.py](sestavit.py), [zkontrolovat.py](zkontrolovat.py), [servis.py](servis.py), [nahled.py](nahled.py). V běžném Pythonu s Pillow, NumPy a ReportLab spustit [vydat.py](vydat.py), poté [overit-vydani.py](overit-vydani.py) s nástrojem Poppler. Zdrojová 002/0.5.0, vydaný ART028, hlavní model a osobní sestava se kontrolují přes SHA-256. [Matice všech vazeb](matice.md).
