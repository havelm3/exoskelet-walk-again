"""Kontrola vydaných dat proti oběma studiím a snímek skutečného exportu. Blender a potom Pillow."""
from pathlib import Path
import os,hashlib,json
import numpy as np
HERE=Path(__file__).resolve().parent
ARTICLE=HERE.parent;ROOT=ARTICLE.parents[1]
TMP=Path(os.environ["EXO_002_QA"]);TMP.mkdir(exist_ok=True,parents=True)
SIDES=(("47-prava","X+",1),("47-leva","X−",-1))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest().upper()
try:import bpy
except ImportError:
    from PIL import Image,ImageDraw,ImageFont
    for tag,side,sg in SIDES:
        dst=HERE/"varianty"/tag/"0.1.0.1"
        img=Image.new("RGB",(1500,692),"#f3f5ef");d=ImageDraw.Draw(img)
        def txt(x,y,t,k,bold=False,col="#193e43"):
            font=ImageFont.truetype("C:/Windows/Fonts/"+("segoeuib.ttf" if bold else "segoeui.ttf"),k)
            d.text((x,y),t,font=font,fill=col)
        txt(30,18,"002   /   "+tag.upper()+"   /   VÝROBNÍ REVIZE 0.1.0.1",18,True,"#007763")
        txt(30,53,"Nášlap s integrovaným bočním úchytem",38,True)
        for i in range(2):
            im=Image.open(TMP/(tag+"-uchyt-"+str(i)+".png")).convert("RGB")
            im.thumbnail((706,367));img.paste(im,(30+735*i,138))
        txt(30,523,"Celý jednodílný nášlap · otevřený výrobní Blender",21,True)
        txt(765,523,"Příruba na stojině · samostatně načtené STL",21,True)
        txt(30,582,"Stojina plynule vyrůstá z boku patní misky. Na jejím čele jsou dvě slepé dutiny Ø4,14 mm a dole obdélníková kapsa.",20)
        txt(30,632,"Šířka čela 23,40 mm   •   rozteč dutin 12,00 mm   •   šrouby a vidlice patří k protikusu.",18,False,"#4d6770")
        img.save(dst/"naslap-s-uchytem.png")
