"""Extract as-mounted geometry and create single-piece fasteners with identified physical mates."""
import bpy,bmesh,numpy as np,sys,json,math,hashlib
from pathlib import Path
from mathutils import Vector
from runpy import run_path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));sys.dont_write_bytecode=True
from katalog import *
M=run_path(str(S08/'model.py'));OLD=M['OLD'];Parts=M['Parts'];CUT=OLD['cut']
SOURCE_SHA='020FF3E2837A8B06E59D93DA7D275E117E60AC356AD4EE3D242389673412C685'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def shape(o):
    m=o.data;m.calc_loop_triangles();P=np.array(o.matrix_world);v=np.array([i.co[:] for i in m.vertices])
    return (v@P[:3,:3].T+P[:3,3])*1000,np.array([i.vertices[:] for i in m.loop_triangles])
def describe(v,f):
    p=v[f];vol=abs(float(np.einsum('ij,ij->i',p[:,0],np.cross(p[:,1],p[:,2])).sum()/6))/1000
    return {'size':np.round(v.max(0)-v.min(0),4).tolist(),'min':np.round(v.min(0),4).tolist(),'max':np.round(v.max(0),4).tolist(),'volume_cm3':round(vol,6),'verts':len(v),'faces':len(f)}
def world_mesh(c,n,v,f,col):
    m=bpy.data.meshes.new(n);m.from_pydata((v/1000).tolist(),[],f.tolist());m.update()
    bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free()
    o=bpy.data.objects.new(n,m);c.objects.link(o);o.color=col;return o
def validate(o):
    bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges),o.name
    rem=set(bm.verts);count=0
    while rem:
        stack=[rem.pop()];count+=1
        while stack:
            w=stack.pop()
            for e in w.link_edges:
                n=e.other_vert(w)
                if n in rem:rem.remove(n);stack.append(n)
    bm.free();assert count==1,(o.name,count)
def generated(i,parts):
    metal=(.49,.55,.57,1)
    if i=='008':
        nut=parts.axial('M6 | polotovar AF10',(-3.2,0),0,0,20/math.sqrt(3),metal,6)
        CUT(nut,parts.axial('Nominální závitová obálka',(-4.,1.),0,0,6.,metal,64))
        return nut
    if i=='007':
        sec=[(-21.15,2.7),(-20.85,3.),(-17.15,3.),(-17.15,4.),(0,4.),(0,7.),(4,7.)];key=5.;h=4.
    elif i=='009':
        sec=[(-20.5,2.5),(0,2.5),(0,4.5),(4,4.5)];key=4.;h=4.
    else:
        sec=[(-23.5,2.),(0,2.),(0,3.5),(4,3.5)];key=3.;h=4.
    bolt=OLD['axial_profile'](parts,'Jednodílný šroub',0,0,sec,metal,n=64)
    CUT(bolt,OLD['axial_profile'](parts,'Vnitřní šestihran',0,0,[(h*.45,key/math.sqrt(3)),(h+1,key/math.sqrt(3))],metal,n=6))
    return bolt
def newfile():
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
    s.unit_settings.system='METRIC';s.unit_settings.length_unit='MILLIMETERS';bpy.context.preferences.filepaths.save_version=0;return s
def view(o,dist=None,loc=None,eye=(.90,-.9,.55)):
    bpy.context.view_layer.update();pos=np.array(o.bound_box);target=(pos.max(0)+pos.min(0))/2 if loc is None else loc
    for screen in bpy.data.screens:
        for a in screen.areas:
            if a.type!='VIEW_3D':continue
            sp=a.spaces.active;sp.region_3d.view_distance=dist if dist else max(np.ptp(pos,axis=0)) *2.25
            sp.region_3d.view_location=target;sp.region_3d.view_rotation=(-Vector(eye)).to_track_quat('-Z','Y')
            sp.region_3d.view_perspective='ORTHO';sp.overlay.show_extras=False;sp.overlay.show_floor=False;sp.shading.color_type='OBJECT'
