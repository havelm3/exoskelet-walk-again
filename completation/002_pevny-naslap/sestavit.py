"""Vydání samostatného dílu z původní sestavy. Souřadnice souboru měřeny od osy kotníku."""
import hashlib,json,sys,struct
from pathlib import Path
import bpy,bmesh,numpy as np
from mathutils import Vector
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1];STUDY=ROOT/"cast_study/patni-misky-eu47"
SOURCE=STUDY/"0.2.0/patni-misky-eu47.blend";FIT=STUDY/"0.6.0/pruchod-oznacenou-stenou.blend"
MAIN=ROOT/"design/hlavni-model/osazena-strana.blend"
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest().upper()
def objects(side):
    return bpy.context.scene.objects["C47 "+side+" | pevná patní miska s boční stojinou"]
def extract(m):
    v=np.array([list(x.co) for x in m.vertices]);f=[tuple(p.vertices) for p in m.polygons]
    return v,f
def audit(obj):
    m=obj.data;b=bmesh.new();b.from_mesh(m);v,f=extract(m)
    remaining=set(b.verts);count=0
    while remaining:
        count+=1;todo=[remaining.pop()]
        while todo:
            p=todo.pop()
            for e in p.link_edges:
                w=e.other_vert(p)
                if w in remaining:remaining.remove(w);todo.append(w)
    bad=sum(not e.is_manifold for e in b.edges);vol=b.calc_volume(signed=True)*1e9;b.free()
    assert bad==0 and count==1 and vol>0,(bad,count,vol)
    return dict(pieces=count,open_or_nonmanifold_edges=bad,volume_cm3=round(vol/1000.,5),bbox_mm=np.round([v.min(0)*1000,v.max(0)*1000],4).tolist(),
                sizes_mm=np.round(np.ptp(v,axis=0)*1000,4).tolist(),faces=len(f),vertices=len(v),SLS_PA2200_g=round(vol*.00093,3),
                aluminum_at_2700_g=round(vol*.0027,3))
def setup_view(obj,side):
    for scr in bpy.data.screens:
        for area in scr.areas:
            if area.type=="VIEW_3D":
                s=area.spaces.active;s.region_3d.view_distance=.43;s.region_3d.view_location=(side*-.054,-.109,-.026)
                s.region_3d.view_rotation=Vector((-side,-.58,-.7)).to_track_quat("-Z","Y")
                s.overlay.show_floor=False;s.shading.color_type="OBJECT"
def build():
    assert sha(SOURCE)=="341AFA9C721EBC456BA333220CC0F9003D81B9ABA522F265E522693D765DFFED"
    assert sha(MAIN)=="E75333A885A45A74022A6976522A6E361B3B9F1C76CC518A3C48954F5A842DE6"
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE));samples={}
    for side in ("X+","X−"):
        ob=objects(side);v,f=extract(ob.data);ob.data.calc_loop_triangles()
        samples[side]=(v,f,np.array(ob.matrix_world),np.array([list(t.vertices) for t in ob.data.loop_triangles]))
    bpy.ops.wm.open_mainfile(filepath=str(FIT))
    for side,(v,f,mat,indices) in samples.items():
        ob=objects(side);w,g=extract(ob.data);assert np.array_equal(v,w) and f==g and np.allclose(ob.matrix_world,mat,atol=2e-7)
    for variant,side,sign in (("47-prava","X+",1),("47-leva","X−",-1)):
        base=OUT/"varianty"/variant;prod=OUT/"manufactory/varianty"/variant/"0.1.0.1"
        v,f,mat,indices=samples[side]
        assert np.allclose(mat[:3,:3],np.diag([sign,1,1]),atol=2.e-7)
        vertices=v*[sign,1,1];faces=[(p if sign==1 else p[::-1]) for p in f]
        bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
        s.unit_settings.system="METRIC";s.unit_settings.length_unit="MILLIMETERS"
        bpy.context.preferences.filepaths.save_version=0
        m=bpy.data.meshes.new("Pevný nášlap se stojinou");m.from_pydata(vertices.tolist(),[],faces);m.update()
        obj=bpy.data.objects.new("002 | "+variant+" | pevný nášlap",m);s.collection.objects.link(obj)
        obj.color=(.05,.48,.40,1);obj["Artikl"]="002";obj["Varianta"]=variant;obj["Zdrojová verze"]="0.1.0"
        obj["Rozhraní"]="Obálky M4 Ø4,14 a slepá kapsa klíče, přesné geometrické provedení 0.2.0."
        obj["Směr"]="Špička k -Y. Čelo stojiny směrem "+side
        bpy.context.view_layer.objects.active=obj;obj.select_set(True);setup_view(obj,sign)
        info=audit(obj);print(variant,info,flush=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(base/"model.blend"),compress=True)
        obj["Výrobní verze"]="0.1.0.1";obj["Použití"]="SLS PA12 – zástavbový vzorek; nezávitované obálky."
        bpy.ops.wm.save_as_mainfile(filepath=str(prod/"model-vyrobni.blend"),compress=True)
        stl=prod/("002-"+variant+"-0.1.0.1-mm.stl")
        # Preserve the exact source tessellation for both variants, even when reflecting nonplanar quads.
        dtype=np.dtype([("n","<f4",3),("v","<f4",(3,3)),("a","<u2")])
        record=np.zeros(len(indices),dtype=dtype)
        record["v"]=1000*vertices[indices if sign==1 else indices[:,::-1]]
        tri=record["v"].astype(float);norm=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
        lens=np.linalg.norm(norm,axis=1);assert lens.min()>1e-12
        record["n"]=norm/lens[:,None]
        stl.write_bytes(("002 "+variant+" 0.1.0.1 | mm").encode("ascii").ljust(80,b" ")+struct.pack("<I",len(indices))+record.tobytes())
        for path in (base/"model.blend",prod/"model-vyrobni.blend"):
            bpy.ops.wm.open_mainfile(filepath=str(path));scene=bpy.context.scene;assert len(scene.objects)==1
            test=scene.objects[0];w,g=extract(test.data);assert np.array_equal(vertices,w) and faces==g and audit(test)==info
        blob=stl.read_bytes();nt=struct.unpack_from("<I",blob,80)[0];assert len(blob)==84+50*nt
        dt=np.dtype([("n","<f4",3),("v","<f4",(3,3)),("a","<u2")]);tri=np.frombuffer(blob,dt,offset=84)["v"].astype(float)
        assert np.max(np.abs(np.ptp(tri.reshape(-1,3),axis=0)-info["sizes_mm"]))<.0002
        stlvol=np.einsum("ij,ij->i",tri[:,0],np.cross(tri[:,1],tri[:,2])).sum()/6000.
        assert abs(stlvol-info["volume_cm3"])<.01
        assert np.array_equal(tri,record["v"])
        info.update(stl_triangles=nt,stl_volume_cm3=round(stlvol,5),stl_sha256=sha(stl),
                    source_sha256=sha(SOURCE),fit_sha256=sha(FIT),main_sha256=sha(MAIN))
        (base/"kontrola.json").write_text(json.dumps(info,indent=2,ensure_ascii=False),encoding="utf-8")
if __name__=="__main__":build()
