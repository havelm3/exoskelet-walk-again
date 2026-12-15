import bpy,sys,numpy as np
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent));sys.dont_write_bytecode=True
from rozdelit import D,FILES,id_,side
def render():
    tmp=D/'.pracovni';tmp.mkdir(exist_ok=True)
    for k,path in FILES.items():
        bpy.ops.wm.open_mainfile(filepath=str(path));s=bpy.context.scene
        camera=bpy.data.cameras.new('Náhled');ob=bpy.data.objects.new('Pohled',camera);s.collection.objects.link(ob);s.camera=ob
        camera.type='ORTHO';camera.clip_start=.0001
        s.render.engine='BLENDER_WORKBENCH';s.display.shading.light='STUDIO';s.display.shading.color_type='OBJECT';s.display.shading.show_shadows=True;s.display.shading.show_cavity=True;s.display.shading.cavity_type='WORLD';s.render.film_transparent=True
        s.render.resolution_x=850;s.render.resolution_y=600;s.render.resolution_percentage=100;s.render.image_settings.color_mode='RGBA'
        meshes=[o for o in s.objects if o.type=='MESH'];ctl=next(o for o in s.objects if 'Rozpad' in o)
        for tag,r in [('obe',0),('prava',0),('detail',1.)]:
            ctl['Rozpad']=r;ctl.update_tag();bpy.context.view_layer.update()
            shown=[o for o in meshes if tag=='obe' or side(o)=='X+'];v=[]
            for o in meshes:
                o.hide_render=o not in shown
                if o in shown:v.extend([o.matrix_world@Vector(b) for b in o.bound_box])
                if id_(o) in ('016','017','022'):o.color=(.91,.54,.27,1)
                if id_(o) in ('014','015'):o.color=(.14,.47,.47,1)
            p=np.array(v);eye=Vector((.45 if tag=='obe' else .83,-1.7,.58 if k=='002' else 1.12)).normalized();rot=(-eye).to_track_quat('-Z','Y')
            center=(p.min(0)+p.max(0))/2;uv=(p-center)@np.array(rot.to_matrix());center+=np.array(rot.to_matrix())@((uv.min(0)+uv.max(0))/2)
            ob.location=Vector(center)+eye;ob.rotation_euler=rot.to_euler();camera.ortho_scale=max(np.ptp(uv[:,0]),np.ptp(uv[:,1])*850/600)*1.12
            s.render.filepath=str(tmp/(k+'-'+tag+'.png'));bpy.ops.render.render(write_still=True)
if __name__=='__main__':render()
