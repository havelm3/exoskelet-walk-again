"""Místní průchod stěnou podle nákresu. Jednotky konstrukční sítě jsou mm."""
import sys,math,json,hashlib
from pathlib import Path
import bpy,numpy as np
from mathutils.bvhtree import BVHTree
OUT=Path(__file__).resolve().parent
OLD=OUT.parent/"0.5.0";SRC=OLD/"puvodni-naslap-v-bote.blend"
DST=OUT/"pruchod-oznacenou-stenou.blend"
sys.dont_write_bytecode=True
SHIFT=16.7;THICK=5.0;Y0=-80;Y1=28;Z0=18;Z1=101
CTRL="Bočnice podle šipky | ovládání"
NAMES=["pevná patní miska s boční stojinou","kotníková vidlice","zápustný šroub M4 přední","zápustný šroub M4 zadní"]
def raw(obj):
    m=obj.data;m.calc_loop_triangles()
    a=np.empty(3*len(m.vertices),np.float32);m.vertices.foreach_get("co",a)
    return a.reshape(-1,3).astype(float)*1000,np.array([list(t.vertices) for t in m.loop_triangles])
def bvh(v,f):return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
def xf(v,m):return v@m[:3,:3].T+m[:3,3]
def geometry(side):
    ob=bpy.context.scene.objects;shoe=ob["Bota "+side+" | původní STL"];root=shoe.parent
    M=np.array(root.matrix_world.inverted()@root.parent.matrix_world);M[:3,3]*=1000
    parts={}
    for n in NAMES:
        v,f=raw(ob["C47 "+side+" | "+n]);parts[n]=(xf(v,M),f)
    return root,bvh(*raw(shoe)),parts
def skin(tree):
    yz=[(y,z) for y in range(Y0,Y1+1) for z in range(Z0,Z1+1)]
    v=[]
    for y,z in yz:
        hit=tree.ray_cast((75,y,z),(-1,0,0))[0]
        assert hit is not None and hit.x>-46,(y,z,hit)
        v.append((hit.x-SHIFT,y,z))
    return np.array(v)
def supported_wall(outer):
    p=outer.copy();y=p[:,1];z=p[:,2]
    def ease(t):
        t=np.clip(t,0,1)
        return t*t*(3-2*t)
    bed=40.8+.094*(y-16.)
    frac=ease((z-bed-9.)/18.)*ease((y+67.)/23.)*ease((16.-y)/25.)
    p[:,0]+=SHIFT*(1-frac)
    return p
def patch(outer,opening=None):
    vs=np.concatenate((outer,outer-[THICK,0,0]));n=len(outer);stride=Z1-Z0+1
    fs=[]
    def kept(y,z):
        return Y0<=y<Y1 and Z0<=z<Z1 and (opening is None or
                  not (opening[0]<=y<opening[1] and opening[2]<=z<opening[3]))
    for y in range(Y0,Y1):
        for z in range(Z0,Z1):
            if not kept(y,z):continue
            a=(y-Y0)*stride+z-Z0;b=a+stride;c=b+1;d=a+1
            fs.extend(((a,b,c),(a,c,d),(n+a,n+c,n+b),(n+a,n+d,n+c)))
            for i,j,yy,zz in ((a,b,y,z-1),(b,c,y+1,z),(c,d,y,z+1),(d,a,y-1,z)):
                if not kept(yy,zz):fs.extend(((i,n+i,n+j),(i,n+j,j)))
    faces=np.array(fs);ids,indices=np.unique(faces,return_inverse=True)
    return vs[ids],indices.reshape(faces.shape)
def overlaps(v,f,wv,wf,wall):
    pairs=bvh(v,f).overlap(wall)
    if not pairs:return None
    ids=np.unique([j for i,j in pairs]);tri=wv[wf[ids]]
    return [int(np.floor(tri[:,:,1].min())),int(np.ceil(tri[:,:,1].max())),
            int(np.floor(tri[:,:,2].min())),int(np.ceil(tri[:,:,2].max()))]
def merge(bounds):
    rows=[r for r in bounds if r is not None]
    return [min(r[0] for r in rows),max(r[1] for r in rows),min(r[2] for r in rows),max(r[3] for r in rows)] if rows else None
def service(parts,n):
    # Stripping the loose foot-bed is a separate operation. Check relative lateral
    # extraction of the fixed fork hardware and disengagement of the rigid cup.
    direction=-1 if n==NAMES[0] else 1
    v,f=parts[n]
    if n==NAMES[0]:
        # Limit the hierarchy, not the mesh test. Any midfoot entering the test patch remains included.
        use=f[((v[f][:,:,1].max(1)>Y0-3)&(v[f][:,:,1].min(1)<Y1+3))]
    else:use=f
    for d in range(0,29,1):
        yield d,v+[d*direction,0,0],use
def measurements(side,outer,parts):
    v,f=patch(outer);wall=bvh(v,f);rows={}
    for n in NAMES:
        series=[overlaps(p,q,v,f,wall) for d,p,q in service(parts,n)]
        rows[n]={"posed":series[0],"sweep":merge(series),"at_28":series[-1],"states":series}
    return rows
def makeobj(coll,parent,name,vertices,faces,color):
    me=bpy.data.meshes.new(name);me.from_pydata((vertices*.001).tolist(),[],faces.tolist());me.update()
    ob=bpy.data.objects.new(name,me);coll.objects.link(ob);ob.parent=parent;ob.color=color
    return ob
