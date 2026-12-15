"""Vytvoří samostatnou studii ze znovuotevřené hlavní sestavy. Délky v mm."""
from math import cos,radians,sin
from pathlib import Path
from runpy import run_path
import bpy
import numpy as np
from mathutils import Vector

DIR=Path(__file__).resolve().parent.parent
OUT=DIR/"studie/studie-usazeni-nohy.blend"
CONTROL=("Sestava | ovládání obou nohou" if bpy.context.scene.objects.get("Sestava | ovládání obou nohou") else "FIT X+ | ovládání studie")
FIG="Figurína | tělo 1700 mm"
BODY_POSE="Póza těla"
MECH_POSE="Póza rámu"
SEQ="Ukázka"
P0=np.array((96.,32.,824.))
K0=np.array((107.,4.,469.))
A0=np.array((123.,20.817,73.))
# Hip, knee and trunk lean; sampled postures, not motion capture.
POSES=((0,0,0),(26,32,12),(55,64,23))
PARAMS=(("Délka stehna Δ mm",30.),("Délka bérce Δ mm",30.),("Šířka pánve Δ mm",40.),
        ("Obvod horní stehno Δ mm",70.),("Obvod dolní stehno Δ mm",70.),
        ("Obvod pod kolenem Δ mm",50.),("Obvod lýtko Δ mm",50.),("Posun tibie při ohybu mm",12.))


def rotation(angle):
    a=radians(angle)
    return np.array(((1,0,0),(0,cos(a),-sin(a)),(0,sin(a),cos(a))))


def ramp(z,a,b):
    t=np.clip((z-a)/(b-a),0,1)
    return t*t*(3-2*t)


def setup_points(xyz):
    # Lumped leg morph below the pelvis. Arms/hands remain in the torso group.
    x,y,z=xyz.T
    leg=(np.abs(x)<205)
    sign=np.where(x<0,-1.,1.)
    centre_x=sign*(np.interp(z,[73,260,355,469,585,671,790],[123,99.5,102,107,106.3,101.5,93])-np.where(x<0,8,0))
    centre_y=np.interp(z,[73,260,355,469,585,671,790],[20.817,7.6,-2.5,4,4.2,11,18])
    radial=np.column_stack((x-centre_x,y-centre_y,np.zeros(len(z))))
    radial/=np.maximum(1e-9,np.linalg.norm(radial,axis=1))[:,None]
    weights=[np.interp(z,[160,260,355,460,585,671,790],a)*leg for a in
             ((0,0,0,0,0,1,0),(0,0,0,0,1,0,0),(0,0,1,0,0,0,0),(0,1,0,0,0,0,0))]
    return dict(p=xyz,z=z,leg=leg,circ=[radial*w[:,None]/(2*np.pi) for w in weights])


def centres(pose,params):
    ha,ka,_=POSES[pose]
    rt,rs=rotation(-ha),rotation(ka-ha)
    vs=(K0-A0).copy();vt=(P0-K0).copy();vs[0]=vt[0]=0
    ds=vs/np.linalg.norm(vs)*params[1];dt=vt/np.linalg.norm(vt)*params[0]
    glide=np.array((0,params[7]*sin(radians(ka))/sin(radians(POSES[-1][1])),0))
    kp=A0+rs@(K0+ds-A0)-rt@glide
    hp=kp+rt@(P0-K0+dt)
    return kp,hp,ds,dt


def body_points(base,pose,params):
    xyz,z,leg=base["p"],base["z"],base["leg"]
    ha,ka,lean=POSES[pose]
    rt,rs,rb=rotation(-ha),rotation(ka-ha),rotation(lean)
    kp,hp,ds,dt=centres(pose,params)
    p=xyz.copy()
    for i,field in enumerate(base["circ"]):p+=field*params[3+i]
    pelvis_weight=ramp(z,720,840)*(1-ramp(z,925,1080))*(1-ramp(np.abs(xyz[:,0]),180,211))
    p[:,0]+=params[2]/2*np.clip(xyz[:,0]/176,-1,1)*pelvis_weight
    ws=np.clip((z-A0[2])/(K0[2]-A0[2]),0,1)*leg
    wt=np.clip((z-K0[2])/(P0[2]-K0[2]),0,1)*leg
    # Hands moving with the torso receive its full length/height correction.
    ws=np.where(leg,ws,1.);wt=np.where(leg,wt,1.)
    q=p+ws[:,None]*ds+wt[:,None]*dt
    shin=(q-A0)@rs.T+A0
    femur=(q-K0-ds)@rt.T+kp
    torso=(q-P0-ds-dt)@rb.T+hp
    def blend(a,b,w):return (1-w[:,None])*a+w[:,None]*b
    # Smooth joint zones; a skin-based contact estimate near a joint is approximate.
    limb=blend(p,shin,ramp(z,56,110))
    limb=blend(limb,femur,ramp(z,438,502))
    return blend(limb,torso,np.where(leg,ramp(z,775,855),1.))


