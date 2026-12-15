"""Pevné uchycení podpory hrudníku a názorný pohyb výhradně v kyčlích."""
from math import cos, radians, sin
from pathlib import Path
from runpy import run_path
import bpy
import numpy as np
from mathutils import Vector

D = Path(__file__).resolve().parent.parent
bat = run_path(str(D/"skripty/zadni_baterie.py"))
torso = run_path(str(D/"skripty/stit_torza.py"))
PART = "Převzatá přední opora"
CONTROL = "Póza rámu"
ANGLE = "Kyčel ručně °"

def variable(driver, name, ctrl, key):
    var=driver.variables.new()
    var.name=name
    var.targets[0].id=ctrl
    var.targets[0].data_path='["'+key+'"]'

def front_pads(s,c,root,body):
    p=bat["geom"]["Parts"](s.objects["Trup | pevný zadní štít"].users_collection[0],root)
    figure=body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    inv=figure.matrix_world.inverted()@root.matrix_world
    for side,tag in ((-1,"P"),(1,"L")):
        def chest(u,v,l):
            a=radians(side*(118+50*u))
            taper=8*(2*u-1)**4
            z=1133+taper+(84-2*taper)*v
            ray=Vector((sin(a),cos(a),0))
            ok,hit,_,_=figure.ray_cast(inv@(Vector((4,22,z))/1000),inv.to_3x3()@ray)
            assert ok
            return inv.inverted()@hit*1000+ray*(2.1+2.35*l)
        o=torso["patch"](p,"Trup | přední polstrovaná opora "+tag,chest,32,18,(.25,.62,.56,1))
        o[PART]=True;o["Štít torza"]=True
        o.shape_key_add(name="Zapnuto")
        key=o.shape_key_add(name="Uvolnění")
        for i,point in enumerate(key.data):
            u=((i//19)%33)/32.;a=118+50*u;t=.36+.64*(a-97)/73
            w=max(0,min(1,(t-.35)/.65));w=w*w*(3-2*w)
            point.co+=Vector((side*33*w,-38*w,0))/1000
        bat["drive"](key,"value",c,"Rozepnout trupové pásy","p")

def hip_example(s,c,root):
    # Existing hip instances counter-rotate the legs. Rotate the pelvis about
    # their shared transverse line so both neutral legs stay in the same place.
    c.id_properties_ui(CONTROL).update(max=3, description="−1 ruční kontrola rámu; 0 stoj, 1 a 2 vstávání; 3 předklon pánve v kyčlích s nehybnými stehny, podle Kyčel ručně °.")
    hip=s.objects["Kyčel IKO | pevná osa"]
    knee=s.objects["Koleno IKO | pevná osa"]
    ankle=s.objects["Kotník X+ | osa pasivního kloubu"]
    for obj,path,pose3 in ((hip,'["Úhel"]',"max(0,min(60,rucne))"),(knee,'["Úhel"]',"0"),(ankle,"rotation_euler","0")):
        for fc in obj.animation_data.drivers:
            if fc.data_path==path:
                driver=fc.driver
                driver.expression=f"({pose3}) if m==3 else ({driver.expression})"
    angle="radians(max(0,min(60,h)))"
    for fc in root.animation_data.drivers:
        if fc.data_path!="location" or fc.array_index not in (1,2):continue
        dr=fc.driver;variable(dr,"h",c,ANGLE)
        pivot=(f".032*(1-cos({angle}))+.824*sin({angle})" if fc.array_index==1 else f".824*(1-cos({angle}))-.032*sin({angle})")
        dr.expression=f"({pivot}) if m==3 else ({dr.expression})"
    dr=root.driver_add("rotation_euler",0).driver
    variable(dr,"m",c,CONTROL);variable(dr,"h",c,ANGLE)
    dr.expression=f"{angle} if m==3 else 0"

def shape_body(s,c,root,body):
    # Morphs from the original rigid segment lengths/girth are applied before
    # skinning. The source study retains its independent anthropometric poses.
    params=run_path(str(D/"skripty/studie-usazeni-nohy.py"))["PARAMS"]
    keys=body.data.shape_keys
    for key in list(keys.key_blocks)[1:][::-1]:
        if not key.name.startswith("0 | "):
            key.driver_remove("value");body.shape_key_remove(key)
    for i,(label,scale) in enumerate(params[:7]):
        key=keys.key_blocks["0 | "+label]
        key.driver_remove("value");bat["drive"](key,"value",c,label,f"p/{scale}")
    body.parent=root
    col=body.users_collection[0]
    arm=bpy.data.armatures.new("Figurína | kosti pro klouby rámu")
    rig=bpy.data.objects.new("Figurína | vazba na kyčle a kolena",arm);col.objects.link(rig);rig.parent=root;rig[PART]=True
    bpy.ops.object.select_all(action="DESELECT");rig.select_set(True);bpy.context.view_layer.objects.active=rig
    bpy.ops.object.mode_set(mode="EDIT")
    chain=(("Pánev",.032,.824),("Stehna",.032,.824),("Bérce",.004,.469),("Chodidla",.020817,.073))
    last=None
    for name,y,z in chain:
        b=arm.edit_bones.new(name);b.head=(0,y,z);b.tail=(0,y+.045,z);b.parent=last;last=b
    bpy.ops.object.mode_set(mode="OBJECT")
    co=np.array([v.co[:] for v in body.data.vertices]);leg=abs(co[:,0])<.205;z=co[:,2]*1000
    ramp=run_path(str(D/"skripty/studie-usazeni-nohy.py"))["ramp"]
    limb=np.where(leg,1-ramp(z,775,855),0.);thigh=ramp(z,438,502);shin=ramp(z,56,110)
    for (name,_,_),weights in zip(chain,(1-limb,limb*thigh,limb*(1-thigh)*shin,limb*(1-thigh)*(1-shin))):
        group=body.vertex_groups.new(name=name)
        full=np.where(weights>.999999)[0].tolist()
        if full:group.add(full,1.,"REPLACE")
        for i in np.where((weights>0)&(weights<=.999999))[0]:group.add([int(i)],float(weights[i]),"REPLACE")
    mod=body.modifiers.new("Pohyb podle kloubů sestavy","ARMATURE");mod.object=rig
    for n,obj,field,expr in (
        ("Stehna","Kyčel IKO | pevná osa",'["Úhel"]',"-radians(v)"),
        ("Bérce","Koleno IKO | pevná osa",'["Úhel"]',"radians(v)"),
        ("Chodidla","Kotník X+ | osa pasivního kloubu","rotation_euler[0]","v")):
        b=rig.pose.bones[n];b.rotation_mode="XYZ";dr=b.driver_add("rotation_euler",0).driver
        var=dr.variables.new();var.name="v";var.targets[0].id=s.objects[obj];var.targets[0].data_path=field;dr.expression=expr
    # This optional historic comparison parameter gives the tibia an offset
    # increasing with knee flexion; default zero is the kinematic reference.
    dr=rig.pose.bones["Bérce"].driver_add("location",1).driver
    variable(dr,"g",c,"Posun tibie při ohybu mm")
    variable(dr,"k",s.objects["Koleno IKO | pevná osa"],"Úhel")
    dr.expression="g*.001*sin(radians(k))/sin(radians(64))"
    rig.hide_set(True);rig.hide_render=True
    body["Poloha"]="Pánev a trup sledují kostru. Nohy následují skutečné úhly kyčle, kolena a kotníku."

def install(s,c,body):
    root=s.objects[bat["ROOT"]];c["Zobrazit figurínu"]=True;c.update_tag();bpy.context.view_layer.update()
    front_pads(s,c,root,body)
    for o in s.objects:
        if not o.name.startswith("Pás |") or o.type!="MESH" or not o.data.shape_keys:continue
        for n in ("Seřízení 1","Seřízení 2"):
            key=o.data.shape_keys.key_blocks.get(n)
            if key:key.driver_remove("value");o.shape_key_remove(key)
        for k in ("Volná délka větve [mm]","Vratná zásoba [mm]"):
            if k in o:o[k]=[o[k][0]]*3
    waist=s.objects["Bedra | pasivní obloukové vedení"];waist.driver_remove("rotation_euler",0);waist.rotation_euler.x=0.
    hip_example(s,c,root);shape_body(s,c,root,body)
    if "Seřízení pásů pro pózu" in c: del c["Seřízení pásů pro pózu"]
    # Póza těla remains as a legacy property for inspection/figure helpers.
    # It no longer supplies an angle to the body, waist or the thoracic belts.
    c.id_properties_ui("Póza těla").update(description="Historický parametr analytických značek; vlastní figurína sleduje klouby rámu.")
    c["Použití"]="Póza rámu 3 předvádí předklon pomocí Kyčel ručně ° na stojících nohách; −1 umožňuje samostatné nastavení všech kloubů."
    c["Zobrazit figurínu"]=False;c.update_tag();bpy.context.view_layer.update()
