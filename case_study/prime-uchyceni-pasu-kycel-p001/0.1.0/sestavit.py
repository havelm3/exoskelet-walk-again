"""P001: přímé připojení vodicí desky bederního pásu na existující rozhraní kyčle (mm)."""
import hashlib
import json
from math import cos, sin, radians, atan2, degrees
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
PRODUCT=ROOT/"product/michal-havelec-0.8.0/design/zdroje/pred-prevzetim-bederniho-pasu-c/sestava.blend"
MASTER=ROOT/"design/hlavni-model/osazena-strana.blend"
HASHES=("d8216f2ddde53984147b677865bd10b5303dd00d1d4081addadfa6a7f16ebe6a","e75333a885a45a74022a6976522a6e361b3b9f1c76cc518a3c48954f5a842de6")
PELVIS="P001 | ruční poloha pasivních kloubů"
CARRIER="A | napojení na tuhou pánevní výztuhu"
SHOULDER_TOP=1044.4
def hashes():
    return tuple(hashlib.sha256(p.read_bytes()).hexdigest() for p in (PRODUCT,MASTER))

def close_mesh(name,points,faces,collection):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata((np.array(points)*.001).tolist(),[],faces)
    mesh.update()
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    obj=bpy.data.objects.new(name,mesh)
    collection.objects.link(obj)
    return obj

def loft(name,rings,col):
    n=len(rings[0]);f=[tuple(reversed(range(n)))]
    for j in range(len(rings)-1):
        for i in range(n):
            k=(i+1)%n
            f.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i))
    f.append(tuple(range((len(rings)-1)*n,len(rings)*n)))
    return close_mesh(name,[p for ring in rings for p in ring],f,col)

def boolean(a,b,op):
    mod=a.modifiers.new(op,"BOOLEAN")
    mod.operation=op
    mod.solver="EXACT"
    mod.object=b
    bpy.context.view_layer.objects.active=a
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(b,do_unlink=True)

def radial_guide(original,col):
    # Reuse the two sampled outer and inner rims of the original guide, including
    # their anterior relief against the anatomical belt. The slot stays on its
    # exact design circles with the original 31 chords and unchanged endpoints.
    raw=np.array([v.co[:] for v in original.data.vertices])*1000
    rims=raw[:128].reshape(32,4,3)
    outer=np.linspace(-34,11,32);slot=np.linspace(-30.8,8,32)
    angles=np.unique(np.r_[outer,slot]);radii=(111,121.6,130.4,143)
    def rim(a,j,lateral):
        if j in (0,3):
            loop=rims[:,(1 if lateral else 0) if j==0 else (2 if lateral else 3),:]
            return [np.interp(a,outer,loop[:,k]) for k in range(3)]
        samples=np.unique(np.r_[-34,slot,11]);t=np.deg2rad(samples)
        return [252 if lateral else 247,
                np.interp(a,samples,32+radii[j]*np.sin(t)),
                np.interp(a,samples,930+radii[j]*np.cos(t))]
    verts=[];ids={};sides={}
    def point(i,j,k):
        idx=(i,j,k)
        if idx not in ids:
            ids[idx]=len(verts);verts.append(rim(angles[i],j,k))
        return ids[idx]
    for i,(lo,hi) in enumerate(zip(angles,angles[1:])):
        for j in range(3):
            if j==1 and lo>=slot[0] and hi<=slot[-1]:continue
            base=[point(i,j,0),point(i+1,j,0),point(i+1,j+1,0),point(i,j+1,0)]
            top=[point(i,j,1),point(i+1,j,1),point(i+1,j+1,1),point(i,j+1,1)]
            for f in [base,top]+[[base[k],base[(k+1)%4],top[(k+1)%4],top[k]] for k in range(4)]:
                key=tuple(sorted(f))
                if key in sides:del sides[key]
                else:sides[key]=f
    return close_mesh("Vedení",verts,list(sides.values()),col)

