"""Build the four lower-limb rail trials in a copy of the exact P001 source scene."""
import hashlib
import json
import runpy
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
PRODUCT = ROOT / "product/michal-havelec-0.8.0"
BASELINE = PRODUCT / "design/zdroje/pred-prevzetim-c"
SOURCE = BASELINE / "sestava.blend"
SOURCE_HASH = "e370f817e53116ea492c27e4fb1a706fa1a2a0ea156cf5b5f0e9a91ff6a30553"
MAIN = ROOT / "design/hlavni-model/osazena-strana.blend"
MAIN_HASH = "e75333a885a45a74022a6976522a6e361b3b9f1c76cc518a3c48954f5a842de6"
# The free stem meets the rigid terminal fittings at these two sections.
DOMAINS = {"stehno":(577.2,889.2),"holen":(220.2,468.2)}
TITLES = {"A":"výchozí", "B":"přímý úsek", "C":"mělký oblouk", "D":"trasa s pevnými sedly"}
COLORS = {"A":(.38,.44,.47,1), "B":(.07,.46,.64,1), "C":(.18,.56,.27,1), "D":(.93,.34,.08,1)}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False, default=float)+"\n", encoding="utf-8")


def geometry(obj):
    mesh = obj.data
    xyz = np.empty(len(mesh.vertices)*3, dtype=np.float32)
    mesh.vertices.foreach_get("co",xyz)
    m = np.asarray(obj.matrix_world)
    world = (xyz.reshape(-1,3) @ m[:3,:3].T + m[:3,3])*1000
    mesh.calc_loop_triangles()
    faces = np.array([t.vertices[:] for t in mesh.loop_triangles])
    return world,faces


def section(triangles, z):
    ends = np.roll(triangles,-1,axis=1)
    use = (triangles[:,:,2]<=z) != (ends[:,:,2]<=z)
    a,b = triangles[use],ends[use]
    p = a+(b-a)*((z-a[:,2])/(b[:,2]-a[:,2]))[:,None]
    return np.array([p.min(0),p.max(0)])


def ease(t):
    t = np.clip(t,0,1)
    return t**3*(10+t*(-15+6*t))


def paths(base, sign, zones):
    z = base[:,2]
    fraction = (z-z[0])/(z[-1]-z[0])
    chord = base[0,:2]+fraction[:,None]*(base[-1,:2]-base[0,:2])
    transition = 32
    blend = ease((z-z[0])/transition)*ease((z[-1]-z)/transition)
    b = base[:,:2]+(chord-base[:,:2])*blend[:,None]
    bow = 6*np.sin(np.pi*fraction)
    c = b.copy()
    c[:,0] += sign*bow*blend
    # Finite-difference constrained quadratic minimization. X,Y solved independently.
    # Objective = discrete squared second derivative + chord deviation / (36 mm)^4.
    step = z[1]-z[0]
    second = np.diff(np.eye(len(z)),n=2,axis=0)/(step*step)
    weight = 1/36**4
    hessian = second.T@second+np.eye(len(z))*weight
    fixed = (z<=z[0]+6)|(z>=z[-1]-6)
    for low,high in zones:
        fixed |= (z>=low-5)&(z<=high+5)
    d = base[:,:2].copy()
    d[~fixed] = np.linalg.solve(hessian[np.ix_(~fixed,~fixed)],weight*chord[~fixed]-hessian[np.ix_(~fixed,fixed)]@d[fixed])
    return {k:np.column_stack([xy,z]) for k,xy in zip("ABCD",(base[:,:2],b,c,d))}


def knee_transition(base, root, z, prior, code):
    """Start at the neck of the rigid knee boss, merge tangentially into the shaft."""
    origin = root[:2]
    slope = (base[-1,:2]-base[0,:2])/(base[-1,2]-base[0,2])
    line_at_root = base[0,:2]+(root[2]-base[0,2])*slope
    # A half-cosine slope ramp has mean slope m/2. These two lengths make
    # the end positions AND tangents match the pre-existing straight shaft.
    length = 2*(origin-line_at_root)/slope
    assert np.all((length>4)&(length<80)), length
    u = (z-root[2])[:,None]
    inside = np.clip(u,0,length)
    reach = (inside-length/np.pi*np.sin(np.pi*inside/length))/2+np.maximum(0,u-length)
    position = origin+reach*slope
    end = root[2]+float(length.max())
    # C shares the entire rigid-to-straight transition with B. Its original
    # lateral bow enters over the next 64 mm with zero first/second derivatives.
    original_xy = np.column_stack([np.interp(z,base[:,2],prior[:,i]) for i in (0,1)])
    if code=="C":
        position += ease((z-end)/64)[:,None]*(original_xy-position)
    else:
        position[z>=end] = original_xy[z>=end]
    return np.column_stack((position,z)), end


