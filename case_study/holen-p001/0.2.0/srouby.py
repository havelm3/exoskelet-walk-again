"""Single closed right-hand M5 screw mesh for each length and complete revision of the shank study."""
from pathlib import Path
import math,sys,json
import bpy,bmesh,numpy as np
from mathutils import Vector
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D));sys.dont_write_bytecode=True
from merit import ART,NEW,MOUNT,TYPES
# For mesh helpers import the historical study explicitly; its original files remain intact.
from model import closed,look,digest
OLD=MOUNT/'sestava.blend'
OUT=MOUNT/NEW/'sestava.blend'
def helix(L):
    n=48;pitch=.8;steps=int(math.ceil((L-.20)/pitch*12));a=np.arange(n)*math.tau/n
    rings=[]
    def ring(x,r):
        radii=np.broadcast_to(r,a.shape)
        rings.append(np.column_stack([np.full(n,x),radii*np.cos(a),radii*np.sin(a)]))
    for x in np.linspace(L,.20,steps+1):
        phase=(x/pitch-a/math.tau)%1
        dist=np.minimum(phase,1-phase)
        depth=np.clip((dist-.0625)*pitch*math.sqrt(3),0,.491)
        amp=np.clip((x-.20)/1.20,0,1)
        radius=np.minimum(2.5-depth*amp,1.98+max(0,L-x))
        ring(x,radius)
    for x,r in [(.13,2.52),(.045,2.585),(0,2.69),(0,4.10),(-.15,4.25),(-4.75,4.25),(-5,4.0)]:ring(x,r)
    hexr=2/np.cos((a+math.pi/6)%(math.pi/3)-math.pi/6)
    ring(-5,hexr);ring(-2.50,hexr)
    v=np.vstack(rings);f=[]
    for j in range(len(rings)-1):
        for i in range(n):
            h=(i+1)%n;f.append((j*n+i,j*n+h,(j+1)*n+h,(j+1)*n+i))
    f.extend([tuple(reversed(range(n))),tuple(range((len(rings)-1)*n,len(rings)*n))])
    return v,f
def mesh(name,v,f):
    m=bpy.data.meshes.new(name);m.from_pydata((v*.001).tolist(),[],f);m.update()
    bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free()
    return m
def assign(o,k,r):
    o['Artikl']='024';o['Varianta']=k;o['Revize']=NEW;o['Závit']='M5 × 0,8, pravý, skutečný šroubovitý profil v modelu'
    o['Rastr Ø mm']=int(r);o['Délka pod hlavou mm']=TYPES[r][1]
    o['Označení']='Šroub ISO 4762, geometrický návrh obálky; toleranční třídu ověřit na výrobku.'
def build():
    if digest(OLD)!='CB5CD8E0A215EEAFD080AED43ACA8BAC1441D2FA5AE7109E68AFE0C97EBC6FCD':raise ValueError('Změněná výchozí montáž S01')
    stats={}
    for r,(k,L) in TYPES.items():
        bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
        s.unit_settings.system='METRIC';s.unit_settings.length_unit='MILLIMETERS';bpy.context.preferences.filepaths.save_version=0
        v,f=helix(L);o=bpy.data.objects.new(f'ART024 | M5×{L:g} | Ø{r}',mesh(k,v,f));s.collection.objects.link(o);o.color=(.41,.49,.53,1);assign(o,k,r);assert closed(o)==(0,1)
        bm=bmesh.new();bm.from_mesh(o.data);vol=bm.calc_volume()*1e6;bm.free();assert vol>0
        stats[k]=dict(volume_cm3=vol,mass_g=vol*7.85,vertices=len(v),faces=len(f))
        bpy.context.view_layer.objects.active=o;o.select_set(True);look((L+5)*.0021,((L-5)*.0005,0,0),(-.62,-1,.6))
        d=ART/'varianty'/k;d.mkdir(parents=True,exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(d/'model.blend'),compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(OLD));s=bpy.context.scene;bpy.context.preferences.filepaths.save_version=0
    tbl={rec['name']:rec for rec in json.loads((D/'rastry.json').read_text(encoding='utf8'))};cache={};count=0
    for o in s.objects:
        if o.get('Artikl')!='024':continue
        row=tbl[o['Zdroj']];r=row['raster'];k,L=TYPES[r];sg=1 if row['side']=='X+' else -1
        ref=(r,sg)
        if ref not in cache:
            v,f=helix(L);v=(v+[2.5,0,0])*np.array([sg,sg,1]);cache[ref]=mesh('M5 pravočivý | '+k+' / '+row['side'],v,f)
        o.data=cache[ref];assign(o,k,r);o.name+=' | M5×'+str(int(L));count+=1
    assert count==32
    s.name='Holeň S08 | celé M5 na obou rastrech';s['Studie']=NEW
    OUT.parent.mkdir(exist_ok=True);bpy.ops.wm.save_as_mainfile(filepath=str(OUT),compress=True)
    (D/'srouby.json').write_text(json.dumps(stats,indent=2),encoding='utf8')
if __name__=='__main__':build()
