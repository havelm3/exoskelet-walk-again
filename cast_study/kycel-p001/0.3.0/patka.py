"""Build the 005/0.3.0 hip from the immutable 0.2.0 mounting and shared right-hand screw 030."""
from pathlib import Path
import math,sys,os
D=Path(__file__).resolve().parent
PRE=D.parent/'0.2.0'
sys.dont_write_bytecode=True
sys.path.insert(0,str(PRE))
from overit import *
from upravit import write,merge,volume,ROOT
from model import newfile,make,look
from sestavit import shell
OLD=OUT
OUT=OLD.parent/'0.3.0'
REG=OUT.parents[1]
angles=np.arange(72)*math.tau/72
def thread(x,t,pitch):
    phase=(x/pitch-t/math.tau)%1
    radius,depth=(1.25,.276) if pitch==.45 else (2.,.429)
    return radius-np.clip((np.minimum(phase,1.-phase)-.0625)*pitch*math.sqrt(3),0,depth)
def ring(x,r):
    return np.column_stack((np.full(len(angles),x),r*np.cos(angles),r*np.sin(angles)))
def hexr():
    return 3./np.cos((angles+math.pi/6)%(math.pi/3)-math.pi/6)
def body():
    rings=[]
    # Blind female bore, advancing from its bottom to the wearer-facing surface.
    for x in np.linspace(4.,1.11,150):
        radius=thread(x,angles,.45)+.042
        radius=np.maximum(radius,1.34-(x-1.11))
        mix=np.clip((x-3.63)/.23,0,1)
        radius=radius*(1-mix)+1.035*mix
        rings.append(ring(x,radius))
    rings.extend([ring(1.11,hexr()-.065),ring(1.19,hexr()),ring(4.44,hexr()),ring(4.50,hexr()-.055)])
    rings.append(ring(4.50,1.60))
    for x in np.linspace(4.52,9.5,170):
        radius=thread(x-4.50,angles,.7)
        # Neck gives female lead-in and wrench flats a distinct seating shoulder.
        radius=1.54+(radius-1.54)*np.clip((x-4.60)/.35,0,1)
        radius=np.minimum(radius,1.55+9.5-x)
        rings.append(ring(x,radius))
    return shell(rings)
def socket():
    rings=[]
    for x in np.r_[4.25,np.linspace(4.49,10.36,193)]:
        radius=thread(x-4.5,angles,.7)+.065
        radius=np.maximum(radius,2.14-np.maximum(x-4.5,0))
        mix=np.clip((x-10.)/.36,0,1)
        rings.append(ring(x,radius*(1-mix)+1.65*mix))
    rings.extend([ring(10.91,1.65),ring(11.0,1.58)])
    return shell(rings)
def seat_for(bolt,sg):
    v,_=geom(bolt);seat=center(v);seat[0]=sg*(min(sg*v[:,0])+.88)
    return seat,np.diag([sg,sg,1])
def article_path(i,k):
    folder=next(REG.glob(i+'_*'))
    return folder/'varianty'/k/'revize'/'0.2.0/model.blend'
def build():
    sha=read(PRE/'overeni.json');assert digest(OLD/'sestava.blend')==sha['new_sha'] and digest(MAIN)==MAIN_SHA and digest(SRC)==SRC_SHA
    bpy.ops.wm.open_mainfile(filepath=str(OLD/'sestava.blend'));sc=bpy.context.scene
    inventory=[r for r in read(PRE/'soupis.json') if r['i']!='029']
    modified={};record={};facets={}
    def register(o,i,k):
        path=article_path(i,k);o['Varianta']=k;o['Revize']='0.2.0'
        r=next(r for r in inventory if o['Zdroj'] in r['source'])
        r.update(k=k,version='0.2.0',path=path.relative_to(ROOT).as_posix())
        if (i,k) in modified:return
        v,f=geom(o);v=v-center(v)
        role='patka' if i=='028' else 'nosník'
        modified[i,k]=(path,v,f)
        record[i,k]=dict(i=i,k=k,name=r['name'],role=role,file=path.relative_to(ROOT).as_posix(),size=np.ptp(v,axis=0).tolist(),vol_cm3=volume(o),side=o['Strana'],example=o.name)
        facets[i+'-'+k]=v[f].astype(np.float32)
    for sg,side in [(1,'X+'),(-1,'X−')]:
        host=members(sc,'045',side)[0]
        for o in list(members(sc,'029',side)):bpy.data.objects.remove(o,do_unlink=True)
        for bolt in members(sc,'030',side):
            seat,R=seat_for(bolt,sg)
            pad=min(members(sc,'028',side),key=lambda ob:np.linalg.norm(center(geom(ob)[0])-seat))
            v,f=body();write(pad,seat+v@R.T,f)
            v,f=socket();merge(host,seat+v@R.T,f,'DIFFERENCE')
            register(pad,'028','kycel-svornik-m4')
        register(host,'045',host['Varianta'])
    assert len(inventory)==100
    assert all(closed(o)==(0,1) for side in ('X+','X−') for i in ('028','045') for o in members(sc,i,side))
    bpy.context.preferences.filepaths.save_version=0
    sc['Revize']='0.3.0';sc.name='005 | Šroubované patky kyčelních clon'
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'sestava.blend'),compress=True)
    for (i,k),(p,v,f) in modified.items():
        p.parent.mkdir(parents=True,exist_ok=True);ss=newfile();ob=make(ss.collection,'ART'+i+' | '+record[i,k]['name'],v,f,(.23,.50,.49))
        ob['Artikl']=i;ob['Revize']='0.2.0';ob['Varianta']=k;ob.select_set(True);bpy.context.view_layer.objects.active=ob
        look(np.ptp(v,axis=0).max()*.0022,(0,0,0));assert closed(ob)==(0,1)
        bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True)
    dump(D/'dily.json',list(record.values()));dump(D/'soupis.json',inventory);np.savez_compressed(D/'rezy.npz',**facets)
    print('VYDANO',[(k,v['vol_cm3']) for k,v in record.items()])
if __name__=='__main__':build()
