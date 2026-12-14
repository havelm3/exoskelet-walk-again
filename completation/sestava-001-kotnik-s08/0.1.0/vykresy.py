"""Paper drawings and installed views produced from the issued Blender geometry."""
import sys,json,math
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from katalog import *
from specifikace import S

fonts=Path('C:/Windows/Fonts')
for key,name in [('reg','segoeui.ttf'),('bold','segoeuib.ttf')]:
    pdfmetrics.registerFont(TTFont(key,str(fonts/name)))
data=json.loads((HERE/'mereni.json').read_text(encoding='utf8'))['dily']
tri=np.load(HERE/'geometrie-pro-vykresy.npz')
temp=HERE/'.nahledy-pracovni'
points=json.loads((temp/'body.json').read_text())
def txt(c,x,y,t,n=10,font='reg',color='#17373c'):
    c.setFillColor(color);c.setFont(font,n);c.drawString(x*mm,y*mm,t)
def seg(c,a,b,color='#527273',w=.5):
    c.setStrokeColor(color);c.setLineWidth(w);c.line(a[0]*mm,a[1]*mm,b[0]*mm,b[1]*mm)
def wrap(t,width,pt):
    lines=['']
    for w in t.split():
        trial=(lines[-1]+' '+w).strip()
        if pdfmetrics.stringWidth(trial,'reg',pt)>width*mm and lines[-1]:lines.append(w)
        else:lines[-1]=trial
    return lines
def cut(t,idx,d):
    a=t[:,:,idx]-d
    coords=[]
    for f,sd in zip(t[(a.min(1)<0)&(a.max(1)>0)],a[(a.min(1)<0)&(a.max(1)>0)]):
        cross=[f[i]+(f[j]-f[i])*sd[i]/(sd[i]-sd[j]) for i,j in [(0,1),(1,2),(2,0)] if sd[i]*sd[j]<0]
        if len(cross)==2:coords.append(cross)
    return np.array(coords)
def view(c,t,axes,where,idx,plane,box,label):
    x,y,w,h=box;ss=cut(t,idx,plane)[:,:,axes];lo,hi=ss.reshape(-1,2).min(0),ss.reshape(-1,2).max(0)
    sc=min((w-26)/(hi[0]-lo[0]),(h-34)/(hi[1]-lo[1]));p=(np.array([x+w*.49,y+h*.54])-(hi+lo)/2*sc)
    Q=lambda a: a*sc+p
    for a,b in Q(ss):seg(c,a,b,'#183c40',1.25)
    for n in range(2):
        a,b=Q(lo),Q(hi);j=1-n;low,high=a[n],b[n];mark=a[j]-(8 if j==1 else 6)
        def xy(u,v):return (u,v) if n==0 else (v,u)
        for u in [low,high]:
            seg(c,xy(u,mark-1),xy(u,mark+2),'#749295');seg(c,xy(u-.85,mark-.85),xy(u+.85,mark+.85),'#496d70')
        seg(c,xy(low,mark),xy(high,mark),'#496d70')
        call=('%0.2f'%(hi[n]-lo[n])).replace('.',',')
        c.saveState();cp=xy((low+high)/2,mark-3.7);c.translate(cp[0]*mm,cp[1]*mm)
        if n==1:c.rotate(90)
        c.setFont('reg',8.5);c.setFillColor('#2a6369');c.drawCentredString(0,0,call);c.restoreState()
    txt(c,x+3,y+1,label,9,'bold')
def pdf(i,k,mfg):
    tag=i+'-'+k;folder,des,m=paths(i,k);file=(m/'vykres-vyrobni.pdf') if mfg else (des/'vykres.pdf');c=Canvas(str(file),pagesize=(420*mm,297*mm))
    zz=data[tag];s=S[i];rev=MREV if mfg else REV;c.setTitle(f'ART{i} • {CAT[i][1]} • {k} • {rev}')
    txt(c,14,278,'ART'+i+'   '+CAT[i][1],22,'bold');txt(c,15,267,('Výrobní podklad' if mfg else 'Výkres komponenty')+'   /   '+k+'   /   revize '+rev+'   /   mm',12)
    seg(c,(14,260),(406,260),'#236269',2)
    a=tri[tag];solid=int(i)<=5;nut=i in ('008','010','012')
    ax,plane=(0,(6.4 if k=='prava' else -6.4) if i=='003' else .012) if solid else (2,.007)
    b,d=(1,.013) if solid else (0,-.6 if i=='006' or nut else 3.2)
    main=[1,2] if solid else [0,1];side=[0,2] if solid else [1,2]
    view(c,a,main,None,ax,plane,(18,79,141,163),('Příčný řez' if solid else 'Podélný řez')+f'    {"XYZ"[ax]} = {plane:.2f} mm')
    view(c,a,side,None,b,d,(165,79,99,148),('Kolmý řez' if solid else 'Řez čelem')+f'    {"XYZ"[b]} = {d:.2f} mm')
    txt(c,276,242,'Rozměry rozhraní',13,'bold');y=231
    for line in s['dims']:
        for row in wrap(line,125,10.8):txt(c,276,y,row,10.8);y-=5.0
        y-=2.2
    seg(c,(14,71),(406,71),'#a1b5b4')
    outer=' × '.join(f'{v:.2f}'.replace('.',',') for v in zz['size'])
    txt(c,15,60,'Celková obálka X × Y × Z',9,'bold');txt(c,15,52,outer+' mm',13)
    txt(c,165,60,'Materiál vzorku',9,'bold');txt(c,165,52,CAT[i][2],11)
    txt(c,285,60,'Objem / odhad hmotnosti',9,'bold');txt(c,285,52,f"{zz['volume_cm3']:.3f} cm³   /   {zz['mass_g']:.2f} g",11)
    txt(c,15,37,s['axis']+'   Kóty u řezů měří příslušný průřez. Pohledy mají samostatná zvětšení.',10)
    txt(c,15,28,'Závity jsou ve 3D jmenovité obálky. Mezní úchylky, povrch a zajištění závitu nutno určit před výrobou.',10)
    txt(c,15,15,'Zdroj geometrie: kotník P001, studie 0.8.0 a registr ART003–012. Vydání 11. 12. 2026.',9);c.save()
def picture(i,k):
    a=i+'-'+k;_,des,_=paths(i,k);canvas=Image.new('RGB',(1400,800),'#fafaf6');p=ImageDraw.Draw(canvas)
    font=lambda n,b=False:ImageFont.truetype(str(fonts/('segoeuib.ttf' if b else 'segoeui.ttf')),n)
    p.text((40,27),'ART'+i+'   '+CAT[i][1],font=font(36,True),fill='#193639')
    p.text((42,83),'Kotník P001  /  '+k+'  /  konstrukční revize '+REV,font=font(21),fill='#42626a')
    for j,left in [(0,15),(1,710)]:
        im=Image.open(temp/(a+'-'+str(j)+'.png')).convert('RGBA');im.thumbnail((665,590));canvas.paste(im,(left+(670-im.width)//2,135),im)
        if j==0:
            px,py=points[a];xx=left+(670-im.width)//2+px*im.width;yy=135+(1-py)*im.height
            p.ellipse((xx-17,yy-17,xx+17,yy+17),outline='#a35118',width=3)
    p.text((40,738),'Uložení v montážním detailu',font=font(21,True),fill='#25484c')
    p.text((725,738),'Samostatný díl • zvětšeno',font=font(21,True),fill='#25484c')
    canvas.save(des/'umisteni.png',optimize=True)
for i,k in entries():
    pdf(i,k,False);pdf(i,k,True);picture(i,k)
