"""Blender -b -P sestavit.py; spouštět z kořene projektu."""
import hashlib
import json
import sys
from pathlib import Path
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from geometrie import geometry

ARTICLE=HERE.parents[1]
BUILD=ARTICLE/"manufactory/varianty/47/0.1.0.1"
MAIN=ARTICLE.parents[1]/"design/hlavni-model/osazena-strana.blend"
STL=BUILD/"001-47-0.1.0.1-mm.stl"
DEBUG=Path(sys.argv[sys.argv.index("--")+1]) if "--" in sys.argv else HERE
DEBUG.mkdir(parents=True,exist_ok=True)

def audit(obj):
    bm=bmesh.new()
    bm.from_mesh(obj.data)
    bm.transform(obj.matrix_world)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    assert all(p.calc_area()>1e-16 for p in bm.faces)
    todo=[next(iter(bm.verts))]
    seen=set(todo)
    while todo:
        v=todo.pop()
        for e in v.link_edges:
            w=e.other_vert(v)
            if w not in seen:
                seen.add(w)
                todo.append(w)
    assert len(seen)==len(bm.verts)
    result=dict(vertices=len(bm.verts),faces=len(bm.faces),volume_mm3=bm.calc_volume(signed=True)*1e9,
                size_mm=[round(c*1000,4) for c in obj.dimensions])
    assert result["volume_mm3"]>0
    bm.free()
    return result

def run():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    scene=bpy.context.scene
    scene.unit_settings.system="METRIC"
    scene.unit_settings.length_unit="MILLIMETERS"
    verts,faces=geometry()
    m=bpy.data.meshes.new("001 • tvarovaná plocha a rovná základna")
    m.from_pydata([Vector(p)/1000 for p in verts],[],faces)
    m.update()
    bm=bmesh.new()
    bm.from_mesh(m)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method="FIXED")
    bm.to_mesh(m)
    bm.free()
    ob=bpy.data.objects.new("001 | Ergonomická vložka 47 | X+",m)
    scene.collection.objects.link(ob)
    ob["ID / varianta"]="001 / 47"
    ob["Verze dílu"]="0.1.0"
    ob["Tisková orientace"]="Rovná základna na podložce. Špička k -Y, mediální klenba k -X."
    mat=bpy.data.materials.new("TPU 95A | mentolová")
    mat.diffuse_color=(.045,.52,.39,1)
    m.materials.append(mat)
    ob.color=mat.diffuse_color
    for p in m.polygons:
        p.use_smooth=p.normal.z>.1
    bpy.context.view_layer.objects.active=ob
    ob.select_set(True)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                space=area.spaces.active
                space.region_3d.view_distance=.43
                space.region_3d.view_location=(0,-.158,.003)
                space.region_3d.view_rotation=Vector((.55,-.25,1.1)).to_track_quat("Z","Y")
                space.shading.color_type="MATERIAL"
                space.overlay.show_overlays=False
    bpy.context.view_layer.update()
    audit0=audit(ob)
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/"model.blend"))
    ob["Výrobní revize"]="0.1.0.1"
    bpy.ops.wm.save_as_mainfile(filepath=str(BUILD/"model-vyrobni.blend"))
    bpy.ops.wm.stl_export(filepath=str(STL),export_selected_objects=True,global_scale=1000)
    for path in [HERE/"model.blend",BUILD/"model-vyrobni.blend"]:
        bpy.ops.wm.open_mainfile(filepath=str(path))
        assert len(bpy.context.scene.objects)==1
        assert audit(next(iter(bpy.context.scene.objects)))==audit0
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.stl_import(filepath=str(STL),global_scale=.001,use_mesh_validate=True)
    checked=audit(bpy.context.selected_objects[0])
    assert max(abs(a-b) for a,b in zip(checked["size_mm"],audit0["size_mm"]))<.002
    print("SOURCE AND STL",audit0,checked)
    assert abs(checked["volume_mm3"]-audit0["volume_mm3"])/audit0["volume_mm3"]<.0001
    before=hashlib.sha256(MAIN.read_bytes()).hexdigest()
    bpy.ops.wm.open_mainfile(filepath=str(MAIN))
    sensor=bpy.data.objects["Vložka X+ | vyjímatelný nosič"]
    plate=bpy.data.objects["Opora obuvi | pracovní deska 250 × 98"]
    shoe=bpy.data.objects["Obuv | orientační obálka"]
    heel=bpy.data.objects["Patní miska | boční vedení obuvi"]
    fpc=next(o for o in bpy.context.scene.objects if "FPC" in o.name and o.type=="MESH" and o.parent==sensor.parent)
    deps=bpy.context.evaluated_depsgraph_get()
    inv=sensor.matrix_world.inverted()
    def geom(ob):
        ev=ob.evaluated_get(deps)
        m=ev.to_mesh()
        m.calc_loop_triangles()
        vs=[list(1000*(inv@ev.matrix_world@v.co)) for v in m.vertices]
        fs=[tuple(t.vertices) for t in m.loop_triangles]
        ev.to_mesh_clear()
        return vs,fs
    local={key:geom(ob) for key,ob in dict(sensor=sensor,sole=plate,shoe=shoe,heel=heel,fpc=fpc).items()}
    # Match the back of the old sensor in plan. Set Z to its flat base to compare substitution.
    xh,yh,zh=-54,48,-42.6
    local["new"]=([[x+xh,y+yh,z+zh] for x,y,z in verts],faces)
    def bounds(p):
        return [[round(min(row[i] for row in p),3),round(max(row[i] for row in p),3)] for i in range(3)]
    extents={k:bounds(v) for k,(v,f) in local.items()}
    trees={k:BVHTree.FromPolygons(v,f) for k,(v,f) in local.items()}
    overlaps={k:bool(trees["new"].overlap(trees[k])) for k in local if k!="new"}
    report=dict(mesh=audit0,stl=checked,main_sha256=before,bounds=extents,intersections=overlaps,
                flex_object=fpc.name)
    assert before==hashlib.sha256(MAIN.read_bytes()).hexdigest()
    (HERE/"kontrola.json").write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
    (DEBUG/"zastavba-site.json").write_text(json.dumps(local),encoding="utf-8")
    print("VERIFIED",report)

run()
