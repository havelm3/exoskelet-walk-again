"""Blender vykreslí plnou botu a řez. Python s Pillow doplní příčné řezy přímo ze sítí."""
import json,os,tempfile
from pathlib import Path
OUT=Path(__file__).resolve().parent
TMP=Path(os.environ.get("EXO_NAHLED_TMP",tempfile.gettempdir()))/"exo-bota-030"
TMP.mkdir(exist_ok=True)
try:
    import bpy
except ImportError:
    from PIL import Image,ImageDraw,ImageFont
    import numpy as np
    img=Image.new("RGB",(1460,1134),"#eef2f1");d=ImageDraw.Draw(img)
    dark="#233e49";blue="#386486";teal="#078a87";orange="#de6e28";grey="#b3bfbe"
    def font(n,b=False):return ImageFont.truetype("C:/Windows/Fonts/"+("segoeuib.ttf" if b else "segoeui.ttf"),n)
    d.text((25,14),"Boční stojina v obuvi · dvě možné trasy",font=font(37,True),fill=dark)
    d.text((27,68),"Pár z dodaného STL, pracovní vnější délka 340 mm. Rozměry fyzické boty dosud chybějí.",font=font(22),fill=dark)
    for i,desc in enumerate(("Celá bota s vnitřní trasou přes límec","Řez stejné boty s průchodem boční stěnou")):
        x=24+i*718;img.paste(Image.open(TMP/f"{i}.png").convert("RGB").resize((695,292)),(x,112))
        d.text((x+3,407),desc,font=font(20,True),fill=dark)
    M=json.loads((OUT/"rez-pro-nahled.json").read_text(encoding="utf-8"))
    d.text((27,459),"Příčný řez 28 mm před osou kotníku",font=font(28,True),fill=dark)
    d.text((27,500),"Pohled od špičky. Výřez zachycuje vnější polovinu boty. Barevné plochy jsou řezy skutečnými sítěmi.",font=font(18),fill=dark)
    panels=[("A","Přes límec",teal,"STL"),("B","Skrz boční stěnu",orange,"STL_otvor")]
    for i,(tag,title,color,shoe) in enumerate(panels):
        x0=24+718*i;y0=538;w=695;h=443
        d.rounded_rectangle((x0,y0,x0+w,y0+h),radius=10,fill="#f9faf9",outline="#d5dddc",width=2)
        d.text((x0+16,y0+8),tag+"    "+title,font=font(24,True),fill=color)
        scale=4.05;origin=(x0+405,y0+230)
        def xy(q):return (origin[0]+q[0]*scale,origin[1]-q[1]*scale)
        def fill(name,c):
            arr=np.array(M[name]);segs=np.empty_like(arr)
            for j in (0,1):
                segs[:,j,0]=origin[0]+scale*arr[:,j,0];segs[:,j,1]=origin[1]-scale*arr[:,j,1]
            for row in range(y0+51,y0+h-9):
                y=row+.5
                a,b=segs[:,0,:],segs[:,1,:]
                use=((a[:,1]<=y)&(y<b[:,1]))|((b[:,1]<=y)&(y<a[:,1]))
                aa,bb=a[use],b[use]
                xx=sorted(aa[:,0]+(bb[:,0]-aa[:,0])*(y-aa[:,1])/(bb[:,1]-aa[:,1]))
                for lo,hi in zip(xx[::2],xx[1::2]):
                    lo=max(x0+3,lo);hi=min(x0+w-3,hi)
                    if lo<=hi:d.line([(lo,row),(hi,row)],fill=c)
        fill(shoe,grey);fill("společná nosná miska","#748a51")
        fill("stojina "+tag,color);fill("společná závitová příruba","#79818a");fill("vnější nosná vidlice",blue)
        def label(t,p,q):
            d.text((x0+p[0],y0+p[1]),t,font=font(16,True),fill=dark)
            d.line([(x0+p[0]+2,y0+p[1]+22),xy(q)],fill=dark,width=1)
        if tag=="A":label("Nad límcem",(338,57),(-15,36));label("Vnitřní větev",(40,170),(-33,-6))
        else:label("Boční okno",(457,279),(-15,-25.5));label("Vnitřek boty",(38,169),(-49,-14))
        ax,ay=x0+563,y0+408;d.line([(ax,ay),(ax+scale*20,ay)],fill=dark,width=3)
        d.text((ax+15,ay-23),"20 mm",font=font(14),fill=dark)
    d.text((37,1000),"Šedá – materiál objemu STL      Zelená – nosná miska      Modrá – kotníková vidlice",font=font(19),fill=dark)
    d.text((37,1043),"Čelní připojení v obou návrzích sedí 15 mm vně původní polohy. Konkrétní střih a chování při zatížení",font=font(18),fill=dark)
    d.text((37,1071),"vyžadují kontrolu na skutečné botě. V přednoží je dodané STL ve středním řezu vyplněné.",font=font(18),fill=dark)
    img.save(OUT/"porovnani-tras.png")
else:
    from mathutils import Vector
    bpy.ops.wm.open_mainfile(filepath=str(OUT/"bota-a-bocni-uchyceni.blend"));s=bpy.context.scene
    ctrl=s.objects["Studie obuvi | varianta a řez"]
    for i in (0,1):
        ctrl["Varianta"]=1+i;ctrl["Řez obuvi"]=bool(i);ctrl.update_tag();bpy.context.view_layer.update()
        stage=bpy.data.scenes.new("Řez obuví");stage.world=bpy.data.worlds.new("Podklad")
        for o in s.objects:
            if not (o.name.startswith("Nike X+ |") or o.name in ("C47 X+ | vyjímatelná měkká stélka",
                            "Výsuvná lišta | 5 děr a oko kotníku","Kotník | průběžný čep Ø8","Kotník | hlava čepu")):continue
            if o.hide_viewport or o.type!="MESH" or (i and ("stélka" in o.name or "společná nosná miska" in o.name)):continue
            dep=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dep)
            m=bpy.data.meshes.new_from_object(ev,depsgraph=dep);dupe=bpy.data.objects.new(o.name+" náhled",m)
            stage.collection.objects.link(dupe);h=s.objects["Kotník X+ | osa pasivního kloubu"]
            dupe.matrix_world=h.matrix_world.inverted()@ev.matrix_world;dupe.color=o.color
        camdata=bpy.data.cameras.new("Oko");cam=bpy.data.objects.new("Oko",camdata);stage.collection.objects.link(cam);stage.camera=cam
        focus=Vector((-.043,-.104,-.011)) if i==0 else Vector((-.040,-.009,-.018))
        eye=(.92,-.42,.39) if i==0 else (.35,-1.,.34)
        cam.location=focus+Vector(eye);cam.rotation_euler=(focus-cam.location).to_track_quat("-Z","Y").to_euler()
        camdata.type="ORTHO";camdata.ortho_scale=.575 if i==0 else .355;camdata.clip_start=.001
        stage.render.engine="BLENDER_WORKBENCH";shade=stage.display.shading;shade.color_type="OBJECT";shade.light="STUDIO"
        shade.background_type="VIEWPORT";shade.background_color=(.055,.083,.101);shade.show_cavity=True;shade.cavity_type="BOTH"
        stage.display.render_aa="8";stage.view_settings.view_transform="Standard";stage.render.resolution_percentage=100
        stage.render.resolution_x=960;stage.render.resolution_y=403
        stage.render.filepath=str(TMP/f"{i}.png");bpy.ops.render.render(write_still=True,scene=stage.name)
