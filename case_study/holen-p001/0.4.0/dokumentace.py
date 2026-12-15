import sys,json,collections,os,re,shutil
from pathlib import Path
D=Path(__file__).resolve().parent;sys.dont_write_bytecode=True;sys.path[:0]=[str(D),str(D.parent/'0.1.0')]
from katalog import ROOT,C,folder,REG,MOUNT
from materialy import T
from vazby import ROWS
def get(name):return json.loads((D/name).read_text(encoding='utf8'))
def put(path,text):path.write_text(text.strip()+'\n',encoding='utf8')
def link(at,path,title):return '['+title+']('+os.path.relpath(path,at).replace(chr(92),'/')+')'
def fmt(x):return f'{x:.2f}'.replace('.',',')
old=get('../0.1.0/data.json');arts=get('artikly.json');out=get('overeni.json');after=get('po.json');before=get('pred.json');screws=get('sroubove-spoje.json')
removed={'035','036','039','040','043'}
mat=lambda i:{'018':'Oboustranný kontaktní textil, složení a plošná hmotnost k výběru.','019':'Jednodílný měkký tvarovaný elastomer, tvrdost a pevnost krčku k ověření.','022':'Nerez A2-70, ISO 4762 M2×4, rozměrový kandidát.','030':'Ocel, zakázková nízká hlava. Tvrdost a mezní moment otevřené.'}.get(i,T[C[i][1]][0])
by=collections.defaultdict(list)
for r in arts:by[r['i']].append(r)
study=D/'README.md'
for i,rs in by.items():
    host,fix,service=ROWS[i];page=folder(i)/'README.md';nav=[]
    for r in sorted(rs,key=lambda r:r['k']):
        at=ROOT/r['path'];k=r['k'];source=link(at,study,'studie a zdrojové kontroly');q=link(at,D/'po.json','měření sousedství');name=C[i][0]
        if i=='022':source+=' · [Exkalibr OTH014545, A2-70, 11. 12. 2026](https://www.exkalibr.cz/iso4762-sroub-valcova-hlava-vnitrni-sestihran-m2x4-nerez-a2-din-912-baleni-500ks-_d236956.html)'
        dims=' × '.join(fmt(v) for v in r['size_mm']); title='ART'+i+' · '+name
        put(at/'popis.md',f"""# {title}

Varianta **{k}**, konstrukce **0.2.0**, studie **0.4.0**. P001 v životní velikosti. V obou nohách dohromady {r['count']} ks této varianty. [Blender](model.blend) · [kótovaný výkres](vykres.pdf) · [umístění a okolí](umisteni.png) · [kontrola na přípravku](zatezovy-test.md).

**Kam patří.** {host}. {fix}

**Jak se vyjímá.** {service}

**Materiál a rozměry.** {mat(i)} Obálka X × Y × Z v neutrální montáži {dims} mm, objem jednoho kusu {fmt(r['volume_cm3'])} cm³. Samostatný model má počátek uprostřed této obálky. Závitové piloty jsou kreslené jako válce. Uzavřenou síť samostatného dílu jsme po uložení znovu otevřeli a proměřili 11. 12. 2026. Tolerance, životnost a návrhové zatížení vyžadují vzorek. {source} · {q}.
""")
        put(at/'zatezovy-test.md',f"""# ART{i} · Ověření na přípravku

Varianta {k}, 0.2.0. Plán zkoušky, fyzická zkouška dosud neprovedena.

Osadit skutečný protikus {host} a projít celou montáž i rozebrání. {service} Změřit vůli a polohu před zatížením a po demontáži, zaznamenat trvalou deformaci, uvolnění nebo poškození. {T[C[i][1]][3]} Stanovit mezní sílu, cykly a předepsaný bezpečnostní součinitel před zkouškou podle zatížení konkrétního rozhraní. Stav CAD je doložen v {source}.
""")
        nav.append('| '+k+' | '+str(r['count'])+' | '+' · '.join(link(page.parent,at/n,t) for n,t in [('model.blend','Blender'),('vykres.pdf','PDF'),('popis.md','karta'),('umisteni.png','poloha')])+' |')
    put(page,'# ART'+i+' · '+C[i][0]+'\n\nAktuální konstrukce 0.2.0 pro '+link(page.parent,study,'audit montáže 0.4.0')+'. '+fix+'\n\n| Varianta | Ks v obou nohách | Podklady |\n|---|---:|---|\n'+'\n'.join(nav))
