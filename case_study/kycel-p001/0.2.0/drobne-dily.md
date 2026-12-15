# Drobné díly v pravém dolním poli rozpadu 005

![Stejné díly v rozpadu a ve složené kyčli](drobne-dily-rozpad-a-slozeno.png)

Původní obrázek ukazuje rozpad pravé kyčle X+. Souřadnice níže patří původnímu renderu 720 × 555 pixelů před ořezem a vložením do panelu. Pro každý pixel jsme znovu vyslali paprsek ze stejné kamery proti skutečným trojúhelníkům v uloženém Blenderu. Shoda obrysu s původním renderem je 99,76 % podle průniku a sjednocení masek. Zbylý rozdíl připadá na hranu rastru a vyhlazení. Ověřeno 11. 12. 2026. [Všechny viditelné objekty a pixely](objekty-rozpadu.json).

| Co je ve zvětšení vidět | Pixel původního renderu | Co ho drží po složení |
|---|---|---|
| Dva výrazné úlomky pod zlatým překryvem | 247,411 a 238,420 | **041-A a 044-A**, vnitřní a vnější lepicí film mezi 034 a nosným 045. Druhé konce 041-B a 044-B jsou nad středovou skupinou v 292,279 a 285,274. |
| Tečka vlevo u čelní clony | 127,389 | **030**, nízký šroub M2,5. Dosedá do 048 a zasahuje 2,10 mm do patky 028. Uspořádání druhého šroubu zakrývá zvolený pohled. |
| Malý váleček napravo od čela | 207,396 | **028**, kotevní patka. Obrácenou stranu má přilepenou přes 029 k nosiči 045. Obě fólie 029 jsou v původním pohledu zakryté. |
| Jemné výčnělky okolo středové skupiny | 271,388 a 307,295 / 277,414 a 321,287 / 275,288 | **037-A/B** jsou stírací břity, **038-A/B** těsnění. Samostatná **042-B** je měkká pata. Všechny mají hlavičku za odpovídajícím podříznutím v 034. Některé původní prvky mají v pohledu jen tři viditelné pixely. Větší šedé šrouby ve středu jsou ART024 M5×12 do vnitřního kroužku ložiska. |
| Obdélník mimo horní část | 261,159 | **046**, společná závitová příložka čtyř šroubů **047**. Ve složeném stavu se opírá o 045 za pánevní patkou. Každý šroub zasahuje 4,0 mm do příložky. |

**Co potvrdil složený model.** U každé ze dvou patek pravé kyčle změřil řez nulovou mezeru pod hlavou 030, 2,10 mm zasunutí a 0,80 mm rezervy ke dnu. Mezi clonou a patkou je nominální překryv 0,010 mm. Film 029 má tloušťku 0,250 mm a na obou stranách ve sledovaném řezu dosedá. Síť ART028 obsahuje válcový pilot přibližně Ø2,08–2,10 mm. Vnitřní šroubovice M2,5×0,45 chybí, takže modelované vrcholy závitu šroubu pronikají až asi o 0,21 mm radiálně do hladkého pilotu. Pro skutečný vzorek musí mít patka dokončený závit. V tomto stavu nelze z modelu prokázat kontakt boků závitu ani únosnost. [Číselné řezy oběma šrouby](dosednuti-drobnych-dilu.json).

U filmu 041-A je vzdálenost vzorkovaných bodů k dosedacímu protikusu nanejvýš 0,050 mm na okraji komory a 0,0001 mm na nosiči. U 044-A na pravé straně činí nejvyšší vzdálenost 0,0024 mm na nosiči a 0,0014 mm na komoře. V uzavřené poloze filmy zaujímají určená sedla. Přenos zatížení závisí na přilnutí obou povrchů, přípravě materiálu a vytvrzení. V ovladači Rozpad jsou posunuty samostatně, aby je šlo najít v kusovníku. Při vizuální kontrole kořenů 037, 038 a 042 potvrdily vzorky jednotlivě materiál měkké hlavy v dutině a materiál pevného ramene za ní. Sílu nutnou pro vytažení musí určit zkouška elastomeru. [Plochy filmů a řezy tvarovými zámky](overeni.json).

Pro reprodukci spusť v Blenderu [mapovat-rozpad.py](mapovat-rozpad.py) a [dosednuti-drobnych-dilu.py](dosednuti-drobnych-dilu.py), poté Pythonem [oznacit-rozpad.py](oznacit-rozpad.py). Ten sestaví obrázek z původního renderu, mapy ID a naměřeného skutečného řezu sítí. Projektová kontrola uložené sestavy, pohybu, klíčů a servisních drah při opakovaném spuštění prošla. Geometrie sestavy 005/0.2.0 má nadále SHA-256 `31616E4D826728E177505F9E677BE4373D22311923B4E9132160FB45F81D4981`. [Servisní zkoušky](servis.json).
