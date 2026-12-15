"""Vloží původní montáž z 0.2.0 do obou bot. Geometrie původních dílů se neupravuje."""
import json,sys,math
from pathlib import Path
import bpy,numpy as np
from mathutils import Matrix
OUT=Path(__file__).resolve().parent
sys.dont_write_bytecode=True;sys.path.insert(0,str(OUT))
from usazeni import bota,V3,native,register,bvh,YH,YB,XC,BOTTOM,transverse
from kotnik_stavitelny import Parts
SOURCE=OUT.parent/"0.2.0"/"patni-misky-eu47.blend";TARGET=OUT/"puvodni-naslap-v-bote.blend"
CTRL="Usazení 0.2.0 | výška a vnější řez";HEIGHT="Výška proti rovině (mm)";CUT="Řez obuvi"
YS=-28.;LINING=5.
def outline(tree,y):
    profiles=[[],[]]
    for z in np.arange(.5,180.,.4):
        a,b=transverse(tree,y,float(z))
        for i,k in enumerate((a,b)):
            if k is None or (i==0 and k<-46) or (i==1 and k>-66):continue
            row=profiles[i]
            if row and z-row[-1][1]>.61:continue
            row.append([k,float(z)])
    return profiles
def driver(obj,attr,idx,ctrl,key,expr):
    fc=obj.driver_add(attr) if idx is None else obj.driver_add(attr,idx)
    v=fc.driver.variables.new();v.name="v";v.targets[0].id=ctrl;v.targets[0].data_path='["'+key+'"]';fc.driver.expression=expr
def curve(name,p,paths,color,dash=False):
    cv=bpy.data.curves.new(name,"CURVE");cv.dimensions="3D";cv.bevel_depth=.00046;cv.bevel_resolution=2;cv.resolution_u=1
    for pts in paths:
        if dash:chunks=[pts[i:i+7] for i in range(0,len(pts),11)]
        else:chunks=[pts]
        for ch in chunks:
            if len(ch)<2:continue
            sp=cv.splines.new("POLY");sp.points.add(len(ch)-1)
            for pp,xyz in zip(sp.points,ch):pp.co=(*(q*.001 for q in xyz),1.)
    obj=bpy.data.objects.new(name,cv);p.collection.objects.link(obj);obj.parent=p.parent;obj.color=color;return obj
def build():
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE));s=bpy.context.scene
    ctrl=bpy.data.objects.new(CTRL,None);s.collection.objects.link(ctrl);ctrl.empty_display_size=.005
    ctrl[HEIGHT]=0.;ctrl.id_properties_ui(HEIGHT).update(min=-8,max=8,
        description="Výška celé nášlapky vůči odhadnutému lůžku. Kladné hodnoty ji zvednou v botě.")
    ctrl[CUT]=True
    ctrl["Použití"]="Původní 0.2.0, nominální registrace 0 mm. Obuv se při porovnání posouvá, osa sestavy zůstává."
    raw=bota.read()
    # Hide the old schematic shoe sizing proxies; source foot components remain exactly as loaded.
    original=s.objects["EU47 | ovládání rozebrání"];original["Řez obuvi"]=False;original["Rozpad"]=0.;original.update_tag()
    for sign,side in ((1,"X+"),(-1,"X−")):
        col=bpy.data.collections.new("Usazení obuvi "+side);s.collection.children.link(col)
        h=s.objects["Kotník X+ | osa pasivního kloubu" if sign==1 else "FIT X− | Kotník | osa pasivního kloubu"]
        xyz,f=bota.indexed(raw[raw[:,0,1]*sign>0]);v=native(xyz,sign);tree=bvh(v,f);T,zones=register(tree)
        Ti=np.linalg.inv(T);anchors=Ti[:3,3]*.001;basis=Ti.copy();basis[:3,3]=anchors
        root=bpy.data.objects.new("Bota "+side+" | soustava vnější podešve",None);col.objects.link(root);root.parent=h
        root.empty_display_size=.005;root.matrix_basis=Matrix(basis.tolist())
        for idx in (1,2):driver(root,"location",idx,ctrl,HEIGHT,f"{anchors[idx]:.14g}-({Ti[idx,2]*.001:.14g})*v")
        root["Odhad"]=json.dumps(zones,ensure_ascii=False)
        p=Parts(col,root)
        full,section=V3["add_shoe"](p,v,f if sign==1 else f[:,::-1],"Bota "+side+" | původní STL")
        full.color=(.56,.60,.63,1);section.color=(.44,.50,.53,1)
        for obj,expr in ((full,"v"),(section,"not v")):
            for prop in ("hide_viewport","hide_render"):driver(obj,prop,None,ctrl,CUT,expr)
        slope=T[2,1]/T[1,1]
        zbed=zones[0]["estimated_bed"]+(YS-YH)*slope
        outer,inner=outline(tree,YS)
        def xyz(row,offset=0):
            return [(x+offset,YS-.16,z) for x,z in row if z>zbed-1.]
        guide=curve("Průřez "+side+" | skutečný vnější profil",p,[xyz(outer),xyz(inner)],(.20,.60,.86,1))
        est=curve("Průřez "+side+" | odhad vnitřních stěn",p,[xyz(outer,-LINING),xyz(inner,LINING)],(.95,.55,.18,1),True)
        a,b=transverse(tree,YS,zbed)
        bed=curve("Průřez "+side+" | odhadnutá rovina stélky",p,
                  [[(x,YS-.16,zbed) for x in np.linspace(b+LINING,a-LINING,100)]],(.95,.55,.18,1),True)
        for obj in (guide,est,bed):
            for prop in ("hide_viewport","hide_render"):driver(obj,prop,None,ctrl,CUT,"not v")
    s["EU47 | verze"]="0.5.0 / nezměněná sestava 0.2.0 v odhadu podle vnější podešve"
    bpy.ops.object.select_all(action="DESELECT");ctrl.select_set(True);bpy.context.view_layer.objects.active=ctrl
    bpy.context.view_layer.update();bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(TARGET),compress=True,relative_remap=True)
if __name__=="__main__":build()
