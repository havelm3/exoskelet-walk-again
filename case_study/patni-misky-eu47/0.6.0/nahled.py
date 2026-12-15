"""Blender vykreslí otevřenou zkušební bočnici, Pillow doplní příčné řezy."""
from pathlib import Path
import os,tempfile,json
import numpy as np
OUT=Path(__file__).resolve().parent
RENDER=Path(os.environ.get("EXO_NAHLED_TMP",tempfile.gettempdir()))/"exo-stena-060.png"
try:
    import bpy
except ImportError:
    from PIL import Image,ImageDraw,ImageFont
    data=json.loads((OUT/"rez.json").read_text(encoding="utf-8"))
    bg="#edf2ef";ink="#173a45";faint="#647e86";red="#ad3b38";green="#008a80";gold="#c59658";blue="#4d7097"
    page=Image.new("RGB",(1450,1020),bg);d=ImageDraw.Draw(page)
    def text(x,y,t,n=19,c=ink,b=False):
        d.text((x,y),t,font=ImageFont.truetype("C:/Windows/Fonts/"+("segoeuib.ttf" if b else "segoeui.ttf"),n),fill=c)
    text(32,18,"Průchod v místě červené šipky",38,b=True)
    text(34,77,"Příčný řez pravou patou, 88 mm před zadním okrajem obuvi. Stejná nášlapka a vidlice z revize 0.2.0.",20)
    def card(x,y,w,h):d.rounded_rectangle((x,y,x+w,y+h),radius=10,fill="#fafbf8",outline="#d5ddda",width=2)
    card(24,128,438,546);card(485,128,458,546);card(965,128,460,546)
    text(40,143,"Která čára je stěna?",24,b=True)
    im=Image.open(OUT/"oznacena-stena.png").convert("RGB")
    crop=im.crop((86,91,307,513));crop.thumbnail((240,356))
    page.paste(crop,(114,199))
    text(43,570,"Šipka označuje přidanou levou křivku.",16,b=True)
    text(43,599,"Pravá šedá pochází ze skenu boty.",16,faint)
    text(43,627,"Přerušovaná oranžová odhaduje vnitřek.",16,faint)
    text(505,143,"Celá stěna posunutá dovnitř",22,b=True)
    text(985,143,"Přechod a servisní otvor",22,b=True)
    def xy(x0,x,z):return (x0+(x+49)*4.3,626-(z-23)*4.3)
    def fill(segs,ref,col,box):
        if not segs:return
        v=np.asarray([[(xy(ref,*p)) for p in pair] for pair in segs]);a,b=v[:,0],v[:,1]
        for i in range(box[1],box[3]):
            y=i+.5;k=((a[:,1]<=y)&(y<b[:,1]))|((b[:,1]<=y)&(y<a[:,1]))
            aa,bb=a[k],b[k]
            sx=sorted(aa[:,0]+(bb[:,0]-aa[:,0])*(y-aa[:,1])/(bb[:,1]-aa[:,1]))
            for u,w in zip(sx[::2],sx[1::2]):
                u=max(u,box[0]);w=min(w,box[2])
                if u<=w:d.line([(u,i),(w,i)],fill=col,width=1)
    for ref,kind in ((535,"nakres"),(1015,"prechod")):
        box=(ref-28,215,ref+383,633)
        prof=np.array(data[kind]);base=np.array(data["nakres"])+[16.7,0]
        d.line([xy(ref,*p) for p in base],fill="#bac5c7",width=2)
        if kind=="nakres":
            poly=[xy(ref,*q) for q in prof]+[xy(ref,x-5,z) for x,z in prof[::-1]]
            d.polygon(poly,fill="#e8cdb7");d.line([xy(ref,*p) for p in prof],fill=red,width=3)
        else:
            fill(data["skutecny_rez_oknem"],ref,gold,box)
            for x,z in prof[::13]:
                if 46<z<99:
                    u,w=xy(ref,x,z);d.ellipse((u-1,w-1,u+1,w+1),fill=gold)
        for name,segs in data["skutecne_dily"].items():
            fill(segs,ref,green if "miska" in name else blue,box)
        if kind=="nakres":
            for z0,z1 in ((45.55,47.25),(65.55,70.95)):
                for x,z in prof[(prof[:,1]>=z0)&(prof[:,1]<=z1)]:
                    u,w=xy(ref,x,z);d.ellipse((u-2,w-2,u+2,w+2),fill=red)
            text(ref+170,523,"Kořen stojiny",15,red,True);text(ref+170,548,"protíná stěnu.",15,red,True)
            d.line([(ref+170,542),xy(ref,-24,46.6)],fill=red,width=1)
        else:
            text(ref+163,450,"Volný průchod",15,green,True);text(ref+163,473,"stojiny",15,green,True)
            d.line([(ref+162,469),xy(ref,-22,61)],fill=green,width=1)
            text(ref+145,558,"Podešev zůstává široká.",15,faint)
    text(501,635,"Červené body jsou průniky na zakresleném líci.",15,red)
    text(982,635,"Tečky značí odstraněnou část obálky bočnice.",15,faint)
    card(24,694,1401,300)
    render=Image.open(RENDER).convert("RGB");render.thumbnail((550,261));page.paste(render,(42,714))
    text(620,710,"Stejný spoj na obou nohách",25,b=True)
    text(620,759,"Zelená je původní nášlapka se stojinou. Modrá je odnímatelná vidlice.",17)
    text(620,797,"Okno 55 × 53 mm v pracovní bočnici umožňuje boční vysunutí spoje.",17)
    text(620,835,"Ve spodní části výřezu se profil vrací k původní šířce podešve.",17)
    text(620,890,"Rozměr okna platí pro místní CAD model a předpokládanou 5mm vrstvu.",16,faint)
    text(620,924,"Vnitřní tvar skutečné boty, švy, podšívku a průchod límcem je třeba změřit.",16,faint)
    page.save(OUT/"pruchod-v-rezu.png")
