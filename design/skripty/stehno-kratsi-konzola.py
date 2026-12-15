"""Studie kratší horní distanční konzoly na poslední geometrii esíčka."""
from pathlib import Path
from runpy import run_path
from math import cos,sin,tau

import bpy

DIR=Path(__file__).resolve().parent.parent
UPPER_INSET_MM=18
OUT=DIR/"archiv/stehno-kratsi-konzola.blend"


def add_envelopes():
    scene=bpy.context.scene
    collection=bpy.data.collections.new("Studie X+ | kontrolní obálky s výstelkou")
    scene.collection.children.link(collection)
    # Six mm are included in each transverse semi-axis. The thigh stations
    # are anchored on the existing cuffs, the pelvis is a layout assumption.
    cases=(
        ("Stehno","Kyčel IKO | pohyb",
         [(551,109,1,39,45),(585,106.33,4.19,44,49),(650,101.19,9.32,51.5,55),
          (715,96.05,14.44,59,61),(755,94,17,65,68),(785,96,19,68,71)]),
        ("Pánev","Kyčel IKO | pevná osa",
         [(785,0,22,153,67),(805,0,24,172,78),(835,0,28,185,88),
          (880,0,31,190,92),(925,0,33,188,89)]))
    for label,parent,rows in cases:
        verts=[((cx+rx*cos(i*tau/96))/1000,(cy+ry*sin(i*tau/96))/1000,z/1000)
               for z,cx,cy,rx,ry in rows for i in range(96)]
        faces=[tuple(range(95,-1,-1))]
        for row in range(len(rows)-1):
            for i in range(96):
                j=(i+1)%96
                faces.append((96*row+i,96*row+j,96*(row+1)+j,96*(row+1)+i))
        faces.append(tuple(range(len(verts)-96,len(verts))))
        mesh=bpy.data.meshes.new(label+" | odhad těla s výstelkou")
        mesh.from_pydata(verts,[],faces);mesh.update()
        obj=bpy.data.objects.new("Kontrolní obálka | "+label,mesh)
        collection.objects.link(obj)
        obj.parent=scene.objects[parent]
        obj.matrix_parent_inverse=obj.parent.matrix_world.inverted()
        obj.display_type="WIRE";obj.hide_render=True;obj.hide_set(True)
        obj["Přídavek výstelky [mm]"]=6
        obj["Podklad"]="Odhad pro kontrolu zástavby v CAD, bez skenu osoby."

def build_approved(build,output_path,scene_name,upper_strap_angle=0,with_mannequin=False):
    sagittal_y=run_path(str(DIR/"skripty/stehno-esicko.py"))["sagittal_y"]
    build(save=False,output_path=output_path,thigh_y=sagittal_y,upper_inset=UPPER_INSET_MM,
          upper_strap_angle=upper_strap_angle)
    add_envelopes()
    if with_mannequin:
        run_path(str(DIR/"skripty/figurina.py"))["install"]()
    bpy.context.scene.name=scene_name
    bpy.ops.wm.save_as_mainfile(filepath=str(output_path))


if __name__=="__main__":
    build_approved(run_path(str(DIR/"skripty/osazena-strana.py"))["build"],OUT,"Studie | kratší horní stehenní konzola")
