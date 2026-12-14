"""Reopen the original 001 model, measure both seats and render an axial view per fork."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import math
import subprocess
import sys

import bpy
import numpy as np
from mathutils import Vector

folder = Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(folder / 'sestava-artiklu.blend'))
scene = bpy.context.scene
control = next(obj for obj in scene.objects if 'Rozpad' in obj)
assert control['Rozpad'] == 0
graph = bpy.context.evaluated_depsgraph_get()

def points(obj):
    return 1000 * np.array([obj.matrix_world @ vertex.co for vertex in obj.data.vertices],dtype=float)

def ring_level(vertices, radii, target):
    values = vertices[np.abs(radii - target) < .003, 0]
    assert len(values) > 5
    return np.unique(values.round(3))

def display_material(name,color):
    material=bpy.data.materials.new(name)
    material.diffuse_color=color
    return material

# These temporary render materials leave all source meshes and the saved assembly untouched.
for obj in scene.objects:
    if obj.type=='MESH':
        obj.data.materials.clear()
        obj.data.materials.append(display_material(obj.name,obj.color))
        for polygon in obj.data.polygons:
            polygon.material_index=0

result = {}
views = {}
for sign, side in [(1, 'X+'),(-1, 'X−')]:
    fork = next(obj for obj in scene.objects if obj.get('Artikl') == '003' and side in obj.name)
    fork_points = points(fork)
    centers = []
    for screw in [obj for obj in scene.objects if obj.get('Artikl') == '006' and side in obj.name]:
        assert screw.visible_get() and not screw.hide_render
        v = points(screw)
        center = (v.max(0) + v.min(0)) / 2
        centers.append(center)
        screw_radius = np.linalg.norm(v[:,1:] - center[1:], axis=1)
        fork_radius = np.linalg.norm(fork_points[:,1:] - center[1:], axis=1)
        throat = max(sign * ring_level(fork_points, fork_radius, 2.18))
        mouth = throat + 2.24
        assert np.min(np.abs(sign*ring_level(fork_points, fork_radius, 4.42) - mouth)) < .003
        crown = max(sign * ring_level(v,screw_radius,3.98))
        base = max(sign * ring_level(v,screw_radius,2.00))
        assert abs(crown-base-1.98)<.003
        assert abs(throat-2.18-(crown-3.98))<.003
        # Test eight spots on the annulus surrounding the hex socket, with the whole model visible.
        hits = 0
        for n in range(8):
            angle = 2*math.pi*n/8
            start = Vector((sign*.60,(center[1]+2.65*math.cos(angle))/1000,(center[2]+2.65*math.sin(angle))/1000))
            found,hit,normal,idx,first,world = scene.ray_cast(graph,start,Vector((-sign,0,0)),distance=1.2)
            assert found and first==screw and abs(sign*hit.x*1000-crown)<.004,(side,screw.name,first)
            hits+=1
        result[screw.name]={'hloubka_cela_pod_ustim_mm':round(mouth-crown,3),'prekryv_kuzelu_polomer_od_do_mm':[2.18,3.98],'radialni_rozdil_jmenovitych_kuzelu_mm':round((throat-2.18)-(crown-3.98),3),'pocet_prime_viditelnych_bodu_zvenci':hits,'stred_osy_YZ_mm':center[1:].round(3).tolist()}
        screw.data.materials[0].diffuse_color=(.90,.58,.20,1)
        screw.data.materials.append(display_material('Dutina imbusu • zvýraznění',(.22,.15,.07,1)))
        for polygon in screw.data.polygons:
            vertices=polygon.vertices[:]
            if max(screw_radius[list(vertices)])<1.6:
                polygon.material_index=1
    assert len(centers)==2
    assert abs(np.linalg.norm(centers[0][1:]-centers[1][1:])-12)<.003
    views[side]=(sign,np.mean(centers,axis=0))
assert len(result)==4
(folder/'kontrola-art006.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')

camera=bpy.data.cameras.new('Čelní pohled')
eye=bpy.data.objects.new('Čelní pohled',camera)
scene.collection.objects.link(eye)
scene.camera=eye
camera.type='ORTHO'
camera.ortho_scale=.045
camera.clip_start=.0001
scene.render.engine='BLENDER_WORKBENCH'
shading=scene.display.shading
shading.light='STUDIO'
shading.color_type='MATERIAL'
shading.show_cavity=True
shading.cavity_type='BOTH'
shading.show_shadows=False
scene.render.film_transparent=True
scene.render.resolution_x=850
scene.render.resolution_y=690
scene.render.resolution_percentage=100
with TemporaryDirectory(dir=folder) as work:
    for sub,(side,(sg,c)) in enumerate(views.items()):
        center = Vector((c[0],c[1],c[2]+4))/1000
        eye.location=center+Vector((sg*.24,0,0))
        eye.rotation_euler=Vector((-sg,0,0)).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath=str(Path(work)/f'{sub}.png')
        bpy.ops.render.render(write_still=True)
    # Pass any system Python with Pillow after Blender's -- separator.
    if '--' in sys.argv:
        python = sys.argv[sys.argv.index('--')+1]
    else:
        python = 'python'
    subprocess.run([python,str(folder/'popsat-detail-art006.py'),work],check=True)
