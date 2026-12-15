"""Fit the proven knee retainers to the 60 degree hip and close the pelvic M4 joint."""
import json,sys,math,os
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.dont_write_bytecode=True;sys.path.insert(0,str(HERE))
BASE=HERE.parent/'0.1.0';sys.path.insert(0,str(BASE))
from spolecne import ROOT,KNEE,SRC,MAIN,MAIN_SHA,SRC_SHA,dump
import bpy,bmesh,numpy as np
from model import shape,closed,make,newfile,look,digest
from mathutils.bvhtree import BVHTree
from zavit import plate,screw
from katalog import REG
ASSEMBLY=REG/'sestava-005-kycel-s08';OUT=ASSEMBLY/'0.2.0';OLD=ASSEMBLY/'0.1.0'
KMODEL=REG/'sestava-002-holen-s08/0.5.0'
sys.path.insert(0,str(KNEE/'0.4.0'))
from sestavit import merge,rod,write
from podklad import geom,tree
def read(p):return json.loads(p.read_text(encoding='utf8'))
def center(v):return (v.min(0)+v.max(0))/2
def members(scene,art,tag):
    return [o for o in scene.objects if o.type=='MESH' and o.get('Artikl')==art and o.get('Strana',('X+' if 'X+' in o.name else 'X−'))==tag]
def relatives(path):return str(path.relative_to(ROOT)).replace(os.sep,'/')
def volume(obj):
    b=bmesh.new();b.from_mesh(obj.data);out=abs(b.calc_volume())*1e6;b.free();return out
def flip(v):return np.array([[-1.,0,0],[0,-1.,0],[0,0,1.]])
def mapping(points,old,new):
    # Reverse the angle along with the medial axis, a proper rigid transformation around each end.
    # Compress only the middle of the constant-section pocket, outside all elastomer features.
    d=points-old;t=np.degrees(np.arctan2(d[:,1],-d[:,2]));r=np.linalg.norm(d[:,1:],axis=1)
    delta=-30.*np.clip((-41.-t)/64.,0,1)
    phi=np.radians(-t+delta)
    return new+np.column_stack([-d[:,0],r*np.sin(phi),-r*np.cos(phi)])
def extract_knee():
    bpy.ops.wm.open_mainfile(filepath=str(KMODEL/'sestava.blend'));s=bpy.context.scene
    axis={tag:np.array(s.objects[tag+' | řízená osa kolena'].matrix_world.translation)*1000 for tag in ('X+','X−')}
    geo={}
    for tag in axis:
        for i in ('031','033','034','037','038','041','042','044'):
            for o in members(s,i,tag):
                n=o['Zdroj'];end='A' if n.endswith(' A') else 'B' if n.endswith(' B') else ''
                v,f=geom(o);geo[tag,i,end]=(v,f,o['Varianta'])
    return axis,geo
