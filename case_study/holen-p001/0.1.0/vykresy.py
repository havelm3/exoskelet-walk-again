"""Dimensioned A3 drawings and marked up placement views derived from the recorded mesh."""
import sys,json,math,io
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageChops,ImageFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from katalog import *
from materialy import *
F=Path('C:/Windows/Fonts')
for n,font in [('normal','segoeui.ttf'),('bold','segoeuib.ttf')]:pdfmetrics.registerFont(TTFont(n,str(F/font)))
def text(c,x,y,st,h=10,ft='normal'):
    c.setFillColor('#153d42');c.setFont(ft,h);c.drawString(x*mm,y*mm,st)
def line(c,p,q,light=False):
    c.setStrokeColor('#668589' if light else '#284c50');c.setLineWidth(.48 if light else .85);c.line(p[0]*mm,p[1]*mm,q[0]*mm,q[1]*mm)
def wrap(c,x,y,st,w=116,h=11):
    row=''
    for word in st.split():
        trial=(row+' '+word).strip()
        if row and pdfmetrics.stringWidth(trial,'normal',h)>w*mm:text(c,x,y,row,h);y-=5;row=word
        else:row=trial
    if row:text(c,x,y,row,h);y-=5
    return y
def dec(x):return f'{float(x):.2f}'.replace('.',',')
def cuts(t,idx,d):
    a=t[:,:,idx]-d;mask=(a.min(1)<0)&(a.max(1)>0);res=[]
    for f,s in zip(t[mask],a[mask]):
        pts=[f[i]+(f[j]-f[i])*s[i]/(s[i]-s[j]) for i,j in [(0,1),(1,2),(2,0)] if s[i]*s[j]<0]
        if len(pts)==2:res.append(pts)
    return np.asarray(res)
def axes(h,v):return 'XYZ'[h]+' / '+'XYZ'[v]
def view(c,t,xy,box,middle=None):
    ix,iy=xy;idx=3-ix-iy;allpts=t.reshape(-1,3)
    if middle is None:
        segments=None;pts=allpts[:,xy]
    else:
        seg=cuts(t,idx,middle)
        if not len(seg):return False
        segments=seg[:,:,xy];pts=segments.reshape(-1,2)
    lo,hi=pts.min(0),pts.max(0);w0,h0=hi-lo;x,y,w,h=box
    scale=min((w-26)/max(w0,.0001),(h-22)/max(h0,.0001));shift=np.array([x+w*.53,y+h*.54])-(hi+lo)/2*scale
    Q=lambda a:a*scale+shift
    if segments is not None:
        path=c.beginPath()
        for p,q in Q(segments):path.moveTo(p[0]*mm,p[1]*mm);path.lineTo(q[0]*mm,q[1]*mm)
        c.setStrokeColor('#21484d');c.setLineWidth(.82);c.drawPath(path)
    else:
        pixel=650/max(w0,h0);wh=tuple(max(4,int(round(z*pixel))+4) for z in (w0,h0))
        m=Image.new('L',wh,0);draw=ImageDraw.Draw(m);px=np.rint((t[:,:,xy]-lo)*pixel).astype(int)+2;px[:,:,1]=wh[1]-1-px[:,:,1]
        for face in px:draw.polygon([tuple(z) for z in face],fill=255)
        outline=ImageChops.subtract(m,m.filter(ImageFilter.MinFilter(3)))
        rgb=Image.new('RGB',wh,'white');rgb.paste('#b5cdcc',(0,0,*wh),m);rgb.paste('#183f43',(0,0,*wh),outline)
        a,b=Q(lo),Q(hi);c.drawImage(ImageReader(rgb),a[0]*mm,a[1]*mm,(b[0]-a[0])*mm,(b[1]-a[1])*mm)
    amin,amax=Q(lo),Q(hi)
    for n in range(2):
        j=1-n;low,high=amin[n],amax[n];v=amin[j]-4.9
        def pos(a,b):return (a,b) if n==0 else (b,a)
        line(c,pos(low,v),pos(high,v),True)
        for u in (low,high):
            line(c,pos(u,v-1.6),pos(u,v+2),True);line(c,pos(u-.8,v-.8),pos(u+.8,v+.8),True)
        c.saveState();cp=pos((low+high)/2,v-3.1);c.translate(cp[0]*mm,cp[1]*mm)
        if n==1:c.rotate(90)
        c.setFillColor('#335b60');c.setFont('normal',8.8);c.drawCentredString(0,0,dec(hi[n]-lo[n]));c.restoreState()
    return True
