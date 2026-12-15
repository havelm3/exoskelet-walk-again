"""Working material and process assumptions by physical role. Not a manufacturing release."""
T={
'nosník':('EN AW-7075-T6',2.81,'Jeden obráběný kovový kus s dokončením funkčních otvorů. Volba slitiny omezuje hmotnost; kritická jsou únavová místa u krčku a dorazu.','Upnout mezi skutečné ART005 a vnitřní kroužek. Zaznamenat průhyb v obou rovinách, zbytkovou deformaci, otlačení, únavu a kontakty dorazu.'),
'čelist':('EN AW-7075-T6',2.81,'CNC z jednoho kusu s dokončením vrtání a závitů. Přesná dutina čelisti musí odpovídat profilu nosníku v dané výšce.','Změřit skluz po nosníku, rozevření čelisti po dotažení a po cyklech, místní otlačení nosníku a vytržení přípoje desky.'),
'šroub':('Ocel, třída a ochrana otevřené',7.85,'Podle hotového rozhraní porovnat sériový šroub s měřeným vzorkem, případně nechat zhotovit z jednoho kusu. Závit a tolerance určit před zařazením do objednávky.','Zkontrolovat záběr skutečného závitu, dosednutí a přístup klíče, povolení při cyklech, protržení protikusu a zachycení části při demontáži.'),
'textil':('Nosná tkanina, materiál a plošná hmotnost otevřené',None,'Vystřihnout rozvin po zaměření těla, švů a přídavků, obšít hrany a připravit zkušební zakončení. Uváděný model je v sevřeném tvaru.','Zkoušet v tahu s reálnými přítlačnými deskami. Měřit skluz, prodloužení, poškození při otěru a zajištění rozepnuté manžety.'),
'pěna':('Uzavřená pružná pěna, druh a tvrdost otevřené',None,'Tvarování nebo řezání měkké vrstvy podle fyzického modelu, pro vzorek bez zatížení. Volba musí zohlednit stlačení, tření a čištění.','Na neživé maketě změřit rozložení kontaktu, stlačení hran a zotavení po opakovaném sevření. Rozměr figuríny nedokládá tlak na uživatele.'),
'deska':('EN AW-6082-T6, studie materiálu',2.70,'Tvarově obráběný zkušební díl se zaoblením u pásu. Zvolit povrch a rozhraní závitů až po ověření měkkých částí.','Zkoušet skutečný pás a podložení. Měřit přenesený tah, lokální deformaci, otlačení textilu, vytržení závitu a přesah ke kůži.'),
'ložisko':('Katalogové ložisko IKO CRBF5515ATUU',None,'Nakupovaný celek z katalogu IKO, včetně vnitřních prvků. Digitální model zobrazuje montážní obálku a příklady válečků.','Na přípravku prověřit souosost kroužků, moment otáčení, radiální a axiální vůli, montážní plochy a klopný moment při skutečném předpětí.'),
'víko':('EN AW-6082-T6, studijní volba',2.70,'Obrobit kotouč, založit rozteč děr a přeměřit dostupnou hloubku před stanovením závitu. Víko zakrývá prázdné místo pasivního kloubu.','Ověřit upevnění, průhyb při místním tlaku, zajištění šroubů a mezeru ke kloubu při všech zkušebních úhlech.'),
'hlava':('Ocel, třída a délka neurčené',None,'Model zobrazuje pouze montážní prostor hlavy. Číslo eviduje otevřenou pozici pro budoucí výběr celého šroubu.','Změřit potřebnou délku dříku, délku plného závitu, zbývající hloubku a dosednutí. Poté zopakovat cyklickou zkoušku upevnění kloubu.'),
'clona':('PA12, návrhový materiál vzorku',1.01,'Tvarová maketa pro kontrolu pohybu, případně SLS PA12. Definitivní technologii spojení, tloušťku a houževnatost ověřit na nárazovém vzorku.','V celém rozsahu prověřit mezery sondou na přípravku, se zatížením i s uvolněním dílu. Zkontrolovat otěr, prasknutí, nové střižné hrany a servis.'),
'film':('Technický lepicí film, typ a hustota otevřené',None,'Vyříznout z kalibrovaného filmu podle tvaru sedla. Stanovit lepidlo, přípravu materiálu a podmínky vytvrzení.','Na skutečném podkladu zkoušet smyk a odtrh, stárnutí, vliv vlhkosti a zbytkovou tloušťku po stlačení.'),
'patka':('Kovová závitová patka, pracovní model z oceli',7.85,'Obrábět příložnou patku s otvorem pro skutečný závit nebo vložku. Prověřit lepicí plochu a plnou délku závitu.','Změřit vytržení závitu a odtržení lepené patky při namáhání čela, včetně opakované demontáže.'),
'pryž':('Pružný elastomer, tvrdost a hustota otevřené',None,'Předběžně výsek nebo tvarovaný pružný profil. Tvrdost, tření, upevnění a výrobní tolerance souvisejí s skutečným protikusem.','Změřit tření a odolnost proti vytržení v celém rozsahu kloubu, ověřit zachycení textilu, stárnutí a deformaci hrany.')}

DIMS={
'013':'Výška samostatného dílu 353,65 mm, rozteč unášeče Ø65, 8× průchod Ø5,5. Spodní svěr v ART005 na šroub M4. Stoje zachovávají geometrii nad Z420 mm z P001.',
'014':'Šrouby čelistí M4 proti jádrům Ø3,3. Dvě kotvy pásu M4 s podélnou roztečí 16 mm. Dosednutí do tvaru nosníku samostatně pro každou stanici.',
'015':'2× průchod Ø4,5 a zapuštění hlavy Ø7,4. Šrouby přecházejí přes rozhraní dělené objímky do ART014. Vzdálenost os podél čelisti dle zdrojového vzoru 34,5 mm.',
'016':'Pod hlavou 13,30 mm, dřík Ø4, hlava Ø6,96 × 4,00. Celkem 17,30 mm. Nominální M4, model závitové obálky.',
'017':'Pod hlavou 13,00 mm, dřík Ø4, hlava Ø6,96 × 4,00. Celkem 17,00 mm. Od ART016 odlišuje délka i poloha v sestavě.',
'020':'Čtyři jádrové dutiny Ø1,98 pro M2. Hladká neprovrtaná vnitřní plocha. Tvar vůči spodnímu textilu přebírá osobní stanici.',
'021':'Čtyři otvory Ø2,50 se sedly Ø4,04 pro M2, dvě samostatné M4 na rámové ucho. Cílovou délku závitu i případný výběh změřit.',
'022':'Dřík Ø1,88, hlava Ø3,70 × 1,70, délka celkem 6,85 a pod hlavou 5,15 mm podle zdrojové konstrukce. Drážka nástroje chybí.',
'024':'Modeluje se jen hlava Ø8,5 × 5 mm. Jedno ID pro dvě skupiny po osmi pozicích s identickou hlavou; dvě délky dříků mohou vyžadovat budoucí varianty.',
'026':'Pouze hlava Ø7 × 4,00 mm. Osm pozic/koleno na Ø73,5. Délka se určí ze skutečného sestaveného víka.',
'027':'Základní kotouč Ø124 × 2 mm. Obloukový vnější lem do R73 a X14,8 v lokálním rámci. Montážní sedla v poloměru 65,2 mm.',
'030':'Hlava Ø4,4 × 0,88, dřík Ø2,4, celková délka 4,70, pod hlavou 3,82 mm. Jde o předběžnou geometrii pro pozici M2,5.'}
