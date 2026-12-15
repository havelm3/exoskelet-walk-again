# Kde z boty vychází nášlapka 0.2.0

V pracovním usazení končí boční stojina nášlapky těsně uvnitř vnějšího povrchu obuvi. Povrchem prochází až připojená kotníková vidlice a obě hlavy M4. Spoj tedy vychází na boku boty pod límcem. Umístění kreslí příčný řez a mapa skutečných průniků obou sítí. [Blender s oběma nohama](puvodni-naslap-v-bote.blend) · [Podélný a příčný řez a mapa průchodu](usazeni-a-vystup.png)

## Součásti a ovládání

Zdrojem je oboustranná montáž z revize 0.2.0. Po otevření výsledku se na každé noze porovnaly otisky souřadnic vrcholů, topologie a světová matice pevné misky s integrovanou stojinou, měkké stélky, vidlice a dvou šroubů. Všech deset kontrolovaných dílů se shoduje s původní montáží. Základem měkkého dílu této řady je komponenta 001, varianta 47, původní zdrojová revize 0.1.0. [Zdrojová montáž 0.2.0](../0.2.0/README.md) · [Komponenta 001](../../../completation/001_ergonomicka-vlozka/README.md)

V Blenderu je vybraný ovladač **Usazení 0.2.0 | výška a vnější řez**. V jeho vlastních vlastnostech přepíná **Řez obuvi** mezi oběma celými botami a příčným řezem v místě stojiny. **Výška proti rovině (mm)** zvedá nášlapku vůči botě o zadaný počet mm. V souřadnicích sestavy zůstává mechanika na místě a posouvá se obuv. Výchozí hodnota je 0 mm. Původní funkci rozložení spojovacích dílů zachovává samostatný ovladač **EU47 | ovládání rozebrání**.

## Odhad podélného usazení podle podešve

Zdroj obuvnických dat je uživatelův STL páru Nike Air Max 95. Měřítko bylo převzato ze studie 0.3.0 s odhadnutou vnější délkou 340 mm. Přibližně 12 mm před a za dílem je pracovní podélná rezerva. Příčná registrace vychází ze společné osy paty. V každém měřicím místě byl výškový základ určen jako medián 63 prvních zásahů zespodu do běhounu. Výška lůžka nad ním vychází z šířkového profilu vnější podešve, z pracovního pásma 36–44 mm u paty a 18–28 mm u přednoží. Sklon spojuje obě odhadnuté výšky. Hodnoty pásem a přiřazení šířkového maxima k úrovni stélky jsou návrhové předpoklady. [Dodané STL](../../../design/dily/Nike_Air_Max_95_Sneakers.stl) · [Rozbor skenu a jeho měřítka](../0.3.0/README.md) · [Výpočet registrace](usazeni.py)

| Stanoviště od zadní hrany směrem ke špičce | X+ od běhounu / nad spodkem boty | X− od běhounu / nad spodkem boty |
|---|---:|---:|
| Pata, 44 mm | 39,0 / 40,7 mm | 40,0 / 41,5 mm |
| Přednoží, 227 mm | 22,0 / 23,9 mm | 22,0 / 23,8 mm |
| Podélný sklon mezi místy | 5,25° | 5,51° |

Model používá rovinu spodku původní nášlapky v lokální výšce −43,0 mm. Vnější povrch je první hit při pohledu zvenčí do STL. Odhad vnitřní stěny v řezu leží 5 mm dovnitř v příčném směru a je zakreslen přerušovaně. Do zkoušky křížení vstoupily pouze viditelné vnější plošky bočnice v sektoru výstupu. Uměle vyplněný prostor uvnitř STL tak nerozhoduje o poloze dílů. Boční tloušťku ani skutečné lůžko ze skenu určit nelze.

