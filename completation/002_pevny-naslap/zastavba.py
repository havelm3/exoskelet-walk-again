"""Vykreslení orientace a skutečného spoje v pracovní sestavě 0.6.0."""
import os,sys
from pathlib import Path
import bpy
from mathutils import Vector
OUT=Path(__file__).resolve().parent
TMP=Path(os.environ["EXO_002_QA"]);TMP.mkdir(exist_ok=True,parents=True)
fit=OUT.parents[1]/"case_study/patni-misky-eu47/0.6.0/pruchod-oznacenou-stenou.blend"
bpy.ops.wm.open_mainfile(filepath=str(fit));s=bpy.context.scene
for side,tag,sign in (("X+","47-prava",1),("X−","47-leva",-1)):
    stage=bpy.data.scenes.new("Zástavba "+side);stage.world=bpy.data.worlds.new("Podklad")
    root=s.objects["C47 "+side+" | pevná patní miska s boční stojinou"].parent.matrix_world.translation
    for ob in s.objects:
        if ob.type!="MESH" or ob.hide_viewport:continue
        n=ob.name
        anchor=n.startswith("C47 "+side+" |") and not any(k in n for k in ("měkká","řez","podešev","límec"))
        patch=n=="Šipka "+side+" | přechod u podešve a servisní okno"
        hardware=n.startswith(("FIT X− | " if sign<0 else "")+"Výsuvná lišta |") or n.startswith(("FIT X− | " if sign<0 else "")+"Kotník |") or n.startswith(("FIT X− | " if sign<0 else "")+"Pouzdro | vedení lišty")
        if not(anchor or patch or hardware):continue
        graph=bpy.context.evaluated_depsgraph_get();ev=ob.evaluated_get(graph);m=bpy.data.meshes.new_from_object(ev,depsgraph=graph)
        q=bpy.data.objects.new(n+" pohled",m);stage.collection.objects.link(q);q.matrix_world=ev.matrix_world.copy()
        q.color=(.03,.60,.45,1) if "miska s" in n else ((.69,.55,.31,1) if patch else (.31,.43,.50,1))
    data=bpy.data.cameras.new("Oko");cam=bpy.data.objects.new("Oko",data);stage.collection.objects.link(cam);stage.camera=cam
    data.type="ORTHO";data.clip_start=.001;stage.render.engine="BLENDER_WORKBENCH"
    shade=stage.display.shading;shade.color_type="OBJECT";shade.light="STUDIO";shade.show_cavity=True;shade.cavity_type="BOTH"
    shade.background_type="VIEWPORT";shade.background_color=(.11,.15,.17);stage.view_settings.view_transform="Standard";stage.display.render_aa="8"
    stage.render.resolution_x=1024;stage.render.resolution_y=635;stage.render.resolution_percentage=100
    for i,offset,direction,scale in ((0,(-.052,-.110,.022),(1.,-.53,.68),.405),(1,(-.022,-.025,-.002),(1.,-.56,.34),.185)):
        target=root+Vector((offset[0]*sign,*offset[1:]));cam.location=target+Vector((direction[0]*sign,*direction[1:]))
        cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler();data.ortho_scale=scale
        stage.render.filepath=str(TMP/(tag+"-"+str(i)+".png"));bpy.ops.render.render(write_still=True,scene=stage.name)