else:
    from mathutils import Vector
    bpy.ops.wm.open_mainfile(filepath=str(OUT/"pruchod-oznacenou-stenou.blend"));s=bpy.context.scene
    root=s.objects["Bota X+ | soustava vnější podešve"];stage=bpy.data.scenes.new("Detail");stage.world=bpy.data.worlds.new("Podklad")
    for ob in s.objects:
        if not (ob.name.startswith(("C47 X+ |","Výsuvná lišta |","Kotník | průběžný čep","Kotník | hlava čepu")) or ob.name=="Šipka X+ | přechod u podešve a servisní okno"):continue
        if ob.type!="MESH" or ob.hide_viewport:continue
        graph=bpy.context.evaluated_depsgraph_get();ev=ob.evaluated_get(graph);m=bpy.data.meshes.new_from_object(ev,depsgraph=graph)
        dupe=bpy.data.objects.new(ob.name+" pohled",m);stage.collection.objects.link(dupe);dupe.matrix_world=root.matrix_world.inverted()@ev.matrix_world;dupe.color=ob.color
        if "miska s" in ob.name:dupe.color=(.03,.46,.39,1)
    cam_data=bpy.data.cameras.new("Oko");cam=bpy.data.objects.new("Oko",cam_data);stage.collection.objects.link(cam);stage.camera=cam
    target=Vector((-.024,-.020,.070));cam.location=target+Vector((1.,-.58,.37));cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler()
    cam_data.type="ORTHO";cam_data.ortho_scale=.205;cam_data.clip_start=.001
    stage.render.engine="BLENDER_WORKBENCH";shade=stage.display.shading;shade.color_type="OBJECT";shade.light="STUDIO";shade.show_cavity=True
    shade.background_type="VIEWPORT";shade.background_color=(.055,.083,.101);stage.view_settings.view_transform="Standard";stage.display.render_aa="8"
    stage.render.resolution_x=925;stage.render.resolution_y=480;stage.render.resolution_percentage=100;stage.render.filepath=str(RENDER)
    bpy.ops.render.render(write_still=True,scene=stage.name)
