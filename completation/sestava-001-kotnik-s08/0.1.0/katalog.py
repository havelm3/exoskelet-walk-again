"""Register of the physical ankle components for study 0.8.0. All dimensions in mm."""
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASE=HERE.parent.parent
ROOT=BASE.parent
S08=ROOT/'cast_study/patni-misky-eu47/0.8.0'
SRC=S08/'prima-holen-p001.blend'
REV='0.1.0';MREV='0.1.0.1'
CAT={
'003':('kotnikova-vidlice','Kotníková vidlice','EN AW-7075-T6',2.81,['prava','leva']),
'004':('vysuvna-lista-s-okem','Výsuvná lišta s okem','42CrMo4+QT',7.85,['spolecna']),
'005':('vodici-pouzdro-listy','Vodicí pouzdro lišty','EN AW-7075-T6',2.81,['prava','leva']),
'006':('zapustny-sroub-naslapu','Zápustný šroub nášlapu M4','ocel, požadovaná třída 10.9',7.85,['spolecna']),
'007':('osazeny-kotnikovy-cep','Osazený kotníkový čep Ø8 / M6','42CrMo4+QT',7.85,['spolecna']),
'008':('nizka-matice-kotniku','Nízká matice kotníku M6','ocel, třída dle výběru matice',7.85,['spolecna']),
'009':('aretacni-sroub-listy','Aretační šroub lišty M5','42CrMo4+QT',7.85,['spolecna']),
'010':('matice-aretace-listy','Matice aretace lišty M5','ocel, třída dle výběru matice',7.85,['spolecna']),
'011':('sverny-sroub-pouzdra','Svěrný šroub pouzdra M4','ocel, požadovaná třída 8.8',7.85,['spolecna']),
'012':('matice-sveru-pouzdra','Matice svěru pouzdra M4','ocel, třída dle výběru matice',7.85,['spolecna'])}
def paths(i,k):
    folder=BASE/(i+'_'+CAT[i][0])
    if len(CAT[i][4])>1:return folder,folder/'varianty'/k,folder/'manufactory/varianty'/k/MREV
    return folder,folder,folder/'manufactory'/MREV
def entries():
    for i,(_,_,_,_,items) in CAT.items():
        for k in items:yield i,k
