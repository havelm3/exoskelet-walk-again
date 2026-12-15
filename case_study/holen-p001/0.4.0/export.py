import bpy,bmesh,sys,json,shutil,collections,numpy as np
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent));from podklad import *
from model import newfile
CHANGED=set('018 019 020 021 022 027 030 031 033 034 037 038 041 042 044'.split())
def modeldir(i,k,allkeys):
    return folder(i) if len(allkeys)==1 and k=='spolecna' else folder(i)/'varianty'/k
def archive(path):
    if (path/'popis.md').exists() and 'konstrukce **0.1.0**' in (path/'popis.md').read_text(encoding='utf8') and (path/'model.blend').exists() and not (path/'archiv/0.1.0').exists():
        target=path/'archiv'/'0.1.0';target.mkdir(parents=True)
        for n in ('model.blend','vykres.pdf','umisteni.png','popis.md','zatezovy-test.md','README.md'):
            if (path/n).exists():shutil.copy2(path/n,target/n)
def start():
    bpy.ops.wm.open_mainfile(filepath=str(NEW));s=bpy.context.scene
    objs=[o for o in s.objects if o.type=='MESH']; groups={}
    for o in objs:
        if cat(o) in CHANGED:groups.setdefault((cat(o),o['Varianta']),[]).append(o)
    rec=[];save=[];fs={}
    tmp=D/'.pracovni';tmp.mkdir(exist_ok=True)
    data=bpy.data.cameras.new('Ortho');cam=bpy.data.objects.new('Pohled',data);s.collection.objects.link(cam);s.camera=cam;data.type='ORTHO';data.clip_start=.0001
    s.render.engine='BLENDER_WORKBENCH';s.display.shading.light='STUDIO';s.display.shading.color_type='OBJECT';s.display.shading.show_shadows=True;s.display.shading.show_cavity=True;s.display.shading.cavity_type='WORLD';s.render.film_transparent=True
    s.render.resolution_x=680;s.render.resolution_y=480;s.render.resolution_percentage=100;s.render.image_settings.color_mode='RGBA'
    def shot(fn,group,center,dir,span,sel):
        show=set(group)
        for obj in objs:
            obj.hide_render=obj not in show
            obj.color=(.92,.47,.12,1) if obj in sel else (.30,.46,.49,1)
        u=Vector(dir).normalized();cam.location=Vector(center)+u;cam.rotation_euler=(-u).to_track_quat('-Z','Y').to_euler();data.ortho_scale=span
        s.render.filepath=str(tmp/(fn+'.png'));bpy.ops.render.render(write_still=True)
    for (i,k),gg in groups.items():
        o=gg[0];tag=side(o);sg=1 if tag=='X+' else -1;v,f=geom(o);lo,hi=v.min(0),v.max(0);c=(lo+hi)/2;size=hi-lo;title=i+'-'+k
        keys={key for ii,key in groups if ii==i};where=modeldir(i,k,keys);where.mkdir(parents=True,exist_ok=True)
        archive(where);keyv=v-c;save.append((i,k,title,where,keyv,[tuple(p.vertices) for p in o.data.polygons]))
        volume=abs(np.einsum('ij,ij->i',keyv[f][:,0],np.cross(keyv[f][:,1],keyv[f][:,2])).sum()/6000)
        rec.append(dict(i=i,k=k,path=str(where.relative_to(ROOT)).replace(chr(92),'/'),count=len(gg),example=o.name,volume_cm3=round(float(volume),6),size_mm=size.round(3).tolist()))
        direc=(sg*.63,-1,.49) if int(i)>=27 else (sg*.6,-.65,.85)
        if i in ('037','038','041','042','044','022','033'):direc=np.linalg.svd(keyv,full_matrices=False)[2].T@[.25,.36,.91]
        sel={o};shot(title+'-dil',sel,c*.001,direc,max(.003,np.linalg.norm(size)*.00128),sel)
        context=[ob for ob in objs if side(ob)==tag and (cat(ob) in ('034','037','038','042','041','044') if int(i)>=34 else cat(ob) in ('013','018','019','020','021','022','014','015') if int(i)<=22 else cat(ob) in ('013','027','028','030','031','032','033'))]
        shot(title+'-mist',context,c*.001,(sg*.82,-1,.51),max(np.linalg.norm(size)*.0013,.095),sel)
        shot(title+'-vrstva',sel,c*.001,(sg*.82,-1,.51),max(np.linalg.norm(size)*.0013,.095),sel)
        # Actual contour from the center plane plus all outlines in one shallow offset plane when needed.
        projections=np.linalg.svd(keyv,full_matrices=False)[2]
        cuts=[]
        for d in [0,1,2]:
            t=keyv[f];n=projections[d];ds=t@n-.002
            for tn,dd in zip(t[(ds.min(1)<0)&(ds.max(1)>0)],ds[(ds.min(1)<0)&(ds.max(1)>0)]):
                pt=[tn[j]+(tn[h]-tn[j])*(-dd[j])/(dd[h]-dd[j]) for j,h in [(0,1),(1,2),(2,0)] if dd[j]*dd[h]<0]
                if len(pt)==2:cuts.append([d,*list((np.array(pt)@projections[[x for x in range(3) if x!=d]].T).flat)])
        fs[title]=np.array(cuts)
    for tag in ('X+',):
        a=axis(tag);st=[o for o in objs if side(o)==tag and cat(o) in ('034','037','038','041','042','044')]; hard={o for o in st if cat(o)=='034'}
        mid=np.vstack([geom(o)[0] for o in st]);center=(mid.min(0)+mid.max(0))*.0005
        shot('kapsa',st,center,(.75,-1,.64),.160,hard)
        foot=[o for o in objs if side(o)==tag and cat(o) in ('005','011','012','013')];shot('pouzdro',foot,(.16,.00,.21),(.68,-1,.31),.145,{o for o in foot if cat(o) in ('011','012')})
        ctrl=next(o for o in s.objects if 'Rozpad' in o);ctrl['Rozpad']=.65;ctrl.update_tag();bpy.context.view_layer.update()
        right=[o for o in objs if side(o)==tag];shot('celek',right,(.19,.00,.37),(.73,-1.6,.38),.63,{o for o in right if cat(o) in CHANGED})
    for i,k,title,where,v,f in save:
        s=newfile();o=make(s.collection,'ART'+i+' | '+C[i][0]+' | '+k,v,f,(.19,.46,.47))
        o['Artikl']=i;o['Varianta']=k;o['Revize']='0.2.0';o['Studie']='0.4.0';o.select_set(True);bpy.context.view_layer.objects.active=o;look(max(np.ptp(v,axis=0))*.002,(0,0,0));bpy.ops.wm.save_as_mainfile(filepath=str(where/'model.blend'),compress=True)
    for r in rec:
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/r['path']/'model.blend'));o,=bpy.context.scene.objects
        assert closed(o)==(0,1) and o['Artikl']==r['i'] and o['Varianta']==r['k'],(r['i'],r['k'],closed(o));v,_=geom(o);assert np.allclose(np.ptp(v,axis=0),r['size_mm'],atol=.001)
    (D/'artikly.json').write_text(json.dumps(rec,ensure_ascii=False,indent=1),encoding='utf8')
    np.savez_compressed(D/'rezy.npz',**fs);print('Vydáno',len(rec),'variant.')
if __name__=='__main__':start()