for i in removed:
    page=folder(i)/'README.md';s=page.read_text(encoding='utf8');marker='**Od revize 0.4.0'
    if marker not in s:s=s.replace('\n','\n\n'+marker+' sestavy je tato geometrie integrální součástí [ART034](../034_zadni-kapsa-dorazu/README.md).** Samostatné soubory níže jsou archiv první verze. [Měření a servis](../../case_study/holen-p001/0.4.0/README.md).\n',1);put(page,s)
def localarchive(path,f):
    if (path/'archiv/0.1.0'/f).exists():return path/'archiv/0.1.0'/f
    return path/f
# Keep old release links in the snapshot pointing to the geometry issued at the time.
hist=MOUNT/'0.3.0-README.md'
if not hist.exists():
    content=(MOUNT/'README.md').read_text(encoding='utf8')
    content=re.sub(r'\]\((\.\./[^)]+)\)',lambda m:']('+os.path.relpath(localarchive((MOUNT/m[1]).resolve().parent,(MOUNT/m[1]).name),MOUNT).replace(chr(92),'/')+')',content)
    put(hist,content)
count=collections.Counter()
for r in old['pieces']:count[r['i']]+=1
order=sorted(C)
matrix=['# Vazby všech artiklů od ART005 po koleno','Každý řádek uvádí hostitele, způsob zachycení a servis. Nula ve sloupci 0.4.0 znamená, že dané místo je nyní součástí ART034. Tření, lepení a měkké zámky čekají na fyzickou zkoušku.',
'| Artikl | Ks 0.3.0 → 0.4.0 | Hostitel / protikus | Zachycení ve směrech zatížení | Demontáž a otevřená zkouška |','|---|---:|---|---|---|']
for i in ['005','011','012',*order]:
    h,fx,sv=ROWS[i];nr=f"{count[i]} → {0 if i in removed else count[i]}" if i in C else '2 ref.';matrix.append('| '+i+' | '+nr+' | '+h+' | '+fx+' | '+sv+' |')
matrix+=['','## Jednotlivé obsazené pozice','V následující tabulce je každá vstupní fyzická pozice samostatně. Ložisko je uvedeno jednou za koleno; interní kroužky a 32 schematických válečků jsou rozvedeny v soupisu 0.1.0. Metrika d je nejmenší nalezená vzdálenost vzorkovaných vrcholů nebo těžišť stěn od ploch protikusu v mm. Nula zahrnuje dosednutí i průnik trojúhelníků. Sama o sobě nedokazuje tvarové držení.','| ID | Strana a poloha zdroje | Stav | Nejbližší vybrané protikusy 0.4.0 |','|---|---|---|---|']
for p in old['pieces']:
    i=p['i'];src=p['source'][0];tag=p['side'];matches=[v for v in after.values() if v['source'] in p['source'] and v['side']==tag and v['id']==i]
    state='V těle 034' if i in removed else 'Katalogová jednotka' if i=='023' else 'Osazeno'
    links='; '.join(h+' '+fmt(min(x[1] for x in lst)) for h,lst in (matches[0]['links'] if matches else {}).items() if lst)
    if i in removed:links='Souvislá jediná síť ART034 na '+tag
    if i=='023':links='Kroužky přes 024; válečky interně uloženy výrobcem'
    matrix.append('| '+i+' | '+tag+' · '+src.replace('|','/')+' | '+state+' | '+links+' |')
for n,row in after.items():
    if row['id'] not in ('005','011','012'):continue
    matrix.append('| '+row['id']+' | '+n.replace('|','/')+' | Reference 001 | '+', '.join(k+' '+fmt(min(v[1] for v in l)) for k,l in row['links'].items() if l)+' |')
