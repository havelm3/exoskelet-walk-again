"""V Blenderu sestavovací pohled. V běžném Pythonu s Pillow výřezy z měření obou sítí."""
import os,tempfile,json
from pathlib import Path
import numpy as np
OUT=Path(__file__).resolve().parent
TMP=Path(os.environ.get("EXO_NAHLED_TMP",tempfile.gettempdir()))/"exo-usazeni-050"
TMP.mkdir(exist_ok=True)
try:
    import bpy
except ImportError:
    from PIL import Image,ImageDraw,ImageFont
    data=json.loads((OUT/"rez-pro-nahled.json").read_text(encoding="utf-8"))
    report=json.loads((OUT/"mereni.json").read_text(encoding="utf-8"))["sides"]["X+"]
    W,H=1490,1190;bg="#eff3f2";fg="#213d48";grey="#738993";teal="#078a85";ochre="#c1792d";blue="#466e97";red="#a34c49"
    page=Image.new("RGB",(W,H),bg);d=ImageDraw.Draw(page)
    def font(n,b=False):return ImageFont.truetype("C:/Windows/Fonts/"+("segoeuib.ttf" if b else "segoeui.ttf"),n)
    def text(x,y,t,sz=17,col=fg,b=False):d.text((x,y),t,font=font(sz,b),fill=col)
    def line(points,col,width=2):d.line(points,fill=col,width=width)
    def dash(points,col,width=2,step=9):
        length=0.
        for a,b in zip(points,points[1:]):
            a,b=np.array(a,dtype=float),np.array(b,dtype=float);seg=float(np.linalg.norm(b-a))
            if seg<.001:continue
            u=0.
            while u<seg:
                w=min(seg,u+step-(length+u)%step+.000001)
                if int((length+u+.000001)/step)%2==0:
                    line([tuple(a+(b-a)*u/seg),tuple(a+(b-a)*w/seg)],col,width)
                u=w
            length+=seg
    def fillsegments(segs,xy,color,box):
        if not segs:return
        arr=np.array([[xy(*a),xy(*b)] for a,b in segs]);a,b=arr[:,0],arr[:,1]
        for row in range(box[1],box[3]):
            y=row+.5;keep=((a[:,1]<=y)&(y<b[:,1]))|((b[:,1]<=y)&(y<a[:,1]))
            aa,bb=a[keep],b[keep]
            xx=sorted(aa[:,0]+(bb[:,0]-aa[:,0])*(y-aa[:,1])/(bb[:,1]-aa[:,1]))
            for lo,hi in zip(xx[::2],xx[1::2]):
                lo=max(box[0],lo);hi=min(box[2],hi)
                if lo<=hi:line([(lo,row),(hi,row)],color,1)
    text(28,14,"Kudy vychází původní nášlapka 0.2.0",40,b=True)
    text(30,75,"Obuv v pracovní délce 340 mm. Výška skryté stélky je odhadnutá z vnější podešve. Všechny mechanické díly mají původní tvar.",19)
    page.paste(Image.open(TMP/"sestava.png").convert("RGB").resize((702,320)),(26,118))
    text(29,444,"Pravá bota a původní spoj při jmenovitém usazení",20,b=True)
    d.rounded_rectangle((754,118,1464,438),radius=8,fill="#fafbf9",outline="#d5ddde",width=2)
    text(770,132,"Podélné usazení v ose paty",22,b=True)
    box=(763,183,1456,411);z0,z1=data["zones"]
    def long(y,z):return (789+(60-y)*1.84,383-z*2.7)
    fillsegments(data["sag_plate"],long,teal,box);fillsegments(data["sag_liner"],long,"#9db99b",box)
    line([long(*p) for p in data["outsole"]],grey,3)
    slope=(z0["estimated_bed"]-z1["estimated_bed"])/(z0["y"]-z1["y"])
    def bed(y):return z0["estimated_bed"]+(y-z0["y"])*slope
    dash([long(46,bed(46)),long(-264,bed(-264))],ochre,2,7)
    for zone,shift in ((z0,4),(z1,5)):
        x,y=long(zone["y"],zone["estimated_bed"]);_,b=long(zone["y"],zone["external_tread_median"])
        line([(x,y),(x,b)],ochre,2);line([(x-5,b),(x+5,b)],ochre);line([(x-5,y),(x+5,y)],ochre)
        text(x+shift,y+10,f'{zone["working_stack"]:.0f} mm',15,ochre,True)
    text(802,390,"Pata",15);text(1337,390,"Špička",15)
    text(757,444,"Šedá – skutečný běhoun    •    oranžová – odhad lůžka",18,b=True)
    for x in (26,754):d.rounded_rectangle((x,504,x+710,1044),radius=9,fill="#fafbf9",outline="#d5ddde",width=2)
    text(44,520,"Příčný řez stojinou a vidlicí",23,b=True);text(44,560,"44 mm před patním měřicím místem, pohled od špičky",16)
    xr,zr=272,983;scale=3.35
    def cross(x,z):return (xr+x*scale,zr-z*scale)
    cb=(31,593,724,1023)
    for name,color in (("měkká stélka","#9db99b"),("pevná patní miska s boční stojinou",teal),("kotníková vidlice",blue),
                       ("zápustný šroub M4 přední","#243c43"),("zápustný šroub M4 zadní","#243c43")):
        # Show the lateral region of interest; the medial sole is cropped at the left edge.
        fillsegments(data["transverse"][name],cross,color,cb)
    prof=np.asarray(data["outer_right"])
    contour=[cross(x,z) for x,z in prof if cb[1]<=cross(x,z)[1]<=cb[3]]
    line(contour,grey,4)
    inner=[cross(x-5,z) for x,z in prof if z>data["bed_at_section"] and cb[1]<=cross(x,z)[1]<=cb[3]]
    dash(inner,ochre,2,6)
    z=data["bed_at_section"];side=np.interp(z,prof[:,1],prof[:,0])
    dash([cross(-69,z),cross(side-5,z)],ochre,2,6)
    def lbl(txt,x,y,q,col=fg):
        text(x,y,txt,17,col,True);line([(x,y+21),cross(*q)],col,1)
    lbl("Původní vidlice",409,650,(-3,83),blue)
    lbl("Vnější plášť ze STL",421,721,(-3,68),grey)
    lbl("Stojina nášlapky",387,798,(-15,59),teal)
    lbl("Odhad vnitřní stěny",373,884,(-10,52),ochre)
    text(45,1008,"Plná zelená plocha – řez přesným dílem 0.2.0",15,teal,True)
    text(771,520,"Kde kov protíná vnější povrch",23,b=True)
    text(771,560,"Pohled z vnější strany X+; souřadnice vůči botě",16)
    gx,gy,sc=814,973,6.2
    def mapyz(y,z):return (gx+(60-y-50)*sc,gy-(z-48)*sc)
    for z in range(50,101,10):
        a=mapyz(10,z);b=mapyz(-47,z)
        line([a,b],"#d3dddb",1);text(a[0]-29,a[1]-11,str(z),13,grey)
    for dist in range(50,111,10):
        px,py=mapyz(60-dist,48);line([(px,py),(px,py+5)],grey,1);text(px-10,py+5,str(dist),13,grey)
    text(788,605,"Výška od spodku podešve (mm)",15,grey)
    text(777,1007,"Vzdálenost od zadního okraje paty ke špičce (mm)",15,grey)
    for n,segs in data["wall_crossing_yz"].items():
        c=blue if "vidlice" in n else red
        for u,v in segs:line([mapyz(*u),mapyz(*v)],c,3)
    text(1197,709,"Obrys průniku",16,blue,True);text(1197,730,"vidlice",16,blue,True)
    text(1197,790,"Průniky hlav M4",16,red,True)
    text(1197,864,"Boční stojina",15,teal,True);text(1197,885,"plášť nekříží.",15,teal,True)
    text(30,1070,"V jmenovité poloze dosedací plocha nášlapky leží přibližně 1,7–4,6 mm uvnitř od vnějšího povrchu obuvi.",22,b=True)
    text(31,1110,"Modré a červené křivky jsou skutečné průniky obou sítí. Obálka průniku neurčuje střih boty ani skutečnou tloušťku bočnice.",17)
    text(31,1146,"Ve špičce na podélné ose sahá původní nášlapka při tomto usazení 2,0 mm (X+) a 2,5 mm (X−) pod vnější běhoun.",17,red,True)
    page.save(OUT/"usazeni-a-vystup.png")
