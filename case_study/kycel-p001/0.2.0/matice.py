"""Produce the mounting register per physical piece and compare pinned article geometry with the knee."""
from pathlib import Path
import json, os, re
from collections import Counter
D=Path(__file__).resolve().parent
R=D.parents[2]
A=R/'completation/sestava-005-kycel-s08/0.2.0'
K=R/'completation/sestava-002-holen-s08/0.5.0'
def read(p):return json.loads(p.read_text(encoding='utf8'))
def save(p,lines):p.write_text('\n'.join(lines)+'\n',encoding='utf8')
def relative(p,d):return os.path.relpath(p,d).replace(os.sep,'/')
def key(r):return tuple(r[n] for n in ('article_id','variant','version'))
routes={
'023':('045/024 vnější; REF-STEHNO/024 vnitřní','Oba rastry svírají čelní plochy. Kroužky a zkřížené válečky vedou axiálně a radiálně a přenášejí klopný moment.','Po uvolnění obou rastrů odebrat jako nakupovanou jednotku; tolerance a předpětí dle IKO.'),
'024i':('REF-STEHNO → vnitřní závit 023','Hlava přitlačuje přírubu. Na Ø65 je 8× pravý M5×12, zasunutí 9,2 mm, 5,8 mm k výstupu. Rozteč zachycuje moment.','Po sejmutí krytů podpírat unášeč a postupně odlehčit. Ověřit dotažení, plný závit a jištění dle výrobce.'),
'024v':('vnější kroužek 023 → pilot M5 v 045','Na Ø105 jde 8× M5×16 přes osazený průchod do 045, sevření 9,6 mm, zasunutí 6,4 mm, rezerva ke dnu 2,6 mm.','Po sejmutí stehenního protikusu. Skutečný vnitřní závit, tuhost a dotažení vyžadují vzorek.'),
'025':('045 / 8×026','Osové sevření osmi hlavami, obvodový moment a smyk předpětím. Dírky protikusu jsou modelované jako piloty pro závit.','Po odebrání ložiska vyjmout 026; zkontrolovat pevnost závitů a deformaci víka.'),
'026':('045 → 025','Na Ø73,5 jde osm M4×8 se sevřením 3,5 a zasunutím 4,5, zbývá 0,5 mm k vnějšímu čelu.','Hlavy přístupné od ložiska až po jeho odebrání. Ověřit závit a jištění.'),
'028':('045 přes 029 / 030','Patka se svým závitovým protikusem je lepená na 045; film nese i odtrh pod hlavou 030.','Po vyjmutí 030 může zůstat na 045. Při sejmutí obnovit film; ověřit smyk i odtrh.'),
'029':('028 ↔ 045','Návrhové oboustranné lepení kruhovou plochou do 38,5 mm². Bez adheze není žádný zámek do nosiče.','Po rozlepení vyměnit. Měřit přípravu materiálu, smyk, odtrh, vliv vlhkosti a stárnutí.'),
'030':('048 → 028','Zakázkový pravý M2,5×0,45, L3,20, zapuštění hlavy Ø4,4×0,88, AF1,70 hluboký 0,47. Zasunutí 2,10, rezerva 0,80 mm.','Povolit od těla, chránit patku před protočením. Ověřit limit mělkého imbusu a skutečný vnitřní závit.'),
'031':('048 / 6 vlastních zámků','Šest hlav Ø1,88 v dutinách Ø1,96, krčky Ø1,06 za hrdly Ø1,14. Rozmístění brání pootočení i odsunutí.','Sejmout společně s 048. Pružné vmáčknutí nebo zalití v lůžku musí ověřit vzorek; pevnost krčku a stěny 0,25 mm otevřená.'),
'032':('REF-STEHNO přes 033','Pohyblivý kotouč drží smykem a tahem prstencového filmu. Překrytí vůči pevnému krytu je volné.','Při oddělení od stehna vyměnit 033; odtrh, tření a únava nejsou změřeny.'),
'033':('032 ↔ REF-STEHNO','Navržený lepicí prstenec R21–26, plocha cca 738 mm², tloušťka 0,55 mm.','Při výměně očistit obě čela, ověřit lepicí systém a výšku po stlačení.'),
'034':('045 přes 2×041 + 2×044','Čtyři lepená sedla orientovaná v různých směrech. Obě přepážky, vratné části a kapsy pro 037/038/042 tvoří jedno těleso.','Po odloučení filmů a odstrojení včetně patek vysunout k tělu. Obětované filmy vyměnit, měřit odtrh a otěr.'),
'037':('034 / podříznutí v místě A nebo B','Tvarová hlava 3,90 za krčkem 2,70 mm omezuje vytažení, koncové stěny drží proti podélnému posunu.','Vyjmout s komorou; vyzkoušet pružnou montáž, vytržení, trvalou deformaci a opotřebení.'),
'038':('034 / sedlo měkkého těsnění','Hlava 0,98 × 2,50 za hrdlem pro krček 0,64 × 1,60, boční stěny vedou tvar.','Vyjmout s komorou; ověřit deformaci při vložení a odtržení hlavy.'),
'041':('034 ↔ 045','Vnitřní zakřivená lepicí plocha cca 51 mm² na film. Obě čela mají v modelu měřené dosednutí.','Výměna při sejmutí komory, ověřit skutečné pokrytí včetně krajního přechodu a odtrh.'),
'042':('034 / kapsa na konci B','Měkká pata má zachycenou hlavu 3,95 × 0,63. Je tvarově vedena proti vytažení i pootočení.','Vyjmout s komorou. Měřit vytržení, tlak a deformaci po cyklech.'),
'044':('034 ↔ 045','Vnější lepená patka, cca 19 mm² na film. Přenáší smyk a odtrh paralelně s 041.','Výměna po rozlepení, kvalifikovat vytvrzení a krajní případy odtrhu.'),
'045':('REF-PANEV + 046/047 / pevný kroužek 023','Čtyři šrouby spojují plochy a nesou tah, čelní tření zachycuje smyk a moment. Po prokluzu nastává styk dříků s průchody. Integrální konce zachycují prst stehna.','Před uvolněním 047 podepřít oba členy, ověřit tuhost, tření, únavu a trvalé posunutí.'),
'046':('045 / 4×047 / přes REF-PANEV','Příložka se čtyřmi pravými šroubovicemi M4×0,70 opřená zezadu o 045 brání axiálnímu vysunutí. Soustava čtyř os přenáší krouticí moment a drží příložku proti protočení.','Přidržet při posledním šroubu; vysunout k tělu. Ověřit čtyři závity kalibrem a zkouškou vytržení.'),
'047':('REF-PANEV → 045 → 046','Hlava Ø7 × 4 sedí na pánvi, pravý M4×16 závituje do 046. Mezi díly 6+6 mm, zasunutí 4,0 mm a ke konci 1,5 mm.','AF3 zvenku. Po dosažení a ověření předpětí navrhnout rozebíratelné jištění kovového závitu a kontrolní značku. Ověřit vibrace a možnost demontáže.'),
'048':('2×030 do 028 přes 029 na 045 / lem 031','Dvě oddělené osy a předpětí přidržují pevnou clonu. Šest dutin drží 031, souběžné krytí kolem 032 umožňuje pohyb.','Po vyjmutí obou 030 sejmout dovnitř jako modul s 031. Změřit pevnost patek, ochranu ve spáře a účinek otěru.')}
def run():
    data=read(D/'soupis.json');a=read(A/'composer.json');b=read(K/'composer.json')
    knee={key(r):r for r in b['components']}
    ids=Counter();matrix=['# Vazba každého fyzického kusu · kyčle P001','',
        '104 řádků odpovídá oběma kyčlím. Označení X+ patří pravé, X− levé. Katalogové ložisko je v tabulce jediná položka na stranu. Pozice v modelu označuje sestavený díl, i když původní jméno nese slovo hlava nebo dřík. Čtyři samostatné ořezané reference pánve a stehna vymezují montážní rozhraní. Stav 11. 12. 2026.','',
        '| Pozice | ART a katalogová varianta | Umístění dle zdroje | Hostitel a protikus | Zachycení | Servis a otevřená zkouška |','|---|---|---|---|---|---|']
    for row in data:
        i,k,s=row['i'],row['k'],row['side'];which=i+('i' if k.startswith('vnitrni') else 'v') if i=='024' else i
        h,x,y=routes[which]; ids[s]+=1
        name=row['source'][0].replace('|','/'); label=s.replace('X+','P').replace('X−','L')+f'{ids[s]:02d}'
        matrix.append(f"| {label} | [{i} · {k}]({relative(R/row['path'],D)}) | {name} | {h} | {x} | {y} |")
    assert set(ids.values())=={52}
    matrix+=['','[Měření obou kontaktních ploch filmů, klíčů, šroubovic a přístupů](overeni.json) · [Ověření servisních drah a dosednutí příložky](servis.json) · [Měřené rastry všech IKO a víkových šroubů](../0.1.0/rastry.json) · [Přesné původní názvy přispívajících sítí](soupis.json).']
    save(D/'matice.md',matrix)
    comp=['# Které díly sdílí koleno s kyčlí','',
        'Porovnání podle čísla artiklu, varianty, revize a skutečné cesty k modelu. Koleno 002 získalo pozitivní zámky a lepicí sedla ve verzi 0.4.0, verze 0.5.0 zachovala jeho kloubovou část při oddělení manžet. Obě porovnávané sestavy používají sérii S08 a pasivní provedení. Stav 11. 12. 2026.','',
        '| Artikl | Varianta | Revize | Kusů v obou kyčlích | Model z 002/0.5.0 |','|---|---|---|---:|---|']
    same=0
    for row in a['components']:
        k=key(row); other=knee.get(k)
        if other:
            assert (A/row['model']).resolve()==(K/other['model']).resolve()
            same+=row['quantity']
        comp.append('| '+' | '.join([*k,str(row['quantity']),'shodný' if other else 'kyčelní geometrie'])+' |')
    assert same==88
    comp+=['',f'Přesný odkaz na tentýž katalogový model má {same} ze 104 kusů. 16 kyčelních kusů tvoří dvě 034, dvě stranové nosné 045, dvě 046, osm 047 a dvě 048. Pro 027 kolena je kyčelním protějškem 048, pro pevný protikus kolena je to 045. Stehenní protikus má přírubu a prst jako součást svého nosníku. Čísla 035, 036, 039, 040 a 043 představovala dílčí prvky starší kapsy. Jsou součástmi pevné 034; samostatný fyzický díl se za ně nevydává.','',
        'Kapsa kolena obepíná 90°, kyčle 60°. Na kyčli leží jediná měkká pata na konci B. Kyčelní A přijímá kolenní B z protější nohy, kyčelní B odpovídá protějšímu A. U 037/038/041/042/044 se převádí koncový profil prostorovou rotací se zachováním geometrie. Tato záměna polohy vysvětluje opačný stranový název na katalogovém dílu. 031 a 033 používají polohu ze stejné strany. Na 034 mají pravý a levý kus vlastní katalogový model, aby orientace servisních úlev a klíčů konce B zůstala jednoznačná.','',
        '[Kolenní matice 002/0.4.0](../../holen-p001/0.4.0/matice.md) · [Koleno 002/0.5.0](../../../completation/sestava-002-holen-s08/0.5.0/composer.json) · [Kyčel 005/0.2.0](../../../completation/sestava-005-kycel-s08/0.2.0/composer.json) · [Přenos filmů na změřenou pánevní plochu](filmy.json).']
    save(D/'srovnani.md',comp)
if __name__=='__main__':run()
