import bpy,sys,numpy as np, math,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from podklad import *
# All potential interface partners, including groups which will consolidate in the next revision.
HOST={'005':['013'],'013':['005','023','024'],'014':['013','015','016','017','021'],'015':['013','014','016'],'016':['014','015'],'017':['014','021'],'018':['019','020','021'],'019':['018'],'020':['018','021','022'],'021':['018','017','022'],'022':['020','021'],'023':['024','013','REF'],'024':['023','013','REF'],'025':['026','REF'],'026':['025','REF'],'027':['028','030','031'],'028':['029','030'],'029':['028','REF'],'030':['027','028'],'031':['027'],'032':['033'],'033':['032','013'],'034':['035','039','043'],'035':['034'],'036':['039','040','037'],'037':['036'],'038':['034','REF'],'039':['034','036'],'040':['036','041'],'041':['040','REF'],'042':['036','REF'],'043':['034','044'],'044':['043','REF']}
def audit(path,out):
    bpy.ops.wm.open_mainfile(filepath=str(path));parts=[o for o in bpy.context.scene.objects if o.type=='MESH'];geo={};trees={};cache={}
    for o in parts:
        v,f=geom(o);geo[o.name]=(v,f,v.min(0),v.max(0));trees[o.name]=tree(v,f)
    def distance(a,b):
        key=tuple(sorted([a.name,b.name]))
        if key in cache:return cache[key]
        ta,tb=trees[a.name],trees[b.name]
        hit=bool(ta.overlap(tb))
        if hit:dist=0.
        else:
            def sample(a,b):
                v,f,*_=geo[a.name]
                p=np.vstack([v[::max(1,len(v)//180)],np.mean(v[f[::max(1,len(f)//60)]],axis=1)])
                return min(float(h[3]) for pt in p if (h:=trees[b.name].find_nearest(pt))[0] is not None)
            dist=min(sample(a,b),sample(b,a))
        cache[key]=(round(dist,4),hit);return cache[key]
    res={}
    for o in parts:
        i=cat(o)
        if i not in HOST:continue
        if i=='023' and 'váleček' in o.name: continue
        row={}
        for h in HOST[i]:
            opts=[b for b in parts if cat(b)==h and side(b)==side(o) and 'váleček' not in b.name]
            if not opts:continue
            av,af,al,ah=geo[o.name];best=1e7;ans=[]
            for b in sorted(opts,key=lambda x:np.linalg.norm(np.maximum(0,np.maximum(al-geo[x.name][3],geo[x.name][2]-ah)))):
                bl,bh=geo[b.name][2:];low=np.linalg.norm(np.maximum(0,np.maximum(al-bh,bl-ah)))
                if low>best+.001:continue
                dist,hit=distance(o,b)
                if dist<best-.001:ans=[];best=dist
                if dist<=best+.001:ans.append((b.name,dist,hit))
            row[h]=ans
        res[o.name]=dict(id=i,side=side(o),source=o.get('Zdroj',''),links=row)
    (D/out).write_text(json.dumps(res,ensure_ascii=False,indent=1),encoding='utf8')
if __name__=='__main__':audit(OLD,'pred.json')
