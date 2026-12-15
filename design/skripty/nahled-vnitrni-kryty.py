"""Mediální pohled na oblasti dorazů. Řez ilustrace skrývá protilehlou nohu a vzdálené díly."""
from pathlib import Path
import tempfile
import bpy
from mathutils import Vector
s=bpy.context.scene;c=s.objects["Sestava | ovládání obou nohou"]
d=bpy.data.cameras.new("Kamera");cam=bpy.data.objects.new("Kamera",d);s.collection.objects.link(cam);s.camera=cam
s.render.engine="BLENDER_WORKBENCH";sh=s.display.shading;sh.light="STUDIO";sh.color_type="OBJECT";sh.show_cavity=True;sh.cavity_type="WORLD";sh.show_shadows=True
sh.background_type="WORLD";s.world.color=(.105,.13,.15);d.type="ORTHO"
s.render.resolution_x=510;s.render.resolution_y=480;s.render.resolution_percentage=100;s.display.render_aa="8"
for o in s.objects:
    if o.hide_get() or "FIT X−" in o.name or o.name.startswith(("FIT pánev","Pánev","Figurína","Postroj","Kazeta","Pack","DC |","Nosič |","Dok |")):o.hide_render=True
c["Kyčel ručně °"]=27.;c["Koleno ručně °"]=55.;c.update_tag();bpy.context.view_layer.update()
for i in range(4):
    j="Kyčel" if i<2 else "Koleno";c["Sejmout vnitřní kryty"]=not bool(i%2);c.update_tag();bpy.context.view_layer.update()
    ax=s.objects[j+" IKO | pevná osa"];target=ax.matrix_world.translation.copy()
    cam.location=target+Vector((-.38,.05,.035));cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler()
    # Clip at 0.30 m from camera to expose X+ medial face behind the other leg.
    d.clip_start=.318;d.clip_end=.66;d.ortho_scale=.20
    s.render.filepath=str(Path(tempfile.gettempdir())/f"bat-kryt-{i}.png");bpy.ops.render.render(write_still=True)
