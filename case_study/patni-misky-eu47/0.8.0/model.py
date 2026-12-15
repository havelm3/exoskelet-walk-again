"""P001 R08. Distances mm. Original ART002 mesh + fastening remain on the sole."""
import sys,math,json,hashlib
from pathlib import Path
from runpy import run_path
import bpy,numpy as np
from mathutils import Vector,Matrix
OUT=Path(__file__).resolve().parent
M=run_path(str(OUT.parent/'0.7.0/model.py'));SEC=run_path(str(OUT/'rez.py'))
OLD=M['OLD'];Parts=M['Parts'];boolean=OLD['boolean'];cut=OLD['cut'];PERSON=M['PERSON']
DEST=OUT/'prima-holen-p001.blend';CTRL='Studie | přímá holeň a index';DY=-26.;DZ=22.;DX=10.
ANK=np.array([199.,20.816592,82.]);ZG=396.;YG=4.
TILT=-math.atan2(YG-ANK[1]-DY,ZG-ANK[2]-DZ)
rot=np.array([[1.,0,0],[0,math.cos(TILT),-math.sin(TILT)],[0,math.sin(TILT),math.cos(TILT)]])
STEP=rot@np.array([0,0,8.])
def ease(x):
    t=np.clip(x,0,1);return t*t*(3-2*t)
def source_side(o,tag):
    return ('X−' in o.name)==(tag=='X−')
def member(c,tag,word):
    return next(o for o in bpy.data.collections[c].objects if source_side(o,tag) and word in o.name)
def data(o):
    m=o.data;P=np.asarray(o.matrix_world);v=np.array([x.co[:] for x in m.vertices]);return (v@P[:3,:3].T+P[:3,3])*1000
def clone(o,c,parent,xyz,word):
    ob=o.copy();ob.data=o.data.copy();ob.animation_data_clear();c.objects.link(ob)
    ob.name=word;ob.parent=parent;ob.matrix_parent_inverse=Matrix.Identity(4);ob.matrix_basis=Matrix.Identity(4)
    inv=np.array(parent.matrix_world.inverted());v=xyz*.001@inv[:3,:3].T+inv[:3,3]
    ob.data.vertices.foreach_set('co',v.astype(np.float32).reshape(-1));ob.data.update();ob['Výchozí díl']=o.name
    return ob
def drive(o,prop,idx,ctrl,expr):
    d=o.driver_add(prop,idx).driver;d.type='SCRIPTED'
    for k,target in (('v','Varianta'),('i','Index výšky')):
        var=d.variables.new();var.name=k;var.targets[0].id=ctrl;var.targets[0].data_path='["'+target+'"]'
    d.expression=expr
def zero(n,par,c):
    o=bpy.data.objects.new(n,None);c.objects.link(o);o.parent=par;o.empty_display_size=.002;return o
def fork(p):
    col=(.13,.37,.53,1);cy=DY;cz=DZ
    # Short upright yoke carried directly on the original keyed ART002 face.
    profile=[(cy-11.65,-4.7),(cy+11.65,-4.7),(cy+11.55,7),(cy+11,cz)]+[(cy+11*math.cos(math.pi*i/48),cz+11*math.sin(math.pi*i/48)) for i in range(1,49)]+[(cy-11.55,7)]
    q=OLD['cheek'](p,'S08 vidlice',profile,(DX-8.5,DX+8.5),col)
    # Keep a flat mounting face that exactly accepts the original two screws and tenon.
    cut(q,p.box('Odlehčení za styčnou plochou',(-22.,-6.46),(-43,-9),(-10,11.0),col))
    plate=OLD['cheek'](p,'Celá plocha původního přípoje',OLD['rounded'](-37.9,-14.5,-5.5,10.2,2.4),(-6.5,-1.),col)
    # Make the crosspiece continuous across the lateral shoe clearance; its bottom is cast with the cheeks.
    bridge=OLD['cheek'](p,'Podélně krátké příčné žebro',OLD['rounded'](-37.45,-14.85,-4.8,9.8,2.1),(-5.65,DX+3.1),col)
    boolean(q,bridge,'UNION');boolean(q,plate,'UNION')
    tenon=OLD['cheek'](p,'Smykový klíč ART002',OLD['rounded'](-29.5,-22.5,-3.15,-.15,.85),(-8.7,-6.3),col)
    boolean(q,tenon,'UNION')
    cut(q,p.box('Drážka pro původní oko',(DX-4,DX+4),(cy-14,cy+14),(cz-13.8,cz+14),col))
    cut(q,p.axial('Obě lícnice',(DX-11,DX+11),cy,cz,8.2,col))
    for y in (-32.,-20.):
        cut(q,OLD['axial_profile'](p,'Průchod, původní kužel a otevřená šachta',y,4.,[(-8,2.18),(-3.02,2.18),(-.78,4.42),(DX+10,4.42)],col))
    return q