def driver(obj,key,ctrl,expr):
    for prop in ("hide_viewport","hide_render"):
        d=obj.driver_add(prop).driver;v=d.variables.new();v.name="v";v.targets[0].id=ctrl
        v.targets[0].data_path='["'+key+'"]';d.expression=expr
def main():
    bpy.ops.wm.open_mainfile(filepath=str(SRC));s=bpy.context.scene;old=s.objects["Usazení 0.2.0 | výška a vnější řez"]
    old["Řez obuvi"]=True;old.update_tag();bpy.context.view_layer.update()
    ctrl=bpy.data.objects.new(CTRL,None);s.collection.objects.link(ctrl);ctrl.empty_display_size=.005
    ctrl["Stěna"]=3;ctrl.id_properties_ui("Stěna").update(min=0,max=3,description="0 původní řez, 1 označená stěna, 2 zkušební otvor, 3 bočnice s přechodem u podešve a servisním oknem")
    allrec={}
    for side in ("X+","X−"):
        root,tree,parts=geometry(side);outer=skin(tree);rec=measurements(side,outer,parts)
        changed=supported_wall(outer);solution=measurements(side,changed,parts)
        allrec[side]={"sketch":rec,"transition":solution};bounds=merge([r["sweep"] for r in rec.values()])
        print(side,bounds,[(n,r["posed"],r["at_28"]) for n,r in rec.items()],flush=True)
        # Local window around the upright above the bed. Never silently cut the entire sole
        # or extend an opening beyond the measured patch to manufacture a passing result.
        opening=(-54,9,47,98)
        coll=bpy.data.collections.new("Průchod podle šipky "+side);s.collection.children.link(coll)
        envelope=merge([r["sweep"] for r in solution.values()])
        print(side,"transition",envelope,[(n,r["posed"]) for n,r in solution.items()],flush=True)
        # Size the opening to the occupied wall cells and reserve room at each edge.
        service_opening=(-47,8,46,99)
        assert envelope[0]>=service_opening[0]+2 and envelope[1]<=service_opening[1]-2
        assert envelope[2]>=service_opening[2]+2 and envelope[3]<=service_opening[3]-2
        for mode,cut,surface,name in ((1,None,outer,"bočnice bez otvoru"),(2,opening,outer,"zkušební otvor"),(3,service_opening,changed,"přechod u podešve a servisní okno")):
            vs,fs=patch(surface,cut)
            ob=makeobj(coll,root,"Šipka "+side+" | "+name,vs,fs,
                       (.64,.48,.21,1));driver(ob,"Stěna",ctrl,"v!="+str(mode))
            ob["Posun do boty (mm)"]=SHIFT;ob["Předpoklad tloušťky X (mm)"]=THICK
            if cut:ob["Okno Y/Z (mm)"]=list(cut)
        # Construction contour at the exact location of the arrow in the original section.
        from mathutils import Vector
        profile=outer[outer[:,1]==-28]
        cv=bpy.data.curves.new("Šipka řez "+side,"CURVE");cv.dimensions="3D";cv.bevel_depth=.00055;cv.bevel_resolution=1
        sp=cv.splines.new("POLY");sp.points.add(len(profile)-1)
        for p,(x,y,z) in zip(sp.points,profile):p.co=(x*.001,(y-.18)*.001,z*.001,1)
        ob=bpy.data.objects.new("Šipka "+side+" | zakreslený obrys",cv);coll.objects.link(ob);ob.parent=root;ob.color=(.9,.095,.07,1);driver(ob,"Stěna",ctrl,"v!=1")
    ctrl["Odhad"]="Pevné usazení 0 mm. Modelovaná je lokální zkušební bočnice; skutečné STL je v původní poloze."
    bpy.ops.object.select_all(action="DESELECT");ctrl.select_set(True);bpy.context.view_layer.objects.active=ctrl
    for coll in bpy.data.collections:
        if coll.name.startswith("Usazení obuvi"):
            # Keep source shoe available through mode 0, prevent double wall overlay.
            for ob in coll.objects:
                if ob.type=="EMPTY":continue
                for prop in ("hide_viewport","hide_render"):
                    f=ob.animation_data.drivers.find(prop) if ob.animation_data else None
                    if not f:continue
                    d=f.driver;v=d.variables.new();v.name="mode";v.targets[0].id=ctrl;v.targets[0].data_path='["Stěna"]'
                    d.expression="("+d.expression+") or mode!=0"
    bpy.context.view_layer.update()
    right=s.objects["Bota X+ | soustava vnější podešve"]
    centre=right.matrix_world@Vector((-.023,-.026,.061))
    eye=right.matrix_world.to_quaternion()@Vector((1.,-.66,.38))
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                space=area.spaces.active;space.region_3d.view_distance=.33
                space.region_3d.view_rotation=(-eye).to_track_quat("-Z","Y")
                space.region_3d.view_location=centre;space.overlay.show_extras=False
                space.shading.color_type="OBJECT"
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(DST),compress=True,relative_remap=True)
    (OUT/"sweep.json").write_text(json.dumps(allrec,indent=2,ensure_ascii=False),encoding="utf-8")
if __name__=="__main__":main()