put(D/'matice.md','\n\n'.join(matrix[:2])+'\n\n'+'\n'.join(matrix[2:]))
bom=['# Sestava 002 · pasivní holeň S08 s kolenem','[Montážní Blender 0.4.0](0.4.0/sestava.blend) · [matice každého upevnění](../../case_study/holen-p001/0.4.0/matice.md) · [rozpad](../../case_study/holen-p001/0.4.0/rozpad.png) · [předchozí kusovník a montáž 0.3.0](0.3.0-README.md).','**150 účtovaných fyzických dílů dohromady, 75 na nohu.** Devět funkcí na každém koleni bylo původně oddělených. Nyní je obsahuje tělo kapsy ART034. ART005, ART011/012 a konce stehenních nosičů jsou zobrazené jako reference. Pro kontrolu použít **Ovládání | rozpad a úhel pasivního kolena**, vlastnosti **Rozpad** a **Koleno °**.','| ID | Varianta | Revize dílu | Ks na pár | g/kus | Podklady |','|---|---|---|---:|---:|---|']
total=0;unknown=0;qty=0
for i in order:
    if i in removed:
        bom.append('| '+i+' | integrální funkce 034 | — | 0 | v ART034 | '+link(MOUNT,folder(i)/'README.md','historie')+' |');continue
    if i in by:
        rows=[(r['k'],'0.2.0',r['count'],r['volume_cm3'],ROOT/r['path']) for r in by[i]]
    elif i=='024':
        dat=get('../0.2.0/srouby.json');rows=[(k,'0.2.0',16,val['volume_cm3'],folder(i)/'varianty'/k) for k,val in dat.items()]
    elif i=='026':
        rows=[('spolecna','0.2.0',16,get('../0.3.0/sroub.json')['hmotnost_g_pri_7_85']/7.85,folder(i))]
    else:rows=[(r['k'],'0.1.0',r['count'],r['vol_cm3'],(ROOT/r['file']).parent) for r in old['article'] if r['i']==i]
    for k,rev,n,vol,at in rows:
        rho=7.85 if i in ('024','026','030') else 7.9 if i=='022' else T[C[i][1]][1];mass=960 if i=='023' else vol*rho if rho else None
        if mass is None:unknown+=n
        else:total+=n*mass
        qty+=n
        bom.append('| '+i+' · '+C[i][0]+' | '+k+' | '+rev+' | '+str(n)+' | '+(fmt(mass) if mass else 'otevřená')+' | '+' · '.join(link(MOUNT,at/f,t) for f,t in [('popis.md','karta'),('model.blend','Blender'),('vykres.pdf','PDF'),('umisteni.png','poloha')])+' |')
assert qty==150
bom+=['',f'Známé a odhadnuté hmotnosti dohromady **{fmt(total/1000)} kg**; dalších {unknown} pozic vyžaduje váhu nebo materiálový list. Dvě jednotky IKO jsou podle katalogu 1,920 kg. Celková hmotnost ani únosnost zatím nejsou ověřené.',
'Cena páru IKO dle předchozího ověření 11. 12. 2026 je 1 153,22 GBP bez DPH. Rozměrový kandidát ART022 M2×4 je nabízen po balení 500 ks za 176 Kč s DPH, tedy 0,352 Kč/ks nebo 5,63 Kč za 16 spotřebovaných kusů při nákupu celého balení. Zakázkové díly a dodaná cena celé sestavy jsou otevřené. [IKO](https://qualitybearingsonline.co.uk/products/crbf5515atuu-iko-mounted-holed-sealed-crossed-roller-bearing) · [Exkalibr, M2×4 A2-70](https://www.exkalibr.cz/iso4762-sroub-valcova-hlava-vnitrni-sestihran-m2x4-nerez-a2-din-912-baleni-500ks-_d236956.html).',
'[Předchozí M5 studie 0.2.0](../../case_study/holen-p001/0.2.0/README.md) · [M4 víka 0.3.0](../../case_study/holen-p001/0.3.0/README.md) · [kotníkový celek ART002–012](../sestava-001-kotnik-s08/README.md).']
put(MOUNT/'README.md','\n\n'.join(bom[:3])+'\n\n'+'\n'.join(bom[3:]))
print('BOM',qty,'mass',total,'unknown',unknown,'positions',len(old['pieces']))