def run():
    assert all(M['digest'](k)==v for k,v in M['CHECK'].items())
    shoes=M['ref_geometry']();bpy.ops.wm.open_mainfile(filepath=str(PERSON));s=bpy.context.scene
    c=M['group']('0.8.0 | nosná holeň a přímá vidlice');refs=M['group']('0.8.0 | obuv z 0.6.0')
    ctrl=zero(CTRL,None,c);ctrl['Varianta']=1;ctrl.id_properties_ui('Varianta').update(min=0,max=1,description='0 původní P001, 1 přímější holeň')
    ctrl['Index výšky']=2;ctrl.id_properties_ui('Index výšky').update(min=0,max=4,description='Pět otvorů, rozteč 8 mm. Střed 2, jen pro variantu 1.')
    ctrl['Obuv']=0;ctrl.id_properties_ui('Obuv').update(min=0,max=2,description='0 vypnuto, 1 místní okno 0.6.0, 2 celý vnější STL')
    refmark=[]
    for tag,sg in (('X+',1),('X−',-1)):
        h=s.objects[tag+' | osa Kotník'];tib=h.parent;cup=s.objects['C47 '+tag+' | pevná patní miska s boční stojinou'];orig=s.objects['C47 '+tag+' | kotníková vidlice']
        sh=member('Nosníky',tag,'Holenní spojka');housing=member('Kotevní lišta a čep',tag,'Pouzdro')
        bverts,bfaces=SEC['geom'](sh);cent=np.array(h.matrix_world.translation)*1000;delta=np.array([sg*DX,DY,DZ])
        def rigid(v):return (v-cent)@rot.T+cent+delta
        # Numerical sections of the existing structural member establish the reference centre for each Z.
        knots=np.arange(174.05,415.,1);points=np.array([SEC['section'](bverts,bfaces,z)[2][1] for z in knots])
        old_y=lambda z:np.interp(z,knots,points)
        line=lambda z:cent[1]+DY+(z-cent[2]-DZ)*(-math.tan(TILT))
        calf_displacement=float(line(283.)-old_y(283.))
        # Match local channel slope by rigidly turning clamp, its fasteners and the inserted beam section together.
        old_slope=(old_y(293.)-old_y(273.))/20.
        angle=TILT+math.atan(old_slope);co,si=math.cos(angle),math.sin(angle)
        clamp_rot=np.array([[1.,0,0],[0,co,-si],[0,si,co]])
        pivot=np.array([0.,old_y(283.),283.])
        def clamp_coords(v):return (v-pivot)@clamp_rot.T+pivot+[0.,calf_displacement,0.]
        def warp(v):
            z=v[:,2];dist=rigid(v);dz=dist[:,2]-z
            znew=z+(1-ease((z-195)/69))*dz
            target=line(znew)-old_y(z)
            # Exact original calf clamp-and-beam fit kept over its complete height.
            calf=ease((z-252)/16)*(1-ease((z-298)/18))
            shift=target
            upper=1-ease((z-366)/14);shift*=upper
            blend=ease((z-195)/29)
            out=v.copy();out[:,1]+=blend*shift+(1-blend)*(dist[:,1]-v[:,1]);out[:,2]=znew
            out[:,0]+=sg*DX*(1-ease((z-195)/65))
            return out+(clamp_coords(v)-out)*calf[:,None]
        # Set the original/product pose while fixing new vertices in the shank coordinate basis.
        strip=clone(sh,c,tib,warp(bverts),'S08 '+tag+' | nosná holenní kost')
        idx=zero('S08 '+tag+' | posuv ve vedení',tib,c)
        # Match the tibia parent frame without moving geometry when changing parent below.
        bpy.context.view_layer.update()
        for o in list(bpy.data.collections['Kotevní lišta a čep'].objects):
            if not source_side(o,tag):continue
            base=o.name.removeprefix('FIT X− | ');mobile=base.startswith(('Výsuvná lišta','Kotník |'))
            ob=clone(o,c,idx if mobile else tib,rigid(data(o)),'S08 '+tag+' | '+base)
            M['select'](ob,ctrl,'Varianta','a!=1');M['select'](o,ctrl,'Varianta','a!=0')
        for o in list(s.objects):
            if not source_side(o,tag) or o.type!='MESH':continue
            if 'Lýtko | nosná čelist' not in o.name and 'Lýtko | šroub dělené' not in o.name and ('držák lýtka | nosná čelist' not in o.name):continue
            v=data(o);xx=(v[:,0]-4)*sg+4;w=ease((xx-195.)/12.) if 'kratším jazýčkem' in o.name else 1.
            v=v+(clamp_coords(v)-v)*(w[:,None] if isinstance(w,np.ndarray) else w)
            ob=clone(o,c,tib,v,'S08 '+tag+' | '+o.name.split(' | ',1)[-1]);M['select'](ob,ctrl,'Varianta','a!=1');M['select'](o,ctrl,'Varianta','a!=0')
        M['select'](sh,ctrl,'Varianta','a!=0');M['select'](strip,ctrl,'Varianta','a!=1');M['select'](orig,ctrl,'Varianta','a!=0')
        shoe_frame=zero('S08 '+tag+' | poloha původního nášlapu',h,c)
        for obj in [g for g in s.objects if g.type=='MESH' and g.parent==h]:obj.parent=shoe_frame
        # Make geometry in the original sole frame. Mirroring the custom yoke does not mirror a catalog motor.
        q=fork(Parts(c,shoe_frame));q.name='S08 '+tag+' | krátká vidlice ART002'
        if sg<0:q.data.transform(Matrix.Diagonal((-1,1,1,1)));q.data.flip_normals()
        M['select'](q,ctrl,'Varianta','a!=1')
        tf,shoe=shoes[tag]
        for mode,(vv,ff),nm in ((1,shoe[2],'místní panel 0.6'),(2,shoe[0],'vnější STL')):
            v=vv@tf[:3,:3].T+tf[:3,3];v[:,0]*=sg
            if sg*np.linalg.det(tf[:3,:3])<0:ff=ff[:,::-1]
            ob=M['W']['makeobj'](refs,shoe_frame,'S08 '+tag+' | '+nm,v,ff,(.56,.62,.60,1));M['select'](ob,ctrl,'Obuv',f'a!={mode}')
        # One physical foot mesh and hardware for both studies. Move the rotation centre, countertranslate sole at neutral.
        original_loc=np.array(h.location)
        for j in range(3):
            slide='((2-max(0,min(4,i)))*'+str(STEP[j]/1000)+')'
            drive(idx,'location',j,ctrl,'v*'+slide)
            drive(h,'location',j,ctrl,str(original_loc[j])+'+v*('+str(delta[j]/1000)+'+'+slide+')')
            drive(shoe_frame,'location',j,ctrl,'-v*'+str(delta[j]/1000))
        refmark.append(dict(side=tag,calf_dy=calf_displacement,calf_rot_deg=math.degrees(angle),source_axis=cent.tolist(),offset=delta.tolist()))
        # Avoid letting a partially built left branch evaluate the right-side alternative as its datum.
        ctrl['Varianta']=0;ctrl.update_tag();bpy.context.view_layer.update()
    ctrl['Varianta']=1;ctrl.update_tag();bpy.ops.object.select_all(action='DESELECT');ctrl.select_set(True);bpy.context.view_layer.objects.active=ctrl
    s['P001 studie 0.8.0']=json.dumps(refmark,ensure_ascii=False)
    bpy.context.view_layer.update()
    for scr in bpy.data.screens:
        for a in scr.areas:
            if a.type=='VIEW_3D':
                sp=a.spaces.active;sp.region_3d.view_location=(.20,.005,.28);sp.region_3d.view_distance=.88;sp.region_3d.view_rotation=Vector((-1,.20,-.06)).to_track_quat('-Z','Y');sp.shading.color_type='OBJECT';sp.overlay.show_extras=False
    bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(DEST),compress=True)
if __name__=='__main__':run()


