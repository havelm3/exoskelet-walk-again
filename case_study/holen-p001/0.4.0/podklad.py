import bpy,sys,json,math,hashlib
import numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'0.1.0'));sys.dont_write_bytecode=True
from model import shape,closed,make,look,digest
from katalog import ROOT,MOUNT,REG,MAIN,P001,S08,folder,C
OLD=MOUNT/'0.3.0'/'sestava.blend';NEW=MOUNT/'0.4.0'/'sestava.blend'
def geom(obj):
    v,f=shape(obj);return v.astype(float),f
def tree(v,f):return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
def cat(o):return o.get('Artikl','')
def side(o):return 'X+' if 'X+' in o.name else 'X−'
def axis(tag):return np.array(bpy.context.scene.objects[tag+' | řízená osa kolena'].matrix_world.translation)*1000
def polar(o):
    v,_=geom(o);a=axis(side(o));sg=1 if side(o)=='X+' else -1
    d=v-a;return np.column_stack([d[:,0]*sg,np.linalg.norm(d[:,1:],axis=1),np.rad2deg(np.arctan2(d[:,1],-d[:,2]))])
if __name__=='__main__':
    bpy.ops.wm.open_mainfile(filepath=str(OLD));s=bpy.context.scene
    for o in s.objects:
        if o.type=='MESH' and side(o)=='X+' and cat(o)>='027' and cat(o)!='REF':
            p=polar(o);print(cat(o),o.name,p.min(0).round(2),p.max(0).round(2))
    bpy.ops.wm.open_mainfile(filepath=str(S08))
    for o in bpy.context.scene.objects:
        if 'suchého zipu vpředu' in o.name and 'bérec' in o.name: print('HOOK',o.name,o.hide_render,np.array(o.matrix_world.translation))
