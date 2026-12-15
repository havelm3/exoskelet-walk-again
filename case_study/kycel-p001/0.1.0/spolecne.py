from pathlib import Path
import re,sys,json

D=Path(__file__).resolve().parent
ROOT=D.parents[2]
KNEE=ROOT/'case_study/holen-p001'
MOUNT=ROOT/'completation/sestava-005-kycel-s08/0.1.0'
SRC=ROOT/'product/michal-havelec-0.1.0/sestava.blend'
MAIN=ROOT/'design/hlavni-model/osazena-strana.blend'
SRC_SHA='707D02BB94B050F2EAA226838BE7844FE03D6D70B5147871D11110CFB81172AE'
MAIN_SHA='E75333A885A45A74022A6976522A6E361B3B9F1C76CC518A3C48954F5A842DE6'
sys.dont_write_bytecode=True
sys.path.insert(0,str(KNEE/'0.1.0'))
from katalog import C,REG,slug

NEW={'045':('Nosný přípoj kyčle k pánvi','nosník','Pevný nosič kroužku Ø105, víka Ø73,5 a kloubových dorazů. Čtyři boční průchody přenášejí svěr do pánevního oblouku.'),
     '046':('Závitová příložka pánevního přípoje','deska','Čtyři osy v rastru 14 × 10 mm. V modelu příložky jsou hladké díry Ø4,0 mm. Funkční M4 vyžaduje změnu otvoru nebo vhodnou vložku.'),
     '047':('Šroub přípoje pánevního oblouku M4','šroub','Čtyři boční pozice na jeden přípoj 045/046. Zdrojová osová délka dříku 15,5 mm, jeho hladká obálka Ø3,8 mm. Hlava Ø7 × 4 mm, imbus AF3.')}

def folder(i):
    return next(REG.glob(i+'_*')) if i not in NEW else REG/(i+'_'+slug(NEW[i][0]))

def describe(i):
    return NEW[i] if i in NEW else C[i]

def dump(path, value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2,default=float)+'\n',encoding='utf8')

def art_id(n,c):
    if 'napojení na tuhou pánevní výztuhu' in n:return '045'
    if 'závitová příložka' in n:return '046'
    if re.search(r'M4 (?:hlava|dřík) (25|39)-(923|933)',n):return '047'
    if 'stehenní nosník mezi oběma klouby' in n:return 'REF-STEHNO'
    if 'polovina pánevní výztuhy' in n:return 'REF-PANEV'
    if 'Kyčel' not in n:return None
    from katalog import classify
    return classify(n.replace('Kyčel','Koleno'),c)
