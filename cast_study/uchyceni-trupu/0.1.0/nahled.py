import sys
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from sestavit import *
def run():
    bpy.ops.wm.open_mainfile(filepath=str(A/'sestava.blend'));sc=bpy.context.scene
    ct=sc.objects['006 | ovládání montáže']
    camera=bpy.data.cameras.new('Kamera');ob=bpy.data.objects.new('Pohled',camera);sc.collection.objects.link(ob);sc.camera=ob
    camera.type='ORTHO';camera.clip_start=.0001
    sc.render.engine='BLENDER_WORKBENCH';sc.display.shading.light='STUDIO';sc.display.shading.color_type='OBJECT';sc.display.shading.show_shadows=True
    sc.display.shading.show_cavity=True;sc.display.shading.cavity_type='WORLD';sc.render.film_transparent=True
    sc.render.resolution_x=950;sc.render.resolution_y=795;sc.render.resolution_percentage=100;sc.render.image_settings.color_mode='RGBA'
    for tag,direc,r,opens in [('predek',(.7,-1.7,.45),0,False),('zada',(-.8,1.8,.35),0,False),('rozpad',(.85,-1.9,.45),1,False),('servis',(.43,-1.6,.6),0,True)]:
        ct['Rozpad']=r
        for k in DEFAULTS:ct[k]=int(opens)
        ct.update_tag();bpy.context.view_layer.update()
        coords=np.vstack([geom(o)[0] for o in sc.objects if 'Artikl' in o])/1000
        eye=Vector(direc).normalized();rot=(-eye).to_track_quat('-Z','Y');M=np.array(rot.to_matrix())
        xy=coords@M;mid=center(xy)@M.T;ob.location=Vector(mid)+eye;ob.rotation_euler=rot.to_euler();camera.ortho_scale=max(np.ptp(xy[:,0]),np.ptp(xy[:,1])*950/795)*1.12
        sc.render.filepath=str(D/'.pracovni'/(tag+'.png'));bpy.ops.render.render(write_still=True)
if __name__=='__main__':run()
