"""V Blenderu vykreslit panely a odečíst průřez sítí. V Pythonu s Pillow sestavit list."""
from pathlib import Path
import os,tempfile,json
import numpy as np
OUT=Path(__file__).resolve().parent
TMP=Path(os.environ.get("EXO_NAHLED_TMP",tempfile.gettempdir()))/"exo-kotnik-040"
TMP.mkdir(exist_ok=True)
try:
    import bpy
except ImportError:
    from PIL import Image,ImageDraw,ImageFont
    dark="#233e49";bg="#edf2f1";colors=["#c9a363","#b7bfc1","#169795","#da9242","#4c5d64"]
    img=Image.new("RGB",(1440,1010),bg);d=ImageDraw.Draw(img)
    def font(n,b=False):return ImageFont.truetype("C:/Windows/Fonts/"+("segoeuib.ttf" if b else "segoeui.ttf"),n)
    d.text((25,15),"Přímá stojina na původní ose kotníku",font=font(39,True),fill=dark)
    d.text((27,74),"Patní misky EU 47    /    revize 0.4.0    /    pohled z vnější strany",font=font(21),fill=dark)
    for i,desc in enumerate(("0.3.0   ·   vidlice, příruba a dvojice M4","0.4.0   ·   oko přímo na konci stojiny","Demontáž   ·   čep ven, bota s nášlapem dolů")):
        x=24+(i%2)*707;y=123+(i//2)*424
        img.paste(Image.open(TMP/f"{i}.png").convert("RGB").resize((684,358)),(x,y))
        d.text((x+3,y+365),desc,font=font(21,True),fill=dark)
    x0=731;y0=547;w=684;h=358
    d.rounded_rectangle((x0,y0,x0+w,y0+h),radius=8,fill="#f8faf9",outline="#d5dddc",width=2)
    d.text((x0+16,y0+10),"Řez osou uloženého modelu",font=font(22,True),fill=dark)
    origin=(x0+256,y0+184);scale=13.0
    for name,color in zip(("lišta","vložka","oko","pouzdro","čep"),colors):
        seg=np.array(json.loads((TMP/"rez.json").read_text(encoding="utf-8"))[name])
        seg[:,:,0]=origin[0]+scale*seg[:,:,0];seg[:,:,1]=origin[1]-scale*seg[:,:,1]
        for row in range(y0+46,y0+h-32):
            y=row+.5;a,b=seg[:,0,:],seg[:,1,:]
            use=((a[:,1]<=y)&(y<b[:,1]))|((b[:,1]<=y)&(y<a[:,1]))
            aa,bb=a[use],b[use]
            xx=sorted(aa[:,0]+(bb[:,0]-aa[:,0])*(y-aa[:,1])/(bb[:,1]-aa[:,1]))
            for lo,hi in zip(xx[::2],xx[1::2]):
                lo=max(x0+3,lo);hi=min(x0+w-3,hi)
                if lo<=hi:d.line([(lo,row),(hi,row)],fill=color)
    def label(t,x,y,gx,gz):
        d.text((x0+x,y0+y),t,font=font(15,True),fill=dark)
        d.line([(x0+x+6,y0+y+19),(origin[0]+scale*gx,origin[1]-scale*gz)],fill=dark,width=1)
    label("Lišta",83,55,0,9);label("Vložka M6",32,205,-2.5,-4.8)
    label("Oko stojiny",434,65,7,9);label("Kluzné pouzdro",449,124,7.3,4.52)
    label("Osazený čep Ø8",449,218,10,-3)
    d.text((x0+17,y0+327),"Vlevo k botě                                        vpravo ven",font=font(16),fill=dark)
    d.text((x0+3,y0+365),"Čep se dotahuje do pevné vložky v liště.",font=font(21,True),fill=dark)
    d.text((26,969),"Pevnost jednostranného uložení a skutečné obutí vyžadují fyzické ověření.",font=font(17),fill=dark)
    img.save(OUT/"primy-kotnik-pred-po.png")
else:
    from mathutils import Vector
    for i in range(3):
        file=OUT.parent/"0.3.0"/"bota-a-bocni-uchyceni.blend" if i==0 else OUT/"primy-kotnik.blend"
        bpy.ops.wm.open_mainfile(filepath=str(file));s=bpy.context.scene
        if i==0:
            c=s.objects["Studie obuvi | varianta a řez"];c["Varianta"]=1;c["Řez obuvi"]=False
        else:
            c=s.objects["Přímý kotník | řez a demontáž"];c["Demontáž čepu"]=1. if i==2 else 0.
        c.update_tag();bpy.context.view_layer.update()
        stage=bpy.data.scenes.new("Detail");stage.world=bpy.data.worlds.new("Podklad")
        hinge=s.objects["Kotník X+ | osa pasivního kloubu"]
        for o in s.objects:
            n=o.name
            if not (n.startswith("Nike X+ |") or n.startswith("Přímo X+ |") or
                  n.startswith(("Výsuvná lišta |","Kotník | průběžný čep","Kotník | hlava čepu"))):continue
            if o.type!="MESH" or o.hide_viewport or (i==2 and ("bota" in n or "stélka" in n)):continue
            ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
            m=bpy.data.meshes.new_from_object(ev,depsgraph=bpy.context.evaluated_depsgraph_get())
            dupe=bpy.data.objects.new(n+" detail",m);stage.collection.objects.link(dupe)
            dupe.matrix_world=hinge.matrix_world.inverted()@ev.matrix_world;dupe.color=o.color
            if i==1:
                match=next((v for k,v in (("Výsuvná lišta","lišta"),("závitová vložka","vložka"),("miska se stojinou","oko"),
                          ("kluzné pouzdro","pouzdro"),("osazený čep","čep")) if k in n),None)
                if match:
                    if "section" not in globals():section={}
                    arr=np.array([list((dupe.matrix_world@v.co)*1000) for v in m.vertices]);m.calc_loop_triangles()
                    T=arr[np.array([list(t.vertices) for t in m.loop_triangles])];plane=.017;segments=[]
                    for t in T[(T[:,:,1].min(axis=1)<=plane)&(T[:,:,1].max(axis=1)>plane)]:
                        points=[]
                        for a,b in zip(t,np.roll(t,-1,axis=0)):
                            if a[1]<=plane<b[1] or b[1]<=plane<a[1]:
                                q=a+(b-a)*((plane-a[1])/(b[1]-a[1]));points.append([q[0],q[2]])
                        if len(points)==2:segments.append(points)
                    section[match]=segments
        if i==1:(TMP/"rez.json").write_text(json.dumps(section,ensure_ascii=False),encoding="utf-8")
        data=bpy.data.cameras.new("Oko");cam=bpy.data.objects.new("Oko",data);stage.collection.objects.link(cam);stage.camera=cam
        focus=Vector((.000,-.015,.004)) if i<2 else Vector((.006,-.013,-.024))
        cam.location=focus+Vector((1.,-.51,.29) if i<2 else (.61,-.95,.36));cam.rotation_euler=(focus-cam.location).to_track_quat("-Z","Y").to_euler()
        data.type="ORTHO";data.clip_start=.001;data.ortho_scale=.158 if i<2 else .235
        stage.render.engine="BLENDER_WORKBENCH";shade=stage.display.shading;shade.color_type="OBJECT";shade.light="STUDIO"
        shade.background_type="VIEWPORT";shade.background_color=(.055,.083,.101);shade.show_cavity=True;shade.cavity_type="BOTH"
        stage.display.render_aa="8";stage.view_settings.view_transform="Standard";stage.render.resolution_percentage=100
        stage.render.resolution_x=900;stage.render.resolution_y=472;stage.render.filepath=str(TMP/f"{i}.png")
        bpy.ops.render.render(write_still=True,scene=stage.name)