def collect():
    assert digest(SRC)==SOURCE_SHA;bpy.ops.wm.open_mainfile(filepath=str(SRC));s=bpy.context.scene
    inp={};placements=[];original={}
    for sg,tag,k in [(1,'X+','prava'),(-1,'X−','leva')]:
        hinge=np.array(s.objects[tag+' | osa Kotník'].matrix_world.translation)*1000
        S=lambda n:s.objects['S08 '+tag+' | '+n]
        foot=lambda n:s.objects['C47 '+tag+' | '+n]
        for id,n in [('002','pevná patní miska s boční stojinou'),('pad','vyjímatelná měkká stélka')]:
            v,f=shape(foot(n));original[tag+' '+id]=(v,f)
        rot=M['rot'];ident=np.eye(3);hand=np.diag([sg,sg,1]);orients={'003':ident,'004':rot,'005':rot}
        for i,n,z in [('003','krátká vidlice ART002',0),('004','Výsuvná lišta | 5 děr a oko kotníku',0),('005','Pouzdro | vedení lišty a objímka holeně',44)]:
            v,f=shape(S(n));R=orients[i];pos=hinge+rot@np.array([0,0,z]);vv=(v-pos)@R
            var=k if i!='004' else 'spolecna'
            if (i,var) not in inp:inp[i,var]=(vv,f)
            placements.append((i,var,tag,pos,R))
        for kind,n,y in [('006','přední',-32),('006','zadní',-20)]:
            ob=foot('zápustný šroub M4 '+n);v,f=shape(ob);mi,ma=v.min(0),v.max(0);pos=(mi+ma)/2;pos[0]=ma[0] if sg==1 else mi[0]
            if sg==1 and ('006','spolecna') not in inp:inp['006','spolecna']=((v-pos)@hand,f)
            placements.append(('006','spolecna',tag+' '+n,pos,hand))
        for i,n,ref,side in [('007','Kotník | hlava čepu','head',1),('008','Kotník | opěrná hlava na vnitřní straně','newnut',-1),('009','Aretace výšky | hlava','head',1),('010','Aretace výšky | zajišťovací matice','nut',-1),('011','Objímka | hlava','head',1),('012','Objímka | zajišťovací matice','nut',-1)]:
            v,f=shape(S(n));lo,hi=v.min(0),v.max(0);pos=(lo+hi)/2
            if ref=='head':pos[0]=lo[0] if sg==1 else hi[0]
            else:pos[0]=hi[0] if sg==1 else lo[0]
            if ref=='newnut':pos[0]=hinge[0]-sg*8.65
            # Rigidly turn common articles for X−. Do not mirror a helical fastener.
            R=rot@hand
            if i in ('010','012') and sg==1:inp[i,'spolecna']=((v-pos)@R,f)
            placements.append((i,'spolecna',tag,pos,R))
    temp=bpy.data.collections.new('Jedna síť');s.collection.children.link(temp)
    for i in ('007','008','009','011'):
        o=generated(i,Parts(temp,None));bpy.context.view_layer.update();inp[i,'spolecna']=shape(o)
    return inp,placements,original
def emit():
    rows,places,original=collect();stats={};triangles={}
    for (i,k),(v,f) in rows.items():
        folder,design,mfg=paths(i,k);design.mkdir(parents=True,exist_ok=True);mfg.mkdir(parents=True,exist_ok=True)
        s=newfile();title=CAT[i][1];o=world_mesh(s.collection,i+' | '+k+' | '+title,v,f,(.19,.47,.49,1));validate(o)
        o['Artikl']=i;o['Varianta']=k;o['Konstrukce']=REV;o['Materiál']=CAT[i][2]
        o['Závitové plochy']='Hladké jmenovité obálky. Závit číst podle výkresu.' if int(i)>=6 else 'Bez závitů v tomto dílu.'
        o.select_set(True);bpy.context.view_layer.objects.active=o;view(o)
        out=describe(v,f);out['mass_g']=round(out['volume_cm3']*CAT[i][3],4);stats[i+'-'+k]=out
        for mf,path,name in [(False,design,'model.blend'),(True,mfg,'model-vyrobni.blend')]:
            if mf:o['Výrobní revize']=MREV
            s.name=i+' '+k+' '+(MREV if mf else REV);bpy.ops.wm.save_as_mainfile(filepath=str(path/name),compress=True)
        triangles[i+'-'+k]=v[f].astype(np.float32)
    # Independent installation review with both sides and the physical single-piece screws.
    s=newfile();s.name='S08 | instalace artiklů 003–012';allParts=[]
    for i,k,tag,pos,R in places:
        v,f=rows[i,k];n=i+' '+tag+' | '+CAT[i][1];col=(.26,.50,.53,1) if i in ('003','005') else (.68,.47,.27,1) if i=='004' else (.52,.56,.58,1)
        ob=world_mesh(s.collection,n,v@R.T+pos,f,col);ob['Artikl']=i;ob['Varianta']=k;ob['Revize']=REV;allParts.append(ob)
    for n,(v,f) in original.items():
        ob=world_mesh(s.collection,n,v,f,(.33,.42,.40,1));ob['Reference']=n
    ctrl=bpy.data.objects.new('Ovládání | rozpad spojovacího materiálu',None);s.collection.objects.link(ctrl);ctrl.empty_display_size=.002
    ctrl['Rozpad']=0.;ctrl.id_properties_ui('Rozpad').update(min=0.,max=1.,description='Boční vysunutí samostatných šroubů a matic. Návrhová vizualizace.')
    motions={'006':.038,'007':.036,'008':-.026,'009':.032,'010':-.027,'011':.034,'012':-.028}
    for ob in allParts:
        i=ob['Artikl']
        if i not in motions:continue
        d=ob.driver_add('location',0).driver;var=d.variables.new();var.name='e';var.targets[0].id=ctrl;var.targets[0].data_path='["Rozpad"]'
        d.expression=f'{motions[i]*(-1 if "X−" in ob.name else 1)}*max(0,min(1,e))'
    ctrl.select_set(True);bpy.context.view_layer.objects.active=ctrl
    view(allParts[0],.73,(.004,-.05,.14),(.55,-1.4,.4))
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'sestava-artiklu.blend'),compress=True)
    (HERE/'mereni.json').write_text(json.dumps({'zdroj_sha':SOURCE_SHA,'dily':stats},ensure_ascii=False,indent=2),encoding='utf8')
    np.savez_compressed(HERE/'geometrie-pro-vykresy.npz',**triangles)
if __name__=='__main__':emit()

