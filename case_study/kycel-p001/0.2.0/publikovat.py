"""Generate the revision BOM, seven drawings, assembly manual, and illustrated component cards."""
from pathlib import Path
import os,sys,json,math,io
from collections import Counter
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageChops,ImageFilter
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'0.1.0'))
from spolecne import *
D=HERE
MOUNT=MOUNT.parent/'0.2.0'
from materialy import T
F=Path('C:/Windows/Fonts')
for n,file in [('Text','segoeui.ttf'),('Bold','segoeuib.ttf')]:pdfmetrics.registerFont(TTFont(n,str(F/file)))
def read(p):return json.loads(p.read_text(encoding='utf8'))
def write(p,s):p.write_text(s.strip()+'\n',encoding='utf8')
def rel(p,start):return os.path.relpath(p,start).replace(os.sep,'/')
def fr(x):return f'{float(x):.2f}'.replace('.',',')
def font(n,b=False):return ImageFont.truetype(str(F/('segoeuib.ttf' if b else 'segoeui.ttf')),n)
def caption(canvas,x,y,s,size=10,b=False):
    canvas.setFillColor('#214b4c');canvas.setFont('Bold' if b else 'Text',size);canvas.drawString(x*mm,y*mm,s)
def paragraph(c,x,y,body,width=115):
    line=''
    for word in body.split():
        tmp=(line+' '+word).strip()
        if line and pdfmetrics.stringWidth(tmp,'Text',11)>width*mm:
            caption(c,x,y,line,11);y-=5;line=word
        else:line=tmp
    if line:caption(c,x,y,line,11)
    return y-8
