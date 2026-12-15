"""Map source CAD bodies to physical pieces, including multi-body schematic screws and belt returns."""
from pathlib import Path
import re,unicodedata,json
D=Path(__file__).resolve().parent
R=D.parents[2]
A=R/'completation/sestava-006-uchyceni-trupu-s08/0.1.0'
def slug(s):
    return re.sub('[^a-z0-9]+','-',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()).strip('-')
def read(p):return json.loads(p.read_text('utf-8-sig'))
def dump(p,v):p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n','utf8')
# (name, group, mating components, retention / service, state)
T={}
def item(i,n,g,h,fix,state='konstrukční návrh'):
    T[str(i)]=(n,g,h,fix,state)
item(49,'Polovina nosného pánevního oblouku','Pánev','050–052, kyčel 005 přes 045/046/047','Obě poloviny spojuje zadní příložka čtyřmi M5; vpředu dvě čtyřbodová rozhraní k příslušným kyčlím.')
item(50,'Zadní spojovací příložka pánve','Pánev','049, 051, 052','Svírá společné dosedací plochy šrouby a maticemi. Při rozpojení obě poloviny podepřít.')
item(51,'Šroub zadního spoje pánve','Pánev','049/050 a 052','Hlava a dřík tvoří jeden šroub; metrická obálka M5, skutečný závit, třída a předpětí otevřené.','obálka spojovacího materiálu')
item(52,'Matice zadního spoje pánve','Pánev','051 a 049/050','Šestihranná obálka M5; ve zdroji není úplný funkční závit. Ověřit shodu šroubu, opření a jištění.','obálka spojovacího materiálu')
item(53,'Objímka zadní stojiny','Rám','049, 054 a 055','Přední a zadní čelist obepínají oblouk; přední část má pokračovat do stojiny. Čtyři průchody páru čelistí. Chybí zadní závit či matice pro svěr.')
item(54,'Šroub objímky zadní stojiny','Rám','053','Stahovací M4 z modelu má hladký dřík. V průchozích čelistech chybí závitový protikus.','otevřený závitový protikus')
item(55,'Zadní stojina pánevního oblouku','Rám','053 a 056','Plynulé napojení na přední čelist a zadní nosnou desku vyžaduje definovaný kovový svar nebo integrální výrobu. Geometrie ukazuje styčné oblasti.')
item(56,'Nosná deska zadní opory','Rám','055, 061 a 071','Deska přenáší reakce obou opor do dvou stojin. Navržený kovový spoj, způsob přivaření a zatížení potřebují ověření.')
item(57,'Tvarované křídlo bederní opěrky','Opěrka','058/059, 060 a 064','Tvarovaná skořepina s žebry a konzolami. Zdroj předpokládá pevné připojení; vazba kov/polymer vyžaduje spoj či zkoušku.')
item(58,'Snímatelná bederní výstelka','Opěrka','057 přes 059','Dva kontaktní pásky na každé straně. Při servisu odlepit a zvednout mimo tělo; tlak, stlačení a odtrh změřit.')
item(59,'Kontaktní páska bederní výstelky','Opěrka','057/058','Každá CAD plocha značí spojený suchý zip; nosný rub, protilehlý textil a lepení nebo šití doladit.','funkční obálka spojeného suchého zipu')
item(60,'Příčné žebro bederní opěrky','Opěrka','057','Příčná nosná spojka obou křídel; definitivní integrace, materiál a spoje na koncích otevřené.')
item(61,'Navařovací patka bederní opěrky','Opěrka','056, 062, 063','Patka navržená k přivaření na nosnou desku. Ověřit kov, svar, závitové pouzdro a dno před utažením.')
item(62,'Odnímatelná příruba bederní opěrky','Opěrka','061/063 a 064','Příruba se šroubuje na patku a nese hloubkovou konzolu. Přístup po sejmutí výstelky.')
item(63,'Šroub příruby bederní opěrky','Opěrka','061 a 062','Obálka M4 s hlavou a dříkem. Dotáhnout až po kontrole skutečného závitu a délky záběru.','obálka spojovacího materiálu')
item(64,'Hloubková konzola bederní opěrky','Opěrka','057/062','Pevná konzola drží odstup křídla. Napojení na přírubu a skořepinu vyžaduje určení spoje.')
item(65,'Tuhý zadní štít torza','Štít','066/067, 069/070, 074','Zakřivená zadní a boční plocha přenáší reakci do čtyř rambových patic. Uchycení polymeru a kontaktních vložek není výrobně dořešeno.'.replace('rambových','ramenních'))
item(66,'Boční výstelka štítu','Štít','065 a 067','Dva čepy označují místa upevnění; chybí doložený pozitivní zámek nebo textilní retence. Ověřit vytažení a čistitelnost.')
item(67,'Čep boční výstelky','Štít','065/066','Hladký čep vymezuje polohu. Geometrie sama nezajišťuje axiální držení měkké vložky.','funkční obálka')
item(68,'Stojina zadního štítu','Štít','069/070, 071/072','Dva šrouby na stojinu kotví do navařovacích patek zadní desky; boční ramena ji spojují se štítem.')
item(69,'Rameno zadního štítu','Štít','068 a 070','Nosné rameno vyžaduje pevný spoj na obou koncích. Zdroj obsahuje kontaktní a překrývající se plochy.')
item(70,'Patice bočního ramene štítu','Štít','065/069','Roznáší zatížení křivého štítu. Šrouby či konkrétní lepení k polymeru nejsou předepsány.')
item(71,'Navařovací patka štítu','Štít','056, 068, 072','Navržený svar k desce. Hladké jádro pro M4; předepisuje se ověření závitu a jeho vytržení.')
item(72,'Šroub stojiny štítu','Štít','068/071','Schématická M4 hlava s dříkem. Závit, délku plného záběru a dotažení určit na dokončeném protikusu.','obálka spojovacího materiálu')
item(73,'Přední tvarovaná výstelka trupu','Trupové pásy','076 do obou úrovní pásu','Přiléhá k pěnám obou pásů při zapnutí. Odnímatelné spojení textilních rubů, způsob přišití a krytí styku nutno navrhnout.','otevřená retence výstelky')
item(74,'Kotva průvlaku trupového pásu','Trupové pásy','065/075','Obálka kotvy. Otevřený modelovaný průvlak či zajištěné zakončení pásu a retence kotvy do štítu vyžadují dopracování.','funkční obálka')
item(75,'Větev nastavitelného trupového pásu','Trupové pásy','074, 076 a 077','Pás a jeho vratný konec jsou jeden textilní střih. Přes stavěcí můstek spony a ukotvení ke štítu. Kontrola skluzu, konce, švu a rozpojení nutná.')
item(76,'Čelní polstrování trupového pásu','Trupové pásy','075/073','Čtyři polstrované úseky na obou pásech. Předpokládané přišití rubu k textilu; stehy a pevnost nejsou ověřeny.')
item(77,'Polovina přední spony trupového pásu','Trupové pásy','075 a protější 077','Jedna polovina tvoří jazyk, druhá dutinu. Můstek drží provlečený vratný konec. Chybí ověřená pružná západka, předepsaná síla a vybraná skutečná spona.','obálka poloviny přezky')
item(78,'Dělené sedlo kotvy bederního pásu','Bederní pás','049, 079, 080 a 082','Tvarově obejme rám; dvě M4 a matice vytvářejí svěr. Horní polovina nese vzpěry. Ověřit tření a odolnost proti pootočení.')
item(79,'Šroub sedla bederního pásu','Bederní pás','078/080','Dva příčné M4 na sedlo. Hlava s dříkem tvoří jeden díl. Závit není zobrazen.','obálka spojovacího materiálu')
item(80,'Matice sedla bederního pásu','Bederní pás','078/079','Předpokládaná šestihranná matice M4; zjistit skutečný závit, zajištění a opření.','obálka spojovacího materiálu')
item(81,'Oblouková vodicí deska bederního pásu','Bederní pás','082 a kladky 084','Dvě kladky Ø8 v modelové drážce 8,8. Vodicí plech přenáší zatížení do pevných vzpěr.')
item(82,'Ohnutá vzpěra bederního vedení','Bederní pás','078/081','Každá souvislá navržená vzpěra má čtyři CAD úseky mezi sedlem a deskou. Pro výrobu vyřešit poloměry, svary a únavu.')
item(83,'Bočnice bederního vozíku','Bederní pás','081/084/085 a 089','Dvě příložky zachycují sestavu po stranách drážky. Axiální jištění čepu není v podkladu uzavřeno.')
item(84,'Kladka bederního vozíku','Bederní pás','081/083/085','Vodicí kladka obepíná čep a je mezi bočnicemi. Ověřit vedení v drážce pod zatížením.')
item(85,'Čep kladky bederního vozíku','Bederní pás','083/084','Model má válcový čep; chybí mechanický detail jeho jištění proti vysunutí.','otevřené jištění čepu')
item(86,'Pevná výztuha bederního křídla','Bederní pás','087/088,089/090','Pevný polotovar pracuje přes boční přípoj s vozíkem. K čalounění a nášivkám nutno předepsat spoj.')
item(87,'Polstrované křídlo bederního pásu','Bederní pás','086 přes 088','Měkké křídlo je snímatelné z kontaktních míst a sleduje bok. Předepsat kontaktní textil, rub a zkoušku odtrhu.')
item(88,'Kontaktní plocha bederní výstelky','Bederní pás','086/087','Dvě modelové kontaktní plochy na každém křídle. Představují polohu spojených textilních protikusů; rozpis materiálu otevřený.','funkční obálka spojeného suchého zipu')
item(89,'Přípoj bederního křídla na vozík','Bederní pás','083/086','Válcová obálka spojuje místa na křídle a vozíku. Otevřené spoje obou konců a odolnost vůči momentu.','funkční obálka')
item(90,'Kotvicí nášivka bederního pásu','Bederní pás','086 a 091/092','Polohová obálka nášivky. Navrhnout textilní plochu, šev nebo nýtování; zdroj nemá specifikaci stehu.','funkční obálka')
item(91,'Přední tahová větev bederního pásu','Bederní pás','090/093','Textilní větev s vlastním vratným koncem kolem můstku. Kontrolovat tření nastavovače a ukotvení konce.')
item(92,'Zadní spojovací větev bederního pásu','Bederní pás','090 na zadních koncích 086','Dvě půlky zadní spojovací textilie navazují u zad. Spoj u středu a krajní švy vyžadují předpis.')
item(93,'Polovina přezky bederního pásu','Bederní pás','091 a protilehlá 093','Spona má dvě samostatné poloviny s průvleky a vratnými můstky. Výběr skutečného uzávěru a jištění proti rozepnutí je otevřený.','obálka poloviny přezky')
def classify(n):
    raw=n;seq=int(n[-3:]) if re.search(r'\.\d{3}$',n) else 0
    n=re.sub(r'\.\d{3}$','',n);part=n.split(' | ',1)[-1]
    if 'polovina pánevní výztuhy' in n:return 49,n
    if n.startswith('FIT pánev | zadní spojovací příložka'):return 50,n
    if 'FIT pánev | spoj M5' in n:return (52 if 'matice' in n else 51),re.sub('hlava|dřík','šroub',n)
    for prefix,items in [
      ('Nosič',[('objímka',53),('stahovací M4',54),('hlava M4',54),('stojina oblouku',55),('zádová deska',56)]),
      ('Opěrka',[('tvarovaná skořepina',57),('odnímatelná výstelka',58),('suchý zip',59),('zadní spojovací žebro',60),('navařovací patka',61),('horní navařovací',61),('odnímatelná příruba',62),('horní příruba',62),('montážní dřík',63),('hlava M4',63),('horní dřík',63),('horní hlava',63),('hloubková konzola',64),('horní hloubková',64)]),
      ('Trup',[('pevný zadní štít',65),('měkká boční',66),('čep vložky',67),('nosná stojina',68),('rameno křídla',69),('patice ramene',70),('navařovací patka',71),('šroub M4',72),('hlava M4',72),('přední polstrovaná',73)]),
      ('Pás',[('nosný průvlak',74),('popruh',75),('vratný konec',75),('hrudní polstrování',76),('přední spona',77),('západkový jazyk',77),('horní okraj spony',77),('dolní okraj spony',77),('kryt jazyku',77),('záda spony',77),('stavěcí můstek',77)]),
      ('Bedra',[('dělené sedlo',78),('svorník sedla',79),('hlava sedla',79),('matice sedla',80),('pevná oblouková',81),('žebro pevné',82),('pohyblivá příložka',83),('nosná kladka',84),('čep kladky',85),('pevná výztuha',86),('odnímatelné polstrované',87),('plocha spoje',88),('pevné spojení',89),('kotvicí nášivka',90),('přední tahový',91),('vratný konec',91),('zadní spojovací',92),('spona',93),('jazyk',93),('okraj průvleku',93),('stavěcí můstek',93),('horní okraj',93),('dolní okraj',93),('čelo spony',93),('záda spony',93)])]:
        if not n.startswith(prefix+' | '):continue
        for txt,i in items:
            if not (part.startswith(txt) or (i==90 and txt in part)):continue
            if i in (54,63,72,79):
                key=re.sub('stahovací M4|hlava M4|montážní dřík M4|šroub M4|horní dřík M4|horní hlava M4|svorník sedla|hlava sedla',lambda m:'horní šroub' if m[0].startswith('horní') else 'šroub',raw)
            elif i in (75,77,91,93):key=' '.join(part.split()[-(2 if i in (75,77) else 1):])
            elif i==82:key=part[-1]+' '+str(seq//4+1)
            else:key=raw
            return i,key
    return None