def build():
    assert digest(OLD/'sestava.blend')==read(BASE/'overeni.json')['sestava_sha256']
    kaxis,kgeo=extract_knee();kmeta={(r['article_id'],r['variant']):r for r in read(KMODEL/'composer.json')['components']}
    bpy.ops.wm.open_mainfile(filepath=str(OLD/'sestava.blend'));s=bpy.context.scene
    original=read(BASE/'soupis.json');docs=read(BASE/'dily.json')
    inv={n:r for r in original for n in r['source']};new={};altered={};met=[]
    def assign(o,kind=None,olditem=None):
        i=o['Artikl'];r=inv[o['Zdroj']]
        if olditem:
            path=(KMODEL/olditem['model']).resolve();k=olditem['variant'];ver=olditem['version']
        else:
            k=kind or r['k'];ver='0.2.0'
            orig=(ROOT/r['path']).parent
            if kind!=None and kind!=r['k']:
                orig=next(REG.glob(i+'_*'))/'varianty'/k
            path=orig/'revize'/ver/'model.blend'
            key=i,k;v,f=geom(o);p=center(v)
            if key not in new:
                new[key]=dict(i=i,k=k,path=path,v=v-p,f=f,name=r['name'],example=o.name,side=o['Strana'],volume=volume(o))
        oldvariant=r['k'];r.update(k=k,version=ver,path=relatives(path));o['Varianta']=k;o['Revize']=ver
        altered[o.name]={'i':i,'drive_geometry':'koleno' if olditem else 'kycel','old_variant':oldvariant,'variant':k,'ver':ver}
    for sg,tag,opposite in [(1,'X+','X−'),(-1,'X−','X+')]:
        origin=np.array(s.objects[tag+' | osa Kyčel'].matrix_world.translation)*1000
        n=np.array([sg,0.,0.]);holder=members(s,'045',tag)[0];beam=members(s,'REF-STEHNO',tag)[0]
        for i in ('034','037','038','042','041','044'):
            for o in members(s,i,tag):
                # The low/high ends exchange labels when the heel goes from knee A to hip B.
                e='B' if o.name.endswith(' A') else 'A' if o.name.endswith(' B') else ''
                v,f,k=kgeo[opposite,i,e];v=mapping(v,kaxis[opposite],origin)
                reuse=i!='034'
                if i in ('041','044'):
                    d=v-origin;rad=np.linalg.norm(d[:,1:],axis=1)
                    idx=np.flatnonzero(abs(rad-(max(rad) if i=='041' else min(rad)))<.009)
                    bt=tree(*geom(holder));delta=[]
                    for j in idx:
                        vec=np.array([0,*d[j,1:]])/rad[j]*(1 if i=='041' else -1)
                        h=bt.ray_cast(v[j]-.15*vec,vec,.4)[0]
                        assert h is not None,(i,o.name,j)
                        delta.append(float((np.array(h)-v[j])@vec))
                    if max(map(abs,delta))>.002:
                        reuse=False
                        for j,z in zip(idx,delta):
                            vec=np.array([0,*d[j,1:]])/rad[j]*(1 if i=='041' else -1);v[j]+=z*vec
                    met.append(dict(obj=o.name,prenos_odchylka_min_mm=min(delta),prenos_odchylka_max_mm=max(delta),srovnane_body=len(idx),zmena_tvaru=not reuse))
                write(o,v,f)
                if i=='034':
                    # Trim the ends of the transferred knee lip adjacent to the 60-degree hip stops.
                    # The 041 land below R60.65 is retained. The trim follows the axial service path.
                    from sestavit import shell
                    for angles in [(13.,24.1),(91.9,103.)]:
                        rings=[]
                        for t in np.linspace(*np.radians(angles),35):
                            rd=np.array([0,math.sin(t),-math.cos(t)])
                            rings.append([origin+u*n+rr*rd for u,rr in [(-2,60.70),(-2,62.15),(24,62.15),(24,60.70)]])
                        merge(o,*shell(rings),'DIFFERENCE')
                if reuse:
                    old=kmeta[i,k];assign(o,olditem=old)
                    uu=kgeo[opposite,i,e][0]
                    diff=(np.linalg.norm(v-v[0],axis=1)-np.linalg.norm(uu-uu[0],axis=1))
                    assert np.max(abs(diff))<.0004,(i,max(abs(diff)))
                else:
                    own=('kycel-60' if sg==1 else 'kycel-60-leva') if i=='034' else 'kycel-'+o.name[-1].lower()+('-prava' if sg==1 else '-leva')
                    assign(o,own)
        front=members(s,'048',tag)[0];lip=members(s,'031',tag)[0]
        # All six actual keys from the knee are installed as a rigid unit at the hip.
        for i in ('031','033'):
            o=members(s,i,tag)[0];v,f,k=kgeo[tag,i,''];v=v-kaxis[tag]+origin
            if i=='033':
                d=v-origin;ix=np.flatnonzero(abs(d[:,0]*sg-max(d[:,0]*sg))<.002)
                target=tree(*geom(beam));diff=[]
                for j in ix:
                    hit=target.ray_cast(v[j]-.05*n,n,.1)[0];assert hit is not None
                    diff.append(float((np.array(hit)-v[j])@n))
                assert max(map(abs,diff))<.002
                met.append(dict(obj=o.name,prenos_odchylka_min_mm=min(diff),prenos_odchylka_max_mm=max(diff),srovnane_body=len(ix),zmena_tvaru=False))
            write(o,v,f);assign(o,olditem=kmeta[i,k])
        for t in (3.75+60*j for j in range(6)):
            th=math.radians(t);p=origin+59.8*np.array([0,math.sin(th),-math.cos(th)])
            merge(front,*rod(p,n,[(1.25,.98),(1.63,.98),(1.64,.57),(3.8,.57)]),'DIFFERENCE')
        assign(front)
        # The tangential position of the rail and its support stays as measured. Thicken the steel plate toward the wearer.
        plateobj=members(s,'046',tag)[0];oldv,_=geom(plateobj);cy,cz=center(oldv)[1:]
        basis=np.array([-sg,-sg,1.]);seat=np.array([origin[0]+sg*18.,cy,cz])
        v,f=plate();write(plateobj,seat+v*basis,f);assign(plateobj)
        v,f=screw()
        for o in members(s,'047',tag):
            legacy,_=geom(o);screwseat=seat.copy();screwseat[1:]=center(legacy)[1:]
            write(o,screwseat+v*basis,f);assign(o)
    for o in s.objects:
        if o.type=='MESH' and o.get('Artikl') in ('046','047','034','048','031','037','038','042','033','041','044'):
            assert closed(o)==(0,1),(o.name,closed(o))
    bpy.context.preferences.filepaths.save_version=0;s['Revize']='0.2.0';s.name='005 | Jištěné pasivní kyčle'
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'sestava.blend'),compress=True)
    rec=[];arr={}
    for (i,k),r in new.items():
        p=r['path'];v=r['v'];f=r['f'];p.parent.mkdir(parents=True,exist_ok=True)
        ss=newfile();ob=make(ss.collection,'ART'+i+' | '+r['name'],v,f,(.23,.50,.49));ob['Artikl']=i;ob['Varianta']=k;ob['Revize']='0.2.0'
        ob.select_set(True);bpy.context.view_layer.objects.active=ob;look(np.ptp(v,axis=0).max()*.0022,(0,0,0))
        assert closed(ob)==(0,1);bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True)
        role={'034':'clona','046':'deska','047':'šroub','048':'clona','041':'film','044':'film'}[i]
        rec.append(dict(i=i,k=k,name=r['name'],role=role,file=relatives(p),size=np.ptp(v,axis=0).tolist(),vol_cm3=r['volume'],side=r['side'],example=r['example']))
        arr[i+'-'+k]=v[f].astype(np.float32)
    np.savez_compressed(HERE/'rezy.npz',**arr);dump(HERE/'dily.json',rec);dump(HERE/'soupis.json',original);dump(HERE/'presuny.json',altered);dump(HERE/'filmy.json',met)
    print('VYDANO',[(r['i'],r['k']) for r in rec],met)
if __name__=='__main__':build()
