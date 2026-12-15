"""Two matched sagittal projections of the right personal shank and a local cutaway-free close-up."""
from pathlib import Path
import bpy
from mathutils import Vector
import numpy as np
OUT=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(OUT/'prima-holen-p001.blend'));source=bpy.context.scene
ctrl=source.objects['Studie | přímá holeň a index'];ctrl['Index výšky']=2;ctrl['Obuv']=0
for mode in (0,1):
    bpy.context.window.scene=source;ctrl['Varianta']=mode;ctrl.update_tag();bpy.context.view_layer.update()
    props=[]
    for o in source.objects:
        if o.type!='MESH' or not o.visible_get() or 'X−' in o.name or o.name.startswith('Obuv'):continue
        pos=o.matrix_world;v=np.array([pos@Vector(c) for c in o.bound_box]);x,y,z=np.mean(v,axis=0)
        if x<.030 or z>.55:continue
        if o.name.startswith('Kyčel'):continue
        if ('bérec' in o.name or 'Lýtko' in o.name or 'Pod kolenem' in o.name or 'lýtka' in o.name) and not any(k in o.name for k in ('nosník','kost')):color=(.42,.51,.51,1)
        elif 'Holenní spojka' in o.name or 'holenní kost' in o.name or 'Výsuvná lišta' in o.name:color=(.92,.47,.12,1)
        elif 'vidlice' in o.name or 'Pouzdro' in o.name:color=(.18,.40,.53,1)
        elif 'miska' in o.name:color=(.52,.62,.56,1)
        else:color=tuple(o.color)
        props.append((o.data,o.name,pos.copy(),color))
    scene=bpy.data.scenes.new('Obraz '+str(mode));bpy.context.window.scene=scene
    for data,n,m,col in props:
        ob=bpy.data.objects.new(n+' obraz',data);scene.collection.objects.link(ob);ob.matrix_world=m;ob.color=col
    lens=bpy.data.cameras.new('Kamera');cam=bpy.data.objects.new('Kamera',lens);scene.collection.objects.link(cam);scene.camera=cam;lens.type='ORTHO'
    scene.render.engine='BLENDER_WORKBENCH';scene.display.shading.color_type='OBJECT';scene.display.shading.light='STUDIO';scene.display.shading.show_shadows=True;scene.display.shading.show_cavity=True;scene.display.shading.cavity_type='WORLD';scene.render.film_transparent=True
    for detail in (0,1):
        tar=Vector((.21,-.076,.293)) if not detail else Vector((.21,-.025,.112))
        eye=Vector((1,0,0)) if not detail else Vector((1,-.38,.13))
        cam.location=tar+eye;cam.rotation_euler=(-eye).to_track_quat('-Z','Y').to_euler()
        lens.ortho_scale=.55 if not detail else .17
        scene.render.resolution_x=510 if not detail else 720;scene.render.resolution_y=720 if not detail else 430;scene.render.resolution_percentage=100
        scene.render.filepath=str(OUT/f'.s08-{mode}-{detail}.png');bpy.ops.render.render(write_still=True)