def split_mesh(obj, elevations):
    """Split at displacement knots so every triangle follows the same section translation."""
    # Freeze Blender's exact triangulation before BMesh touches the mesh. Reordering
    # the boundary of a nonplanar n-gon in either knee boss changes its surface.
    obj.data.calc_loop_triangles()
    initial = bpy.data.meshes.new("Původní trojúhelníky")
    initial.from_pydata([v.co[:] for v in obj.data.vertices],[],
                        [t.vertices[:] for t in obj.data.loop_triangles])
    initial.update()
    bm = bmesh.new()
    bm.from_mesh(initial)
    bpy.data.meshes.remove(initial)
    mw = obj.matrix_world
    normal = mw.to_3x3().transposed()@Vector((0,0,1))
    inverse = mw.inverted()
    # Full end meshes stay intact. The intersections are straight on each input face.
    for z in elevations:
        plane = inverse@Vector((0,0,z*.001))
        bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                              plane_co=plane,plane_no=normal,dist=2e-8)
    bm.normal_update()
    mesh = bpy.data.meshes.new("Řezy nosníku")
    bm.to_mesh(mesh)
    bm.free()
    return mesh


def alternative(obj, source_mesh, coll, code, base, path):
    result = obj.copy()
    result.data = source_mesh.copy()
    result.name = code+" | "+obj.name
    coll.objects.link(result)
    m = np.array(obj.matrix_world)
    local = np.array([v.co[:] for v in result.data.vertices])
    z = (local@m[2,:3]+m[2,3])*1000
    shift = np.column_stack([np.interp(z,base[:,2],path[:,i]-base[:,i],left=0,right=0) for i in (0,1)]+[z*0])
    local += shift @ np.linalg.inv(m[:3,:3]).T * .001
    result.data.vertices.foreach_set("co",local.astype(np.float32).ravel())
    result.data.update()
    return result


def distance(p,line):
    return np.linalg.norm(np.cross(p-line[0],line[-1]-line[0]),axis=-1)/np.linalg.norm(line[-1]-line[0])


def angles(a,b):
    return np.arctan2(np.linalg.norm(np.cross(a,b),axis=-1),np.sum(a*b,axis=-1))


def metrics(p, original, joints, end_transition):
    z = p[:,2]
    delta = np.diff(p,axis=0)
    lengths = np.linalg.norm(delta,axis=1)
    tangents = delta/lengths[:,None]
    # Smooth curvature measurement at 8 mm increments to suppress tessellation noise.
    q = p[::4]
    d = np.diff(q,axis=0)
    bend = angles(d[1:],d[:-1])
    local_k = bend/((np.linalg.norm(d[:-1],axis=1)+np.linalg.norm(d[1:],axis=1))/2)
    projections = {}
    for key,i in (("celni_XZ",0),("bocni_YZ",1)):
        direction=np.arctan2(d[:,i],d[:,2])
        signed=np.diff(direction)
        # Discard changes <0.1 degrees per 8 mm before comparing signs.
        signs=np.sign(signed[np.abs(signed)>np.deg2rad(.1)])
        projections[key]=int(np.sum(signs[1:]!=signs[:-1]))
    off = distance(p,p)
    axisoff = distance(p,joints)
    axial = np.linalg.norm(p[-1]-p[0])
    mm = lambda x: round(float(x),4)
    transitions=[]
    for start,length in ((True,end_transition[0]),(False,end_transition[1])):
        region = (z<=z[0]+length) if start else (z>=z[-1]-length)
        v=np.diff(p[region],axis=0)
        transitions.append(dict(vyska_mm=mm(length),delka_mm=mm(np.linalg.norm(v,axis=1).sum()),
            zmena_tecny_deg=mm(np.rad2deg(angles(v[:1],v[-1:]))[0])))
    return dict(delka_mm=mm(lengths.sum()),tetiva_mm=mm(axial),prodlouzeni_mm=mm(lengths.sum()-axial),
        max_odstup_mm=mm(off.max()),rms_odstup_mm=mm(np.sqrt(np.mean(off**2))),
        absolutni_krivost_deg=mm(np.rad2deg(bend.sum())),max_krivost_na_mm=round(float(local_k.max()),7),
        min_polomer_mm=mm(1/local_k.max()),zmeny_znamenka=projections,
        proxy_excentricity_vuci_spojnici_stredu_kloubu_mm=mm(axisoff.max()),
        rms_vuci_spojnici_stredu_kloubu_mm=mm(np.sqrt(np.mean(axisoff**2))),
        koncove_prechody=transitions,
        max_posun_vodorovneho_rezu_mm=mm(np.linalg.norm((p-original)[:,:2],axis=1).max()))