def rounded_yz(x,halfwidth,low,high,r):
    values=[]
    for sy,sz,start in ((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        yy=32+sy*(halfwidth-r);zz=(high-r) if sz==1 else (low+r)
        for t in np.linspace(start,start+90,7):
            values.append((x,yy+r*cos(radians(t)),zz+r*sin(radians(t))))
    return values

def direct_anchor(old,col):
    guide=radial_guide(old,col)
    # At the slot the bridge occupies only the lower flange, below the neutral
    # carriage. The far face retains the mounting rectangle and four M4 axes.
    sections=[(249,12.5,1036,1046.0,2.4),(252,12.5,1036,1046.0,2.4),
              (253.5,12.5,1035.6,1045.8,2.4),(255,12.6,1034.7,1045.5,2.4),
              (257,12.9,1032.8,1045.0,2.4),(259,13.3,1030.2,1044.5,2.4),
              (260,13.55,1028.1,1044.2,2.4),(260.8,13.8,1025.9,1044.05,2.4),
              (261.5,14,1024,1044,2.4),(265,14,1024,1044,2.4)]
    bridge=loft("Přímý můstek",[rounded_yz(*row) for row in sections],col)
    boolean(guide,bridge,"UNION")
    for y in (25,39):
        for z in (1029,1039):
            angles=np.arange(36)*2*np.pi/36
            rings=[[(x,y+2*np.cos(t),z+2*np.sin(t)) for t in angles] for x in (257.2,266)]
            # The 1039 mm row intersects the bridge. A blind core leaves the
            # guide-side wall solid, keeping the same bolt length as the source.
            boolean(guide,loft("Obálka závitu",rings,col),"DIFFERENCE")
    return guide,sections

def cropped_carrier(original,col):
    mesh=original.data.copy()
    obj=bpy.data.objects.new("Zkrácený nosič",mesh);col.objects.link(obj)
    bm=bmesh.new();bm.from_mesh(mesh)
    clip=bmesh.ops.bisect_plane(bm,geom=list(bm.faces)+list(bm.edges)+list(bm.verts),
        plane_co=(0,0,SHOULDER_TOP/1000),plane_no=(0,0,1),clear_outer=True,dist=2e-8)
    border=[e for e in clip["geom_cut"] if isinstance(e,bmesh.types.BMEdge) and e.is_boundary]
    assert border
    bmesh.ops.holes_fill(bm,edges=border)
    # The source curves inboard just above the highest bolts. Continue the
    # X265 seat up to the cap so its last millimetre cannot enter the new flange.
    for v in bm.verts:
        if v.co.z>.001*1043 and v.co.x<.265:
            v.co.x=.265
    # Repair submicron coincident edges in the old boolean tessellation of the
    # stationary bearing carrier before triangulating its planar mating faces.
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-6)
    bmesh.ops.dissolve_limit(bm,angle_limit=radians(.001),verts=list(bm.verts),edges=list(bm.edges),delimit=set())
    bmesh.ops.triangulate(bm,faces=list(bm.faces),ngon_method="BEAUTY")
    bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=1e-6)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(mesh);bm.free();mesh.update()
    return obj

def mirror(o,col):
    mesh=o.data.copy()
    mesh.transform(Matrix.Translation((.008,0,0))@Matrix.Diagonal((-1,1,1,1)))
    mesh.flip_normals()
    ob=bpy.data.objects.new("Zrcadlo",mesh);col.objects.link(ob)
    return ob

def variant(o,key,col,control):
    for c in list(o.users_collection):
        if c!=col:c.objects.unlink(o)
    if o.name not in col.objects:col.objects.link(o)
    o["Varianta kotvy"]=key
    for setting in ("hide_viewport","hide_render"):
        d=o.driver_add(setting).driver
        v=d.variables.new();v.name="volba";v.targets[0].id=control;v.targets[0].data_path='["Varianta"]'
        d.expression="volba != "+str("AB".index(key))

def route(points):
    p=np.asarray(points);delta=np.diff(p,axis=0);lens=np.linalg.norm(delta,axis=1)
    chord=p[-1]-p[0];chord_length=np.linalg.norm(chord);deviations=np.cross(p-p[0],chord)/chord_length
    rms=np.sqrt(sum(l*(a@a+a@b+b@b)/3 for a,b,l in zip(deviations,deviations[1:],lens))/lens.sum())
    r=lambda x:round(float(x),3)
    return dict(body_mm=p.round(4).tolist(),delka_mm=r(lens.sum()),tetiva_mm=r(chord_length),
        prodlouzeni_mm=r(lens.sum()-chord_length),max_excentricita_mm=r(np.linalg.norm(deviations,axis=1).max()),rms_excentricita_mm=r(rms))

def geometry(o):
    m=np.array(o.matrix_world)
    return (np.array([v.co[:] for v in o.data.vertices])@m[:3,:3].T+m[:3,3])*1000

def routes(sc,side):
    F=lambda p:np.array(p) if side=="L" else np.array((8-p[0],p[1],p[2]))
    label="X+" if side=="L" else "X−"
    rods=sc.objects
    rail=geometry(rods["FIT "+label+" | polovina pánevní výztuhy"])
    # The source rail's first loft rings precede boolean-hole vertices.
    railcentres=rail[:24].reshape(6,4,3).mean(axis=1)
    start=F((265,32,1034))
    a=[];b=[]
    def radial(r,angle):
        th=radians(angle)
        return F((249.5,32+r*sin(th),930+r*cos(th)))
    for shift in (0,4):
        chain=[]
        for i in range(shift,shift+4):
            name="Bedra | žebro pevné kotvy "+side+(f".{i:03d}" if i else "")
            vv=geometry(rods[name]);p,q=vv.reshape(2,-1,3).mean(axis=1)
            if i==shift:chain.append(p)
            chain.append(q)
        # Compare like endpoints on the lower running surface, under each roller.
        # The old ribs enter the upper flange. Carry the measuring polyline round
        # the nearest closed end of the slot, never across its empty track.
        angle=degrees(atan2(chain[-1][1]-32,chain[-1][2]-930))
        end_angle,roller_angle=(-32.4,-4) if shift==0 else (9.5,4)
        upper=[radial(138,t) for t in np.linspace(angle,end_angle,12)]
        lower=[radial(116,t) for t in np.linspace(end_angle,roller_angle,24)]
        end=radial(121.6,roller_angle)
        a.append(route([start,*railcentres[1:5],F((229,137,1090)),*chain,*upper,*lower,end]))
        lower_b=[radial(116,t) for t in np.linspace(0,roller_angle,12)]
        b.append(route([start,F((261.5,32,1034)),F((259,32,1037.35)),F((255,32,1040.1)),
                     F((251,32,1041)),F((249.5,32,1043)),*lower_b,end]))
    return {"A":a,"B":b}

