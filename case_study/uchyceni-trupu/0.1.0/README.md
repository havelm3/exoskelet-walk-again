# Pasivní mechanická opora trupu · 006 / 0.1.0

Samostatná studijní sestava ukazuje, které fyzické díly mezi pánví a hrudníkem drží postavu, kde se dají rozepnout a co ještě chybí k výrobě. První revize, ověřeno 11. 12. 2026. [Blender](../../../completation/sestava-006-uchyceni-trupu-s08/0.1.0/sestava.blend) · [Obrázek sestavení a rozpadu](../../../completation/sestava-006-uchyceni-trupu-s08/0.1.0/rozpad.png) · [Seznam všech artiklů](../../../completation/sestava-006-uchyceni-trupu-s08/0.1.0/kusovnik.md) · [Manuál](../../../completation/sestava-006-uchyceni-trupu-s08/0.1.0/manual.pdf).

| Skupina | Artikly | Pozice | Co obsahuje |
|---|---|---:|---|
| Pánevní kostra | 049–052 | 11 | Dvě poloviny kovového oblouku, zadní spojka, čtyři šrouby a matice. |
| Zadní nosný rám | 053–056 | 11 | Dvě dvojice objímek a jejich čtyři šrouby, dvě stojiny a jedna deska. |
| Bederní opěrka | 057–064 | 30 | Křídla, dvě snímatelné pěny s kontaktními pásky, žebra, patky, příruby, konzoly a šrouby. |
| Pevný zadní štít | 065–072 | 25 | Tuhá skořepina s bočním vedením, výstelky, čepy, stojiny, ramena a jejich upevnění. |
| Trupové pásy a přední opory | 073–077 | 18 | Dvě přední opory, čtyři větve, čtyři polstrované úseky a dvě dvoudílné spony. |
| Nosný bederní pás | 078–093 | 50 | Dvě boční křídla na vedení s kladkami, samostatné polstrování, přední a zadní větve a spodní dvoudílná spona. |

Kusovník rozeznává 145 modelovaných pozic, 45 artiklů a 103 tvarových variant. Výstelka je samostatný díl. Hlava s dříkem tvoří jednu šroubovou pozici. Vratný konec s textilní větví představuje jeden střih a stěny jedné poloviny spony jednu funkční pozici. U některých takových pozic zobrazuje jeden objekt více zdrojových povrchů; samotné spojení sítí do katalogové pozice neprokazuje spojitý výrobní polotovar. Společné tvarové varianty se přidělují po kontrole triangulace a souřadnic v tuhé transformaci. Nesouhlasící tvary mají vlastní variantu.

## Rozhraní s pasivními kyčlemi

Hlavní referenční model má obě stehenní větve u syntetické figuríny 170 cm. Osobní P001 má pánevní rám a bederní pás, ale [jeho model](../../../product/michal-havelec-0.1.0/sestava.blend) neobsahuje vyšší štít. Z něj proto nelze převzít výšku, polstrování ani obvod hrudníku. Zdroj nové horní sestavy je [hlavní pevná konfigurace](../../../design/hlavni-model/osazena-strana.blend). Anatomicky pravá je při pohledu figuríny k −Y strana X−. Katalog spodních končetin označuje X+ jako technickou pravou; při montáži mezi katalogy se řiďte znaménkem X a polohou otvorů.

Na každém konci oblouku ART049 se skutečné čtyři osy kryjí s rozhraním známého nosiče 045, příložky 046 a čtyř 047. V řezu Y/Z je rastr 14 × 10 mm. V hlavní sestavě mají osy světové Y 25/39 mm a Z 923/933 mm. Osa každého otvoru zůstává průchozí a paprsek 3 mm od osy měří 6,00 mm kovu jak u 006, tak u výřezu v 005. Pro přiložení pasivních kyčlí 005 z osobní velikosti se však každá strana musí přesunout **o 42 mm ke středu a o 106 mm dolů**, bez změny měřítka a natočení. Rozteč obou montážních stran je tedy o 84 mm užší. Celý trup 006 se bez změny šířky nepřipojí na obě kyčle stojící v jejich původních osobních pozicích najednou. [Osm proměřených os](rozhrani-005.json) · [005/0.3.0 a montážní spoje](../../../completation/sestava-005-kycel-s08/0.3.0/README.md).

Dvanáct skutečných sítí 045/046/047 lze v novém Blenderu zobrazit v samostatné kolekci. Patří do 005. Při instalaci na celou postavu je třeba přeměřit oba boční úchyty, celý rám, volný pohyb stehen a individuální tělo; zde se kontrolovalo místní rozhraní a převzetí geometrie. Štít je pevný vůči pánvi, samostatný zádový kloub a přidaný pohon nejsou součástí 006.