def volume(obj):
    points,faces=geometry(obj)
    a,b,c=(points-points.mean(0))[faces].transpose(1,0,2)
    return abs(float(np.sum(np.einsum("ij,ij->i",a,np.cross(b,c)))/6))


def rail_exit(p, middle, triangles):
    from mathutils.bvhtree import BVHTree
    # Each triangle is independent; BVH is used only for a ray against the actual surface.
    t=BVHTree.FromPolygons(triangles.reshape(-1,3),np.arange(triangles.size//3).reshape(-1,3),all_triangles=True)
    v=middle-p
    hit=t.ray_cast(p,v/np.linalg.norm(v),250)[0]
    if hit is None: raise ValueError("Chybí průsečík se skutečným povrchem nosníku")
    return float(np.linalg.norm(np.asarray(hit)-p))


def main():
    assert digest(SOURCE)==SOURCE_HASH and digest(MAIN)==MAIN_HASH
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE))
    sc = bpy.context.scene
    rows = json.loads((BASELINE/"rozmery.json").read_text(encoding="utf-8"))["stanice"]
    groups={}
    for code,title in TITLES.items():
        coll=bpy.data.collections.new(code+" | "+title)
        sc.collection.children.link(coll)
        groups[code]=coll
    selection=bpy.data.objects.new("Studie | výběr nosníku A až D",None)
    sc.collection.objects.link(selection)
    selection["Varianta"]=0
    selection.id_properties_ui("Varianta").update(min=0,max=3,description="0 A původní, 1 B přímá, 2 C oblouk, 3 D pevná sedla")
    records=[]
    for name in dict.fromkeys(r["nosnik"] for r in rows):
        stations=[r for r in rows if r["nosnik"]==name]
        side=stations[0]["strana"]
        sign=1 if side=="X+" else -1
        seg="stehno" if "stehenní" in name else "holen"
        joints=np.array([sc.objects[side+" | osa "+j].matrix_world.translation[:] for j in (("Koleno","Kyčel") if seg=="stehno" else ("Kotník","Koleno"))])*1000
        obj=sc.objects[name]
        vv,ff=geometry(obj)
        triangles=vv[ff]
        low,high=DOMAINS[seg]
        elevations=np.arange(low,high+1,2.)
        base=np.array([section(triangles,z).mean(0) for z in elevations])
        zones=[]
        for r in stations:
            bounds=np.concatenate([geometry(sc.objects[r[k]])[0] for k in ("celist","vidlice")])
            zones.append((float(bounds[:,2].min()),float(bounds[:,2].max())))
        if seg=="holen":
            zones.append((low,232.2))
            # The IKO bearing rim and its M5 pattern sweep the upper stem in flexion.
            zones.append((440.2,high))
        paths_by_code=paths(base,sign,zones)
        # The source mesh is geometrically unchanged in A.
        for coll in list(obj.users_collection):coll.objects.unlink(obj)
        groups["A"].objects.link(obj)
        cut=split_mesh(obj,elevations)
        if seg=="stehno":
            # The original 10 mm flange ends at Z=573 and its 6 mm stem starts
            # on a laterally offset seating face. Sample on the stem side.
            extra_z=np.r_[573.0002,573.2,575.2,elevations]
            extended=np.array([section(triangles,z).mean(0) for z in extra_z])
            knee_mesh=split_mesh(obj,extra_z)
        for i,(code,path) in enumerate(paths_by_code.items()):
            knee=seg=="stehno" and code in ("B","C")
            if knee:
                rail,end=knee_transition(base,extended[0],extra_z,path,code)
                o=alternative(obj,knee_mesh,groups[code],code,extended,rail)
                path=rail[-len(base):]
            else:
                o=obj if code=="A" else alternative(obj,cut,groups[code],code,base,path)
            o["Studie varianta"],o["Studie segment"],o["Studie strana"]=code,seg,side
            o["Výchozí díl"]=name
            o.color=COLORS[code]
            for prop in ("hide_viewport","hide_render"):
                if o.animation_data:o.driver_remove(prop)
                drv=o.driver_add(prop).driver
                var=drv.variables.new()
                var.name="index"
                var.targets[0].id=selection
                var.targets[0].data_path='["Varianta"]'
                drv.expression=f"index != {i}"
            ov,of=geometry(o)
            ot=ov[of]
            observed=np.array([section(ot,z).mean(0) for z in elevations])
            err=np.linalg.norm(observed-path,axis=1).max()
            assert err < .02,(name,code,err)
            trans=(32,32) if code in "ABC" else (min(b[0] for b in zones[:2])-low,high-max(b[1] for b in zones[:2]))
            if knee:
                trans=(end-low,32)
            m=metrics(observed,base,joints,trans)
            measures=[]
            for r in stations:
                xy=np.array([s["osa_mm"][:2] for s in r["pripoje"]]).mean(0)
                z=r["sverne_srouby"][0]["celo_hlavy_mm"][2]
                middle=np.r_[xy,z]
                center=section(ot,z).mean(0)
                span=np.linalg.norm(center-middle)
                exit_at=rail_exit(center,middle,ot)
                measures.append(dict(nazev=r["stanice"],merici_bod_mm=middle.round(4).tolist(),
                    stred_nosniku_mm=center.round(4).tolist(),vzdalenost_mm=round(float(span),4),
                    od_povrchu_po_stred_ok_mm=round(float(span-exit_at),4)))
            spans=np.array([s["vzdalenost_mm"] for s in measures])
            # Equal-area, constant-profile normalized mass comparison using a neutral cross-section.
            zref=(low+high)/2
            bounds=section(triangles,zref)
            # Exact section area by signed horizontal clipping of oriented triangles.
            def cross_area(ts,z):
                verts=np.roll(ts,-1,axis=1)
                cross=(ts[:,:,2]<=z)!=(verts[:,:,2]<=z)
                segs=ts[cross.sum(1)==2];ends=np.roll(segs,-1,axis=1)
                down=(segs[:,:,2]>z)&(ends[:,:,2]<=z)
                up=(segs[:,:,2]<=z)&(ends[:,:,2]>z)
                def point(mask):
                    a,b=segs[mask],ends[mask];return a+(b-a)*((z-a[:,2])/(b[:,2]-a[:,2]))[:,None]
                a,b=point(up),point(down)
                return abs(np.sum(a[:,0]*b[:,1]-a[:,1]*b[:,0]))/2
            area=cross_area(triangles,zref)
            got=cross_area(ot,zref)
            assert abs(area-got)<.02,(area,got)
            records.append(dict(varianta=code,segment=seg,strana=side,objekt=o.name,zdrojovy_objekt=name,
                strednice_mm=observed.round(4).tolist(),klouby_mm=joints.round(4).tolist(),metriky=m,
                stanice=measures,nominal_osova_vzdalenost_mm=round(float(spans.mean()),4),
                rozpeti_stanic_mm=round(float(spans.ptp() if hasattr(spans,"ptp") else np.ptp(spans)),4),
                smerodatna_odchylka_stanic_mm=round(float(spans.std()),4),
                rez_z_mm=round(zref,4),plocha_rezu_mm2=round(float(area),4),
                objem_celku_mm3=round(volume(o),3),objemova_proxy_mm3=round(area*m["delka_mm"],3),
                max_odchylka_modelu_od_cilove_krivky_mm=round(float(err),6),
                pevna_sedla_z_mm=np.round(zones,4).tolist()))
        bpy.data.meshes.remove(cut)
        if seg=="stehno":
            bpy.data.meshes.remove(knee_mesh)
    mount_rows=runpy.run_path(str(OUT/"uchyty-c.py"))["mount_c"](sc,selection,rows,records,geometry,section)
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action="DESELECT")
    selection.select_set(True)
    bpy.context.view_layer.objects.active=selection
    sc["Studie"]="Nosné části P001 · 0.1.0"
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"studie.blend"),compress=True)
    write(OUT/"geometrie.json",dict(datum="2026-12-15",zdroj_sha256=SOURCE_HASH,hlavni_model_sha256=MAIN_HASH,nosniky=records,uchyty_C=mount_rows))
    assert digest(SOURCE)==SOURCE_HASH and digest(MAIN)==MAIN_HASH


if __name__=="__main__":
    main()
