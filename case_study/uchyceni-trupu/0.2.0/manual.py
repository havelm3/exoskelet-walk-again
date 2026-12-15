"""Manual and numerical overview from the issued geometry and verification."""
from pathlib import Path
import runpy
D=Path(__file__).resolve().parent
G=runpy.run_path(str(D/'vydat.py'));globals().update({k:v for k,v in G.items() if not k.startswith('__')})
STEPS=[
('1  Připravit pánevní oblouk','Obě poloviny 049 přiložit ke spojce 050. Montovat čtyři šrouby 051 M5×22 do průchozích matic 052. Závit vyčnívá 1 mm. Rozhraní ke dvěma kyčlím 005 zachovává v každém boku rastr 14 × 10 mm. Obě kyčle jsou v tomto výkrese jen externí reference.'),
('2  Usadit zadní objímky','Na nosný rám přiložit přední čelist 053 se dvěma závity, proti ní původní zadní průchozí čelist. Zezadu zavést šrouby 054 M4×20 a usadit obě hlavy. Čtyři spoje udrží 0,80mm montážní štěrbinu ve jmenovitém CAD. Dotažení musí určit zkouška svěru na skutečném rámu.'),
('3  Oporu připojit k desce','Dolní patky 061 nyní mají plnou šířku, před zhotovením zkontrolovat materiál desky a způsob připojení. Příruby zajistit šesti 063 M4×8. Stojiny štítu upevnit čtyřmi 072 M4×12 do patek 071. Slepá sedla obou různých šroubů poskytují 1 mm rezervy ke dnu.'),
('4  Osadit kladky bederního pásu','Čelisti 078 svírají rám čtyřmi 079 M4×32 s maticemi 080. Pro každou kladku 084 srovnat bočnice 083 s otvorem kladky. Z vnější strany prostrčit čep 085. Do odkryté drážky na tělové straně radiálně nasadit jednu 094. Zkontrolovat dosednutí po obvodu, volný chod a axiální vůli. Při servisu nejprve radiálně sejmout 094 a posunout 085 v ose 16 mm ven. Poté jej vyjmout podélně ve směru Y. Při dalším přímém vysouvání hlava narazí na pánevní oblouk.'),
('5  Upevnit textil a kontrolovat spony','Na začátku každého trupového pásu je 074 mezi otvorem pevného štítu a otvorem pásu 075. Při výrobní montáži vytvořit obě závěrné hlavy, chránit okraj textilu. Funkční plochy vratných konců a čelních přezek zůstávají volné. Při výměně spojovací kotvu odvrtat mimo tělo a namontovat novou.'),
('6  Připevnit obě přední výstelky','Dva poddajné knoflíky každé 073 vkládat z tělové strany do slepých sedel 076 odpovídajícího horního a dolního pásu. Zkontrolovat, že hlavy zapadly za zúžené hrdlo a obě strany drží. V běžném otevření pásu výstelky zůstávají přichycené. Mimo tělo lze měkké hlavy postupně stlačit, oporu odloupnout a vyjmout.'),
('7  Zkontrolovat boční vložky','Čtyři poddajné nýty 067 mají jednu hlavu v podříznuté dutině 066, druhou za průchozím otvorem 065. Dvě původní bederní výstelky 058 se sejmou samostatně přes kontaktní pásky. Po sestavení zkontrolovat odkryté hrany, volný chod kladek a přístup ke všem třem předním sponám.'),
('8  Před zatížením ověřit celý řetězec','Na přípravku změřit svěr, povolení, vytržení, trvalou deformaci, únavu a sílu sepnutí/odpojení. U švů, svarů, přechodů kov–polymer, západek spon a materiálu měkkých dílů doplnit konstrukční a výrobní předpisy. Rozměry vycházejí z figuríny 170 cm.')]
def run():
    write(A/'manual.md','# Montáž, jištění a servis 006 / 0.2.0\n\n'+'\n\n'.join('## '+t+'\n\n'+b for t,b in STEPS)+'\n\n[PDF](manual.pdf) · [Kusovník](kusovnik.md) · [Matice každé pozice](../../../case_study/uchyceni-trupu/0.2.0/matice.md).')
    c=Canvas(str(A/'manual.pdf'),pagesize=(210*mm,297*mm));c.setTitle('006 / 0.2.0 · Nosné spoje a údržba')
    for j,key in enumerate(['M4','kladka','predni','bok']):
        caption(c,15,277,'006   /   Montáž pevné opory trupu',19,True)
        caption(c,15,262,f'0.2.0    •    12. 12. 2026    •    strana {j+1}/4',12)
        c.drawImage(ImageReader(sec(key)),17*mm,155*mm,176*mm,94*mm,preserveAspectRatio=True,anchor='c')
        y=142
        for t,b in STEPS[j*2:j*2+2]:
            caption(c,16,y,t,14,True);y=paragraph(c,16,y-10,b,175)-8
        caption(c,16,16,'Montážní CAD; skutečná únosnost konstrukce ani síla uvolnění nejsou doložené.',9)
        c.showPage()
    c.save()
if __name__=='__main__':run()