## Rozměry a servis

Vnější rozměry zapnuté sestavy bez referenčních kyčelních dílů jsou **483,74 × 301,94 × 502,81 mm** (X/Y/Z). Tuhý štít má 332,33 × 67,43 × 278,00 mm. Zadní kovová deska má 152 × 5 × 158 mm. Střed bederní přezky je na Z 954,56 mm. Trupové pásy vycházejí ze zdrojového rámu na Z 1144 a 1205 mm.

Znovuotevřeno bylo všech 103 samostatných variant i montáž. V neutrálu a při každém ze tří samostatných servisních koncových stavů se všechny vrcholy všech 145 pozic shodují se zdrojem s největší souřadnicovou odchylkou 0,00013 mm. Otevřený pár čelistí tělové spony vykázal na horním i dolním pásu nejmenší vzorkovanou vzdálenost vrchol–povrch 58,00 mm, bederní přezka 70,56 mm. V zapnutém stavu vyšlo 0,00 mm u trupových spon a 0,20 mm u bederní. Hodnoty popisují usazení a průchod při rozevření. Sílu zajištění západek ani skluz popruhu měření nestanovuje. Posuvný rozpad přemístil každou pozici alespoň o 51,61 mm; slouží k identifikaci. Servisní mezistavy v 006 interpolují mezi zdrojovými povrchy. Spolehlivě se porovnaly uvedené koncové polohy, nikoli každá dráha při současném ovládání více prvků. [Kontrola pohybu](overeni.json) · [Ověření vydání a 106 stran PDF](overeni-vydani.json).

## Co zbývá konstrukčně uzavřít

- **Nosná cesta od štítu a bederní opěrky.** Ze zad a boků vede přes skořepiny, patice/konzoly a dvě soustavy stojin na pevnou desku a pánev. U čtyř stahovacích šroubů ART054 jsou obě čelisti průchozí a v modelu chybí funkční závit či matice. Napojení stojin na desku a patic na kov či polymer potřebuje definovaný svar nebo konkrétní rozebíratelný spoj. Samotné plochy dotyku či průnik dílů nenesou doloženou sílu.
- **Bederní pás.** Jeho samostatné kotvení vede přes křídla, bočnice a dvě kladky na každé straně do sedel kolem pánve. Čepy kladek 085 nemají doložené axiální jištění. Prověřit vedení při zatížení, nášivky, zadní spoj a skluz textilu v nastavovači.
- **Hrudní opora.** Retence předních výstelek 073, bočních vložek 066 a skutečné průvlaky a kotevní zakončení textilu 074 jsou otevřené. Uzavřený vzhled spon neurčuje sílu odjištění ani chování při opakovaném zatížení. Suchý zip v kusovníku zastupuje celý pár na každém zobrazeném místě; rozpis háček/smyčka a uchycení k rubu čeká na výběr materiálu.
- **Fyzická zkouška.** Ověřit přenos síly, statický skluz, únavu, retenci spon, čištění a životnost měkkých vrstev. Rozložení tlaku, dýchání, nošení bezvládného trupu a individuální usazení vyžadují samostatné posouzení. Osobní hmotnost 116 kg neurčuje nosnost této opory.

[Matice všech 45 artiklů](matice.md) · [145 pozic a názvy původních těles](pozice.json) · [Pevný štít v hlavním modelu](../../../docs/stit-torza.md) · [Bederní pás](../../../docs/nosny-bederni-pas.md) · [Původní zádová opěrka](../../../docs/zadova-operka.md).

## Reprodukce

Z kořene projektu spustit v Blenderu 5.2 pomocí `blender -b --python-exit-code 1 --python case_study/uchyceni-trupu/0.1.0/SKRIPT.py` postupně [audit.py](audit.py), [sestavit.py](sestavit.py), [overit.py](overit.py) a [nahled.py](nahled.py). Definice a přiřazení dílů jsou v [dily_trupu.py](dily_trupu.py). V běžném Pythonu s Pillow, NumPy, ReportLab a pypdf spustit [publikovat-006.py](publikovat-006.py) a [kontrola-vydani.py](kontrola-vydani.py) s nástrojem Poppler. [Zdrojové soubory a SHA-256](inventar-zdroju.json) ověřují hlavní model, P001 a 005. Historie začíná touto revizí. [Rozcestník](../README.md).
