"""Mediální kryty náboje a prostoru dorazů. Lokální X roste od těla ven."""
from pathlib import Path
from runpy import run_path
from math import cos,sin,pi,radians,ceil
import bpy
D=Path(__file__).resolve().parent.parent
geom=run_path(str(D/"skripty/kotnik_stavitelny.py"));Parts=geom["Parts"];cut=geom["cut"];soften=geom["soften"]
COL="Klouby | vnitřní chrániče";KEY="Sejmout vnitřní kryty"
COLOR=(.21,.43,.45,1);HARD=(.35,.42,.45,1)
def section(p,name,first,last,outline,col=COLOR):
    steps=int(ceil(last-first))
    rings=[]
    for i in range(steps+1):
        a=radians(first+(last-first)*i/steps)
        rings.append([(x,r*sin(a),-r*cos(a)) for x,r in outline])
    return p.loft(name,rings,col)
def install(s,ctrl):
    c=bpy.data.collections.new(COL);s.collection.children.link(c);ctrl[KEY]=False
    ctrl["Pouze sejmout čelní clony"]=False
    fixed=(("Kyčel",88,-1,60),("Koleno",-118,1,90))
    for pref,side in (("","P"),("FIT X− | ","L")):
        for joint,a,sign,limit in fixed:
            n=f"{joint} {side} | ";axis=s.objects[pref+joint+" IKO | pevná osa"];p=Parts(c,axis)
            lo=min(a,a+sign*limit)-17;hi=max(a,a+sign*limit)+17
            body=p.axial(n+"vnitřní clona",(1,3),0,0,124,COLOR,128)
            cover=section(p,"Nástroj",lo,hi,[(1.01,39),(3.01,39),(3.01,73),(1.01,73)])
            geom["boolean"](body,cover,"UNION")
            lip=section(p,"Nástroj",lo+2.5,hi-2.5,[(2,71),(14.8,71),(14.8,73),(2,73)])
            geom["boolean"](body,lip,"UNION")
            for end in (lo+.04,hi-1.0):
                wall=section(p,"Nástroj",end,end+.96,[(2,42),(3.55,42),(3.55,72),(2,72)])
                geom["boolean"](body,wall,"UNION")
            for q,polarity in ((0,-sign),(limit,sign)):
                angle=radians(a+sign*q+polarity*(4.5+5));y=65.2*sin(angle);z=-65.2*cos(angle)
                socket=p.axial(n+"patka závitové vložky",(3,6.15),y,z,7,HARD,32)
                p.axial(n+"lepicí film patky",(6.15,6.4),y,z,7,HARD,32)
                cut(socket,p.axial("Nástroj",(2.5,5.9),y,z,2.1,HARD,24))
                cut(body,p.axial("Nástroj",(.5,3.2),y,z,2.7,HARD,24))
                cut(body,p.axial("Nástroj",(.5,1.9),y,z,4.7,HARD,24))
                head=p.axial(n+"zapuštěná hlava",(1,1.88),y,z,4.4,HARD,32)
                cut(head,p.axial("Nástroj",(.9,1.55),y,z,1.65,HARD,6))
                p.axial(n+"dřík M2.5",(1.87,5.7),y,z,2.4,HARD,24)
            soften(body,.48)
            run_path(str(D/"skripty/bocni_uzaver.py"))["install"](c,s,ctrl,n,p,axis,pref,joint,a,sign,limit,section,Parts)
            for o in [k for k in c.objects if k.name.startswith(n)]:
                o["Mediální chránič"]=True
                removable="patka" not in o.name and "film" not in o.name
                if removable or pref:
                    for path in ("hide_viewport","hide_render"):
                        d=o.driver_add(path).driver;v=d.variables.new();v.name="off";v.targets[0].id=ctrl;v.targets[0].data_path='["'+KEY+'"]';d.expression="off" if removable else "False"
                        if any(k in o.name for k in ("vnitřní clona","měkký lem čelní","zapuštěná hlava","dřík M2.5")):
                            face=d.variables.new();face.name="front";face.targets[0].id=ctrl;face.targets[0].data_path='["Pouze sejmout čelní clony"]'
                            d.expression="("+d.expression+") or front"
                        if pref:
                            w=d.variables.new();w.name="left";w.targets[0].id=ctrl;w.targets[0].data_path='["Levá strana X−"]'
                            d.expression="("+d.expression+") or not left"