def photo(page,im,box):
    im=im.convert('RGBA');bb=im.getchannel('A').getbbox()
    if bb:im=im.crop(bb)
    x,y,w,h=box;im.thumbnail((w,h),Image.Resampling.LANCZOS)
    page.paste(im,(x+(w-im.width)//2,y+(h-im.height)//2),im)
def preview():
    page=Image.new('RGB',(1490,1040),'#eff4f3');d=ImageDraw.Draw(page)
    d.text((34,20),'005   /   Pasivní kyčle P001',font=font(39,True),fill='#163a37')
    d.text((36,78),'Obě strany, uložení a servisní rozpad',font=font(23),fill='#3c5550')
    for j,(im,title) in enumerate([('obe','Pánevní a stehenní rozhraní • levá a pravá'),('vnejsi','Pravá • víko z vnější strany'),('vnitrni','Pravá • tělová clona dorazu'),('rozpad','Pravá • vedený rozpad')]):
        x=24+(j%2)*740;y=126+(j//2)*450;d.rounded_rectangle((x,y,x+710,y+421),12,fill='white')
        d.text((x+15,y+9),title,font=font(22,True),fill='#244944')
        photo(page,Image.open(D/'.pracovni'/(im+'.png')),(x+16,y+55,678,350))
    page.save(MOUNT/'rozpad.png')

INFO={
'034':'Stranová komora 60°. V koncích A/B je hrdlo 2,70 a hlava 3,90 mm pro 037. Klíče 038 mají krček 0,64 × 1,60 a hlavu 0,98 × 2,50. Pouze konec B má kapsu hlavy 3,95 × 0,63 pro 042. Čtyři výměnné lepicí plochy 041/044 nesou komoru na 045. Kotvící sedla jsou částí jediného tělesa. Koncový lem má místní úlevu R60,70 pro servis.',
'046':'Čtyři pravé průchozí závity M4 × 0,70. Rastr 14 × 10, středy ±7 a ±5 mm. Deska 28 × 20 × 5,50 mm. Přítlačné čelo zůstává na původní úrovni; nový materiál přidává 2 mm na tělové straně. Při šroubu 047 M4×16 a sevření 12 mm je zasunutí 4,0 mm a od špičky k protilehlému čelu zbývá 1,5 mm.',
'047':'Čtyři na kyčel. Pravý M4 × 0,70, délka pod hlavou 16,0; hlava Ø7 × 4, imbus AF3 hloubka 2,0 mm. Jeden uzavřený díl se šroubovicí. Prospektivní velikost ISO 4762; toleranční třídu, pevnost, dotažení a skutečný spoj nutno předepsat před výrobou. Geometrické zasunutí 4,0 mm odpovídá 5,71 stoupáním včetně částečných krajních profilů.',
'048':'Dvě sedla Ø4,7 s průchody Ø2,7 pro nízké 030 na R65,2. Na R59,8 je šest podříznutých děr pro 031 po 60°, první +3,75°. Hlava klíče Ø1,88, dutina Ø1,96, krček Ø1,06, hrdlo Ø1,14. Krycí stěna nad hlavou 0,25 mm. Rozebírá se dovnitř společně s pružným lemem.'}
def material(i,role):
    if i=='046':return ('Ocel, konstrukční předpoklad',7.85,'Závity vytvoř závitníkem vhodným pro zvolený materiál; před sérií zkontroluj kalibrem.','Prověřit vytržení všech čtyř závitů a cyklický skluz boční patky.')
    if i=='047':return ('Ocel, vzor šroubu',7.85,'Kandidát ke koupi po ověření skutečné výrobní tolerance a plného závitu.','Změřit předpětí, povolení, vytržení krátkého závitu a opakovanou montáž na přípravku.')
    return T[role]
def project(c,tri,axes,box,cut=False,plane=None):
    a,b=axes;depth=3-a-b;segments=None;cloud=tri.reshape(-1,3)
    if cut:
        for frac in (.0001,.12,-.17,.30):
            offset=(cloud[:,depth].min()+cloud[:,depth].max())*.5+frac*np.ptp(cloud[:,depth])
            if plane is not None:offset=plane
            delta=tri[:,:,depth]-offset;mask=(delta.min(1)<0)&(delta.max(1)>0)
            lines=[]
            for f,ds in zip(tri[mask],delta[mask]):
                hit=[f[i]+(f[j]-f[i])*ds[i]/(ds[i]-ds[j]) for i,j in [(0,1),(1,2),(2,0)] if ds[i]*ds[j]<0]
                if len(hit)==2:lines.append(hit)
            if lines:break
        segments=np.array(lines)[:,:,[a,b]];uv=segments.reshape(-1,2)
    else:uv=cloud[:,[a,b]]
    lo,hi=uv.min(0),uv.max(0);span=hi-lo;x,y,w,h=box
    z=min((w-31)/max(.001,span[0]),(h-31)/max(.001,span[1]))
    start=np.array([x+w*.53,y+h*.54])-z*(hi+lo)/2
    P=lambda v:z*v+start
    if cut:
        path=c.beginPath()
        for f,g in P(segments):path.moveTo(f[0]*mm,f[1]*mm);path.lineTo(g[0]*mm,g[1]*mm)
        c.setStrokeColor('#2c5654');c.setLineWidth(.9);c.drawPath(path)
    else:
        scale=680/max(span);dim=tuple(max(3,int(q*scale)+5) for q in span)
        shade=Image.new('L',dim,0);d=ImageDraw.Draw(shade);coordinates=np.rint((tri[:,:,[a,b]]-lo)*scale).astype(int)+2
        coordinates[:,:,1]=dim[1]-1-coordinates[:,:,1]
        for face in coordinates:d.polygon([tuple(pt) for pt in face],fill=255)
        rgb=Image.new('RGB',dim,'white');rgb.paste('#b7cecb',(0,0,*dim),shade)
        rgb.paste('#1d4b48',(0,0,*dim),ImageChops.subtract(shade,shade.filter(ImageFilter.MinFilter(3))))
        p,q=P(lo),P(hi);c.drawImage(ImageReader(rgb),*(p*mm),*((q-p)*mm))
    for direction in (0,1):
        j=1-direction;minimum,maximum=P(lo),P(hi);ordinate=minimum[j]-4
        def point(u,v):return (u*mm,v*mm) if direction==0 else (v*mm,u*mm)
        c.setStrokeColor('#587b78');c.setLineWidth(.6)
        c.line(*point(minimum[direction],ordinate),*point(maximum[direction],ordinate))
        for u in (minimum[direction],maximum[direction]):c.line(*point(u-.8,ordinate-1.3),*point(u+.8,ordinate+1.3))
        c.saveState();c.translate(*point((maximum[direction]+minimum[direction])/2,ordinate-3.1))
        if direction:c.rotate(90)
        c.setFont('Text',9);c.drawCentredString(0,0,fr(span[direction]));c.restoreState()
    return offset if cut else None
def drawing(r,t,path):
    c=Canvas(str(path/'vykres.pdf'),pagesize=(420*mm,297*mm));i=r['i']
    title=f"ART{i}   {r['name']}";c.setTitle(title)
    caption(c,15,277,title,21,True);caption(c,15,263,r['k']+'    /    0.2.0    /    mm',11)
    order=list(map(int,np.argsort(r['size'])));front=tuple(sorted(order[1:]));cut=tuple(j for j in range(3) if j!=order[1])
    caption(c,16,243,'Průmět  '+' / '.join('XYZ'[n] for n in front),12,True);project(c,t,front,(13,104,144,133))
    caption(c,165,243,'Řez  '+' / '.join('XYZ'[n] for n in cut),12,True)
    z=project(c,t,cut,(162,104,109,133),True,5.0001 if i=='046' else None);caption(c,165,232,'Rovina '+'XYZ'[order[1]]+' = '+fr(z)+' mm',9)
    caption(c,280,243,'Rozhraní v sestavě',13,True);y=paragraph(c,280,230,INFO[i])
    paragraph(c,280,y,'u je vzdálenost od roviny kyčelní osy směrem ven. Obloukové poloměry jsou měřené od osy kyčle.')
    caption(c,16,79,'Obálka X × Y × Z',10,True);caption(c,16,67,' × '.join(fr(x) for x in r['size'])+' mm',15)
    caption(c,205,79,'Návrhový materiál vzorku',10,True);caption(c,205,67,material(i,r['role'])[0],13)
    paragraph(c,16,46,'Počátek samostatného dílu je ve středu jeho obálky ve stojící sestavě. Řez je kótován v uvedené rovině. Montážní výkres studie. Výrobní tolerance a únava nejsou doložené.',380)
    caption(c,16,18,'S08   /   pasivní kyčel P001    •    11. 12. 2026',10);c.save()

def publish():
    preview();physical=read(D/'soupis.json');new=read(D/'dily.json');alltri=np.load(D/'rezy.npz')
    counts=Counter((r['i'],r['k'],r['side']) for r in physical)
    catalogue={};byid={}
    original={(r['i'],r['k']):r for r in read(KNEE/'0.1.0/data.json')['article']}
    known={};items=[]
    for r in new:
        i,k=r['i'],r['k'];dir=(ROOT/r['file']).parent;typ=r['role']
        drawing(r,alltri[i+'-'+k],dir);mat=material(i,typ)
        title='ART'+i+'   '+r['name'];im=Image.new('RGB',(1350,700),'#f4f6f5');d=ImageDraw.Draw(im);d.text((32,25),title,font=font(34,True),fill='#1d4441');d.text((33,86),k+'   /   uložení v pasivní kyčli P001',font=font(22),fill='#395951')
        stem=i+'-'+k;raw=D/'.pracovni';bg=Image.open(raw/(stem+'-celek.png')).convert('RGBA');overlay=Image.open(raw/(stem+'-pruhled.png')).convert('RGBA');overlay.putalpha(overlay.getchannel('A').point(lambda x:int(x*.76)));bg=Image.alpha_composite(bg,overlay)
        photo(im,bg,(24,151,641,450));photo(im,Image.open(raw/(stem+'-dil.png')),(685,151,641,450))
        d.text((33,638),'Poloha • oranžově přes okolní díly',font=font(20,True),fill='#244641');d.text((699,638),'Samostatný díl',font=font(20,True),fill='#244641');im.save(dir/'umisteni.png')
        path=MOUNT/'README.md'
        known[i,k]=r['vol_cm3']*mat[1] if mat[1] else None
        write(dir/'popis.md',f"""# {title}

Varianta **{k}**, revize 0.2.0, stav 11. 12. 2026. Souřadnice XYZ jsou orientovány jako v neutrální montáži. Na X+ je pravá noha. Na X− je levá. Počátek dílu je ve středu obálky.

{INFO[i]}

Rozměry obálky jsou {' × '.join(fr(n) for n in r['size'])} mm. Předpokládaný materiál je {mat[0]}. Modelový odhad hmotnosti činí {fr(known[i,k])} g při hustotě {fr(mat[1])} g/cm³. {mat[2]}

[Blender](model.blend) · [Kótovaný výkres](vykres.pdf) · [Poloha](umisteni.png) · [Zkouška](zatezovy-test.md) · [Montážní kusovník]({rel(path,dir)}) · [Zdrojová studie]({rel(D/'README.md',dir)}).
""")
        write(dir/'zatezovy-test.md',f"# Plán zkoušky ART{i} · {k}\n\nStav 11. 12. 2026. Proběhlo digitální znovuotevření a kontrola jedné souvislé uzavřené sítě a obálky.\n\n{mat[3]}\n\nNa stolici s tuhými protikusy změř výchozí polohu, posun při zatížení a po odlehčení. Před zatěžováním je nutné stanovit síly, momenty, dovolenou deformaci, počet cyklů a přejímací kritéria podle návrhu celého nosného řetězce. Sada P001 zohledňuje rozměry uživatele 116 kg. Dosud neproběhla fyzická zkouška.")
        byid.setdefault(i,[]).append(dir)
    for i,dirs in byid.items():
        base=next(REG.glob(i+'_*'));link=' · '.join(f'[{p.name}]({rel(p/"popis.md",base)})' for p in dirs)
        # Old drawing links continue to resolve to the previous revision.
        text=(base/'README.md').read_text(encoding='utf8')
        marker='## Kyčelní revize 0.2.0'
        newlinks=' · '.join(f"[{p.parents[1].name if 'varianty' in p.parts else 'společná'}]({rel(p/'popis.md',base)})" for p in dirs)
        write(base/'README.md',text.split(marker)[0].strip()+'\n\n'+marker+'\n\n'+newlinks+' · [Montáž]('+rel(MOUNT/'README.md',base)+').')
    for r in physical:
        key=r['i'],r['k']
        if key in catalogue:continue
        i,k=key;qright=counts[i,k,'X+'];qleft=counts[i,k,'X−'];p=ROOT/r['path'];q=qright+qleft
        catalogue[key]=dict(article_id=i,name=r['name'],variant=k,version=r['version'],quantity=q,right=qright,left=qleft,model=rel(p,MOUNT))
        if key not in known:
            row=original.get(key);density=T[C[i][1]][1] if i in C else None
            if i=='045':m=next(t['vol_cm3'] for t in read(D.parent/'0.1.0/dily.json') if (t['i'],t['k'])==key)*T['nosník'][1]
            elif i=='023':m=960.
            elif i=='024':m=read(KNEE/'0.2.0/srouby.json')[k]['mass_g']
            elif i=='026':m=read(KNEE/'0.3.0/sroub.json')['hmotnost_g_pri_7_85']
            elif i=='030':m=next(x for x in read(KNEE/'0.4.0/artikly.json') if x['i']==i)['volume_cm3']*7.85
            elif row and density:m=row['vol_cm3']*density
            else:m=None
            known[key]=m
    entries=sorted(catalogue.values(),key=lambda r:(r['article_id'],r['variant']))
    assert sum(r['quantity'] for r in entries)==104 and len(entries)==len(set((r['article_id'],r['variant']) for r in entries))
    external=[dict(name='Stehenní nosník P001',quantity=2,role='Referenční horní výřez. Unášeč vnitřního kroužku a prst dorazu jsou integrální součástí tohoto nosníku.'),dict(name='Poloviny pánevní výztuhy P001',quantity=2,role='Referenční patka bočního nosného oblouku, zastřižená u Y100 mm. Boční příložka 046 a šrouby 047 jsou v sestavě 005.')]
    manifest=dict(schema_version=1,assembly_id='005',assembly=MOUNT.parent.name,version='0.2.0',scope='both_legs',total_quantity=104,components=entries,external_interfaces=external);dump(MOUNT/'composer.json',manifest)
    md=['# Kusovník 005 · obě pasivní kyčle','', '52 fyzických kusů na kyčel, 104 za pár. Jedno ložisko je v Blenderu zastoupeno dvěma kroužky a 32 schematickými válečky. U každé položky odkaz vede ke konkrétní použité revizi.','', '| ID | Položka | Varianta | Verze | X+ | X− | Celkem | g/kus |','|---|---|---|---|---:|---:|---:|---:|']
    subtotal=0;unknown=0
    for r in entries:
        i,k=r['article_id'],r['variant'];m=known[i,k];q=r['quantity']
        if m is None:unknown+=q
        else:subtotal+=q*m
        md.append(f"| {i} | [{r['name']}]({r['model']}) | {k} | {r['version']} | {r['right']} | {r['left']} | {q} | {fr(m) if m is not None else 'otevřená'} |")
    md+=['',f'Známý dílčí součet obou kyčlí je **{fr(subtotal)} g**. Zahrnuje dvě katalogová ložiska po 960 g a odhady z objemů CAD. Hmotnost dalších {unknown} kusů zůstává otevřená, zejména u lepicích filmů a elastomerů. Protikusy a hmotnost celých nohou jsou mimo tento součet.','',
         'Cena ložisek podle projektového podkladu z 11. 12. 2026 je 576,61 GBP za kus, 1 153,22 GBP bez DPH za pár. Přesná cena obráběných, měkkých a lepených dílů i kompletního páru zůstává otevřená. [Snímek cenového soupisu 002](../../../case_study/holen-p001/0.4.0/kusovnik.md) · [Katalogová položka IKO](../../023_zkrizene-lozisko-iko-crbf5515atuu/popis.md).','', '[Strojově čitelný kusovník](composer.json) · [Zdrojové názvy všech pozic]('+rel(D/'soupis.json',MOUNT)+').']
    write(MOUNT/'kusovnik.md','\n'.join(md))
if __name__=='__main__':publish()


