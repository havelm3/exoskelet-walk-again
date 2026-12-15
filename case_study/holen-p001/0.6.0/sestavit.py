"""Issue the two interface excerpts and assemble four rigid instances of the issued catalog part."""
from pathlib import Path
import runpy,math,sys
D=Path(__file__).resolve().parent
globals().update({k:v for k,v in runpy.run_path(str(D/'podklad-kolene.py')).items() if not k.startswith('__')})
def build():
    source=read(D/'podklad.json');expected=read(D.parent/'0.5.0/overeni.json')
    assert digest(BASE/'sestava.blend')==source['sha256']==expected['002']['sha256']
    assert digest(ARTICLE)==source['sha_art028'] and digest(MAIN)==MAIN_SHA and digest(SRC)==SRC_SHA
    bpy.ops.wm.open_mainfile(filepath=str(ARTICLE));article,=bpy.context.scene.objects
    geometry,faces=geom(article);assert article['Revize']=='0.2.0' and article['Varianta']=='kycel-svornik-m4'
    bpy.ops.wm.open_mainfile(filepath=str(BASE/'sestava.blend'));sc=bpy.context.scene
    control=next(o for o in sc.objects if 'Rozpad' in o)
    assert control['Rozpad']==control['Koleno °']==0
    data=[];cache={}
    TARGET.mkdir(exist_ok=True)
    for o in sc.objects:
        if o.type=='MESH':
            o['Strana']='X+' if 'X+' in o.name else 'X−';o['Pohyblivý']=bool(o.parent and 'řízená osa kolena' in o.parent.name)
    for sg,side,variant in [(1,'X+','prava'),(-1,'X−','leva')]:
        host=on_side(sc,'REF',side)[0]
        for o in list(on_side(sc,'029',side)):bpy.data.objects.remove(o,do_unlink=True)
        for bolt in on_side(sc,'030',side):
            seat,Rbasis=seat_for(bolt,sg)
            pad=min(on_side(sc,'028',side),key=lambda ob:np.linalg.norm(center(geom(ob)[0])-seat))
            write(pad,seat+(geometry+[5.305,0,0])@Rbasis.T,faces)
            pad['Varianta']='kycel-svornik-m4';pad['Revize']='0.2.0'
            artg=geom(pad)[0];assert np.max(np.abs((artg-seat)@Rbasis-[5.305,0,0]-geometry))<.0002
            v,f=socket();merge(host,seat+v@Rbasis.T,f,'DIFFERENCE')
            assert closed(pad)==(0,1)
        assert closed(host)==(0,1)
        host['Varianta']=variant;host['Revize']='0.2.0';host['Rozhraní']='REF-STEHNO-KOLENO'
        v,f=geom(host);c=center(v);vol=volume(host);p=TARGET/'rozhrani'/'stehno'/variant/'0.2.0'/'model.blend'
        cache[side]=(p,v-c,f)
        data.append(dict(i='REF',k=variant,side=side,file=p.relative_to(ROOT).as_posix(),world_center_mm=c.tolist(),size=np.ptp(v,axis=0).tolist(),vol_cm3=vol,example=host.name,name='Dolní rozhraní stehenního nosníku',role='nosník'))
    bpy.context.preferences.filepaths.save_version=0
    bpy.data.orphans_purge(do_recursive=True);sc['Revize montáže']='0.6.0';sc['Studie']='0.6.0'
    bpy.ops.wm.save_as_mainfile(filepath=str(TARGET/'sestava.blend'),compress=True)
    arr={}
    for r in data:
        p,v,f=cache[r['side']];p.parent.mkdir(parents=True,exist_ok=True)
        ss=newfile();o=make(ss.collection,'REF-STEHNO-KOLENO | '+r['k'],v,f,(.22,.47,.49));o['Rozhraní']='REF-STEHNO-KOLENO';o['Revize']='0.2.0';o['Varianta']=r['k']
        o.select_set(True);bpy.context.view_layer.objects.active=o;look(np.ptp(v,axis=0).max()*.0022,(0,0,0))
        assert closed(o)==(0,1);bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True)
        arr[r['k']]=v[f].astype(np.float32)
    np.savez_compressed(D/'rezy.npz',**arr);dump(D/'rozhrani.json',data)
if __name__=='__main__':build()