**Špička sleduje jiný profil než přední běhoun.** Při jmenovité registraci se spodní plocha nášlapky na podélné ose dostává až 1,98 mm pod vnější běhoun X+ a 2,45 mm na X−. Největší rozdíl leží 321,5 mm před zadní hranou paty. Vzorkování v kroku 0,25 mm zachytilo záporný rozdíl v úseku 318,50–321,75 mm na X+ a 311,75–321,75 mm na X−. Při zvednutí o 4 mm se na téže měrné čáře spodní plocha dostává 2,02 a 1,55 mm nad vnější běhoun. Zda zbývá místo pro skutečnou tloušťku podešve až k vnitřní stélce je otevřené. K ověření je potřeba i podélný profil lůžka na konci špičky.

## Měření bočního výstupu

| Jmenovitá poloha | X+ | X− |
|---|---:|---:|
| Dosedací plocha stojiny pod vnějším povrchem, 763 vzorků na stranu | 1,68–4,59 mm | 1,75–4,60 mm |
| Přední a zadní hlava M4 před vnějším povrchem, v ose šroubu | 2,67 / 1,66 mm | 2,55 / 1,50 mm |
| Rozsah křivek průniku vidlice v podélném směru od zadní hrany | 56,5–102,3 mm | 55,9–102,5 mm |
| Výška týchž křivek nad spodkem obuvi | 54,3–93,1 mm | 54,7–93,7 mm |

Na fyzické botě odpovídají šroubům dvě místa přibližně 84 a 96 mm před zadní hranou paty, 83–85 mm nad spodkem podešve. Vzdálenost se odečítá v podélné projekci. Rozsah křivek udává krajní body geometrického průniku, nikoli tvar nebo rozměry otvoru ke zhotovení.

| Výška nášlapky vůči pracovní rovině | X+ rozsah zahloubení čela | X− rozsah zahloubení čela |
|---:|---:|---:|
| −8 mm | 0,72–4,57 mm | 0,81–4,58 mm |
| −4 mm | 0,87–4,58 mm | 1,14–4,60 mm |
| 0 mm | 1,68–4,59 mm | 1,75–4,60 mm |
| +4 mm | 1,62–4,60 mm | 1,69–4,63 mm |
| +8 mm | 0,92–4,59 mm | 0,89–4,43 mm |

Ve všech deseti kombinacích zůstává boční výstup pevné misky pod vnějším povrchem a vidlice s hlavami šroubů jej kříží. Rozsah na čele je příčná vzdálenost od měřených bodů k vnějšímu povrchu. Pro posouzení skutečného volného místa pro chodidlo jsou potřeba vnější délka konkrétního páru, délka vyjmuté stélky, výšky jejího lůžka u paty a přednoží a tloušťka bočnice u obou šroubů. Plastový nebo kovový díl může zasahovat do obšívky, i když ještě nekříží vnější povrch.

## Reprodukce

Ověřeno 11. prosince 2026 na znovuotevřeném Blenderu 5.2.0. Z kořene projektu se spouští následující příkazy. První dva používají Blender v dávkovém režimu. Poslední dva vytvoří náhled z renderu a z řezů kontrolovaných sítí. Python pro poslední krok vyžaduje NumPy a Pillow. [Generátor](model.py) · [Ověření geometrie](overeni.py) · [Měřené hodnoty, transformační matice a SHA-256 zdrojů](mereni.json) · [Náhledový skript](nahled.py)

```powershell
blender -b --python-exit-code 1 -P case_study/patni-misky-eu47/0.5.0/model.py
blender -b --python-exit-code 1 -P case_study/patni-misky-eu47/0.5.0/overeni.py
blender -b --python-exit-code 1 -P case_study/patni-misky-eu47/0.5.0/nahled.py
python case_study/patni-misky-eu47/0.5.0/nahled.py
```

Ověřovací skript zkontroloval také otisk zdrojového STL, soubor revize 0.2.0 a hlavní model. SHA-256 hlavního modelu zůstal `FC02590C1718942B1A1F0EDF4CA1B76BDFC56373FD4B540E9644AA4B32F0CF92`. Studie řeší statické usazení původní mechaniky v odhadnutém objemu. Nepokrývá deformaci obuvi při chůzi, tlak na nohu ani pevnost bočnice.