else:
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    def raw(obj):
        m=obj.data;m.calc_loop_triangles()
        return (np.array([list(v.co) for v in m.vertices]),[tuple(p.vertices) for p in m.polygons],
                np.array([list(t.vertices) for t in m.loop_triangles]))
    def faces(tree,x,y,z,dx,dy=0,dz=0):
        v=tree.ray_cast((x,y,z),(dx,dy,dz))[0];assert v is not None
        return np.array(v)
    def arm(obj,sg):
        v,f,t=raw(obj);m=np.array(obj.matrix_world)
        v=(v@m[:3,:3].T+m[:3,3])*np.array([sg,1,1])*1000
        tree=BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True)
        X=lambda y,z:float(faces(tree,3,y,z,-1)[0])
        face=X(-26,7.15);holes=[]
        for y in (-32.,-20.):
            width=faces(tree,-10,y,4,0,1)[1]-faces(tree,-10,y,4,0,-1)[1]
            depth=face-X(y,4);holes.append([width,depth])
        pocket=[faces(tree,-7.8,-26,-1.65,0,1)[1]-faces(tree,-7.8,-26,-1.65,0,-1)[1],
            faces(tree,-7.8,-26,-1.65,0,0,1)[2]-faces(tree,-7.8,-26,-1.65,0,0,-1)[2],face-X(-26,-1.65)]
        assert abs(face+6.50)<.002 and np.allclose(holes,[[4.14,7.5]]*2,atol=.005) and np.allclose(pocket,[7.4,3.4,2.55],atol=.005),(face,holes,pocket)
        return {"rovina_cela_x_mm":round(face*sg,3),"prumer_hloubka_obou_dutin_mm":np.round(holes,3).tolist(),
                "kapsa_sirka_vyska_hloubka_mm":np.round(pocket,3).tolist(),
                "delka_sirka_vyska_mm":np.round(np.ptp(v,axis=0)[[1,0,2]],3).tolist()}
    def render(obj,tag,sg,detail):
        s=bpy.context.scene
        obj.color=(.15,.50,.44,1)
        ca=bpy.data.cameras.new("Náhled");cam=bpy.data.objects.new("Kamera",ca);s.collection.objects.link(cam);s.camera=cam
        # Same physical heel datum on left and right, mirrored azimuth.
        center=Vector(((-.016 if detail else -.053)*sg,-.023 if detail else -.108,-.010 if detail else -.027))
        eye=Vector((1.*sg,-.32 if detail else -.60,.31 if detail else .52))
        cam.location=center+eye;cam.rotation_euler=(-eye).to_track_quat("-Z","Y").to_euler()
        ca.type="ORTHO";ca.ortho_scale=.086 if detail else .36;ca.clip_start=.001
        s.render.engine="BLENDER_WORKBENCH";shade=s.display.shading;shade.color_type="OBJECT";shade.light="STUDIO";shade.show_cavity=True;shade.cavity_type="BOTH"
        shade.show_shadows=True;shade.background_type="VIEWPORT";shade.background_color=(.075,.105,.12)
        s.view_settings.view_transform="Standard";s.display.render_aa="8";s.render.resolution_percentage=100
        s.render.resolution_x=1200;s.render.resolution_y=621
        s.render.filepath=str(TMP/(tag+"-uchyt-"+str(int(detail))+".png"));bpy.ops.render.render(write_still=True)
    art=ROOT/"case_study/patni-misky-eu47";src=art/"0.2.0/patni-misky-eu47.blend";fit=art/"0.6.0/pruchod-oznacenou-stenou.blend"
    assert sha(src)=="341AFA9C721EBC456BA333220CC0F9003D81B9ABA522F265E522693D765DFFED" and sha(fit)=="F82DEC745462FB323A8CA4E534352C1EA0BB4154DD08FBC8DBB6C23478885A7F"
    originals={}
    for ref in (src,fit):
        bpy.ops.wm.open_mainfile(filepath=str(ref))
        for tag,side,sign in SIDES:
            ob=bpy.context.scene.objects["C47 "+side+" | pevná patní miska s boční stojinou"]
            v,f,t=raw(ob);mat=np.array(ob.matrix_world)
            assert np.allclose(mat[:3,:3],np.diag([sign,1,1]),atol=2e-7)
            # A local ankle origin is exactly coincident with the assembly pivot.
            assert np.allclose(np.array(ob.parent.matrix_world)[:3,3],mat[:3,3],atol=1.e-7)
            new=(v*np.array([sign,1,1]),f if sign>0 else [p[::-1] for p in f],t if sign>0 else t[:,::-1])
            if tag in originals:
                a,b,c=originals[tag];assert np.array_equal(a,new[0]) and b==new[1] and np.array_equal(c,new[2])
            originals[tag]=new
    for tag,side,sg in SIDES:
        dst=HERE/"varianty"/tag/"0.1.0.1";prod=dst/"model-vyrobni.blend";stl=next(dst.glob("*.stl"))
        v,f,t=originals[tag]
        for fn in (ARTICLE/"varianty"/tag/"model.blend",prod):
            bpy.ops.wm.open_mainfile(filepath=str(fn));s=bpy.context.scene
            assert len(s.objects)==1;ob=s.objects[0];w,g,_=raw(ob)
            assert np.array_equal(v,w) and f==g and np.array_equal(ob.matrix_world,np.eye(4))
        m=arm(ob,sg);render(ob,tag,sg,False)
        dtype=np.dtype([("n","<f4",3),("v","<f4",(3,3)),("a","<u2")])
        rec=np.frombuffer(stl.read_bytes(),dtype=dtype,offset=84);assert np.array_equal(rec["v"],(1000*v[t]).astype("<f4"))
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.wm.stl_import(filepath=str(stl),global_scale=.001,use_mesh_validate=True)
        ob=bpy.context.selected_objects[0];stl_dims=arm(ob,sg);assert stl_dims==m
        render(ob,tag,sg,True)
        report={"varianta":tag,"referencni_sestavy":["0.2.0","0.6.0"],"body_blender_vs_zdroj_max_mm":0,
            "shodne_trojuhelniky_stl":len(rec),"pocatek":"osa kotníku, jednotková matice samostatného dílu",
            "mereni_vyrobni_blend_i_znovu_importovane_stl":m,"sha_blend":sha(prod),"sha_stl":sha(stl)}
        (dst/"kontrola-uchytu.json").write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
        print("PASS",tag,m,flush=True)
