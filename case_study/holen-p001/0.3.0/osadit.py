"""Build the right-hand screw as one closed mesh and replace only ART026 in revision 0.2.0."""
import sys, math, json, bpy, bmesh
import numpy as np
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D));sys.dont_write_bytecode=True
from mereni import ART,OLD,OUT,closed,look,digest
from srouby import mesh
def hardware():
    n=48; pitch=.7; L=8.; a=np.arange(n)*math.tau/n; rings=[]
    def ring(x,r):
        rings.append(np.column_stack([np.full(n,x),r*np.cos(a),r*np.sin(a)]))
    for x in np.linspace(L,.16,145):
        phase=(x/pitch-a/math.tau)%1; depth=np.clip((np.minimum(phase,1-phase)-.0625)*pitch*math.sqrt(3),0,.429)
        radius=np.minimum(2.-depth*np.clip((x-.16)/.90,0,1),1.57+L-x)
        ring(x,radius)
    for x,r in [(.09,2.025),(.03,2.09),(0,2.16),(0,3.38),(-.12,3.5),(-3.8,3.5),(-4.,3.3)]:ring(x,r)
    hexr=1.5/np.cos((a+math.pi/6)%(math.pi/3)-math.pi/6)
    ring(-4.,hexr);ring(-2.,hexr)
    v=np.vstack(rings); faces=[]
    for j in range(len(rings)-1):
        for i in range(n):
            h=(i+1)%n; faces.append((j*n+i,j*n+h,(j+1)*n+h,(j+1)*n+i))
    faces.extend([tuple(reversed(range(n))),tuple(range((len(rings)-1)*n,len(rings)*n))])
    return v,faces
def describe(o):
    o['Artikl']='026';o['Varianta']='spolecna';o['Revize']='0.2.0'
    o['Závit']='M4 × 0,7 pravý';o['Šroub']='ISO 4762 M4×8, imbus 3, návrhová třída 12.9'
    o['Délka pod hlavou mm']=8.;o['Osa montáže']='od těla k vnějšímu víku ART025'
def generate():
    vv,ff=hardware()
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
    s.unit_settings.system='METRIC';s.unit_settings.length_unit='MILLIMETERS';bpy.context.preferences.filepaths.save_version=0
    o=bpy.data.objects.new('ART026 | M4×8 | víko pasivního kolena',mesh('ISO 4762 M4×8 pravý',vv,ff));s.collection.objects.link(o);describe(o);o.color=(.57,.62,.65,1)
    assert closed(o)==(0,1);bm=bmesh.new();bm.from_mesh(o.data);g=bm.calc_volume()*1e6*7.85;bm.free();assert g>0
    o.select_set(True);bpy.context.view_layer.objects.active=o;look(.026,(.002,0,0),(-.58,-1,.54));bpy.ops.wm.save_as_mainfile(filepath=str(ART/'model.blend'),compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(OLD));s=bpy.context.scene;bpy.context.preferences.filepaths.save_version=0
    count=0; meshes={}
    for o in s.objects:
        if o.get('Artikl')!='026': continue
        sg=1 if 'X+' in o.name else -1
        if sg not in meshes:meshes[sg]=mesh('M4×8 / '+str(sg),(vv+[2.,0,0])*[sg,sg,1],ff)
        o.data=meshes[sg];describe(o)
        # Heads withdraw medially; leave the M5 drivers and all other objects untouched.
        driver=next(fc.driver for fc in o.animation_data.drivers if fc.data_path=='location' and fc.array_index==0)
        driver.expression=f'{o.location.x:.10f}-min(1,max(0,u))*{sg*.153:.9f}'
        o.name=o.name.replace('hlava M4 pro pasivní víko','M4×8 víka');count+=1
    assert count==16
    s['Studie']='0.3.0';s.name='Holeň S08 | celé M4 a M5';OUT.parent.mkdir(exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT),compress=True)
    print('Hmotnost g',g);(D/'sroub.json').write_text(json.dumps({'hmotnost_g_pri_7_85':g,'pocet':count}),encoding='utf8')
if __name__=='__main__':generate()

