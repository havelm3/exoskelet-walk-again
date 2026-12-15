"""Two matched views of the reopened assembly and a measured transverse section."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector
import numpy as np
OUT=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(OUT/'sedlo-pod-cepem.blend'))
s=bpy.context.scene;c=s.objects['Studie | nosné sedlo a obuv'];h=s.objects['X+ | osa Kotník']
a=np.asarray(h.matrix_world.translation)*1000
cam=bpy.data.cameras.new('Studijní kamera');camera=bpy.data.objects.new('Kamera',cam);s.collection.objects.link(camera);s.camera=camera
cam.type='ORTHO';cam.ortho_scale=.145
direction=Vector((.85,-.44,.14));center=h.matrix_world.translation+Vector((-.006,-.013,-.009));camera.location=center+direction;camera.rotation_euler=(-direction).to_track_quat('-Z','Y').to_euler()
s.render.engine='BLENDER_WORKBENCH';s.display.shading.color_type='OBJECT';s.display.shading.light='STUDIO';s.display.shading.show_shadows=True;s.display.shading.show_cavity=True;s.display.shading.cavity_type='WORLD';s.render.film_transparent=True
s.render.resolution_x=750;s.render.resolution_y=650;s.render.resolution_percentage=100;s.render.image_settings.color_mode='RGBA'
gear=['Výsuvná lišta','Kotník | průběžný','Kotník | hlava čepu','Kotník | opěrná hlava']
for o in s.objects:
    if o.type!='MESH':continue
    keep=o.name.startswith(('S07 X+ |','C47 X+ |',*gear))
    # Workbench respects render visibility. Disable all display drivers for this temporary render.
    for prop in ('hide_render','hide_viewport'):
        o.driver_remove(prop)
        setattr(o,prop,not keep)
    if 'miska' in o.name:o.color=(.84,.53,.20,1)
    if 'vidlice' in o.name:o.color=(.18,.39,.55,1)
    if 'stélka' in o.name:o.color=(.29,.50,.44,1)
for mode in (0,1):
    for o in s.objects:
        if o.name.startswith(('C47 X+ |','S07 X+ |')) and 'stélka' not in o.name:
            o.hide_render=o.hide_viewport=(o.name.startswith('S07') != bool(mode))
    bpy.context.view_layer.update();s.render.filepath=str(OUT/f'.pohled-{mode}.png');bpy.ops.render.render(write_still=True)
draw={}
for title,n in (('miska','S07 X+ | nosná miska se spodním sedlem'),('vidlice','S07 X+ | dvoulícní vidlice'),('lišta','Výsuvná lišta | 5 děr a oko kotníku'),('čep','Kotník | průběžný čep Ø8'),('výstelka','C47 X+ | vyjímatelná měkká stélka')):
    o=s.objects[n];m=o.data;m.calc_loop_triangles();P=np.asarray(o.parent.matrix_world @ o.matrix_basis);v=(np.array([v.co[:] for v in m.vertices])@P[:3,:3].T+P[:3,3])*1000-a
    seg=[];yy=.017
    for tri in m.loop_triangles:
        vv=v[list(tri.vertices)];cross=[]
        for p,q in zip(vv,np.roll(vv,1,axis=0)):
            if (p[1]<=yy<q[1]) or (q[1]<=yy<p[1]):
                pt=p+(yy-p[1])/(q[1]-p[1])*(q-p);cross.append(pt[[0,2]].tolist())
        if len(cross)==2:seg.append(cross)
    draw[title]=seg
(OUT/'.rez.json').write_text(json.dumps(draw),encoding='utf8')