else:
    from mathutils import Vector
    bpy.ops.wm.open_mainfile(filepath=str(OUT/"puvodni-naslap-v-bote.blend"));s=bpy.context.scene
    ctrl=s.objects["Usazení 0.2.0 | výška a vnější řez"];ctrl["Řez obuvi"]=False;ctrl.update_tag();bpy.context.view_layer.update()
    stage=bpy.data.scenes.new("Vizuální řez");stage.world=bpy.data.worlds.new("Podklad")
    root=s.objects["Bota X+ | soustava vnější podešve"]
    for obj in s.objects:
        n=obj.name
        if not (n=="Bota X+ | původní STL" or n.startswith("C47 X+ |") or n.startswith(("Výsuvná lišta |","Kotník | průběžný čep","Kotník | hlava čepu"))):continue
        if obj.type!="MESH" or obj.hide_viewport:continue
        ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());m=bpy.data.meshes.new_from_object(ev,depsgraph=bpy.context.evaluated_depsgraph_get())
        dupe=bpy.data.objects.new(n+" render",m);stage.collection.objects.link(dupe);dupe.matrix_world=root.matrix_world.inverted()@ev.matrix_world;dupe.color=obj.color
    cam_data=bpy.data.cameras.new("Oko");cam=bpy.data.objects.new("Oko",cam_data);stage.collection.objects.link(cam);stage.camera=cam
    target=Vector((-.045,-.107,.076));cam.location=target+Vector((1.,-.39,.33))
    cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler();cam_data.type="ORTHO";cam_data.ortho_scale=.50;cam_data.clip_start=.001
    stage.render.engine="BLENDER_WORKBENCH";shade=stage.display.shading;shade.color_type="OBJECT";shade.light="STUDIO"
    shade.background_type="VIEWPORT";shade.background_color=(.055,.083,.101);shade.show_cavity=True;shade.cavity_type="BOTH"
    stage.display.render_aa="8";stage.view_settings.view_transform="Standard";stage.render.resolution_percentage=100
    stage.render.resolution_x=960;stage.render.resolution_y=437;stage.render.filepath=str(TMP/"sestava.png")
    bpy.ops.render.render(write_still=True,scene=stage.name)
