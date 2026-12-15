"""Functional article families. One line identifies the repeating physical supply item."""
from pathlib import Path
import re,unicodedata
DIR=Path(__file__).resolve().parent
ROOT=DIR.parents[2]
S08=ROOT/'case_study/patni-misky-eu47/0.8.0/prima-holen-p001.blend'
P001=ROOT/'product/michal-havelec-0.1.0/sestava.blend'
MAIN=ROOT/'design/hlavni-model/osazena-strana.blend'
REG=ROOT/'completation'
MOUNT=REG/'sestava-002-holen-s08'
REV='0.1.0'
# id; name; category; functional interface. A/B names on chamber ends describe locations.
catalogue="""
013;Holenní nosník s kolenním unášečem;nosník;Dolní konec dosedá do ART005. Nahoře je unášeč vnitřního kroužku a prst dorazu součástí sítě nosníku. Otvory unášeče jsou na kružnici Ø65.
014;Vnitřní čelist bércové manžety;čelist;Čelist obejme vnitřní plochu nosníku. Jazýček připojuje vnější destičku pásu. Dva příčné M4 upevňují protilehlou čelist.
015;Vnější čelist objímky bérce;čelist;Vnější polovina objímky má zahloubená sedla pro dvě hlavy M4. Vnitřní tvar kopíruje konkrétní stanici nosníku.
016;Šroub dělené objímky M4;šroub;Přichází z vnějšku přes pohledovou čelist, původní dřík Ø4 a hlava Ø6,96 × 4. Vnitřní čelist obsahuje jádro Ø3,3.
017;Přípojný šroub destičky M4;šroub;Dva příčné M4 spojují kotevní jazýček s tvarovanou vnější destičkou. Hlava Ø6,96 × 4, pohledové sedlo přístupné od rámu.
018;Textilní pás bércové manžety;textil;Nosný pás obepíná měkkou výstelku. P001 předepisuje délku střední linie 440 mm pod kolenem a 473 mm na lýtku. Rozvin, zakončení a šití otevřené.
019;Měkká bércová výstelka;pěna;Vyjímatelná měkká vrstva mezi kůží a páskem. Rozměr je pro figurínu P001, skutečné stlačení a odlehčení hran ověřit na tvarovém přípravku.
020;Hladká vnitřní přítlačná destička;deska;Hladká strana směřuje k noze. Čtyři šrouby M2 spojují vnější destičku, pás a vnitřní díl bez vyčnívající hlavy ke kůži.
021;Vnější přítlačná destička s přípojem;deska;Na rámové straně drží pás čtyřmi M2 a přenáší sílu přes dva přípojné M4 do vnitřní čelisti. Tvarované sedlo vychází z P001.
022;Šroub přítlačných destiček M2;šroub;Ve zdroji je plný dřík Ø1,88 a hlava Ø3,70, pouze obálka pohonu a závitu. Čtyři pozice v manžetě směřují od nohy k rámu.
023;Zkřížené ložisko IKO CRBF5515ATUU;ložisko;Jeden katalogový montážní celek. Ø55 × Ø120 × 15 mm. Vnitřní 8× M5 na Ø65, vnější 8× Ø5,5 na Ø105. Kroužky a 32 schematických válečků jsou rozpis CAD reprezentace.
024;Upevnění kroužku a unášeče M5;hlava;Na koleno 8 pozic vnějšího kroužku na Ø105 a 8 pozic unášeče na Ø65. Ve zdroji je jen hlava Ø8,5 × 5 s kapsou imbusu. Délka, standard a případné rozdílné šrouby obou kružnic zůstávají otevřené.
025;Vnější víko pasivního kolena;víko;Víko P001 Ø103 × 5 mm má 8 jádrových otvorů Ø3,3 na Ø73,5. Závit, utěsnění a délku příslušných M4 je nutné doplnit.
026;Upevnění vnějšího pasivního víka M4;hlava;Osm pozic na Ø73,5. S08 zobrazuje jen hlavy. Dosah do slepého závitu víka, způsob zajištění i konečná délka nejsou definovány.
027;Vnitřní clona kolenního dorazu;clona;Tělová clona zakrývá dráhu dorazu. Dvě sedla Ø4,7 a otvory Ø2,7 pro šrouby do lepených patek. Není součástí nosné cesty.
028;Kotevní patka vnitřní clony;patka;Patka Ø7 × 3,15 mm, modelové jádro Ø2,1. Lepí se na pevnou čelist a drží šroub clony. Určit skutečný závit, lepenou plochu a odtrh.
029;Lepicí film kotevní patky;film;Kruhová vrstva Ø7 × 0,25 mm mezi kotevní patkou a pevným dílem, dvě místa na koleno.
030;Šroub kotevní patky clony M2,5;šroub;V sestavě dvě hlavy a dva samostatně nakreslené dříky. Každý pár zde tvoří jeden skutečný šroub. Obálka Ø2,4, hlava Ø4,4 × 0,88, celková délka 4,70.
031;Měkký lem čelní clony;pryž;Pružná kruhová obruba tvoří hranu průchodu u rotujícího překryvu. R60,9 až 61,66. Uchycení a držení profilu ověřit.
032;Rotující překryv kolena;clona;Prstencový kotouč R20,5 až 59,85 na pohyblivém unášeči překrývá přístup na tělové straně. Při pohybu musí míjet pevný lem.
033;Lepené prstencové sedlo překryvu;film;Prstencová mezivrstva R21 až 26, tloušťka 0,54. Přenáší upevnění překryvu na pohyblivý díl.
034;Zadní kapsa dorazu;clona;Zadní sektorová stěna přes dráhu 90° včetně bočního přesahu, R60,55 až 75,6. Navazuje na pevné přepážky včetně jejich lepených okrajů.
035;Vratný lem zadní kapsy;clona;Vratná sektorová stěna R60,55 až 61,65, spojuje se s kapsou při vnitřním okraji.
036;Přepážka zadní kapsy;clona;Jedna u každého konce zdvihu. Radiální rozsah R39,6 až 60,65 a úhlový výsek 1,55°. Odděluje dráhu prstu od přístupné hrany.
037;Stírací břit přepážky;pryž;Na obou koncích u vnitřního poloměru přepážky, R39,48 až 39,95. Zkoušet měkkou hranu a odolnost proti uvolnění.
038;Těsnění přepážky;pryž;Úzký koncový profil R60,85 až 69,48. Jde o geometrickou obálku v místech A a B.
039;Spoj přepážky;clona;Spojovací sektor s přesahem R60,3 až 60,7 mezi přepážkou a stěnou. Určit technologii spojení i rozměr svaru nebo lepené spáry.
040;Sedlo přepážky;clona;Podklad na pevné části, rozsah R58,8 až 60,65. Navazuje na samostatný tenký film.
041;Vnitřní film zadní kapsy;film;Lepená sektorová vrstva mezi sedlem a protikusem, R60,65 až 60,89. Zkontrolovat tloušťku ve stlačení.
042;Měkká pata zadní kapsy;pryž;Doplňková poddajná patka pouze na konci A, R39,6 až 41,25. Zdroj ji na konci B nepoužívá.
043;Vnější patka zadní kapsy;clona;Spojovací patka při vnějším poloměru obou konců, R69,75 až 74,7. Lepí se přes film k pevnému rozhraní.
044;Film vnější patky;film;Tenký sektor mezi patkou a čelistí R69,53 až 69,75. Ve studii jsou oba konce A/B.
""".strip()
C={i:(n,typ,info) for i,n,typ,info in (r.split(';') for r in catalogue.splitlines())}
def slug(t):return re.sub(r'[^a-z0-9]+','-',unicodedata.normalize('NFKD',t.lower()).encode('ascii','ignore').decode()).strip('-')
def folder(i):return REG/(i+'_'+slug(C[i][0]))
def classify(n,c):
    if 'Koleno IKO | ' in n:
        if 'váleček' in n or 'IKO pevný' in n or 'IKO otočný' in n:return '023'
        if 'M5' in n:return '024'
        if 'hlava M4' in n:return '026'
    if 'vnější pasivní víko' in n and 'Koleno' in n:return '025'
    if c=='Kryty dorazů' and n.startswith('Koleno '):
        label=n.split(' | ')[-1]
        for j,k in enumerate(['vnitřní clona','patka závitové','lepicí film patky','zapuštěná hlava','měkký lem čelní','rotující překryv','lepené sedlo překryvu','zadní kapsa','vratný lem','přepážka zadní','stírací břit','těsnění zadní','spoj přepážky','sedlo přepážky','vnitřní film','měkká pata','patka zadní','film zadní']):
            if label.startswith(k):return str(27+j).zfill(3)
        if label.startswith('dřík M2'):return '030'
    if n.startswith('S08 ') and 'nosná holenní kost' in n:return '013'
    if ('Pod kolenem' in n or n.startswith('S08 ')) and 'nosná čelist' in n:
        return '015' if 'vnější' in n else '014'
    if 'šroub dělené objímky' in n and ('Pod kolenem' in n or n.startswith('S08 ')):return '016'
    if 'přípoj M4' in n and ('Podkolenní upínka' in n or 'držák lýtka' in n):return '017'
    if 'bérec |' in n:
        for i,k in [('018','textilní nosný'),('019','výstelka'),('020','hladká přítlačná'),('021','vnější destička'),('022','šroub M2')]:
            if k in n:return i
    return None