def prop(obj,key,value,lo,hi,description):
    obj[key]=value
    obj.id_properties_ui(key).update(min=lo,max=hi,description=description)


def drv(block,path,control,variables,expr,index=None):
    curve=block.driver_add(path) if index is None else block.driver_add(path,index)
    driver=curve.driver
    for short,key in variables.items():
        var=driver.variables.new();var.name=short;var.type="SINGLE_PROP"
        var.targets[0].id=control;var.targets[0].data_path='["'+key+'"]'
    driver.expression=expr


def effective(vals):
    idx="(m if m>=0 else s)"
    return f"({vals[0]:.10g} if {idx}<.5 else ({vals[1]:.10g} if {idx}<1.5 else {vals[2]:.10g}))"


def empty(col,name):
    obj=bpy.data.objects.new(name,None);col.objects.link(obj)
    obj.empty_display_size=.012
    return obj


def marker(col,name,color):
    if "mechanick" in name:
        bpy.ops.mesh.primitive_torus_add(major_radius=.008,minor_radius=.0017,rotation=(0,radians(90),0))
    else:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=.0045)
    obj=bpy.context.object;obj.name=name
    for c in list(obj.users_collection):c.objects.unlink(obj)
    col.objects.link(obj);obj.color=color;obj.show_in_front=True
    return obj