def pdf(r,t):
    i=r['i'];k=r['k'];name,typ,inf=C[i];d=(ROOT/r['file']).parent;c=Canvas(str(d/'vykres.pdf'),pagesize=(420*mm,297*mm));c.setTitle(f'ART{i} | {name} | {k}')
    def title(sub):
        text(c,16,277,f'ART{i}   {name}',20,'bold');text(c,16,265,k+'    /    konstrukce '+REV+'    /    '+sub,11)
        line(c,(15,258),(405,258),True)
    title('montážní rozměry v milimetrech')
    size=np.array(r['size']);order=np.argsort(size);idx=int(order[0]);ax=tuple(sorted(map(int,order[1:])))
    text(c,17,245,'Průmět  '+axes(*ax),12,'bold');view(c,t,ax,(14,99,142,136))
    # Cut perpendicular to one axis; select near mid-span with a real material intersection.
    secidx=idx;secaxes=ax
    if int(i)>=23 or i=='013':secidx=int(order[1]);secaxes=tuple(j for j in range(3) if j!=secidx)
    offs=None
    for frac in (.001,.13,-.17,.29,.43):
        z=frac*size[secidx]+.00003
        if view(c,t,secaxes,(162,99,112,136),z):offs=z;break
    if offs is not None:
        text(c,164,245,'Řez  '+axes(*secaxes),12,'bold')
        text(c,164,232,'Rovina '+'XYZ'[secidx]+' = '+dec(offs)+' mm od středu obálky.',8.8)
    text(c,281,245,'Montážní rozhraní',13,'bold')
    y=wrap(c,281,233,inf,119,11)
    if i in DIMS:y=wrap(c,281,y-5,DIMS[i],119,10)
    if i=='023':wrap(c,281,y-5,'Vnitřek je schematický. Výkres nepopisuje valivé dráhy ani skutečný počet válečků. Katalog IKO je určující pro nákup.',119,10)
    line(c,(15,84),(405,84),True)
    text(c,16,72,'Celková obálka v orientaci studie (X × Y × Z)',9,'bold');text(c,16,63,' × '.join(dec(u) for u in size)+' mm',13)
    text(c,217,72,'Návrhový materiál',9,'bold');text(c,217,63,T[typ][0],11)
    text(c,16,48,'Střed obálky je nula samostatného modelu. Kóty u řezů měří daný průřez. Pohledy mají samostatná zvětšení.',10)
    wrap(c,16,36,'Zástavbový výkres ze studie 0.8.0. Funkční tolerance, rádiusy, materiálová specifikace a případné závity zůstávají k výrobnímu uvolnění.',375,10)
    text(c,16,16,'P001, mechanismus bérce   /   11. 12. 2026',9)
    if i=='013':
        c.showPage();title('příčné řezy nosníkem od dolního čela')
        lower=t[:,:,2].min()
        for j,dz in enumerate((20.,88.,199.,267.)):
            u=14+j*99;z=lower+dz
            text(c,u+3,238,'Řez '+str(j+1)+'   +'+dec(dz)+' mm',11,'bold')
            view(c,t,(0,1),(u,111,97,111),z)
            ss=cuts(t,2,z).reshape(-1,3);ctr=(ss.min(0)+ss.max(0))/2
            text(c,u+4,98,'Střed X '+dec(ctr[0])+'   Y '+dec(ctr[1]),9)
        wrap(c,17,70,'Řezy ukazují, jak se mění průřez i vyosení podél nosníku. Výškové stanice jsou měřené od nejnižšího bodu dílu ve stojící sestavě. Středy X/Y jsou vztažené k obálce samostatného artiklu, nikoli k anatomické ose kolena.',375,11)
        text(c,17,25,'Měření trojúhelníků nosníku. mm   /   11. 12. 2026',9)
    c.save()
def Fnt(size,b=False):return ImageFont.truetype(str(F/('segoeuib.ttf' if b else 'segoeui.ttf')),size)
tmp=DIR/'.pracovni'
def openp(k):return Image.open(tmp/k).convert('RGBA')
def paste(canvas,im,x,y,w,h):
    im.thumbnail((w,h));canvas.paste(im,(round(x+(w-im.width)/2),round(y+(h-im.height)/2)),im)
def composition(r):
    i=r['i'];k=r['k'];key=i+'-'+k;p=(ROOT/r['file']).parent
    im=Image.new('RGB',(1400,800),'#fafbf8');draw=ImageDraw.Draw(im);draw.text((36,24),'ART'+i+'   '+C[i][0],font=Fnt(32,True),fill='#193c40')
    draw.text((38,76),'Osobní pasivní sestava P001  /  '+k+'  /  revize '+REV,font=Fnt(20),fill='#476468')
    ctx=openp(key+'-okolí.png');goal=openp(key+'-cíl.png');goal.putalpha(goal.getchannel('A').point(lambda a:int(a*.68)));ctx=Image.alpha_composite(ctx,goal)
    paste(im,ctx,14,112,672,590);paste(im,openp(key+'-díl.png'),715,112,672,590)
    draw.text((38,726),'Poloha • cílový díl zvýrazněný i přes okolí',font=Fnt(20,True),fill='#23494e')
    draw.text((718,726),'Samostatný díl • zvětšení podle velikosti',font=Fnt(20,True),fill='#23494e')
    im.save(p/'umisteni.png',optimize=True)
def overall():
    im=Image.new('RGB',(1600,1440),'#fafbf8');draw=ImageDraw.Draw(im)
    draw.text((45,25),'Od kotníkového pouzdra ke kolenu',font=Fnt(40,True),fill='#193c40')
    draw.text((46,88),'P001   /   pravá noha X+   /   studijní montážní rozpad',font=Fnt(24),fill='#476468')
    for j,(fn,title,caption) in enumerate([('slozeno','Sestavená holeň','Oranžový nosník spojuje ART005 a kolenní unášeč.'),('rozpad','Rozpad mechanismu','Dvě stanice pásů a kolenní uložení.'),('uchyty','Podkolenní a lýtkový úchyt','Čelisti na nosníku, destičky, pás a měkká výstelka.'),('koleno','Pasivní koleno','Ložisko, vnější víko a vnitřní chrániče dorazu.')]):
        x=25+(j%2)*796;y=140+(j//2)*650
        draw.text((x+15,y),title,font=Fnt(26,True),fill='#23494e')
        paste(im,openp(fn+'.png'),x,y+34,762,533)
        draw.text((x+15,y+577),caption,font=Fnt(19),fill='#35575b')
    im.save(DIR/'rozpad.png',optimize=True)
meta=json.loads((DIR/'data.json').read_text(encoding='utf8'));allgeo=np.load(DIR/'rezy.npz')
for r in meta['article']:
    pdf(r,allgeo[r['i']+'-'+r['k']]);composition(r)
overall()
