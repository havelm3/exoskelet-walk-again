"""Confirm the revision only changes four steel standoffs, two tapped carriers and four removed films."""
from pathlib import Path
import hashlib,sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from patka import *
def signature(p):
    bpy.ops.wm.open_mainfile(filepath=str(p));result={}
    for o in bpy.context.scene.objects:
        if o.type!='MESH':continue
        vs,fs=geom(o);result[o.name]=(o['Artikl'],hashlib.sha256(vs.tobytes()+fs.tobytes()).hexdigest())
    return result
a=signature(OLD/'sestava.blend');b=signature(OUT/'sestava.blend')
removed=sorted(set(a)-set(b));delta=sorted(n for n in b if a[n]!=b[n])
assert not set(b)-set(a) and len(removed)==4 and all(a[n][0]=='029' for n in removed)
assert sorted(b[n][0] for n in delta)==['028']*4+['045']*2
dump(D/'srovnani-siti.json',dict(before=len(a),after=len(b),unchanged=len(b)-len(delta),changed=delta,removed=removed,source=digest(OLD/'sestava.blend'),release=digest(OUT/'sestava.blend')))