def main():
    before=hashes();assert before==HASHES
    bpy.ops.wm.open_mainfile(filepath=str(PRODUCT));sc=bpy.context.scene
    control=bpy.data.objects.new("Studie | přímá kotva bederního pásu",None)
    sc.collection.objects.link(control);control["Varianta"]=1
    control.id_properties_ui("Varianta").update(min=0,max=1,description="0 původní sedla; 1 přímé připojení do kyčle")
    cols={}
    for key,title in (("A","výchozí kotvení"),("B","přímé kotvení")):
        c=bpy.data.collections.new(key+" | "+title);sc.collection.children.link(c);cols[key]=c
    row={}
    prototypes={};sections=[]
    for side,label in (("L","X+"),("P","X−")):
        carrier=sc.objects[("" if side=="L" else "FIT X− | ")+CARRIER]
        guide=sc.objects["Bedra | pevná oblouková vodicí deska "+side]
        nut=sc.objects["FIT "+label+" | závitová příložka"]
        stems=("žebro pevné kotvy","dělené sedlo","svorník sedla","hlava sedla","matice sedla")
        dropped=[o for o in sc.objects if any(o.name.startswith("Bedra | "+part+" "+side) for part in stems)]
        old=[carrier,guide,nut,*dropped]
        assert len(old)==19
        if side=="L":
            pivot=cropped_carrier(carrier,cols["B"])
            anchor,sections=direct_anchor(guide,cols["B"])
            prototypes={"nosič kyčle":pivot,"přímá kotva s vedením":anchor}
        new=[]
        for role,prototype in prototypes.items():
            obj=prototype if side=="L" else mirror(prototype,cols["B"])
            obj.name="B | "+side+" | "+role;obj.data.name=obj.name
            obj.parent=sc.objects[PELVIS];obj["Strana kotvy"]=side;obj["Role kotvy"]=role
            obj.color=(.12,.47,.54,1) if role=="nosič kyčle" else (.96,.48,.12,1)
            mat=bpy.data.materials.new(obj.name);mat.diffuse_color=obj.color;obj.data.materials.clear();obj.data.materials.append(mat)
            variant(obj,"B",cols["B"],control);new.append(obj.name)
        for ob in old:variant(ob,"A",cols["A"],control)
        row[side]=dict(vyrazene_v_B=sorted(o.name for o in dropped),nahrazene_v_B=[o.name for o in (carrier,nut,guide)],
            nove_v_B=new,rodic=sc.objects[PELVIS].name,trasy=routes(sc,side))
    bpy.context.view_layer.update()
    sc["Studie"]="P001 · přímé připojení bederního pásu ke kyčli 0.1.0"
    control.empty_display_size=.012
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                space=area.spaces.active
                space.region_3d.view_rotation=Vector((-1,-.38,-.20)).to_track_quat("-Z","Y")
                space.region_3d.view_perspective="ORTHO"
                space.region_3d.view_location=(.24,.054,1.005)
                space.region_3d.view_distance=.43
                space.overlay.show_overlays=False
                space.shading.color_type="OBJECT"
    bpy.ops.object.select_all(action="DESELECT");control.select_set(True);bpy.context.view_layer.objects.active=control
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"studie.blend"),compress=True)
    after=hashes();assert after==before
    info=dict(datum="2026-12-15",zdroj=str(PRODUCT.relative_to(ROOT)),zdroj_sha256=before[0],hlavni_sha256=before[1],
        sha256_po_sestaveni=after,studie_sha256=hashlib.sha256((OUT/"studie.blend").read_bytes()).hexdigest(),
        vyska_rezu_mm=SHOULDER_TOP,rez_pripojovaciho_mustku_L_x_polovina_sirky_zmin_zmax_radius_mm=sections,
        strany=row,osa_symetrie_x_mm=4,modelovane_objekty_AB=[562,528],
        omezeni="Lomené trasy vedou středem připojovací plochy ke spodnímu pracovnímu boku drážky pod každou kladkou, kolem pevného materiálu. Jsou geometrickou aproximací; neurčují reakce ani napětí.")
    (OUT/"geometrie.json").write_text(json.dumps(info,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

if __name__=="__main__":main()