def build():
    if Path(bpy.data.filepath).resolve()!= (DIR/"archiv/osazena-strana-jednostranna-archiv.blend").resolve():
        raise ValueError("Otevři archiv původní jednostranné sestavy.")
    scene=bpy.context.scene
    original=list(scene.objects);body=scene.objects[FIG]
    col=bpy.data.collections.new("Studie usazení | ovládání a orientační body");scene.collection.children.link(col)
    ctrl=empty(col,CONTROL);ctrl.empty_display_type="CIRCLE";ctrl.empty_display_size=.06;ctrl.location=(.42,.09,.91)
    prop(ctrl,SEQ,0,0,2,"Přednastavené fáze na snímcích 1 / 20 / 40 / 60 / 80")
    for key in (BODY_POSE,MECH_POSE):prop(ctrl,key,-1,-1,2,"−1 podle časové osy, 0 stoj, 1 mezifáze, 2 hlubší poloha")
    for key,scale in PARAMS:prop(ctrl,key,0.,0. if key==PARAMS[-1][0] else -scale,scale,"Změna vybraného parametru v mm")
    for f,p,label in ((1,0,"Stoj"),(20,1,"Klesání"),(40,2,"Začátek vstávání"),(60,1,"Vstávání"),(80,0,"Stoj")):
        ctrl[SEQ]=p;ctrl.keyframe_insert(data_path='["'+SEQ+'"]',frame=f,group="Demonstrace")
        scene.timeline_markers.new(label,frame=f)
    scene.frame_start=1;scene.frame_end=80;scene.frame_set(1)
    action=ctrl.animation_data.action
    for curve in action.layers[0].strips[0].channelbag(ctrl.animation_data.action_slot).fcurves:
        for key in curve.keyframe_points:key.interpolation="CONSTANT"
    mech=empty(col,"FIT X+ | posun rámu vůči stojné noze")
    for obj in original:
        if obj!=body and obj.parent is None:obj.parent=mech
    # Stage translation compensates the true ankle centre at each preset. The
    # root's Y/Z translation does not modify any local mechanical dimensions.
    hip,knee=(scene.objects[n+" IKO | pevná osa"] for n in ("Kyčel","Koleno"))
    hinge=scene.objects["Kotník X+ | osa pasivního kloubu"]
    mvars={"s":SEQ,"m":MECH_POSE};bvars={"s":SEQ,"m":BODY_POSE}
    for obj,field in ((hip,0),(knee,1)):
        drv(obj,'["Úhel"]',ctrl,mvars,effective([p[field] for p in POSES]))
    drv(hinge,"rotation_euler",ctrl,mvars,effective([radians(p[0]-p[1]) for p in POSES]),0)
    h=np.array((217.,32.,824.));k=np.array((185.,4.,469.));a=np.array((177.,20.817,73.))
    ds=[(a-(h+rotation(-ha)@(k-h)+rotation(ka-ha)@(a-k)))/1000 for ha,ka,_ in POSES]
    for i in (1,2):drv(mech,"location",ctrl,mvars,effective([v[i] for v in ds]),i)
    neutral=np.zeros(len(body.data.vertices)*3,np.float32);body.data.vertices.foreach_get("co",neutral)
    base=setup_points(neutral.reshape((-1,3)).astype(np.float64)*1000)
    basis=body.shape_key_add(name="Basis")
    zero=np.zeros(len(PARAMS))
    def shape(name,p):
        key=body.shape_key_add(name=name)
        key.data.foreach_set("co",np.asarray(p/1000,dtype=np.float32).ravel())
        key.slider_min=-1.;return key
    for i in range(len(POSES)):
        condition=effective([float(j==i) for j in range(len(POSES))])
        pose_key=basis if i==0 else shape("Fáze "+str(i),body_points(base,i,zero))
        if i:drv(pose_key,"value",ctrl,bvars,condition)
        for j,(name,scale) in enumerate(PARAMS):
            if j==7 and i==0:continue
            par=zero.copy();par[j]=scale
            key=shape(f"{i} | {name}",body_points(base,i,par));key.relative_key=pose_key
            drv(key,"value",ctrl,dict(bvars,v=name),f"v/{scale}*{condition}")
    body["Poloha"]="Nezávislé tři pózy, opora X+ je ukotvena na kotníku."
    # Femoral landmark derives exclusively from the synthetic body's pose and size.
    for name,color,idx in (("FIT | koleno figuríny",(.99,.48,.12,1),0),("FIT | kyčel figuríny",(.92,.56,.14,1),1)):
        obj=marker(col,name,color)
        for axis in range(3):
            values=[f"{centres(i,zero)[idx][axis]/1000:.9g}" for i in range(3)]
            variables=bvars.copy()
            for j,short in ((0,"l"),(1,"t"),(7,"g")):
                v=zero.copy();v[j]=1
                factors=[(centres(i,v)[idx][axis]-centres(i,zero)[idx][axis])/1000 for i in range(3)]
                if max(abs(x) for x in factors)>1e-9:
                    variables[short]=PARAMS[j][0]
                    for i,factor in enumerate(factors):
                        if abs(factor)>1e-10:values[i]+=f"{factor:+.8g}*{short}"
            expr=f"({values[0]} if (m if m>=0 else s)<.5 else ({values[1]} if (m if m>=0 else s)<1.5 else {values[2]}))"
            assert len(expr)<255,expr
            drv(obj,"location",ctrl,variables,expr,axis)
    kref=marker(col,"FIT | mechanické koleno v rovině figuríny",(.1,.83,.94,1))
    kref.parent=knee;kref.location=(-.078,0,0)
    href=marker(col,"FIT | mechanická kyčel v rovině figuríny",(.1,.83,.94,1))
    href.parent=hip;href.location=(-.121,0,0)
    # X− is the unarticulated reference scan. Keep it available in its collection.
    bpy.data.collections["Strana X−"].hide_viewport=True;bpy.data.collections["Strana X−"].hide_render=True
    ctrl["Použití"]="Póza −1 sleduje čas. 0/1/2 nastavuje tělo nebo rám nezávisle. Délky a obvody v mm."
    scene.name="Studie | usazení osazené nohy X+"
    run_path(str(DIR/"skripty/manzety_fit.py"))["install"](scene,ctrl,body)
    run_path(str(DIR/"skripty/bercove_manzety.py"))["install"](scene,ctrl,body)
    run_path(str(DIR/"skripty/leva_noha_fit.py"))["install"](scene,ctrl,body)
    run_path(str(DIR/"skripty/panev_rozhrani.py"))["install"](scene,ctrl,body)
    bpy.ops.object.select_all(action="DESELECT");ctrl.select_set(True);bpy.context.view_layer.objects.active=ctrl
    for a in bpy.context.screen.areas:
        if a.type=="PROPERTIES":a.spaces.active.context="OBJECT"
    scene.frame_set(1)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT),compress=True)


if __name__=="__main__":build()
