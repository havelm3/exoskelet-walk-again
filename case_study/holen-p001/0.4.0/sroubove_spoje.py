import bpy,sys,numpy as np,math,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from podklad import *
def ray(t,p,d):
    values=[];p=np.array(p)
    for _ in range(32):
        h=t.ray_cast(p,d,75.)[0]
        if h is None:break
        q=np.array(h);values.append(q);p=q+.0006*d
    return values
def radii(seat,n,t,u):
    p=seat+u*n;b=np.cross(n,[0,0,1] if abs(n[2])<.85 else [1,0,0]);b/=np.linalg.norm(b);c=np.cross(n,b);out=[]
    for a in .016+np.arange(12)*math.tau/12:
        h=t.ray_cast(p,b*np.cos(a)+c*np.sin(a),20.)[0]
        if h is not None:out.append(float(np.linalg.norm(np.array(h)-p)*2))
    return [round(min(out),3),round(max(out),3)] if out else []
bpy.ops.wm.open_mainfile(filepath=str(NEW));s=bpy.context.scene
parts=[o for o in s.objects if o.type=='MESH'];geo={o.name:geom(o) for o in parts};tt={o.name:tree(*geo[o.name]) for o in parts if cat(o) in ('014','015','020','021','028','027','005','012')}
results={}
for o in parts:
    i=cat(o)
    if i not in ('016','017','022','030'):continue
    tag=side(o);v,f=geo[o.name]
    if i in ('016','017','030'):
        ax=int(np.argmax(np.ptp(v,axis=0))) if i!='030' else 0
        # Farthest radial vertices belong to the head; axial extrema of the Ø head determine its seat.
        rest=np.delete(v,ax,axis=1);ctr=(rest.min(0)+rest.max(0))/2;rad=np.linalg.norm(rest-ctr,axis=1)
        head=v[rad>({ '016':3.3,'017':3.3,'030':2.1}[i]),ax]
        lo,hi=v[:,ax].min(),v[:,ax].max();sg=1 if abs(head.min()-lo)<abs(head.max()-hi) else -1
        n=np.eye(3)[ax]*sg;seat=np.insert(ctr,ax,head.max() if sg>0 else head.min());L=float(np.max((v-seat)@n))
    else:
        # The screw is modeled in known order from tip to head: first 48 vertices form the tip plane.
        tip=v[:48].mean(0);end=v[-48:].mean(0);n=(tip-end)/np.linalg.norm(tip-end);seat=tip-4*n;L=4.
    guide,host={'016':('015','014'),'017':('021','014'),'022':('021','020'),'030':('027','028')}[i]
    def selected(k):return min([b for b in parts if cat(b)==k and side(b)==tag],key=lambda b:tt[b.name].find_nearest(seat)[3])
    g,h=selected(guide),selected(host);t=tt[h.name];b=np.cross(n,[0,0,1] if abs(n[2])<.85 else [1,0,0]);b/=np.linalg.norm(b)
    r={'016':1.88,'017':1.88,'022':.91,'030':1.17}[i]
    def vals(offset):return [round(float((v-seat)@n),3) for v in ray(t,seat+n*(-8)+b*offset,n) if -1<(v-seat)@n<40]
    wall=vals(r);axisline=vals(0)
    first=next((x for x in wall if x>=-.08),None); assert first is not None,(o.name,wall)
    guide_profile=[round(float((v-seat)@n),3) for v in ray(tt[g.name],seat+n*(-8)+b*(2.92 if i in ('016','017') else 1.65 if i=='022' else 1.8),n)]
    out=dict(hlava_dosed_dle_paprsku_mm=guide_profile,delka_pod_hlavou_mm=round(L,3),vstup_do_jadra_mm=first,zasunuti_mm=round(L-first,3),material_v_ose=axisline,material_na_stene=wall,jadro_prumer_mm=radii(seat,n,t,first+.25))
    if axisline:out['rezerva_k_prvnimu_materialu_za_spickou_mm']=round(axisline[-2]-L,3) if len(axisline)>=2 else None
    results[o.name]=out
(D/'sroubove-spoje.json').write_text(json.dumps(results,indent=1,ensure_ascii=False),encoding='utf8')
for i in ('016','017','022','030'):
    rr=[v for k,v in results.items() if k.startswith('ART'+i)]
    print(i,len(rr),rr[0])
